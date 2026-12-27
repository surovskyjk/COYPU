"""
Expanded plots: the detached window shows the same stations, stops, guides and captions the
docked plot does, not only its curves.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import os

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

import pyqtgraph as pg
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

import graphs_dock
import plot_widgets
import profile_dock

STATIONS = [(0.5, "Alpha"), (1.2, "Beta")]


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def graphsWidget(qtApplication):
    widget = graphs_dock.PerformanceGraphsWidget({})
    stations = np.linspace(0.0, 2.0, 50)
    widget.updateGeometryData({
        "stationCantPossible": stations, "cantPossible": np.full(50, 120.0),
        "stationHorizontal": stations, "curvature": np.where(stations > 1.0, 0.002, 0.0),
    })
    widget.setStations(STATIONS)
    yield widget
    for window in widget.detachedWindows:
        window.close()


def popupLines(window):
    return [item for item in window.plotWidget.plotItems["main"].items
            if isinstance(item, pg.InfiniteLine)]


def markerCaption(marker):
    return marker.label.format if getattr(marker, "label", None) is not None else ""


def testTheExpandedGeometryPlotShowsTheStations(graphsWidget):
    window = graphsWidget.openDetachedWindow("geometry")

    markers = window.plotWidget.plotStationMarkers["main"]
    assert sorted((marker.value(), markerCaption(marker)) for marker in markers) == STATIONS
    # Nothing else was copied twice, the dock's own crosshair stays behind
    assert len(popupLines(window)) == len(STATIONS)


def testEveryRowOfTheDockCarriesItsStationsIntoTheWindow(graphsWidget):
    window = graphsWidget.openDetachedWindow("speed")
    assert len(window.plotWidget.plotStationMarkers["main"]) == len(STATIONS)


def testHiddenStationsStayHiddenAndTheWindowCanShowThem(graphsWidget):
    graphsWidget.setStationMarkersVisible(False)
    window = graphsWidget.openDetachedWindow("geometry")

    popupWidget = window.plotWidget
    stationAction = popupWidget.plotMenus["main"]["stationAction"]
    assert popupWidget.plotStationMarkers["main"] == []
    assert not stationAction.isChecked()

    # The window's own toggle works, because the stations travelled as data and not as drawings
    stationAction.trigger()
    assert len(popupWidget.plotStationMarkers["main"]) == len(STATIONS)


def testTheStationToggleStateIsSharedByEveryMenuOfTheDock(graphsWidget):
    graphsWidget.setStationMarkersVisible(False)
    for parts in graphsWidget.plotMenus.values():
        assert not parts["stationAction"].isChecked()


def testTheSlewGuidesAreCarriedIntoTheWindow(graphsWidget):
    stations = np.linspace(0.0, 2.0, 50)
    graphsWidget.setSlewPlotVisible(True)
    graphsWidget.updateSlewData({"slewProfileStationKm": stations,
                                 "slewProfileOffsetMm": np.sin(stations) * 20.0}, dMaxM=0.05)

    window = graphsWidget.openDetachedWindow("slew")

    horizontal = sorted(line.value() for line in popupLines(window) if line.angle == 0)
    assert horizontal == [-50.0, 0.0, 50.0]
    guideCaptions = {markerCaption(line) for line in popupLines(window) if line.angle == 0}
    assert "d_max" in guideCaptions


def testDockDrawnStopLinesKeepTheirLook(qtApplication):
    widget = plot_widgets.CoypuPlotWidget({})
    plotItem = widget.addPlotRow("tachoTrack", 0)
    widget.setSeriesData("tachoTrack", "speed", [0.0, 2.0], [10.0, 20.0])
    widget.buildMarker(plotItem, 1.5, 90, "#8a8a8a", "Gamma", "#1c1c1c",
                       penStyle=Qt.PenStyle.DotLine)

    window = widget.openDetachedWindow("tachoTrack")
    try:
        lines = popupLines(window)
        assert len(lines) == 1
        assert lines[0].value() == 1.5
        assert markerCaption(lines[0]) == "Gamma"
        assert lines[0].pen.style() == Qt.PenStyle.DotLine
    finally:
        window.close()


def testTheProfileGradientCaptionsAreCarriedIntoTheWindow(qtApplication):
    widget = profile_dock.ProfilePlotWidget({})
    widget.updateProfileData({"stationVertical": np.array([0.0, 1.0, 2.0]),
                              "elevation": np.array([300.0, 305.0, 302.0]),
                              "slope": np.array([5.0, -3.0])})
    widget.setStations(STATIONS)

    window = widget.openDetachedWindow("profile")
    try:
        captions = [item.toPlainText() for item in window.plotWidget.plotItems["main"].items
                    if isinstance(item, pg.TextItem)]
        assert sorted(captions) == ["-3.00 ‰", "5.00 ‰"]
        assert len(window.plotWidget.plotStationMarkers["main"]) == len(STATIONS)
    finally:
        window.close()
