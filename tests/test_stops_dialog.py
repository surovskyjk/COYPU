# Stops dialog behaviour: untouched OK, automatic Ex and Sp columns, imported ids and the matrix dock labels

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

import gui_overlay
import scenario_matrix_dock
import stops_model
from translation_manager import TranslationManager


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def silencedDialogs(monkeypatch):
    for name in ("information", "warning", "critical", "question"):
        monkeypatch.setattr(QMessageBox, name, staticmethod(lambda *args, **kwargs: QMessageBox.StandardButton.Yes))


def languageDictionary(code="en"):
    return TranslationManager().getLanguage(code)


# Stops with awkward floats that a six digit text format would move
def buildSettings():
    records = [
        stops_model.buildStopRecord("Alfa", 0.123456789012, 30.0, "Alfa town", 12000, stopId="s001"),
        stops_model.buildStopRecord("Beta", 5.1 + 0.2, 31.7, "Beta town", 800, stopId="s002"),
        stops_model.buildStopRecord("Gama", 12.3456789, 29.999999, "Gama town", 5400, stopId="s003"),
        stops_model.buildStopRecord("Delta", 20.0, 45.0, "Delta town", 300, stopId="s004"),
    ]
    stops_model.applyPatternRules(records, 2000)
    settingsData = {"stopRecords": records, "activeStopPattern": "Os", "spPopulationThreshold": 2000,
                    "isSpThresholdAuto": True, "defaultDwellTime": 30.0}
    stops_model.syncTrainStops(settingsData)
    return settingsData


def testAnUntouchedOkLeavesTheTrainStopsIdentical(qtApplication):
    settingsData = buildSettings()
    before = [list(stop) for stop in settingsData["trainStops"]]
    dialog = gui_overlay.StopsSettingsDialog(settingsData, languageDictionary(), None)

    result = dialog.getSettings()

    assert result["trainStops"] == before
    assert [record["stationingKm"] for record in result["stopRecords"]] == \
        [record["stationingKm"] for record in settingsData["stopRecords"]]
    assert result["stopRecords"] == settingsData["stopRecords"]


def testTheNumberTextReadsBackAsTheSameFloat():
    for value in (0.1 + 0.2, 12.3456789, 30.0, 1e-7, 123456.789012, 5.0):
        assert float(gui_overlay.exactNumberText(value)) == value
    assert gui_overlay.exactNumberText(30.0) == "30"


def testANewTerminusTakesExFromTheOldOne(qtApplication):
    dialog = gui_overlay.StopsSettingsDialog(buildSettings(), languageDictionary(), None)
    dialog.addStopRow()
    newRow = dialog.tableStops.rowCount() - 1
    dialog.tableStops.item(newRow, gui_overlay.STOPS_COL_KM).setText("25")

    records = dialog.readRecords()

    assert records[0]["stopInEx"] is True and records[3]["stopInEx"] is False
    assert records[4]["stopInEx"] is True and records[4]["stopInOs"] is True
    assert records[4]["stopId"] == "s005"


def testRemovingTheLastStopMovesTheTerminusBack(qtApplication):
    dialog = gui_overlay.StopsSettingsDialog(buildSettings(), languageDictionary(), None)
    dialog.tableStops.setCurrentCell(3, 0)

    dialog.removeStopRow()

    records = dialog.readRecords()
    assert [record["stopId"] for record in records] == ["s001", "s002", "s003"]
    assert [record["stopInEx"] for record in records] == [True, False, True]


def testAManualExTickSticksAndIsMarked(qtApplication):
    dialog = gui_overlay.StopsSettingsDialog(buildSettings(), languageDictionary(), None)
    exItem = dialog.patternItem(1, "Ex")

    exItem.setCheckState(Qt.CheckState.Checked)

    assert dialog.cellIsManual(1, "Ex") is True
    assert exItem.font().italic() is True
    assert exItem.toolTip() != ""
    dialog.tableStops.item(0, gui_overlay.STOPS_COL_KM).setText("0.2")
    assert dialog.cellFlag(1, "Ex") is True


def testAClickOnSpRunsTheHandlerForOnePass(qtApplication, monkeypatch):
    dialog = gui_overlay.StopsSettingsDialog(buildSettings(), languageDictionary(), None)
    passes = []
    original = dialog.updateCounters
    monkeypatch.setattr(dialog, "updateCounters", lambda: (passes.append(1), original())[1])

    dialog.patternItem(1, "Sp").setCheckState(Qt.CheckState.Checked)

    assert len(passes) == 1
    assert dialog.cellIsManual(1, "Sp") is True


def testResetOverridesIsOnlyEnabledWhileAutomaticIsOn(qtApplication):
    dialog = gui_overlay.StopsSettingsDialog(buildSettings(), languageDictionary(), None)
    assert dialog.btnResetOverrides.isEnabled() is True

    dialog.checkSpThresholdAuto.setChecked(False)
    assert dialog.btnResetOverrides.isEnabled() is False
    assert dialog.spinSpThreshold.isEnabled() is False

    dialog.checkSpThresholdAuto.setChecked(True)
    assert dialog.btnResetOverrides.isEnabled() is True


