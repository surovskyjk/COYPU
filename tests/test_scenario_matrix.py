# Scenario matrix over pattern, tier, vehicle and direction on a small synthetic corridor

import copy
import os
import time

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication

import schedule_rules
import scenario_matrix
import stops_model


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


# A synthetic vehicle with constant tractive effort, certified up to the given cant deficiency
def buildVehicle(name, maxCantDeficiencyMm=150.0):
    return {
        "trainParam": [[name, 1.08, 113.5, 52.9]],
        "trainRes": [[name, 1.6616, 0.00415, 0.00017]],
        "trainTrac": [[name, 0, 200, 150.0, 0, 0]],
        "trainMaxSpeed": 160.0,
        "trainBrakeDecel": 1.0,
        "maxCantDeficiencyMm": maxCantDeficiencyMm,
        "directionLabels": {"forward": "", "reverse": ""},
    }


# Five stops on a 4 km corridor, the Sp pattern keeps three of them and the Ex pattern the two endpoints
def buildRecords():
    records = [stops_model.buildStopRecord(f"Stop {index}", float(index), 60.0, stopId=f"s00{index + 1}")
               for index in range(5)]
    for index, record in enumerate(records):
        record["stopInSp"] = index in (0, 2, 4)
        record["stopInEx"] = index in (0, 4)
    return records


def buildStorage(records=None, withZeroSpeedTier=False):
    storage = {
        "stationSpeedLimits": np.array([0.0, 1.5, 4.0]),
        "speedLimits": np.array([100.0, 120.0, 100.0]),
        "stationSpeed150": np.array([0.0, 2.0, 4.0]),
        "speedLimits150": np.array([160.0, 0.0 if withZeroSpeedTier else 160.0, 160.0]),
        "LandXML": {"stationHorizontal": np.array([0.0, 4.0])},
        "settingsData": {
            "defaultDwellTime": 30.0,
            "stopRecords": records if records is not None else buildRecords(),
            "activeStopPattern": "Os",
            "vehicles": [buildVehicle("Certified unit"), buildVehicle("Regional unit", 100.0)],
        },
    }
    return storage


def runMatrix(storage, profileKeys, vehicleIndices, patternKeys, cancelCallback=None, progress=None):
    job = scenario_matrix.buildMatrixJob(storage, profileKeys, vehicleIndices, patternKeys)
    return scenario_matrix.runScenarioMatrix(job, progress, cancelCallback)


@pytest.fixture(scope="module")
def fullMatrix():
    storage = buildStorage()
    return storage, runMatrix(storage, ["TTP", "150"], [0, 1], ["Os", "Sp", "Ex"])


def findCell(matrix, profileKey, vehicleIndex, patternKey, directionKey):
    matches = [cell for cell in matrix["cells"]
               if (cell["profileKey"], cell["vehicleIndex"], cell["patternKey"], cell["direction"])
               == (profileKey, vehicleIndex, patternKey, directionKey)]
    assert len(matches) == 1
    return matches[0]


def testCellCountIsPatternsTimesTiersTimesDirectionsTimesVehicles(fullMatrix):
    _, matrix = fullMatrix

    assert len(matrix["cells"]) == 3 * 2 * 2 * 2
    assert matrix["patternKeys"] == ["Os", "Sp", "Ex"]
    assert matrix["vehicleIndices"] == [0, 1]
    assert scenario_matrix.countEnginePasses(3, 2) == 12
    assert not matrix["wasCancelled"]


def testFewerStopsNeverTakeLonger(fullMatrix):
    _, matrix = fullMatrix

    for profileKey in ("TTP", "150"):
        for directionKey in ("forward", "reverse"):
            osCell = findCell(matrix, profileKey, 0, "Os", directionKey)
            spCell = findCell(matrix, profileKey, 0, "Sp", directionKey)
            exCell = findCell(matrix, profileKey, 0, "Ex", directionKey)
            assert osCell["status"] == spCell["status"] == exCell["status"] == scenario_matrix.STATUS_OK
            assert exCell["rawOriginDestS"] <= spCell["rawOriginDestS"] <= osCell["rawOriginDestS"]
            assert exCell["rawOriginDestS"] < osCell["rawOriginDestS"]


