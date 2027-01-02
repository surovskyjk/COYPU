# States of the program: empty, working, out of date, refused and failed
import copy

import numpy as np
import pytest
from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtWidgets import QFileDialog

import default_values
import gui
import gui_overlay
import messages
import optimization_runner
import result_state
import sample_line
import side_panels
import translation_manager
import vehicle_dialog
import workflow_dock

LANGUAGE = translation_manager.TranslationManager().getLanguage("en")
STOPS = [[10.2, 30.0], [11.6, 45.0], [13.3, 30.0]]


@pytest.fixture(scope="module")
def sharedWindow(application):
    window = gui.MainWindow()
    window.changeLanguage("en")
    window.resize(1280, 720)
    window.show()
    yield window
    window.clearProjectModified()
    window.close()


@pytest.fixture
def window(sharedWindow):
    sharedWindow.performCompleteReset()
    settle()
    return sharedWindow


# Everything the status bar said. Without a network the map may report its own fault after the last text
@pytest.fixture
def statusTexts(window, monkeypatch):
    texts = []
    showText = window.setEngineStatus
    monkeypatch.setattr(window, "setEngineStatus", lambda text: (texts.append(text), showText(text)))
    return texts


def settle(milliseconds=30):
    loop = QEventLoop()
    QTimer.singleShot(milliseconds, loop.quit)
    loop.exec()


def waitWhile(isRunning):
    for _ in range(2000):
        if not isRunning():
            break
        settle(20)
    assert not isRunning()
    settle()


def loadLine(window):
    window.parseLandXML(sample_line.buildLandXml(), "line.xml")
    window.dataStorage["settingsData"]["trainStops"] = copy.deepcopy(STOPS)
    settle()


def calculateAll(window):
    loadLine(window)
    window.calculateGeometry()
    window.calculateTrainSpeed()
    waitWhile(window.simulationController.isRunning)


def stepState(window, stepKey):
    window.refreshWorkflow()
    return window.leftColumn.workflow.stepButtons[stepKey].state


def testSheetWithoutLineOffersToLoadOne(window):
    sheet = window.sheetWidget
    assert sheet.emptyState.isVisible() and sheet.loadButton.text() and sheet.openButton.text()
    assert window.runPanel.emptyLabel.isVisible() and not window.runPanel.table.isVisible()
    loadLine(window)
    assert not sheet.emptyState.isVisible()
    # The next step is offered where its result will stand
    assert window.runPanel.emptyButton.text() == LANGUAGE["designCantButton"]


@pytest.mark.parametrize("command", ["calculateGeometry", "calculateGeometryI", "calculateTrainSpeed",
                                     "runAlignmentOptimization", "exportLandXml", "appendLandXML",
                                     "exportVehicleReport", "exportGeometryReport"])
def testCommandWithoutLineSaysWhatIsMissing(window, shownMessages, command):
    getattr(window, command)()
    assert [text.split(" | ")[0] for text in shownMessages] == [LANGUAGE["needLine"]]


@pytest.mark.parametrize("content", ["<LandXML><broken", "<LandXML/>"])
def testUnusableFileKeepsTheLoadedLine(window, shownMessages, content):
    loadLine(window)
    before = window.dataStorage["LandXML"]
    window.parseLandXML(content, "broken.xml")
    window.appendLandXMLContent(content, "broken.xml")
    window.parseXMLTTP(content, "broken.xml")
    assert window.dataStorage["LandXML"] is before
    assert len(shownMessages) == 3 and all("broken.xml" in text for text in shownMessages)


def testCancelledFileChoiceIsSilent(window, shownMessages, monkeypatch):
    monkeypatch.setattr(QFileDialog, "getOpenFileName", staticmethod(lambda *args, **kwargs: ("", "")))
    window.openLandXML()
    window.openXMLTTP()
    window.openAutodetectXML()
    assert shownMessages == []


def testChangedInputMakesOnlyItsResultsOutOfDate(window, shownMessages, monkeypatch):
    calculateAll(window)
    assert stepState(window, workflow_dock.STEP_RUN) in (workflow_dock.STATE_DONE, workflow_dock.STATE_WARNING)
    oldSpeeds = np.array(window.dataStorage["kinematicsSpeedM_0"])

    window.dataStorage["settingsData"]["trainMaxSpeed"] = 70.0
    assert stepState(window, workflow_dock.STEP_RUN) == workflow_dock.STATE_OUTDATED
    assert stepState(window, workflow_dock.STEP_CANT) != workflow_dock.STATE_OUTDATED
    assert window.runPanel.outdatedMessage.isVisible() and LANGUAGE["partVehicle"] in window.runPanel.outdatedMessage.textLabel.text()
    assert np.array_equal(oldSpeeds, window.dataStorage["kinematicsSpeedM_0"])

    # It is not written to a file, and no file is even asked for
    monkeypatch.setattr(QFileDialog, "getSaveFileName", staticmethod(lambda *args, **kwargs: pytest.fail("asked for a file")))
    window.exportVehicleReport(0)
    assert shownMessages[-1].startswith(LANGUAGE["outdatedExport"])

    window.runPanel.outdatedMessage.button.click()
    waitWhile(window.simulationController.isRunning)
    assert stepState(window, workflow_dock.STEP_RUN) != workflow_dock.STATE_OUTDATED
    assert not window.runPanel.outdatedMessage.isVisible()