def testCsvImportKeepsTheIdsOfMatchingRows(qtApplication, monkeypatch, tmp_path):
    settingsData = buildSettings()
    dialog = gui_overlay.StopsSettingsDialog(settingsData, languageDictionary(), None)
    csvPath = tmp_path / "stops.csv"
    csvPath.write_text(
        "stopName,stationingKm,dwellTimeS\nDelta,20.0005,45\nalfa ,0.123456789012,30\nNew stop,9.0,30\n",
        encoding="utf-8")
    monkeypatch.setattr(QFileDialog, "getOpenFileName", staticmethod(lambda *args, **kwargs: (str(csvPath), "")))

    dialog.importCSV()

    records = {record["stopName"]: record for record in dialog.readRecords()}
    assert records["Delta"]["stopId"] == "s004"
    assert records["alfa"]["stopId"] == "s001"
    assert records["New stop"]["stopId"] == "s005"


def testPatternHeadersCarryTheFullNameAndMarkTheActiveOne(qtApplication):
    settingsData = buildSettings()
    settingsData["activeStopPattern"] = "Sp"
    dialog = gui_overlay.StopsSettingsDialog(settingsData, languageDictionary(), None)

    spHeader = dialog.tableStops.horizontalHeaderItem(gui_overlay.STOPS_COL_FIRST_PATTERN + 1)
    osHeader = dialog.tableStops.horizontalHeaderItem(gui_overlay.STOPS_COL_FIRST_PATTERN)

    assert spHeader.font().bold() is True and osHeader.font().bold() is False
    assert "Sp" in spHeader.toolTip() and "semi-fast" in spHeader.toolTip()
    assert osHeader.toolTip() == "Os (local)"


# --- matrix dock and dialog ---

def testDirectionComboIsLabelledByTheStopsNotByOneVehicle(qtApplication):
    settingsData = buildSettings()
    settingsData["vehicles"] = [{"directionLabels": {"forward": "Custom of vehicle one", "reverse": ""}}]
    widget = scenario_matrix_dock.ScenarioMatrixWidget(languageDictionary())

    widget.setData({"settingsData": settingsData})

    texts = [widget.directionCombo.itemText(index) for index in range(widget.directionCombo.count())]
    assert texts == ["Along the chainage: Alfa → Delta", "Opposite direction: Delta → Alfa"]
    assert widget.directionCombo.itemData(0) == "forward" and widget.directionCombo.itemData(1) == "reverse"


def testEmptyStateHidesTheTablesAndOffersARunButton(qtApplication):
    widget = scenario_matrix_dock.ScenarioMatrixWidget(languageDictionary())
    widget.show()
    requested = []
    widget.runRequested.connect(lambda: requested.append(1))

    widget.setData({"settingsData": buildSettings()})

    assert widget.emptyHost.isVisible() and not widget.tableSplitter.isVisible()
    assert not widget.controlsHost.isVisible()
    widget.runButton.click()
    assert requested == [1]


def testLegTableShowsATotalRowAndNoDwellAtTheDestination(qtApplication):
    settingsData = buildSettings()
    storage = {"settingsData": settingsData, scenario_matrix_dock.scenario_matrix.MATRIX_STORAGE_KEY: {
        "evaluatedAt": "2026-01-01T00:00:00", "inputSignature": "x", "profileKeys": ["TTP"],
        "patternKeys": ["Os"], "vehicleIndices": [0], "designContext": {},
        "cells": [{
            "profileKey": "TTP", "vehicleIndex": 0, "vehicleName": "Unit", "patternKey": "Os",
            "direction": "forward", "status": "ok", "rawTotalRunS": 900.0, "rawOriginDestS": 700.0,
            "rawRunningS": 640.0, "dwellTotalS": 60.0, "originStopId": "s001", "destinationStopId": "s003",
            "sections": [
                {"fromStopId": "s001", "toStopId": "s002", "fromStationingKm": 0.1, "toStationingKm": 5.3,
                 "lengthKm": 5.2, "rawRunS": 300.0, "dwellAtToS": 60.0, "maxSpeedKmh": 96.4},
                {"fromStopId": "s002", "toStopId": "s003", "fromStationingKm": 5.3, "toStationingKm": 12.3,
                 "lengthKm": 7.0, "rawRunS": 340.0, "dwellAtToS": 30.0}],
        }, {
            "profileKey": "TTP", "vehicleIndex": 0, "vehicleName": "Unit", "patternKey": "Os",
            "direction": "reverse", "status": "tooFewStops", "rawTotalRunS": None, "rawOriginDestS": None,
            "rawRunningS": None, "dwellTotalS": None, "originStopId": None, "destinationStopId": None,
            "sections": []}],
    }}
    widget = scenario_matrix_dock.ScenarioMatrixWidget(languageDictionary())
    widget.setData(storage)

    widget.matrixTable.setCurrentCell(0, 0)

    assert widget.legTable.rowCount() == 3
    assert widget.legTable.item(1, 4).text() == scenario_matrix_dock.NO_VALUE_TEXT
    assert widget.legTable.item(0, 4).text() == "60"
    assert widget.legTable.item(2, 0).text() == "Total"
    assert widget.legTable.item(2, 1).text() == "12.200"
    assert widget.legTable.item(2, 4).text() == "60"
    assert widget.legTable.item(0, 2).textAlignment() & Qt.AlignmentFlag.AlignRight
    # The scheduled dwell and the highest speed sit next to the raw dwell, a matrix without a speed shows none
    assert widget.legTable.columnCount() == 7
    assert widget.legTable.item(0, 5).text() == "60"
    assert widget.legTable.item(1, 5).text() == scenario_matrix_dock.NO_VALUE_TEXT
    assert widget.legTable.item(2, 5).text() == "60"
    assert widget.legTable.item(0, 6).text() == "96"
    assert widget.legTable.item(1, 6).text() == scenario_matrix_dock.NO_VALUE_TEXT
    assert widget.legTable.item(2, 6).text() == "96"

    # A cell without a result leaves no dangling separator in the info line
    widget.directionCombo.setCurrentIndex(1)
    assert not widget.cellInfoLabel.text().rstrip().endswith("·")


