"""
Multi profile kinematics evaluation, including the TTP only case that used to produce nothing.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import copy
import os
import time

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication, QMessageBox

import batch_metrics
import profile_state
import project_file
import simulation_runner


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


# Pumping the loop below also fires timers other modules queued, so modals are recorded not shown
@pytest.fixture(autouse=True)
def silencedDialogs(monkeypatch):
    shown = []
    for dialogName in ("information", "warning", "critical", "question"):
        monkeypatch.setattr(QMessageBox, dialogName,
                            staticmethod(lambda *args, **kwargs: shown.append(dialogName)))
    return shown


# The synthetic vehicle every case here drives, certified to the conventional 150 mm by default
def buildVehicle(maxCantDeficiencyMm=150.0):
    return {
        "trainParam": [["Test unit", 1.08, 113.5, 52.9]],
        "trainRes": [["Test unit", 1.6616, 0.00415, 0.00017]],
        "trainTrac": [["Test unit", 0, 200, 150.0, 0, 0]],
        "trainMaxSpeed": 160.0,
        "trainBrakeDecel": 1.0,
        "maxCantDeficiencyMm": maxCantDeficiencyMm,
    }


# A 2 km corridor carrying an imported TTP profile and, optionally, a designed V150 profile
def buildStorage(withDesignProfile=False, maxCantDeficiencyMm=150.0):
    storage = {
        "stationSpeedLimits": np.array([0.0, 0.5, 1.2, 2.0]),
        "speedLimits": np.array([80.0, 120.0, 60.0, 100.0]),
        "settingsData": {
            "defaultDwellTime": 30.0,
            "trainStops": [[0.0, 0.0, "A"], [1.0, 60.0, "B"], [2.0, 0.0, "C"]],
            "vehicles": [buildVehicle(maxCantDeficiencyMm)],
        },
    }
    if withDesignProfile:
        storage["stationSpeed150"] = np.array([0.0, 1.0, 2.0])
        storage["speedLimits150"] = np.array([160.0, 160.0, 160.0])
    return storage


# --- worker storage isolation ---

def testWorkerStorageCarriesEveryLoadedProfile():
    storage = buildStorage(withDesignProfile=True)
    workerStorage = simulation_runner.buildSimulationStorage(storage, [[0.0, 0.0, "A"]])

    assert workerStorage["stationSpeedLimits"] is not None
    assert workerStorage["speedLimits150"] is not None
    assert "stationSpeed100" not in workerStorage


def testWorkerStorageOwnsTheProjectedStopsWithoutTouchingTheCaller():
    storage = buildStorage()
    enteredStops = copy.deepcopy(storage["settingsData"]["trainStops"])

    workerStorage = simulation_runner.buildSimulationStorage(storage, [[5.0, 0.0, "projected"]])

    # The caller's own stop list must survive untouched, which is what removed the restore race
    assert storage["settingsData"]["trainStops"] == enteredStops
    assert workerStorage["settingsData"]["trainStops"] == [[5.0, 0.0, "projected"]]


def testProfileEvaluationNeverMutatesTheBaseStorage():
    baseStorage = simulation_runner.buildSimulationStorage(buildStorage(withDesignProfile=True), [])
    before = copy.deepcopy(baseStorage["settingsData"]["vehicles"])

    simulation_runner.runProfileEvaluation(baseStorage, "TTP")
    assert baseStorage["settingsData"]["vehicles"] == before


def testOverriddenVehicleKeepsItsOwnProfile():
    storage = buildStorage()
    storage["settingsData"]["vehicles"][0]["speedLimitPlot"] = ["unlimited", "unlimited"]
    baseStorage = simulation_runner.buildSimulationStorage(storage, [])

    profileStorage = simulation_runner.runProfileEvaluation(baseStorage, "TTP")
    assert profileStorage["settingsData"]["vehicles"][0]["speedLimitPlot"] == ["unlimited", "unlimited"]


def testSharedDirectionIsStampedOntoEveryVehicle():
    storage = buildStorage()
    storage["settingsData"]["runReversed"] = True
    storage["settingsData"]["vehicles"].append(buildVehicle())

    workerStorage = simulation_runner.buildSimulationStorage(storage, [])
    assert all(vehicleSettings["runReversed"]
               for vehicleSettings in workerStorage["settingsData"]["vehicles"])


def testStaleVehicleDirectionLosesToTheSharedOne():
    storage = buildStorage()
    # An older project file pinned the direction per vehicle, the ribbon toggle now overrides it
    storage["settingsData"]["vehicles"][0]["runReversed"] = True

    workerStorage = simulation_runner.buildSimulationStorage(storage, [])
    assert workerStorage["settingsData"]["vehicles"][0]["runReversed"] is False


def testProfileEvaluationStampsItsOwnDirectionOntoItsCopy():
    baseStorage = simulation_runner.buildSimulationStorage(buildStorage(), [])

    reverseStorage = simulation_runner.runProfileEvaluation(baseStorage, "TTP", True)
    forwardStorage = simulation_runner.runProfileEvaluation(baseStorage, "TTP", False)

    assert reverseStorage["settingsData"]["vehicles"][0]["runReversed"] is True
    assert forwardStorage["settingsData"]["vehicles"][0]["runReversed"] is False
    assert baseStorage["settingsData"]["vehicles"][0]["runReversed"] is False
    assert reverseStorage["kinematicsStationM_0"][0] > reverseStorage["kinematicsStationM_0"][-1]
    assert forwardStorage["kinematicsStationM_0"][0] < forwardStorage["kinematicsStationM_0"][-1]


def testPipelineCachesBothDirectionsOfEveryTier():
    storage = buildStorage(withDesignProfile=True)
    baseStorage = simulation_runner.buildSimulationStorage(storage, storage["settingsData"]["trainStops"])
    progress = []

    payload = simulation_runner.runMultiProfilePipeline(
        baseStorage, ["TTP", "150"], lambda done, total: progress.append((done, total)))

    assert payload["evaluatedProfileKeys"] == ["TTP", "150"]
    for profileKey in ("TTP", "150"):
        assert set(payload["resultsByProfile"][profileKey]) == {"forward", "reverse"}
        forwardStations = np.asarray(
            payload["resultsByProfile"][profileKey]["forward"]["0"]["kinematicsStationM"], dtype=float)
        reverseStations = np.asarray(
            payload["resultsByProfile"][profileKey]["reverse"]["0"]["kinematicsStationM"], dtype=float)
        assert forwardStations[0] < forwardStations[-1]
        assert reverseStations[0] > reverseStations[-1]
    # Progress counts two engine passes per tier
    assert progress[-1] == (4, 4)


def testCancelledPipelineKeepsOnlyTheFinishedPasses():
    baseStorage = simulation_runner.buildSimulationStorage(buildStorage(), [])
    calls = []

    # The run is cancelled once the first pass has been cached
    def cancelAfterFirstPass():
        calls.append(1)
        return len(calls) > 1

    payload = simulation_runner.runMultiProfilePipeline(baseStorage, ["TTP"], None, cancelAfterFirstPass)
    assert set(payload["resultsByProfile"]["TTP"]) == {"forward"}
    assert payload["evaluatedProfileKeys"] == []


def testReversedRunIntegratesFromTheHighestChainage():
    storage = buildStorage()
    baseStorage = simulation_runner.buildSimulationStorage(
        storage, storage["settingsData"]["trainStops"])

    payload = simulation_runner.runMultiProfilePipeline(baseStorage, ["TTP"])
    reverseResults = payload["resultsByProfile"]["TTP"]["reverse"]["0"]
    stationsM = np.asarray(reverseResults["kinematicsStationM"], dtype=float)
    assert stationsM[0] > stationsM[-1]

    flatStorage = dict(storage)
    flatStorage["simulatedTrainStops"] = payload["projectedTrainStops"]
    for resultKey in simulation_runner.PROFILE_RESULT_KEYS:
        flatStorage[f"{resultKey}_0"] = reverseResults[resultKey]

    _, originDestTime, legs = batch_metrics.computeTravelTimeSections(flatStorage, 0)
    # The stops are listed A to C but reached C to A, so every section must still read positive
    assert originDestTime is not None and originDestTime > 0.0
    assert [label for label, _ in legs] == ["C → B", "B → A"]
    assert all(legTime is not None and legTime > 0.0 for _, legTime in legs)


# --- which tiers actually run ---

def testOnlyLoadedProfilesAreEvaluable():
    vehicles = [buildVehicle()]
    assert simulation_runner.evaluableProfileKeys(buildStorage(), vehicles) == ["TTP"]
    assert simulation_runner.evaluableProfileKeys(buildStorage(withDesignProfile=True),
                                                  vehicles) == ["TTP", "150"]


def testUncertifiedTiersAreExcluded():
    storage = buildStorage(withDesignProfile=True, maxCantDeficiencyMm=130.0)
    vehicles = storage["settingsData"]["vehicles"]
    # A 130 mm vehicle may not drive the V150 design profile, but TTP stays available to it
    assert simulation_runner.evaluableProfileKeys(storage, vehicles) == ["TTP"]


def testNothingIsEvaluableWithoutAnyProfile():
    storage = {"settingsData": {"vehicles": [buildVehicle()]}}
    assert simulation_runner.evaluableProfileKeys(storage, [buildVehicle()]) == []


# --- the reported bug ---

def testTtpOnlyRunProducesRealTravelTimes():
    storage = buildStorage()
    vehicles = profile_state.vehicleSettingsList(storage)
    profileKeys = simulation_runner.evaluableProfileKeys(storage, vehicles)
    baseStorage = simulation_runner.buildSimulationStorage(
        storage, storage["settingsData"]["trainStops"])

    payload = simulation_runner.runMultiProfilePipeline(baseStorage, profileKeys)
    assert payload["evaluatedProfileKeys"] == ["TTP"]

    vehicleResults = payload["resultsByProfile"]["TTP"]["forward"]["0"]
    timesS = np.asarray(vehicleResults["kinematicsTimeS"], dtype=float)
    speedsMs = np.asarray(vehicleResults["kinematicsSpeedM"], dtype=float)

    assert timesS.size > 0
    assert np.all(np.diff(timesS) > 0), "the elapsed time array must be strictly increasing"
    # The run is bounded by the TTP ceiling, not by the vehicle's own 160 km/h top speed
    assert np.max(speedsMs) * 3.6 <= 120.0 + 1e-6

    # Project onto the flat keys the statistics dock reads and confirm no section is a fake zero
    flatStorage = dict(storage)
    flatStorage["simulatedTrainStops"] = payload["projectedTrainStops"]
    for resultKey in simulation_runner.PROFILE_RESULT_KEYS:
        flatStorage[f"{resultKey}_0"] = vehicleResults[resultKey]

    _, originDestTime, legs = batch_metrics.computeTravelTimeSections(flatStorage, 0)
    assert originDestTime is not None and originDestTime > 0.0
    assert legs and all(legTime is not None and legTime > 0.0 for _, legTime in legs)


def testUncertifiedVehicleGetsNoTrajectory():
    storage = buildStorage(withDesignProfile=True, maxCantDeficiencyMm=100.0)
    baseStorage = simulation_runner.buildSimulationStorage(storage, [])

    payload = simulation_runner.runMultiProfilePipeline(baseStorage, ["150"])
    for directionKey in ("forward", "reverse"):
        vehicleResults = payload["resultsByProfile"]["150"][directionKey]["0"]
        assert vehicleResults["kinematicsTimeS"] is None
        assert vehicleResults["kinematicsWarning"] == simulation_runner.WARNING_NOT_CERTIFIED


def testCacheSurvivesTheProjectFileJsonRoundTrip():
    baseStorage = simulation_runner.buildSimulationStorage(buildStorage(), [])
    payload = simulation_runner.runMultiProfilePipeline(baseStorage, ["TTP"])

    restored = project_file.decodeValue(project_file.encodeValue(payload["resultsByProfile"]))
    # Vehicle indices are stored as strings because encodeValue stringifies every dict key
    assert "0" in restored["TTP"]["forward"]
    assert len(restored["TTP"]["forward"]["0"]["kinematicsTimeS"]) > 0
    assert len(restored["TTP"]["reverse"]["0"]["kinematicsTimeS"]) > 0


# --- threading ---

def testControllerRunsOffTheGuiThread(qtApplication):
    controller = simulation_runner.SimulationController()
    received = []
    controller.simulationFinished.connect(received.append)

    storage = buildStorage()
    controller.startSimulation(storage, ["TTP"], storage["settingsData"]["trainStops"])
    assert controller.isRunning()

    deadline = time.monotonic() + 60.0
    while not received and time.monotonic() < deadline:
        QApplication.processEvents()

    assert received, "the worker never reported back"
    assert not controller.isRunning()
    assert set(received[0]["resultsByProfile"]["TTP"]) == {"forward", "reverse"}
    controller.waitForFinish()