def testReverseDirectionLegsComeInReverseOrder(fullMatrix):
    _, matrix = fullMatrix

    forward = findCell(matrix, "TTP", 0, "Os", "forward")
    reverse = findCell(matrix, "TTP", 0, "Os", "reverse")

    assert [section["fromStopId"] for section in forward["sections"]] == ["s001", "s002", "s003", "s004"]
    assert [section["toStopId"] for section in forward["sections"]] == ["s002", "s003", "s004", "s005"]
    assert [section["fromStopId"] for section in reverse["sections"]] == ["s005", "s004", "s003", "s002"]
    assert [section["toStopId"] for section in reverse["sections"]] == ["s004", "s003", "s002", "s001"]
    assert (forward["originStopId"], forward["destinationStopId"]) == ("s001", "s005")
    assert (reverse["originStopId"], reverse["destinationStopId"]) == ("s005", "s001")
    assert all(section["toStationingKm"] < section["fromStationingKm"] for section in reverse["sections"])


def testOriginDestinationIsRunningPlusIntermediateDwell(fullMatrix):
    _, matrix = fullMatrix

    cell = findCell(matrix, "TTP", 0, "Os", "forward")

    assert cell["dwellTotalS"] == pytest.approx(3 * 60.0)
    assert cell["rawOriginDestS"] == pytest.approx(cell["rawRunningS"] + cell["dwellTotalS"], abs=1.0)
    assert cell["rawTotalRunS"] >= cell["rawOriginDestS"]
    assert all(section["lengthKm"] == pytest.approx(1.0) for section in cell["sections"])
    assert sum(section["rawRunS"] for section in cell["sections"]) == pytest.approx(cell["rawRunningS"])


def testUncertifiedVehicleGetsNotCertified(fullMatrix):
    _, matrix = fullMatrix

    for directionKey in ("forward", "reverse"):
        blocked = findCell(matrix, "150", 1, "Os", directionKey)
        assert blocked["status"] == scenario_matrix.STATUS_NOT_CERTIFIED
        assert blocked["rawOriginDestS"] is None and blocked["sections"] == []
        # TTP is open to every vehicle, and the certified vehicle keeps its V150 run
        assert findCell(matrix, "TTP", 1, "Os", directionKey)["status"] == scenario_matrix.STATUS_OK
        assert findCell(matrix, "150", 0, "Os", directionKey)["status"] == scenario_matrix.STATUS_OK


def testPatternWithASingleStopIsFlaggedTooFewStops():
    records = buildRecords()
    for record in records:
        record["stopInEx"] = record["stopId"] == "s001"
    storage = buildStorage(records)

    matrix = runMatrix(storage, ["TTP"], [0], ["Ex"])

    assert [cell["status"] for cell in matrix["cells"]] == [scenario_matrix.STATUS_TOO_FEW_STOPS] * 2
    assert all(cell["rawTotalRunS"] is not None for cell in matrix["cells"])


def testZeroSpeedTierIsFlaggedInsteadOfSimulated():
    storage = buildStorage(withZeroSpeedTier=True)

    matrix = runMatrix(storage, ["150"], [0], ["Os"])

    assert [cell["status"] for cell in matrix["cells"]] == [scenario_matrix.STATUS_ZERO_SPEED_SECTION] * 2


def testCancelStopsBetweenPasses():
    storage = buildStorage()
    calls = []

    def cancelAfterOnePass():
        calls.append(1)
        return len(calls) > 1

    matrix = runMatrix(storage, ["TTP"], [0], ["Os", "Sp"], cancelCallback=cancelAfterOnePass)

    assert matrix["wasCancelled"] is True
    assert len(matrix["cells"]) == 1


def testProgressCountsEveryEnginePass():
    progress = []

    runMatrix(buildStorage(), ["TTP"], [0], ["Os", "Ex"], progress=lambda done, total: progress.append((done, total)))

    assert progress[0] == (0, 4)
    assert progress[-1] == (4, 4)


def testWorkerCopyNeverTouchesTheCallersStorage():
    storage = buildStorage()
    before = copy.deepcopy(storage["settingsData"])

    runMatrix(storage, ["TTP"], [0, 1], ["Os"])

    assert storage["settingsData"] == before
    assert "trainStops" not in storage["settingsData"]


# --- signature and staleness ---

def testSignatureTracksTheInputsThatChangeTheResult():
    storage = buildStorage()
    baseline = scenario_matrix.computeInputSignature(storage)

    assert scenario_matrix.computeInputSignature(copy.deepcopy(storage)) == baseline

    movedStop = copy.deepcopy(storage)
    movedStop["settingsData"]["stopRecords"][1]["stationingKm"] = 1.2
    assert scenario_matrix.computeInputSignature(movedStop) != baseline

    heavierVehicle = copy.deepcopy(storage)
    heavierVehicle["settingsData"]["vehicles"][0]["trainParam"][0][2] = 200.0
    assert scenario_matrix.computeInputSignature(heavierVehicle) != baseline

    otherProfile = copy.deepcopy(storage)
    otherProfile["speedLimits"] = np.array([100.0, 90.0, 100.0])
    assert scenario_matrix.computeInputSignature(otherProfile) != baseline

    longerLine = copy.deepcopy(storage)
    longerLine["LandXML"]["stationHorizontal"] = np.array([0.0, 4.5])
    assert scenario_matrix.computeInputSignature(longerLine) != baseline


