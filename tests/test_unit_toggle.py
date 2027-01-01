"""
The km/h versus m/s toggle must reach every axis, table column and hover readout, not just the
kinematics dock it was originally wired to.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import os

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from test_alignment_optimizer import buildLscslDict

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication, QMessageBox

import gui


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def silencedDialogs(monkeypatch):
    for name in ("information", "warning", "critical"):
        monkeypatch.setattr(QMessageBox, name, staticmethod(lambda *args, **kwargs: None))


@pytest.fixture(scope="module")
def sharedWindow(qtApplication):
    window = gui.MainWindow()
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 400.0)
    lxml["alignmentCoordinates"] = []
    lxml["denseAlignment"] = []
    window.dataStorage["LandXML"] = lxml
    window.dataStorage["settingsData"]["trainStops"] = [[0.25, 60.0, "A"], [0.65, 30.0, "B"]]
    window.calculateGeometry()
    return window


@pytest.fixture
def mainWindow(sharedWindow):
    sharedWindow.toggleUnitsAction.setChecked(False)
    return sharedWindow


def testSpeedAxisCaptionFollowsTheToggle(mainWindow):
    mainWindow.toggleUnitsAction.setChecked(True)
    assert "km/h" in mainWindow.sheetWidget.canvas.plotTitles["speed"]

    mainWindow.toggleUnitsAction.setChecked(False)
    assert "m/s" in mainWindow.sheetWidget.canvas.plotTitles["speed"]


def testSpeedCurvesAreRescaledNotJustRelabelled(mainWindow):
    mainWindow.toggleUnitsAction.setChecked(True)
    mainWindow.refreshSheet()
    kmhSeries = mainWindow.sheetWidget.canvas.plotSeries["speed"].get("speedLimits150")
    assert kmhSeries is not None and kmhSeries["y"].size > 0
    kmhPeak = float(np.nanmax(kmhSeries["y"]))

    mainWindow.toggleUnitsAction.setChecked(False)
    mainWindow.refreshSheet()
    msPeak = float(np.nanmax(mainWindow.sheetWidget.canvas.plotSeries["speed"]["speedLimits150"]["y"]))
    assert msPeak == pytest.approx(kmhPeak / 3.6, rel=1e-6)


def testHoverReadoutFollowsTheDistanceUnit(mainWindow):
    mainWindow.sheetWidget.canvas.setUnitSystem(True)
    assert mainWindow.sheetWidget.canvas.formatChainage(1.25) == "km 1.250"

    mainWindow.sheetWidget.canvas.setUnitSystem(False)
    assert mainWindow.sheetWidget.canvas.formatChainage(1.25) == "1,250.0 m"


def testStatusBarChainageFollowsTheDistanceUnit(mainWindow):
    mainWindow.toggleUnitsAction.setChecked(True)
    mainWindow.updateStatusChainage(2.5)
    assert mainWindow.statusChainageLabel.text().endswith("km 2.500")

    mainWindow.toggleUnitsAction.setChecked(False)
    mainWindow.updateStatusChainage(2.5)
    assert mainWindow.statusChainageLabel.text().endswith("2,500.0 m")


def testDesignSegmentHeadersFollowTheToggle(mainWindow):
    statsWidget = mainWindow.trackStatsWidget

    statsWidget.useKmh = True
    assert "km/h" in statsWidget.designSegmentHeaders()[1]
    assert "km" in statsWidget.designSegmentHeaders()[2]

    statsWidget.useKmh = False
    assert "m/s" in statsWidget.designSegmentHeaders()[1]
    assert statsWidget.designSegmentHeaders()[2].endswith("[m]")


def testDesignSpeedValuesAreConvertedNotOnlyLabelled(mainWindow):
    statsWidget = mainWindow.trackStatsWidget
    statsWidget.useKmh = True
    kmhText = statsWidget.formatDesignSpeed(144.0)
    statsWidget.useKmh = False
    msText = statsWidget.formatDesignSpeed(144.0)
    assert float(kmhText) == pytest.approx(144.0)
    assert float(msText) == pytest.approx(40.0, rel=1e-3)


def testMapLegendCaptionIsTranslatedAndFollowsTheToggle(mainWindow):
    mainWindow.mapWidget.setUnitSystem(True)
    assert mainWindow.mapWidget.speedLegendCaption().endswith("[km/h]")

    mainWindow.mapWidget.setUnitSystem(False)
    assert mainWindow.mapWidget.speedLegendCaption().endswith("[m/s]")


def testTogglingUnitsMarksTheProjectModified(mainWindow):
    mainWindow.isProjectModified = False
    mainWindow.toggleUnitsAction.setChecked(True)
    assert mainWindow.isProjectModified