def testChangedLimitsMakeTheCantDesignOutOfDate(window):
    calculateAll(window)
    window.dataStorage["settingsData"]["maxD"] = [120.0]
    assert stepState(window, workflow_dock.STEP_CANT) == workflow_dock.STATE_OUTDATED
    assert stepState(window, workflow_dock.STEP_RUN) != workflow_dock.STATE_OUTDATED
    window.elementPanel.outdatedMessage.button.click()
    assert stepState(window, workflow_dock.STEP_CANT) != workflow_dock.STATE_OUTDATED


def testHandTypedSpeedsCountOnlyForAVehicleThatUsesThem():
    storage = {"settingsData": copy.deepcopy(default_values.defVal), "LandXML": {}}
    before = result_state.runInputs(storage, STOPS)
    storage["settingsData"]["manualSpeedLimits"] = [[10.0, 60.0]]
    assert result_state.changedParts(before, result_state.runInputs(storage, STOPS)) == []
    storage["settingsData"]["speedLimitPlot"] = ["manualSpeedLimits", "manualSpeedLimits"]
    assert result_state.changedParts(before, result_state.runInputs(storage, STOPS)) == ["vehicle", "speeds"]
    # Results of unknown origin, as in an opened project, are never called out of date
    assert result_state.changedParts(None, before) == []


def testStoppedRunKeepsTheOldResults(window, statusTexts):
    calculateAll(window)
    oldResults = window.simulationResultsByProfile
    window.calculateTrainSpeed()
    assert window.statusStopButton.isVisible() and window.statusProgress.isVisible()
    window.statusStopButton.click()
    assert not window.statusStopButton.isEnabled()
    waitWhile(window.simulationController.isRunning)
    assert window.simulationResultsByProfile is oldResults
    assert LANGUAGE["statusSimulationStopped"] in statusTexts
    assert not window.statusStopButton.isVisible() and window.calculateTrainSpeedAction.isEnabled()


def testStoppedOptimisationKeepsTheLoadedLine(window, statusTexts):
    loadLine(window)
    before = np.array(window.dataStorage["LandXML"]["stationHorizontal"])
    window.runAlignmentOptimization()
    window.optimizationController.cancelOptimization()
    waitWhile(window.optimizationController.isRunning)
    assert np.array_equal(before, window.dataStorage["LandXML"]["stationHorizontal"])
    assert LANGUAGE["optStopped"] in statusTexts
    assert window.alignmentOptimizationAction.isEnabled() and not window.statusProgress.isVisible()


def testOptimizerLeavesAfterTheCurrentCurve(designedStorage):
    worker = optimization_runner.OptimizationWorker(
        optimization_runner.buildOptimizationStorage(designedStorage), {}, "design", "EPSG:5514", True)
    payloads, progress = [], []
    worker.optimizationFinished.connect(payloads.append)
    worker.progressChanged.connect(lambda done, total: progress.append(done))
    worker.requestCancel()
    worker.runOptimization()
    assert payloads == [{"wasCancelled": True}] and progress == [1]


def testFailedRunSaysSoAndKeepsTheResults(window, shownMessages):
    calculateAll(window)
    oldResults = window.simulationResultsByProfile
    window.onSimulationFailed("broken engine")
    assert shownMessages[-1].startswith(LANGUAGE["simulationFailed"])
    assert stepState(window, workflow_dock.STEP_RUN) == workflow_dock.STATE_ERROR
    assert window.simulationResultsByProfile is oldResults
    window.calculateTrainSpeed()
    waitWhile(window.simulationController.isRunning)
    assert stepState(window, workflow_dock.STEP_RUN) != workflow_dock.STATE_ERROR


def testUnsavedProjectIsNotReportedAsSaved(window, shownMessages, tmp_path):
    loadLine(window)
    # A folder of the same name cannot be replaced by the file
    (tmp_path / "project.coypu" / "inside").mkdir(parents=True)
    assert window.writeProjectTo(str(tmp_path / "project.coypu")) is False
    assert shownMessages[-1].startswith(LANGUAGE["projectNotSaved"])
    assert window.isProjectModified


def testBatchRunsInTheStatusBar(window, statusTexts):
    window.startWork(3, window.batchController.cancelBatch)
    window.onBatchVariantStarted(1, "Line A")
    assert statusTexts[-1].endswith(", Line A") and "2" in statusTexts[-1]
    assert window.statusStopButton.isVisible()
    window.endWork()


