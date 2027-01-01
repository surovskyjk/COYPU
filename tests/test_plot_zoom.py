"""
Chainage oriented zoom: the vertical axis holds still unless the user asks for it, every row of
the sheet shows the same stretch, and two axes of one plot keep their zero lines together.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import os

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication

import kinematics_dock
import plot_widgets
import track_sheet


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


@pytest.fixture(scope="module")
def sheetCanvas(qtApplication):
    return track_sheet.TrackSheetCanvas({})


@pytest.fixture
def loadedSheet(sheetCanvas):
    stations = np.linspace(0.0, 2.0, 200)
    sheetCanvas.updateData({"LandXML": {
        "stationCantPossible": stations, "cantPossible": np.full(200, 120.0),
        "stationHorizontal": stations, "curvature": np.where(stations > 1.0, 0.002, 0.0),
        "curvatureSign": np.ones(200), "geometryType": np.full(200, "Curve"),
    }}, {}, "150")
    for rowKey in track_sheet.PLOT_ROWS:
        sheetCanvas.setVerticalZoomEnabled(rowKey, False)
        sheetCanvas.setInteractionMode(rowKey, plot_widgets.MODE_PAN)
        sheetCanvas.resetPlotView(rowKey)
    return sheetCanvas


# Cant on the left and curvature on the right axis, as the large comparison windows draw them
@pytest.fixture
def twoAxisPlot(qtApplication):
    widget = plot_widgets.CoypuPlotWidget({})
    plotItem = widget.addPlotRow("main", 0)
    widget.addRightAxis("main")
    plotItem.vb.setYRange(-170.0, 170.0, padding=0)
    widget.plotRightViews["main"].setYRange(-0.004, 0.004, padding=0)
    widget.enableZeroLock("main")
    return widget


def axisSpan(viewBox):
    low, high = viewBox.viewRange()[1]
    return high - low


def zeroFraction(viewBox):
    low, high = viewBox.viewRange()[1]
    return (0.0 - low) / (high - low)


@pytest.mark.parametrize("rowKey", track_sheet.PLOT_ROWS)
def testEveryRowNavigatesOnTheChainageAxisOnly(loadedSheet, rowKey):
    assert loadedSheet.plotItems[rowKey].vb.state["mouseEnabled"] == [True, False]


def testEveryRowFollowsTheChainageOfTheOneThatMoved(loadedSheet):
    loadedSheet.plotItems["cant"].vb.setXRange(0.5, 1.0, padding=0)
    for rowKey in track_sheet.PLOT_ROWS:
        assert loadedSheet.plotItems[rowKey].vb.viewRange()[0] == pytest.approx([0.5, 1.0]), rowKey


def testTheSecondAxisNeverTakesTheMouseItself(twoAxisPlot):
    # It sits over the primary view, so a wheel landing here would detach its zero line
    assert twoAxisPlot.plotRightViews["main"].state["mouseEnabled"] == [False, False]


def testTheSecondAxisKeepsItsProportionWhenTheFirstZoomsOut(twoAxisPlot):
    rightView, leftView = twoAxisPlot.plotRightViews["main"], twoAxisPlot.plotItems["main"].vb
    ratioBefore = axisSpan(rightView) / axisSpan(leftView)
    spanBefore = axisSpan(rightView)

    leftView.setYRange(-2000.0, 2000.0, padding=0)

    assert axisSpan(rightView) / axisSpan(leftView) == pytest.approx(ratioBefore)
    # Zooming out used to leave curvature standing at full amplitude while cant shrank
    assert axisSpan(rightView) > spanBefore * 3.5


def testBothZeroLinesStayTogetherThroughAnOffCentrePan(twoAxisPlot):
    rightView, leftView = twoAxisPlot.plotRightViews["main"], twoAxisPlot.plotItems["main"].vb
    leftView.setYRange(-100.0, 900.0, padding=0)
    assert zeroFraction(rightView) == pytest.approx(zeroFraction(leftView))


def testInteractionModesDoNotSilentlyReleaseTheVerticalAxis(loadedSheet):
    for mode in (plot_widgets.MODE_PAN, plot_widgets.MODE_BOX_ZOOM):
        loadedSheet.setInteractionMode("cant", mode)
        assert loadedSheet.plotItems["cant"].vb.state["mouseEnabled"] == [True, False]


def testVerticalZoomToggleReleasesAndRelocksTheAxis(loadedSheet):
    loadedSheet.setVerticalZoomEnabled("cant", True)
    assert loadedSheet.plotItems["cant"].vb.state["mouseEnabled"] == [True, True]
    loadedSheet.setVerticalZoomEnabled("cant", False)
    assert loadedSheet.plotItems["cant"].vb.state["mouseEnabled"] == [True, False]


def testAReleasedAxisSurvivesAnInteractionModeChange(loadedSheet):
    loadedSheet.setVerticalZoomEnabled("cant", True)
    loadedSheet.setInteractionMode("cant", plot_widgets.MODE_BOX_ZOOM)
    assert loadedSheet.plotItems["cant"].vb.state["mouseEnabled"] == [True, True]
    loadedSheet.setVerticalZoomEnabled("cant", False)


def testResetRestoresTheFixedCantScaleRatherThanTheDataExtent(loadedSheet):
    loadedSheet.plotItems["cant"].vb.setYRange(-3.0, 7.0, padding=0)
    loadedSheet.resetPlotView("cant")
    low, high = loadedSheet.plotItems["cant"].vb.viewRange()[1]
    assert (low, high) == pytest.approx((0.0, track_sheet.CANT_SCALE_MM * 1.03))


def testResetPutsTheStraightBackIntoTheMiddleOfTheCurvatureRow(loadedSheet):
    curvatureView = loadedSheet.plotItems["curvature"].vb
    curvatureView.setYRange(-3.0, 7.0, padding=0)
    loadedSheet.resetPlotView("curvature")
    assert zeroFraction(curvatureView) == pytest.approx(0.5)


def testTheContextMenuOffersBothNewEntries(loadedSheet):
    parts = loadedSheet.plotMenus["cant"]
    assert parts["verticalZoomAction"].isCheckable()
    assert not parts["verticalZoomAction"].isChecked()
    assert parts["resetViewAction"] is not None


def testMenuEntriesFollowALanguageChange(loadedSheet):
    loadedSheet.retranslateMenus({"plotVerticalZoom": "Svislé přiblížení",
                                   "plotResetFitY": "Obnovit pohled"})
    parts = loadedSheet.plotMenus["cant"]
    assert parts["verticalZoomAction"].text() == "Svislé přiblížení"
    assert parts["resetViewAction"].text() == "Obnovit pohled"
    loadedSheet.retranslateMenus({})


def testPlotsWithoutARangePolicyKeepAutoRanging(qtApplication):
    # Killing auto range everywhere would leave these plots showing nothing
    widget = kinematics_dock.KinematicsPlotWidget({})
    assert widget.plotItems["forces"].vb.state["autoRange"][1]
    assert widget.plotItems["forces"].vb.state["mouseEnabled"] == [True, False]