def testPatternCaptionsUseAPluralNeutralCount(qtApplication):
    lan = languageDictionary("cz")
    assert "zastávky: 6" in stopsCountFor(lan, 6)
    assert "stops: 1" in stopsCountFor(languageDictionary("en"), 1)


def stopsCountFor(lan, count):
    from ui_kit import stopsCountText
    return stopsCountText(lan, count)


# --- batch dialog stopping pattern import ---

import batch_config
import batch_dialog


def buildBatchDialog(settingsData):
    return batch_dialog.BatchProcessingDialog(settingsData, batch_config.BatchConfigStore(),
                                              languageDictionary(), None)


def importFiles(monkeypatch, dialog, paths):
    monkeypatch.setattr(QFileDialog, "getOpenFileNames",
                        staticmethod(lambda *args, **kwargs: ([str(path) for path in paths], "")))
    dialog.addStopsProfile()


def testNamedHeaderCsvWithoutPatternColumnsAddsThreePatterns(qtApplication, monkeypatch, tmp_path):
    csvPath = tmp_path / "line.csv"
    csvPath.write_text("stopName,stationingKm,population\nAlfa,0,9000\nBeta,5,500\nGama,10,4000\nDelta,15,100\n",
                       encoding="utf-8")
    dialog = buildBatchDialog({"spPopulationThreshold": 3000})

    importFiles(monkeypatch, dialog, [csvPath])

    labels = [profile["label"] for profile in dialog.stopsProfiles]
    assert labels == ["line · Os", "line · Sp", "line · Ex"]
    # The project's own population threshold decides the Sp pattern of the file
    assert [len(profile["trainStops"]) for profile in dialog.stopsProfiles] == [4, 3, 2]


def testLegacyCsvStillAddsOneProfile(qtApplication, monkeypatch, tmp_path):
    csvPath = tmp_path / "old.csv"
    csvPath.write_text("Station,Dwell Time,Name\n0,20,A\n5,30,B\n9,30,C\n", encoding="utf-8")
    dialog = buildBatchDialog({})

    importFiles(monkeypatch, dialog, [csvPath])

    assert [profile["label"] for profile in dialog.stopsProfiles] == ["old"]
    assert len(dialog.stopsProfiles[0]["trainStops"]) == 3


def testPatternsWithFewerThanTwoStopsAreNotAdded(qtApplication, monkeypatch, tmp_path):
    csvPath = tmp_path / "pair.csv"
    csvPath.write_text("stopName,stationingKm,stopInOs,stopInSp,stopInEx\nA,0,1,1,1\nB,5,1,0,0\n"
                       "C,9,0,1,0\n", encoding="utf-8")
    dialog = buildBatchDialog({})

    importFiles(monkeypatch, dialog, [csvPath])

    assert [profile["label"] for profile in dialog.stopsProfiles] == ["pair · Os", "pair · Sp"]


def testProjectPatternsReplaceTheEarlierOnesInsteadOfDuplicating(qtApplication):
    dialog = buildBatchDialog(buildSettings())
    dialog.appendStopsProfile("Own file", "own.csv", [[0.0, 30.0, "A"], [1.0, 30.0, "B"]])

    dialog.addProjectPatterns()
    firstIds = [profile["stopsProfileId"] for profile in dialog.stopsProfiles]
    dialog.addProjectPatterns()

    assert len(dialog.stopsProfiles) == 1 + 3
    assert dialog.stopsProfiles[0]["label"] == "Own file"
    ids = [profile["stopsProfileId"] for profile in dialog.stopsProfiles]
    assert len(set(ids)) == len(ids)
    assert firstIds[0] == ids[0]


def testProfileListUsesAPluralNeutralCount(qtApplication):
    dialog = buildBatchDialog({})
    dialog.appendStopsProfile("One", "", [[0.0, 30.0, "A"]])
    dialog.refreshStopsProfileList()

    assert dialog.stopsProfileList.item(0).text() == "One (stops: 1)"