# Opening a settings window and applying it without a change must not call the results out of date
def testAppliedWindowWithoutAChangeChangesNothing(application):
    for dialog in buildWindows():
        settings = dialog.settingsData
        storage = {"settingsData": settings, "LandXML": {}}
        before = (result_state.runInputs(storage, STOPS), result_state.designInputs(storage, False))
        settings.update(dialog.getSettings())
        after = (result_state.runInputs(storage, STOPS), result_state.designInputs(storage, False))
        assert [result_state.changedParts(*pair) for pair in zip(before, after)] == [[], []], type(dialog).__name__


# ---- values that cannot be used ------------------------------------------------------------------

def buildWindows():
    settings = copy.deepcopy(default_values.defVal)
    settings["manualSpeedLimits"] = [[10.0, 60.0], [11.0, 80.0]]
    settings["trainStops"] = copy.deepcopy(STOPS)
    return (gui_overlay.GeometrySettingsDialog(settings, LANGUAGE), gui_overlay.StopsSettingsDialog(settings, LANGUAGE),
            gui_overlay.SpeedSettingsDialog(settings, LANGUAGE), vehicle_dialog.VehicleSettingsDialog(settings, LANGUAGE))


def testUntouchedWindowsHaveNothingToCorrect(application):
    for dialog in buildWindows():
        assert dialog.inputCheck.refresh() == [], type(dialog).__name__


def testTextInPlaceOfANumberKeepsTheWindowOpen(application):
    limits, stops, speeds, vehicles = buildWindows()
    limits.tableNlin.item(1, 2).setText("ten")
    stops.tableStops.item(1, gui_overlay.STOPS_COL_KM).setText("abc")
    speeds.tableSpeeds.item(0, 1).setText("")
    vehicles.pages.widget(0).inputBrakeDecel.setText("0")
    for dialog in (limits, stops, speeds, vehicles):
        accepted = []
        dialog.accepted.connect(lambda: accepted.append(True))
        dialog.footer.mainButton.click()
        assert not accepted and not dialog.inputCheck.message.isHidden(), type(dialog).__name__
    # The page with the value is opened, and its cell carries the words
    assert limits.pageList.names.currentItem() is limits.limitItems[limits.tableNlin]
    assert limits.tableNlin.currentColumn() == 2 and "ten" in limits.tableNlin.item(1, 2).toolTip()

    limits.tableNlin.item(1, 2).setText("10")
    accepted = []
    limits.accepted.connect(lambda: accepted.append(True))
    limits.footer.mainButton.click()
    assert accepted and limits.inputCheck.message.isHidden()


def testEmptyRowAndRemovedVehicleHoldNothing(application):
    _, stops, speeds, vehicles = buildWindows()
    speeds.addSpeedRow()
    stops.addStopRow()
    assert speeds.inputCheck.refresh() == [] and stops.inputCheck.refresh() == []
    vehicles.copyVehicle()
    vehicles.pages.widget(1).inputMass.setText("x")
    assert len(vehicles.inputCheck.refresh()) == 1
    vehicles.removeVehicle(1)
    assert vehicles.inputCheck.refresh() == []


def testMessageWindowReturnsTheChosenAction(application, monkeypatch):
    monkeypatch.setattr(messages.MessageWindow, "exec", lambda window: window.actionButtons[1].click())
    assert messages.tellFailure(None, LANGUAGE, "Title", "Text", "details", (("A", 1), ("B", 2))) == 2
    monkeypatch.setattr(messages.MessageWindow, "exec", lambda window: window.reject())
    assert messages.tellFailure(None, LANGUAGE, "Title", actions=(("A", 1),)) is None


def testEveryStateHasItsSign(application):
    for state in ("DONE", "WAITING", "WARNING", "OUTDATED", "RUNNING", "ERROR"):
        assert not messages.signIcon(getattr(workflow_dock, f"STATE_{state}")).isNull()


# A long vehicle name takes the whole row, the units of the other rows stay in the panel
def testLongVehicleNameKeepsUnitsInPanel(application):
    table = side_panels.PropertyTable()
    table.resize(200, 100)
    table.setRows([("Vehicle", None, "A vehicle with quite a long name", ""), ("Length", "L", "18.185", "km")])
    table.show()
    application.processEvents()
    unitLabel = table.rowLabels[1][0][3]
    assert unitLabel.geometry().right() <= 200
    assert table.minimumSizeHint().width() <= 200


# The report page says how to make a report, and the run report gets its room beside the one of the geometry
def testReportPageShowsOnlyReportsThatExist(window):
    window.showReportAction.trigger()
    settle()
    assert window.reportVehicleTable.isHidden()
    assert window.reportGeometryWidget.placeholderText() == LANGUAGE["reportEmpty"]
    window.reportVehicleTable.setData([{"Info": "1"}])
    window.showReportView()
    assert window.reportGeometryWidget.isHidden() and not window.reportVehicleTable.isHidden()
    window.reportGeometryWidget.setPlainText("report")
    window.showReportView()
    settle()
    left, right = window.reportSplitter.sizes()
    assert abs(left - right) < 20
    window.reportGeometryWidget.setPlainText("")
    window.reportVehicleTable.setData({})
    window.showMapView()