def testDirectionLabelsDoNotInvalidateTheMatrix():
    storage = buildStorage()
    baseline = scenario_matrix.computeInputSignature(storage)
    storage["settingsData"]["vehicles"][0]["directionLabels"]["forward"] = "Towards the coast"
    assert scenario_matrix.computeInputSignature(storage) == baseline


def testChangedInputsMarkTheStoredMatrixStaleWithoutDroppingIt():
    storage = buildStorage()
    storage[scenario_matrix.MATRIX_STORAGE_KEY] = runMatrix(storage, ["TTP"], [0], ["Os"])
    assert scenario_matrix.isMatrixStale(storage) is False

    storage["settingsData"]["stopRecords"][2]["stationingKm"] = 2.2

    assert scenario_matrix.isMatrixStale(storage) is True
    assert len(storage[scenario_matrix.MATRIX_STORAGE_KEY]["cells"]) == 2


def testScheduledValuesFollowTheMarginsWithoutAnotherRun(fullMatrix):
    _, matrix = fullMatrix
    cell = findCell(matrix, "TTP", 0, "Os", "forward")

    plain = schedule_rules.defaultScheduleSettings()
    padded = copy.deepcopy(plain)
    # The short legs each round up by most of a step, so only a large margin lifts the run above that floor
    padded["recoveryMargins"]["Os"]["percent"] = 100.0

    plainResult = schedule_rules.scheduleCell(cell, plain)
    paddedResult = schedule_rules.scheduleCell(cell, padded)

    assert paddedResult["scheduledOriginDestS"] > plainResult["scheduledOriginDestS"] >= cell["rawOriginDestS"]
    assert sum(paddedResult["scheduledLegsS"]) + sum(paddedResult["scheduledDwellsS"]) == pytest.approx(
        paddedResult["scheduledOriginDestS"])
    assert sum(paddedResult["scheduledDwellsS"]) == pytest.approx(cell["dwellTotalS"])


def testEverySectionKeepsItsHighestSimulatedSpeed(fullMatrix):
    _, matrix = fullMatrix

    for cell in matrix["cells"]:
        if cell["status"] != scenario_matrix.STATUS_OK:
            continue
        for section in cell["sections"]:
            assert 0.0 < section["maxSpeedKmh"] <= 160.0 + 1e-6

    # The first kilometre of the forward run lies inside the 100 km/h limit
    forward = findCell(matrix, "TTP", 0, "Os", "forward")
    assert forward["sections"][0]["maxSpeedKmh"] <= 100.0 + 1e-6
    assert forward["sections"][-1]["maxSpeedKmh"] > forward["sections"][0]["maxSpeedKmh"]


def testKartoSectionsCarryTheScheduledDwellAndTheMaxSpeed(fullMatrix):
    storage, matrix = fullMatrix
    import karto_export
    storage = copy.deepcopy(storage)
    storage[scenario_matrix.MATRIX_STORAGE_KEY] = matrix
    settingsData = storage["settingsData"]
    records = stops_model.normalizeStopRecords(settingsData["stopRecords"])

    scenarios = karto_export.buildTravelTimes(storage, settingsData, records)["scenarios"]
    okScenarios = [scenario for scenario in scenarios if scenario["status"] == scenario_matrix.STATUS_OK]

    assert okScenarios
    for scenario in okScenarios:
        sections = scenario["sections"]
        # The destination dwell is not part of the journey
        assert sections[-1]["scheduledDwellAtToS"] is None
        scheduledTotalS = sum(section["scheduledRunS"] for section in sections) + sum(
            section["scheduledDwellAtToS"] for section in sections[:-1])
        assert scheduledTotalS == pytest.approx(scenario["scheduledOriginDestS"])
        for section in sections:
            assert section["maxSpeedKmh"] == round(section["maxSpeedKmh"], karto_export.SPEED_DECIMALS)


