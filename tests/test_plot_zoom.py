"""
Chainage oriented zoom: the vertical axis holds still unless the user asks for it, and the
curvature axis keeps both its zero line and its proportion against the cant axis at every zoom.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import os

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication

import graphs_dock
import kinematics_dock
import plot_widgets


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


@pytest.fixture(scope="module")
def graphsWidget(qtApplication):
    return graphs_dock.PerformanceGraphsWidget({})


@pytest.fixture
def loadedWidget(graphsWidget):
    stations = np.linspace(0.0, 2.0, 200)
    graphsWidget.updateGeometryData({
        "stationCantPossible": stations, "cantPossible": np.full(200, 120.0),
        "stationHorizontal": stations, "curvature": np.where(stations > 1.0, 0.002, 0.0),
    })
    graphsWidget.restoreGeometryRange()
    graphsWidget.setVerticalZoomEnabled("geometry", False)
    graphsWidget.setInteractionMode("geometry", plot_widgets.MODE_PAN)
    return graphsWidget


def axisSpan(viewBox):
    low, high = viewBox.viewRange()[1]
    return high - low


def zeroFraction(viewBox):
    low, high = viewBox.viewRange()[1]
    return (0.0 - low) / (high - low)


@pytest.mark.parametrize("plotKey", ["geometry", "speed", "slew"])
def testEveryPlotNavigatesOnTheChainageAxisOnly(loadedWidget, plotKey):
    assert loadedWidget.plotItems[plotKey].vb.state["mouseEnabled"] == [True, False]


def testTheCurvatureViewNeverTakesTheMouseItself(loadedWidget):
    # It sits over the primary view, so a wheel landing here would detach its zero line
    assert loadedWidget.plotRightViews["geometry"].state["mouseEnabled"] == [False, False]


def testCurvatureKeepsItsProportionWhenTheCantAxisZoomsOut(loadedWidget):
    rightView = loadedWidget.plotRightViews["geometry"]
    ratioBefore = axisSpan(rightView) / axisSpan(loadedWidget.plotGeometry.vb)
    spanBefore = axisSpan(rightView)

    loadedWidget.plotGeometry.vb.setYRange(-2000.0, 2000.0, padding=0)

    assert axisSpan(rightView) / axisSpan(loadedWidget.plotGeometry.vb) == pytest.approx(ratioBefore)
    # Zooming out used to leave curvature standing at full amplitude while cant shrank
    assert axisSpan(rightView) > spanBefore * 3.5


def testCurvatureZeroStaysOnTheCantZeroThroughAnOffCentrePan(loadedWidget):
    rightView = loadedWidget.plotRightViews["geometry"]
    loadedWidget.plotGeometry.vb.setYRange(-100.0, 900.0, padding=0)
    assert zeroFraction(rightView) == pytest.approx(zeroFraction(loadedWidget.plotGeometry.vb))


def testInteractionModesDoNotSilentlyReleaseTheVerticalAxis(loadedWidget):
    for mode in (plot_widgets.MODE_PAN, plot_widgets.MODE_BOX_ZOOM):
        loadedWidget.setInteractionMode("geometry", mode)
        assert loadedWidget.plotGeometry.vb.state["mouseEnabled"] == [True, False]


def testVerticalZoomToggleReleasesAndRelocksTheAxis(loadedWidget):
    loadedWidget.setVerticalZoomEnabled("geometry", True)
    assert loadedWidget.plotGeometry.vb.state["mouseEnabled"] == [True, True]
    loadedWidget.setVerticalZoomEnabled("geometry", False)
    assert loadedWidget.plotGeometry.vb.state["mouseEnabled"] == [True, False]


def testAReleasedAxisSurvivesAnInteractionModeChange(loadedWidget):
    loadedWidget.setVerticalZoomEnabled("geometry", True)
    loadedWidget.setInteractionMode("geometry", plot_widgets.MODE_BOX_ZOOM)
    assert loadedWidget.plotGeometry.vb.state["mouseEnabled"] == [True, True]
    loadedWidget.setVerticalZoomEnabled("geometry", False)


def testResetRestoresTheDockRangePolicyRatherThanTheDataExtent(loadedWidget):
    loadedWidget.plotGeometry.vb.setYRange(-3.0, 7.0, padding=0)
    loadedWidget.resetPlotView("geometry")
    low, high = loadedWidget.plotGeometry.vb.viewRange()[1]
    assert (low, high) == pytest.approx((-graphs_dock.CANT_RANGE, graphs_dock.CANT_RANGE))


def testResetRealignsTheCurvatureZeroLine(loadedWidget):
    loadedWidget.plotGeometry.vb.setYRange(-3.0, 7.0, padding=0)
    loadedWidget.resetPlotView("geometry")
    assert zeroFraction(loadedWidget.plotRightViews["geometry"]) == pytest.approx(
        zeroFraction(loadedWidget.plotGeometry.vb))


def testTheContextMenuOffersBothNewEntries(loadedWidget):
    parts = loadedWidget.plotMenus["geometry"]
    assert parts["verticalZoomAction"].isCheckable()
    assert not parts["verticalZoomAction"].isChecked()
    assert parts["resetViewAction"] is not None


def testMenuEntriesFollowALanguageChange(loadedWidget):
    loadedWidget.retranslateMenus({"plotVerticalZoom": "Svislé přiblížení",
                                   "plotResetFitY": "Obnovit pohled"})
    parts = loadedWidget.plotMenus["geometry"]
    assert parts["verticalZoomAction"].text() == "Svislé přiblížení"
    assert parts["resetViewAction"].text() == "Obnovit pohled"
    loadedWidget.retranslateMenus({})


def testDocksWithoutARangePolicyKeepAutoRanging(qtApplication):
    # Killing auto range everywhere would leave these plots showing nothing
    widget = kinematics_dock.KinematicsPlotWidget({})
    assert widget.plotItems["forces"].vb.state["autoRange"][1]
    assert widget.plotItems["forces"].vb.state["mouseEnabled"] == [True, False]
