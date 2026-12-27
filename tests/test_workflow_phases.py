"""
Workflow phase separation guards: loading, optional optimization and the cant design must stay
three distinct, user driven steps that never silently run each other.

These build a real MainWindow on the offscreen Qt platform.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import copy
import os
import time

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from test_alignment_optimizer import buildLscslDict

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication, QMessageBox

import default_values
import geometry_engine
import gui
import optimization_runner
import source_stack

# The synthetic corridor every case in this module optimizes
OPTIMIZATION_CONFIG = {"dMaxM": 0.5, "lMinM": 25.0,
                       "modeLcl": "shiftArc", "modeLscsl": "shiftAndExtend"}


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


# Modal dialogs would block a headless run, so they are recorded rather than shown
@pytest.fixture(autouse=True)
def silencedDialogs(monkeypatch):
    shown = []
    for name in ("information", "warning", "critical"):
        monkeypatch.setattr(QMessageBox, name,
                            staticmethod(lambda *args, **kwargs: shown.append(name)))
    return shown


# One window serves the whole module, a web view per test is slow and its teardown can stall
@pytest.fixture(scope="module")
def sharedWindow(qtApplication):
    return gui.MainWindow()


@pytest.fixture
def mainWindow(sharedWindow):
    sharedWindow.baselineAlignmentCache = None
    sharedWindow.lastGeometryReportLines = []
    sharedWindow.lastVehicleReportIndex = None
    sharedWindow.dataStorage["settingsData"] = copy.deepcopy(default_values.defVal)
    for storageKey in [key for key in sharedWindow.dataStorage
                       if key.startswith(("kinematics", "speedLimits", "stationSpeed"))]:
        sharedWindow.dataStorage.pop(storageKey, None)

    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 400.0)
    # Only the presence of a map polyline gates the calculation, its content is not under test
    lxml["alignmentCoordinates"] = []
    lxml["denseAlignment"] = []
    sharedWindow.dataStorage["LandXML"] = lxml
    sharedWindow.dataStorage["settingsData"]["trainStops"] = [[0.25, 60.0, "Halt A"],
                                                              [0.65, 30.0, "Halt B"]]
    sharedWindow.updateOptimizationActionState()
    return sharedWindow


# Drive phase 2 synchronously through the same pipeline the worker thread uses
def runOptimizationPhase(window, config=None):
    window.captureBaselineAlignment()
    window.restoreBaselineAlignmentData()
    window.clearOptimizationResults(refresh=False)
    window.publishBaselineComparison()

    workerStorage = optimization_runner.buildOptimizationStorage(window.dataStorage)
    payload = optimization_runner.runOptimizedPipeline(
        workerStorage, config or OPTIMIZATION_CONFIG, "design", "EPSG:5514", None, True)
    window.onOptimizationFinished(payload)
    return payload


def testOptimizationDoesNotRunTheCantOrSpeedEngines(mainWindow):
    mainWindow.calculateGeometry()
    assert mainWindow.dataStorage.get("speedLimits150") is not None

    payload = runOptimizationPhase(mainWindow)

    # Phase 2 returns geometry only, and the now stale cant and speed results are dropped
    assert "results" not in payload
    assert mainWindow.dataStorage.get("speedLimits150") is None
    assert mainWindow.dataStorage["LandXML"].get("optimizationSummary")


def testOptimizedGeometryBecomesTheActiveAlignment(mainWindow):
    baselineStations = np.array(mainWindow.dataStorage["LandXML"]["stationHorizontal"])
    runOptimizationPhase(mainWindow)

    lxml = mainWindow.dataStorage["LandXML"]
    assert not np.allclose(lxml["stationHorizontal"], baselineStations)
    assert np.all(np.diff(lxml["stationHorizontal"]) >= -1e-9)
    # The muted comparison series still holds the imported geometry
    assert np.allclose(lxml["stationHorizontalBaseline"], baselineStations)


def testAsBuiltModeIsBlockedWhileAnOptimizationIsActive(mainWindow):
    mainWindow.updateOptimizationActionState()
    assert mainWindow.calculateGeometryIAction.isEnabled()

    runOptimizationPhase(mainWindow)
    assert not mainWindow.calculateGeometryIAction.isEnabled()
    assert "cant" in mainWindow.calculateGeometryIAction.toolTip().lower()

    mainWindow.revertToBaselineAlignment()
    assert mainWindow.calculateGeometryIAction.isEnabled()


def testStopsFollowTheOptimizedChainageAndComeBackOnRevert(mainWindow):
    enteredStops = [stationKm for stationKm, _ in mainWindow.collectStations()]
    runOptimizationPhase(mainWindow)

    projectedStops = [stationKm for stationKm, _ in mainWindow.collectStations()]
    assert projectedStops != enteredStops
    # A stop only ever slides along the corridor, it never jumps to a different part of the line
    for entered, projected in zip(enteredStops, projectedStops):
        assert abs(projected - entered) < 0.05

    mainWindow.revertToBaselineAlignment()
    assert [stationKm for stationKm, _ in mainWindow.collectStations()] == enteredStops


def testRevertRestoresTheImportedAlignment(mainWindow):
    baselineStations = np.array(mainWindow.dataStorage["LandXML"]["stationHorizontal"])
    runOptimizationPhase(mainWindow)
    mainWindow.revertToBaselineAlignment()

    lxml = mainWindow.dataStorage["LandXML"]
    assert np.allclose(lxml["stationHorizontal"], baselineStations)
    assert not lxml.get("optimizationSummary")
    assert "stationHorizontalBaseline" not in lxml


def testRepeatedOptimizationIsMeasuredAgainstTheImportedAlignment(mainWindow):
    firstSummary = runOptimizationPhase(mainWindow)["summary"]
    secondSummary = runOptimizationPhase(mainWindow)["summary"]
    # Re-running must not compound the slew by optimizing an already optimized axis
    assert secondSummary["maxSlewM"] == pytest.approx(firstSummary["maxSlewM"], abs=1e-9)


def testCantDesignRerunsCleanlyOnTheOptimizedGeometry(mainWindow):
    mainWindow.calculateGeometry()
    baselineSpeeds = np.array(mainWindow.dataStorage["speedLimits150"])

    runOptimizationPhase(mainWindow)
    mainWindow.calculateGeometry()

    optimizedSpeeds = np.array(mainWindow.dataStorage["speedLimits150"])
    assert optimizedSpeeds.size > 0
    assert baselineSpeeds.shape != optimizedSpeeds.shape or not np.allclose(baselineSpeeds, optimizedSpeeds)


# The simulation runs on a worker thread, so the event loop has to be spun until it reports back
def waitForSimulation(mainWindow, timeoutS=60.0):
    deadline = time.monotonic() + timeoutS
    while mainWindow.simulationController.isRunning() and time.monotonic() < deadline:
        QApplication.processEvents()
    QApplication.processEvents()
    assert not mainWindow.simulationController.isRunning(), "simulation did not finish in time"


def testCalculationSignalsRefreshTheReportsAndStatsDock(mainWindow):
    refreshed = []
    mainWindow.geometryCalculationFinished.connect(lambda: refreshed.append("geometry"))
    mainWindow.vehicleCalculationFinished.connect(lambda: refreshed.append("vehicle"))

    mainWindow.calculateGeometry()
    assert refreshed == ["geometry"]

    mainWindow.calculateTrainSpeed()
    waitForSimulation(mainWindow)
    assert refreshed == ["geometry", "vehicle"]


def testSimulateEvaluatesEveryPermittedProfile(mainWindow):
    mainWindow.calculateGeometry()
    mainWindow.calculateTrainSpeed()
    waitForSimulation(mainWindow)

    # A finished cant design makes all four design tiers drivable for a vehicle certified to 150 mm
    assert set(mainWindow.simulationResultsByProfile) >= {"100", "130", "150"}
    for profileKey, resultsByDirection in mainWindow.simulationResultsByProfile.items():
        # Both travel directions are evaluated for every tier in the same run
        assert set(resultsByDirection) == {"forward", "reverse"}
        for directionKey, resultsByVehicle in resultsByDirection.items():
            timesS = resultsByVehicle["0"]["kinematicsTimeS"]
            assert timesS is not None and len(timesS) > 0, f"{profileKey} {directionKey} produced no trajectory"


def testSwitchingProfileReprojectsWithoutRerunningTheEngine(mainWindow):
    mainWindow.calculateGeometry()
    mainWindow.calculateTrainSpeed()
    waitForSimulation(mainWindow)

    for profileKey in ("100", "130", "150"):
        mainWindow.profileState.setActiveProfile(profileKey)
        projected = np.array(mainWindow.dataStorage["kinematicsTimeS_0"])
        cached = np.array(
            mainWindow.simulationResultsByProfile[profileKey]["forward"]["0"]["kinematicsTimeS"])

        # No worker was started, the flat keys were reprojected straight from the cache
        assert not mainWindow.simulationController.isRunning()
        assert projected.size > 0
        assert np.allclose(projected, cached)


def testDirectionSwitchReprojectsTheCacheWithoutRerunning(mainWindow):
    mainWindow.calculateGeometry()
    mainWindow.calculateTrainSpeed()
    waitForSimulation(mainWindow)
    cachedBefore = mainWindow.simulationResultsByProfile
    forwardStations = np.array(mainWindow.dataStorage["kinematicsStationM_0"])
    assert forwardStations[0] < forwardStations[-1]

    mainWindow.reverseDirectionAction.setChecked(True)

    # No worker was started, the flat keys now describe the reverse run of the same cache
    assert not mainWindow.simulationController.isRunning()
    assert mainWindow.simulationResultsByProfile is cachedBefore
    reverseStations = np.array(mainWindow.dataStorage["kinematicsStationM_0"])
    assert reverseStations[0] > reverseStations[-1]
    assert mainWindow.dataStorage["settingsData"]["runReversed"] is True

    mainWindow.reverseDirectionAction.setChecked(False)
    assert np.array(mainWindow.dataStorage["kinematicsStationM_0"])[0] < reverseStations[0]
    assert not mainWindow.simulationController.isRunning()


# ---------------------------------------------------------------------------
# The baseline an optimization is measured against always comes from the imported sources
# ---------------------------------------------------------------------------

# Alignment reached the way a real import leaves it, recorded in the source stack as well
def importAlignment(window, lxml):
    lxml = copy.deepcopy(lxml)
    lxml["alignmentCoordinates"] = []
    lxml["denseAlignment"] = []
    window.sourceStack.clearKind(source_stack.LANDXML_KIND)
    stations = lxml["stationHorizontal"]
    window.sourceStack.addEntry(source_stack.LANDXML_KIND, "import.xml", copy.deepcopy(lxml),
                                float(np.min(stations)), float(np.max(stations)))
    window.dataStorage["LandXML"] = lxml
    return lxml


@pytest.fixture
def importedWindow(mainWindow):
    importAlignment(mainWindow, mainWindow.dataStorage["LandXML"])
    yield mainWindow
    mainWindow.sourceStack.clearAll()
    mainWindow.baselineAlignmentCache = None


# Save, then open the archive the way a new session does, with no cache of the earlier one
def saveAndReopen(window, tmpPath):
    manager = window.projectFileManager
    archivePath = tmpPath / "reopened.coypu"
    manager.writeProjectArchive(archivePath, manager.buildProjectPayload(window),
                                manager.collectRawAssets(window))
    window.baselineAlignmentCache = None
    assert window.loadProjectFile(str(archivePath), adoptPath=False)


def testReopenedProjectIsReoptimizedFromItsImportNotFromThePreviousResult(importedWindow, tmp_path):
    importedLxml = copy.deepcopy(importedWindow.dataStorage["LandXML"])
    runOptimizationPhase(importedWindow)
    firstLxml = copy.deepcopy(importedWindow.dataStorage["LandXML"])

    saveAndReopen(importedWindow, tmp_path)
    runOptimizationPhase(importedWindow)

    lxml = importedWindow.dataStorage["LandXML"]
    # The rerun starts from the import again, so it lands exactly where the first run did
    assert np.allclose(lxml["stationHorizontal"], firstLxml["stationHorizontal"], atol=1e-9)
    assert np.allclose(lxml["lineStartX"], firstLxml["lineStartX"], atol=1e-9)
    assert np.allclose(lxml["chainageMapActiveKm"], firstLxml["chainageMapActiveKm"], atol=1e-9)
    # And the muted comparison curve is still the import, not the previous optimization
    assert np.allclose(lxml["stationHorizontalBaseline"], importedLxml["stationHorizontal"])


def testClearingAReopenedProjectRestoresTheImport(importedWindow, tmp_path):
    importedLxml = copy.deepcopy(importedWindow.dataStorage["LandXML"])
    runOptimizationPhase(importedWindow)
    importedWindow.calculateGeometry()
    saveAndReopen(importedWindow, tmp_path)

    importedWindow.revertToBaselineAlignment()

    lxml = importedWindow.dataStorage["LandXML"]
    assert np.allclose(lxml["stationHorizontal"], importedLxml["stationHorizontal"])
    assert np.allclose(lxml["lineStartX"], importedLxml["lineStartX"])
    assert not lxml.get("optimizationSummary")
    # Speeds designed on the optimized axis do not describe the import it went back to
    assert importedWindow.dataStorage.get("speedLimits150") is None


def testANewImportIsOptimizedRatherThanTheCachedPreviousAlignment(importedWindow):
    runOptimizationPhase(importedWindow)
    otherImport = importAlignment(importedWindow, buildLscslDict(300.0, 40.0, 40.0, 30.0, 400.0))

    runOptimizationPhase(importedWindow)

    lxml = importedWindow.dataStorage["LandXML"]
    assert np.allclose(lxml["stationHorizontalBaseline"], otherImport["stationHorizontal"])
    assert lxml["optimizationSummary"]["groups"][0]["radiusOldM"] == pytest.approx(300.0)


def testImportedCurvatureIsPlottedOnTheActiveChainage(importedWindow):
    runOptimizationPhase(importedWindow)
    lxml = importedWindow.dataStorage["LandXML"]
    importedWindow.graphsWidget.updateGeometryData(lxml)

    plottedStations = importedWindow.graphsWidget.plotSeries["geometry"]["curvatureBaseline"]["x"]
    assert np.allclose(plottedStations,
                       geometry_engine.projectChainageKmArray(lxml, lxml["stationHorizontalBaseline"]))
    # Both curves end together, the imported one no longer overshoots by the length the curve gave up
    assert plottedStations[-1] == pytest.approx(lxml["stationHorizontal"][-1])


# ---------------------------------------------------------------------------
# Review fixes: direction view during a run, blocked project actions, cleaned matrix, ribbon pattern
# ---------------------------------------------------------------------------

import scenario_matrix
import stops_model


def simulateBothDirections(window):
    window.calculateGeometry()
    window.calculateTrainSpeed()
    waitForSimulation(window)


def testDirectionSwitchStaysAvailableWhileAMatrixOrBatchRuns(mainWindow, monkeypatch):
    simulateBothDirections(mainWindow)
    monkeypatch.setattr(mainWindow, "isCalculationRunning", lambda: True)

    mainWindow.reverseDirectionAction.setChecked(True)

    # The cached direction is projected at once, so the flat arrays match the flipped flag
    stationsM = np.array(mainWindow.dataStorage["kinematicsStationM_0"])
    assert mainWindow.dataStorage["settingsData"]["runReversed"] is True
    assert stationsM[0] > stationsM[-1]
    mainWindow.reverseDirectionAction.setChecked(False)
    assert np.array(mainWindow.dataStorage["kinematicsStationM_0"])[0] < stationsM[0]


def testUncachedDirectionDuringARunRevertsTheToggle(mainWindow, monkeypatch):
    simulateBothDirections(mainWindow)
    for directionResults in mainWindow.simulationResultsByProfile.values():
        directionResults.pop("reverse", None)
    monkeypatch.setattr(mainWindow, "isCalculationRunning", lambda: True)
    started = []
    monkeypatch.setattr(mainWindow, "calculateTrainSpeed", lambda: started.append(1))

    mainWindow.reverseDirectionAction.setChecked(True)

    assert mainWindow.reverseDirectionAction.isChecked() is False
    assert mainWindow.dataStorage["settingsData"].get("runReversed") is False
    assert started == []
    assert np.array(mainWindow.dataStorage["kinematicsStationM_0"])[0] < \
        np.array(mainWindow.dataStorage["kinematicsStationM_0"])[-1]


def testProjectActionsAreBlockedWhileACalculationRuns(mainWindow, monkeypatch):
    monkeypatch.setattr(mainWindow, "isCalculationRunning", lambda: True)
    marker = {"stopRecords": ["kept"]}
    mainWindow.dataStorage["settingsData"].update(marker)

    assert mainWindow.loadProjectFile("does-not-matter.coypu") is False
    mainWindow.newProject()
    mainWindow.openProject()

    assert mainWindow.dataStorage["settingsData"]["stopRecords"] == ["kept"]
    mainWindow.dataStorage["settingsData"]["stopRecords"] = []


def testCleanAllEmptiesTheMatrixDock(mainWindow):
    mainWindow.dataStorage[scenario_matrix.MATRIX_STORAGE_KEY] = {
        "evaluatedAt": "x", "inputSignature": "x", "profileKeys": ["TTP"], "patternKeys": ["Os"],
        "vehicleIndices": [0], "designContext": {},
        "cells": [{"profileKey": "TTP", "vehicleIndex": 0, "vehicleName": "U", "patternKey": "Os",
                   "direction": "forward", "status": "tooFewStops", "sections": []}]}
    mainWindow.scenarioMatrixWidget.setData(mainWindow.dataStorage)
    assert mainWindow.scenarioMatrixWidget.currentMatrix() is not None

    mainWindow.cleanData()

    assert mainWindow.scenarioMatrixWidget.currentMatrix() is None
    assert scenario_matrix.MATRIX_STORAGE_KEY not in mainWindow.dataStorage


def testRibbonPatternSelectorEditsTheActivePattern(mainWindow):
    settingsData = mainWindow.dataStorage["settingsData"]
    settingsData["trainStops"] = [[0.0, 20.0, "A"], [0.4, 30.0, "B"], [0.8, 30.0, "C"]]
    stops_model.ensureStopSettings(settingsData)
    mainWindow.refreshPatternCombo()
    comboTexts = [mainWindow.ribbonPatternCombo.itemText(index) for index in range(3)]
    assert comboTexts == ["Os (local) (stops: 3)", "Sp (semi-fast) (stops: 2)", "Ex (express) (stops: 2)"]
    assert mainWindow.ribbonPatternCombo.currentData() == "Os"

    mainWindow.ribbonPatternCombo.setCurrentIndex(2)

    assert settingsData["activeStopPattern"] == "Ex"
    assert settingsData["trainStops"] == [[0.0, 20.0, "A"], [0.8, 30.0, "C"]]
    assert [stop[1] for stop in mainWindow.collectStations()] == ["A", "C"]

    settingsData["activeStopPattern"] = "Os"
    stops_model.syncTrainStops(settingsData)
    mainWindow.refreshPatternCombo()


def testSaveWithoutAKartoDatasetWritesNoPointer(mainWindow, monkeypatch, tmp_path):
    import json
    import zipfile
    monkeypatch.setattr(mainWindow.projectFileManager, "collectKartoDataset", lambda window: None)
    target = tmp_path / "nokarto.coypu"

    assert mainWindow.writeProjectTo(str(target))

    with zipfile.ZipFile(target) as archive:
        assert "karto/dataset.json" not in archive.namelist()
        assert "kartoDataset" not in json.loads(archive.read("project.json"))