def testCsvHasOneRowPerLegAndOneForACellWithoutLegs(fullMatrix):
    storage, matrix = fullMatrix
    import karto_export
    storage = copy.deepcopy(storage)
    storage[scenario_matrix.MATRIX_STORAGE_KEY] = matrix
    settingsData = storage["settingsData"]
    records = stops_model.normalizeStopRecords(settingsData["stopRecords"])

    scenarios = karto_export.buildTravelTimes(storage, settingsData, records)["scenarios"]
    lines = scenario_matrix.scenariosToCsv(scenarios).splitlines()

    assert lines[0].split(",") == list(scenario_matrix.CSV_COLUMNS)
    expectedRows = sum(max(len(scenario["sections"]), 1) for scenario in scenarios)
    assert len(lines) - 1 == expectedRows


# --- threading ---

def testControllerRunsTheMatrixOffTheGuiThread(qtApplication):
    controller = scenario_matrix.ScenarioMatrixController()
    received = []
    controller.matrixFinished.connect(received.append)

    controller.startMatrix(buildStorage(), ["TTP"], [0], ["Os"])
    assert controller.isRunning()

    deadline = time.monotonic() + 60.0
    while not received and time.monotonic() < deadline:
        QApplication.processEvents()

    assert received, "the worker never reported back"
    assert not controller.isRunning()
    assert len(received[0]["cells"]) == 2
    controller.waitForFinish()


# --- review fixes: what the signature covers, train length, a failing start ---

def testPopulationAndMunicipalityNeverMakeTheMatrixStale():
    storage = buildStorage()
    baseline = scenario_matrix.computeInputSignature(storage)

    storage["settingsData"]["stopRecords"][1]["population"] = 99999
    storage["settingsData"]["stopRecords"][1]["municipalityName"] = "Renamed town"
    storage["settingsData"]["stopRecords"][1]["stopName"] = "Renamed stop"

    assert scenario_matrix.computeInputSignature(storage) == baseline

    storage["settingsData"]["stopRecords"][1]["dwellTimeS"] = 90.0
    assert scenario_matrix.computeInputSignature(storage) != baseline


@pytest.mark.parametrize("landXmlKey", ["slope", "curvature", "stationVertical"])
def testEveryAlignmentArrayTheEngineReadsChangesTheSignature(landXmlKey):
    storage = buildStorage()
    storage["LandXML"][landXmlKey] = np.array([0.0, 1.0, 2.0])
    baseline = scenario_matrix.computeInputSignature(storage)

    storage["LandXML"][landXmlKey] = np.array([0.0, 1.0, 2.5])

    assert scenario_matrix.computeInputSignature(storage) != baseline


def testOnlyTheVehiclesAndPatternsOfTheStoredMatrixCount():
    storage = buildStorage()
    storage[scenario_matrix.MATRIX_STORAGE_KEY] = runMatrix(storage, ["TTP"], [0], ["Os"])
    assert scenario_matrix.isMatrixStale(storage) is False

    # A vehicle and a pattern outside the matrix can change freely
    storage["settingsData"]["vehicles"][1]["trainParam"][0][2] = 250.0
    for record in storage["settingsData"]["stopRecords"]:
        record["stopInEx"] = False
    storage["settingsData"]["stopRecords"][2]["stopInSp"] = False
    assert scenario_matrix.isMatrixStale(storage) is False

    storage["settingsData"]["vehicles"][0]["trainParam"][0][2] = 250.0
    assert scenario_matrix.isMatrixStale(storage) is True


def testAnotherTierOutsideTheMatrixDoesNotMakeItStale():
    storage = buildStorage()
    storage[scenario_matrix.MATRIX_STORAGE_KEY] = runMatrix(storage, ["TTP"], [0], ["Os"])

    storage["speedLimits150"] = np.array([150.0, 150.0, 150.0])

    assert scenario_matrix.isMatrixStale(storage) is False


def testTrainLongerThanTheLineGetsItsOwnStatus():
    storage = buildStorage()
    storage["settingsData"]["vehicles"][0]["trainParam"][0][3] = 9000.0

    matrix = runMatrix(storage, ["TTP"], [0], ["Os"])

    assert [cell["status"] for cell in matrix["cells"]] == [scenario_matrix.STATUS_TRAIN_TOO_LONG] * 2
    assert all(cell["rawOriginDestS"] is None for cell in matrix["cells"])


def testAFailingStartLeavesTheControllerIdle(qtApplication):
    controller = scenario_matrix.ScenarioMatrixController()

    with pytest.raises(TypeError):
        controller.startMatrix(buildStorage(), ["TTP"], None, ["Os"])

    assert not controller.isRunning()
    assert controller.thread is None
