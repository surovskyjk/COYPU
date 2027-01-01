"""
Map viewport guards: public tile endpoints, a CARTO key that reaches the CARTO hosts only, deep
zoom, a stable camera and an active axis that keeps its rendering style while the imported one
stays a faint dashed reference.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import io
import os
import re

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")
pytest.importorskip("folium")

from PySide6.QtCore import QUrl
from PySide6.QtWebEngineCore import QWebEnginePage
from PySide6.QtWidgets import QApplication

import basemap_key
import map_viewer

# Stand in for a real key, never a working credential
TEST_CARTO_KEY = "testKey 123"

# A short synthetic corridor, enough for two segments and a bounding box
BASELINE_SEGMENTS = [([[50.0, 14.0], [50.001, 14.001]], "Line"),
                     ([[50.001, 14.001], [50.002, 14.003]], "Curve")]
ACTIVE_SEGMENTS = [([[50.0, 14.0], [50.0011, 14.0011]], "Line"),
                   ([[50.0011, 14.0011], [50.0021, 14.0031]], "Curve")]


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def mapWidget(qtApplication, monkeypatch):
    # The developer's own vault and environment must never leak into a test
    monkeypatch.setattr(basemap_key, "loadKey", lambda: "")
    widget = map_viewer.MapWidget(None, {})
    # Only the browser handoff is stubbed, so the real renderMap still injects its script
    renderedPages = []
    monkeypatch.setattr(widget, "publishPage", lambda html: renderedPages.append(html))
    widget.renderedPages = renderedPages
    return widget


def buildLandXml(includeBaseline=False):
    lxml = {
        "denseAlignment": [(0.0, 50.0, 14.0), (0.1, 50.001, 14.001), (0.2, 50.002, 14.003)],
        "stationHorizontal": np.array([0.0, 0.1, 0.1, 0.2]),
        "geometryType": np.array(["Line", "Line", "Curve", "Curve"]),
    }
    if includeBaseline:
        lxml["alignmentCoordinatesBaseline"] = BASELINE_SEGMENTS
    return lxml


# --- tile endpoints --------------------------------------------------------

def testCartoBasemapsUseThePublicRasterEndpoints(mapWidget):
    for baseMapKey in ("positron", "cartodbDark"):
        tileUrl, attribution, nativeZoom = mapWidget.basemapTileUrl(baseMapKey)
        assert "basemaps.cartocdn.com/rastertiles/" in tileUrl
        assert "CARTO" in attribution
        assert nativeZoom >= 19


def testAnUnknownBasemapFallsBackToOpenStreetMap(mapWidget):
    tileUrl, _, _ = mapWidget.basemapTileUrl("somethingElse")
    assert tileUrl == map_viewer.BASEMAP_TILE_SOURCES[map_viewer.FALLBACK_BASEMAP][0]


def testNoKeyIsBakedIntoTheTileUrlsWhenNoneIsSet(mapWidget):
    for baseMapKey in map_viewer.BASEMAP_TILE_SOURCES:
        tileUrl, _, _ = mapWidget.basemapTileUrl(baseMapKey)
        assert "key=" not in tileUrl


def testTheCartoKeyUsesTheParameterCartoExpects(mapWidget):
    mapWidget.setCartoApiKey(TEST_CARTO_KEY)
    for baseMapKey in map_viewer.CARTO_BASEMAPS:
        tileUrl, _, _ = mapWidget.basemapTileUrl(baseMapKey)
        # CARTO reads key, the former api_key parameter still came back watermarked
        assert tileUrl.endswith("?key=testKey%20123")
        assert "api_key" not in tileUrl


def testTheCartoKeyNeverReachesAnotherProvider(mapWidget):
    mapWidget.setCartoApiKey(TEST_CARTO_KEY)
    tileUrl, _, _ = mapWidget.basemapTileUrl("osm")
    assert "key=" not in tileUrl
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    page = mapWidget.renderedPages[-1]
    assert "openstreetmap.org/{z}/{x}/{y}.png\"" in page
    assert "openrailwaymap.org/standard/{z}/{x}/{y}.png\"" in page


def testSourceContainsNoHardcodedCredential():
    for fileName in ("map_viewer.py", "basemap_key.py", "gui.py", "gui_overlay.py"):
        source = io.open(fileName, encoding="utf-8").read()
        assert "api_key=" not in source
        # A literal key value after the parameter would be a credential committed to the source
        assert not re.search(r"[?&]key=[A-Za-z0-9_-]{6,}", source), fileName


def testCartoAttributionFollowsTheCartoWording():
    assert "OpenStreetMap</a> contributors" in map_viewer.CARTO_ATTRIBUTION
    assert 'href="https://carto.com/attribution/">CARTO</a>' in map_viewer.CARTO_ATTRIBUTION
    assert "CC-BY-SA 2.0" in map_viewer.RAIL_OVERLAY_ATTRIBUTION
    assert "OpenRailwayMap" in map_viewer.RAIL_OVERLAY_ATTRIBUTION
    assert "OpenStreetMap</a> contributors" in map_viewer.RAIL_OVERLAY_ATTRIBUTION


# --- keyless fallback ------------------------------------------------------

def testACartoChoiceWithoutAKeyShowsOpenStreetMapAndSaysWhy(mapWidget):
    reported = []
    mapWidget.mapFailed.connect(reported.append)
    mapWidget.setBaseMap("cartodbDark")

    # The preference survives, so the CARTO map comes back once a key is set
    assert mapWidget.currentBaseMap == "cartodbDark"
    assert mapWidget.effectiveBaseMap() == map_viewer.FALLBACK_BASEMAP
    assert reported and "CARTO" in reported[-1]
    assert f"coypuActiveBasemap = \"{map_viewer.FALLBACK_BASEMAP}\"" in mapWidget.renderedPages[-1]


def testSettingAKeyBringsThePreferredCartoMapBack(mapWidget):
    mapWidget.setBaseMap("positron")
    pageCount = len(mapWidget.renderedPages)
    mapWidget.setCartoApiKey(TEST_CARTO_KEY)

    assert mapWidget.effectiveBaseMap() == "positron"
    # The key is baked into the tile URLs, so the page has to be rebuilt to pick it up
    assert len(mapWidget.renderedPages) > pageCount
    assert "?key=testKey%20123" in mapWidget.renderedPages[-1]


def testTheCartoEntriesAreGreyedOutWithoutAKey(mapWidget):
    comboModel = mapWidget.controlsPanel.baseMapCombo.model()
    for itemIndex, (baseMapKey, _, _) in enumerate(map_viewer.BASEMAP_CHOICES):
        isCarto = baseMapKey in map_viewer.CARTO_BASEMAPS
        assert comboModel.item(itemIndex).isEnabled() == (not isCarto)
    assert mapWidget.controlsPanel.baseMapCombo.currentData() == map_viewer.FALLBACK_BASEMAP

    mapWidget.setCartoApiKey(TEST_CARTO_KEY)
    for itemIndex in range(comboModel.rowCount()):
        assert comboModel.item(itemIndex).isEnabled()


def testDarkModeOnlySwitchesToTheCartoDarkMapWithAKey(mapWidget):
    mapWidget.setBaseMap("osm")
    mapWidget.applyTheme(True)
    assert mapWidget.currentBaseMap == "osm"

    mapWidget.applyTheme(False)
    mapWidget.setCartoApiKey(TEST_CARTO_KEY)
    mapWidget.applyTheme(True)
    assert mapWidget.currentBaseMap == "cartodbDark"


def testAScriptErrorNeverShowsTheKey(mapWidget):
    reported = []
    mapWidget.mapFailed.connect(reported.append)
    mapWidget.onPageConsoleMessage(
        "ErrorMessageLevel",
        "Failed to load https://a.basemaps.cartocdn.com/rastertiles/voyager/1/1/1.png?key=secret1", 1)
    assert reported and "secret1" not in reported[0]


def testAClickedAttributionLinkOpensOutsideTheMap(mapWidget, monkeypatch):
    openedUrls = []
    monkeypatch.setattr(map_viewer.QDesktopServices, "openUrl", openedUrls.append)
    linkUrl = QUrl("https://www.openstreetmap.org/copyright")
    isAccepted = mapWidget.mapPage.acceptNavigationRequest(
        linkUrl, QWebEnginePage.NavigationType.NavigationTypeLinkClicked, True)

    assert not isAccepted
    assert openedUrls == [linkUrl]


# --- zoom and camera -------------------------------------------------------

def testViewportAllowsZoomBeyondTheProviderNativeLevel(mapWidget):
    assert map_viewer.MAP_MAX_ZOOM >= 21
    builtMap = mapWidget.buildMap(50.0, 14.0, 11)
    assert builtMap.options["maxZoom"] == map_viewer.MAP_MAX_ZOOM
    assert builtMap.options["minZoom"] == map_viewer.MAP_MIN_ZOOM
    # folium drops its own zoom arguments when tiles are added separately, so this must reach Leaflet
    assert f'"maxZoom": {map_viewer.MAP_MAX_ZOOM}' in builtMap.get_root().render()


def testASavedCameraSurvivesARebuild(mapWidget):
    mapWidget.onViewStateReported(49.5, 15.5, 18)
    builtMap = mapWidget.buildMap(50.0, 14.0, 11)
    assert builtMap.location == [49.5, 15.5]
    assert builtMap.options["zoom"] == 18


def testThePageReportsItsCameraOnLoadNotOnlyOnMove(mapWidget):
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    page = mapWidget.renderedPages[-1]
    assert "whenReady" in page and "coypuReportView" in page


def testFitBoundsIsAvailableAndTheTrackExtentIsRemembered(mapWidget):
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    assert "coypuFitBounds" in mapWidget.renderedPages[-1]

    south, west, north, east = mapWidget.trackBounds
    assert south == pytest.approx(50.0) and north == pytest.approx(50.0021)
    assert west == pytest.approx(14.0) and east == pytest.approx(14.0031)


# --- alignment rendering ---------------------------------------------------

def testEveryRenderingStyleStaysAvailableWithAnOptimizedAxis(mapWidget):
    lxml = buildLandXml(includeBaseline=True)
    for drawMode in (map_viewer.DRAW_MODE_SINGLE, map_viewer.DRAW_MODE_TYPE):
        mapWidget.drawMode = drawMode
        mapWidget.drawAlignment(ACTIVE_SEGMENTS, lxml)
        page = mapWidget.renderedPages[-1]
        # Exactly one dashed polyline, the baseline, so the active axis kept its own styling
        assert page.count(f'"dashArray": "{map_viewer.BASELINE_ALIGNMENT_DASH}"') == 1
        if drawMode == map_viewer.DRAW_MODE_TYPE:
            # ACTIVE_SEGMENTS holds a straight and a curve, each in its own colour of the manual
            for elementType in ("Line", "Curve"):
                seriesIndex = map_viewer.ELEMENT_TYPE_FORMS[elementType][0]
                assert f'"color": "{mapWidget.mapColours["series"][seriesIndex]}"' in page


def testBaselineIsDrawnAsASubtleDashedGuide(mapWidget):
    mapWidget.drawMode = map_viewer.DRAW_MODE_SINGLE
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml(includeBaseline=True))
    page = mapWidget.renderedPages[-1]
    assert f'"color": "{mapWidget.mapColours["inkSoft"]}"' in page
    assert map_viewer.BASELINE_ALIGNMENT_DASH in page


def testNoBaselineIsDrawnBeforeAnyOptimization(mapWidget):
    mapWidget.drawMode = map_viewer.DRAW_MODE_SINGLE
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    page = mapWidget.renderedPages[-1]
    assert f'"dashArray": "{map_viewer.BASELINE_ALIGNMENT_DASH}"' not in page
    assert f'"color": "{mapWidget.mapColours["inkSoft"]}"' not in page


# --- hover inspector -------------------------------------------------------

def testLookupRowsCarryEveryElementMetric(mapWidget):
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    rows = mapWidget.buildLookupPoints()
    assert rows and len(rows[0]) >= 11

    elementName, elementCaption, elementLengthM = rows[0][6], rows[0][7], rows[0][8]
    startKm, endKm = rows[0][9], rows[0][10]
    assert elementName and elementCaption
    assert elementLengthM == pytest.approx(100.0)
    # The stationing range must span the element, not just repeat the hovered chainage
    assert endKm > startKm
    assert (endKm - startKm) * 1000.0 == pytest.approx(elementLengthM)


def testElementLookupSurvivesAnOddStationArray(mapWidget):
    # An odd array leaves the last element without an end station, this used to index past the end
    mapWidget.lxml = {"stationHorizontal": [0.0, 0.1, 0.2],
                      "geometryType": ["Line", "Line", "Curve"]}
    assert mapWidget.buildElementLookup()(0.05) == [None, None, None, None, None]


def testTooltipLabelsAreTranslatedNotHardcoded(mapWidget):
    mapWidget.lan = {"mapTipType": "Prvek", "mapTipRadius": "R", "mapTipLength": "L",
                     "mapTipChainage": "v", "mapSlewTooltip": "Posun"}
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    page = mapWidget.renderedPages[-1]
    assert "Prvek" in page and "Posun" in page


def testSpeedLegendCaptionIsTranslatedAndCarriesTheUnit(mapWidget):
    mapWidget.lan = {"mapSpeedLegendBase": "Rychlost", "unitKmh": "km/h", "unitMs": "m/s"}
    mapWidget.setUnitSystem(True)
    assert mapWidget.speedLegendCaption() == "Rychlost [km/h]"
    mapWidget.setUnitSystem(False)
    assert mapWidget.speedLegendCaption() == "Rychlost [m/s]"


# --- in place layer switching ---------------------------------------------

@pytest.fixture
def liveMapWidget(mapWidget, monkeypatch):
    executedScripts = []
    monkeypatch.setattr(mapWidget.mapBrowser.page(), "runJavaScript",
                        lambda script, *args, **kwargs: executedScripts.append(script))
    mapWidget.executedScripts = executedScripts
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    mapWidget.onMapLoadFinished(True)
    executedScripts.clear()
    return mapWidget


# The same live page, drawn with a CARTO key already in place
@pytest.fixture
def keyedLiveMapWidget(mapWidget, monkeypatch):
    mapWidget.setCartoApiKey(TEST_CARTO_KEY)
    executedScripts = []
    monkeypatch.setattr(mapWidget.mapBrowser.page(), "runJavaScript",
                        lambda script, *args, **kwargs: executedScripts.append(script))
    mapWidget.executedScripts = executedScripts
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    mapWidget.onMapLoadFinished(True)
    executedScripts.clear()
    return mapWidget


def testEveryBasemapIsEmittedSoASwitchStaysInThePage(keyedLiveMapWidget):
    registry = keyedLiveMapWidget.layerRegistry["basemaps"]
    assert len(registry) == len(map_viewer.BASEMAP_CHOICES)
    page = keyedLiveMapWidget.renderedPages[-1]
    for variableName in registry.values():
        assert variableName in page


def testWithoutAKeyOnlyTheKeylessBasemapsAreEmitted(liveMapWidget):
    registry = liveMapWidget.layerRegistry["basemaps"]
    assert set(registry) == {key for key, _, _ in map_viewer.BASEMAP_CHOICES
                             if key not in map_viewer.CARTO_BASEMAPS}
    assert "cartocdn" not in liveMapWidget.renderedPages[-1]


def testSwitchingBasemapDoesNotRebuildThePage(keyedLiveMapWidget):
    pageCount = len(keyedLiveMapWidget.renderedPages)
    keyedLiveMapWidget.setBaseMap("cartodbDark")
    assert len(keyedLiveMapWidget.renderedPages) == pageCount
    assert any("coypuSetBasemap" in script and "cartodbDark" in script
               for script in keyedLiveMapWidget.executedScripts)


def testSwitchingBetweenKeylessBasemapsDoesNotRebuildThePage(liveMapWidget):
    pageCount = len(liveMapWidget.renderedPages)
    liveMapWidget.setBaseMap("cuzk")
    assert len(liveMapWidget.renderedPages) == pageCount
    assert any("coypuSetBasemap" in script and "cuzk" in script
               for script in liveMapWidget.executedScripts)


def testTogglingTheRailOverlayDoesNotRebuildThePage(liveMapWidget):
    pageCount = len(liveMapWidget.renderedPages)
    liveMapWidget.setRailOverlay(True, 0.5)
    liveMapWidget.setRailOverlay(False)
    assert len(liveMapWidget.renderedPages) == pageCount
    assert any("coypuSetRailOverlay" in script for script in liveMapWidget.executedScripts)


def testTogglingStationsDoesNotRebuildThePage(liveMapWidget):
    pageCount = len(liveMapWidget.renderedPages)
    liveMapWidget.setStationsVisible(False)
    assert len(liveMapWidget.renderedPages) == pageCount


def testAStyleChangeStillRebuildsBecauseThePolylinesChange(liveMapWidget):
    pageCount = len(liveMapWidget.renderedPages)
    liveMapWidget.setDrawMode(map_viewer.DRAW_MODE_TYPE)
    assert len(liveMapWidget.renderedPages) > pageCount


def testAToggleBeforeThePageIsLiveFallsBackToARebuild(mapWidget):
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    pageCount = len(mapWidget.renderedPages)
    # isMapReady is false until loadFinished, so the in place helpers cannot be called yet
    mapWidget.setBaseMap("osm")
    assert len(mapWidget.renderedPages) > pageCount


# --- camera persistence ----------------------------------------------------

def testFractionalZoomSurvivesAReportAndARebuild(mapWidget):
    mapWidget.onViewStateReported(49.5, 15.25, 14.6)
    assert mapWidget.viewZoom == pytest.approx(14.6)
    builtMap = mapWidget.buildMap(1.0, 2.0, 3)
    # Truncating to an int used to walk the camera outward on every layer toggle
    assert builtMap.options["zoom"] == pytest.approx(14.6)
    assert builtMap.location == pytest.approx([49.5, 15.25])


def testARestoredCameraKeepsItsFractionalZoom(mapWidget):
    mapWidget.setViewState(49.5, 15.25, 16.4)
    assert mapWidget.viewZoom == pytest.approx(16.4)


# --- fit to track extent ---------------------------------------------------

def testFitTargetsTheActiveAxisRatherThanTheDashedBaseline(liveMapWidget):
    # A baseline reaching well beyond the active axis, so the two boxes genuinely differ
    lxml = buildLandXml()
    lxml["alignmentCoordinatesBaseline"] = [([[49.0, 13.0], [49.5, 13.5]], "Line")]
    liveMapWidget.drawAlignment(ACTIVE_SEGMENTS, lxml)
    liveMapWidget.onMapLoadFinished(True)
    liveMapWidget.executedScripts.clear()
    liveMapWidget.fitToTrackExtent()

    assert liveMapWidget.trackBounds[0] == pytest.approx(49.0)
    assert liveMapWidget.activeTrackBounds[0] == pytest.approx(50.0)

    fitScript = next(s for s in liveMapWidget.executedScripts if "coypuFitBounds" in s)
    south, west, north, east = liveMapWidget.activeTrackBounds
    assert f"coypuFitBounds({south}, {west}, {north}, {east})" in fitScript


def testAFitAskedForBeforeThePageIsLiveIsHonouredLater(liveMapWidget):
    liveMapWidget.isMapReady = False
    liveMapWidget.executedScripts.clear()
    liveMapWidget.fitToTrackExtent()
    assert liveMapWidget.isFitPending
    assert not liveMapWidget.executedScripts

    liveMapWidget.onMapLoadFinished(True)
    assert not liveMapWidget.isFitPending
    assert any("coypuFitBounds" in script for script in liveMapWidget.executedScripts)


def testResetClearsAStaleBoundingBox(mapWidget):
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    assert mapWidget.trackBounds is not None
    mapWidget.resetMap()
    assert mapWidget.trackBounds is None
    assert mapWidget.activeTrackBounds is None


# --- page lifecycle regressions -------------------------------------------

def testTheCursorScriptIsEmittedAfterTheLeafletMapExists(mapWidget):
    # The whole script block used to render into body, before folium built the map global,
    # so the first statement touching it threw and killed every helper declared below it
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    page = mapWidget.renderedPages[-1]

    mapIndex = page.index("= L.map(")
    for helperName in ("coypuFitBounds", "coypuSetBasemap", "coypuSetStations",
                       "coypuSetMeasureMode", "coypuZoomBy", "coypuReportView", "coypuLayers"):
        assert page.index(helperName) > mapIndex, f"{helperName} is emitted before the map exists"


def testTheInjectedScriptIsNotHtmlEscaped(mapWidget):
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    page = mapWidget.renderedPages[-1]
    helperIndex = page.index("coypuFitBounds")
    assert "&lt;" not in page[helperIndex - 500:helperIndex + 500]
    assert "window.coypuLayers = {basemaps:" in page


def testTheBindingsAreGuardedAgainstAMissingMapGlobal(mapWidget):
    mapWidget.resetMap()
    assert "leaflet map global missing" in mapWidget.renderedPages[-1]


def testTheCameraIsReportedOnceTheBridgeArrives(mapWidget):
    # whenReady fires before the asynchronous channel handshake, so the callback reports too
    mapWidget.resetMap()
    page = mapWidget.renderedPages[-1]
    handshakeIndex = page.index("channel.objects.coypuBridge")
    assert "window.coypuReportView()" in page[handshakeIndex:handshakeIndex + 300]


# --- fit control ------------------------------------------------------------

def testFitWithoutAnAlignmentReportsInsteadOfDoingNothing(mapWidget):
    reported = []
    mapWidget.mapFailed.connect(reported.append)
    mapWidget.resetMap()
    mapWidget.fitToTrackExtent()
    assert reported, "an empty extent must be reported, not silently ignored"
    assert not mapWidget.isFitPending


def testFitIsDisabledUntilThereIsSomethingToFrame(mapWidget):
    mapWidget.resetMap()
    assert not mapWidget.controlsPanel.fitTrackButton.isEnabled()
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    assert mapWidget.controlsPanel.fitTrackButton.isEnabled()


def testAQueuedFitDoesNotSurviveAReset(liveMapWidget):
    liveMapWidget.isMapReady = False
    liveMapWidget.fitToTrackExtent()
    assert liveMapWidget.isFitPending
    liveMapWidget.resetMap()
    assert not liveMapWidget.isFitPending


def testNonFiniteBoundsAreRefused(mapWidget):
    assert not mapWidget.hasValidBounds(None)
    assert not mapWidget.hasValidBounds((0.0, 0.0, float("nan"), 1.0))
    assert not mapWidget.hasValidBounds((0.0, 0.0, float("inf"), 1.0))
    assert mapWidget.hasValidBounds((0.0, 0.0, 1.0, 1.0))


# --- script queue -----------------------------------------------------------

def testACursorUpdateDuringALoadIsReplayedRatherThanDropped(liveMapWidget):
    liveMapWidget.isMapReady = False
    liveMapWidget.executedScripts.clear()
    liveMapWidget.setCursorStation(0.1)
    assert "cursor" in liveMapWidget.pendingScripts
    assert not liveMapWidget.executedScripts

    liveMapWidget.onMapLoadFinished(True)
    assert not liveMapWidget.pendingScripts
    assert any("setTrackCursor" in script for script in liveMapWidget.executedScripts)


def testOnlyTheNewestCursorPositionIsReplayed(liveMapWidget):
    liveMapWidget.isMapReady = False
    liveMapWidget.setCursorStation(0.05)
    liveMapWidget.setCursorStation(0.15)
    assert len(liveMapWidget.pendingScripts) == 1


def testAPageThatNeverLoadedIsReported(mapWidget):
    reported = []
    mapWidget.mapFailed.connect(reported.append)
    mapWidget.reportPageFailure(mapWidget.loadGeneration)
    assert reported


def testASupersededPageFailureIsNotReported(mapWidget):
    reported = []
    mapWidget.mapFailed.connect(reported.append)
    mapWidget.reportPageFailure(mapWidget.loadGeneration - 1)
    assert not reported


def testAScriptErrorFromThePageIsSurfacedOnce(mapWidget):
    reported = []
    mapWidget.mapFailed.connect(reported.append)
    mapWidget.onPageConsoleMessage("ErrorMessageLevel", "boom", 1)
    mapWidget.onPageConsoleMessage("ErrorMessageLevel", "boom again", 2)
    mapWidget.onPageConsoleMessage("WarningMessageLevel", "just a warning", 3)
    assert len(reported) == 1
    assert "boom" in reported[0]


# --- rebuild coalescing and the measure tool --------------------------------

def testAnUnchangedStopListCostsNoRebuild(mapWidget):
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    mapWidget.setStations([(0.1, "Alpha")])
    assert mapWidget.redrawTimer.isActive()

    mapWidget.cancelScheduledRedraw()
    mapWidget.setStations([(0.1, "Alpha")])
    assert not mapWidget.redrawTimer.isActive()


def testARenderCancelsAQueuedRedraw(mapWidget):
    mapWidget.scheduleRedraw()
    assert mapWidget.redrawTimer.isActive()
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    assert not mapWidget.redrawTimer.isActive()


def testTheMeasureToolIsArmedInThePageWithoutARebuild(liveMapWidget):
    pageCount = len(liveMapWidget.renderedPages)
    liveMapWidget.setMeasureMode(True)
    assert any("coypuSetMeasureMode(true)" in s for s in liveMapWidget.executedScripts)
    assert len(liveMapWidget.renderedPages) == pageCount


def testZoomingStepsThePageWithoutARebuild(liveMapWidget):
    pageCount = len(liveMapWidget.renderedPages)
    liveMapWidget.zoomBy(1)
    liveMapWidget.zoomBy(-1)
    assert any("coypuZoomBy(1)" in s for s in liveMapWidget.executedScripts)
    assert any("coypuZoomBy(-1)" in s for s in liveMapWidget.executedScripts)
    assert len(liveMapWidget.renderedPages) == pageCount


def testTheMeasureReadoutFollowsTheDistance(mapWidget):
    assert mapWidget.formatMeasureDistance(250.0) == "250.0 m"
    assert mapWidget.formatMeasureDistance(2500.0) == "2.500 km"


def testDrawingIsCappedButTheLookupDataIsNot(mapWidget):
    pointCount = map_viewer.MAX_RENDER_POINTS * 2
    dense = [(i * 0.001, 50.0 + i * 1e-6, 14.0 + i * 1e-6) for i in range(pointCount)]
    thinned = mapWidget.decimateForRender(dense)

    assert len(thinned) <= map_viewer.MAX_RENDER_POINTS + 1
    # The stride must never lose either end of the line
    assert thinned[0] == dense[0]
    assert thinned[-1] == dense[-1]

    # A short line is handed back untouched
    assert mapWidget.decimateForRender(dense[:10]) == dense[:10]


# --- railway overlay and the element details toggle -------------------------

def testAnIdentifyingUserAgentIsSetForTheTileServers():
    # OpenRailwayMap answers a bare browser agent with no referer with 403, so the app names itself
    assert "COYPU" in map_viewer.MAP_TILE_USER_AGENT
    assert map_viewer.MAP_TILE_USER_AGENT.strip() != ""


def testTheRailOverlayIsEmittedAndAddressableFromQt(mapWidget):
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    page = mapWidget.renderedPages[-1]
    overlayName = mapWidget.layerRegistry["railOverlay"]

    assert overlayName, "the overlay must be registered so a toggle can address it"
    assert "openrailwaymap" in page
    assert f"railOverlay: {overlayName}" in page


def testTheRailOverlayTogglesInPlace(liveMapWidget):
    pageCount = len(liveMapWidget.renderedPages)
    liveMapWidget.setRailOverlay(True, 0.6)
    assert any("coypuSetRailOverlay(true, 0.6)" in s for s in liveMapWidget.executedScripts)
    assert len(liveMapWidget.renderedPages) == pageCount


def testElementDetailsAreOnByDefault(mapWidget):
    assert mapWidget.showElementDetails
    assert mapWidget.controlsPanel.detailsButton.isChecked()


def testElementDetailsToggleInPlaceWithoutARebuild(liveMapWidget):
    pageCount = len(liveMapWidget.renderedPages)
    liveMapWidget.setElementDetailsVisible(False)
    assert not liveMapWidget.showElementDetails
    assert any("coypuSetElementDetails(false)" in s for s in liveMapWidget.executedScripts)

    liveMapWidget.setElementDetailsVisible(True)
    assert any("coypuSetElementDetails(true)" in s for s in liveMapWidget.executedScripts)
    assert len(liveMapWidget.renderedPages) == pageCount


def testTheDetailsButtonDrivesTheWidget(mapWidget):
    mapWidget.controlsPanel.detailsButton.setChecked(False)
    assert not mapWidget.showElementDetails
    mapWidget.controlsPanel.detailsButton.setChecked(True)
    assert mapWidget.showElementDetails


def testThePageStartsInTheStoredDetailsState(mapWidget):
    mapWidget.setElementDetailsVisible(False)
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    page = mapWidget.renderedPages[-1]
    assert "window.coypuDetailsInitial = false" in page
    assert "window.coypuDetailsEnabled = window.coypuDetailsInitial" in page


def testTheChainageStillReachesQtWhenDetailsAreHidden(mapWidget):
    # Hiding the inspector must not cost the status bar its chainage readout
    mapWidget.drawAlignment(ACTIVE_SEGMENTS, buildLandXml())
    page = mapWidget.renderedPages[-1]
    reportIndex = page.index("coypuBridge.reportChainage")
    gateIndex = page.index("if (window.coypuDetailsEnabled)")
    assert reportIndex < gateIndex, "the chainage report must not sit behind the details gate"


def testTheRestoredDetailsStateReachesThePanel(mapWidget):
    mapWidget.showElementDetails = False
    mapWidget.syncControlsPanel()
    assert not mapWidget.controlsPanel.detailsButton.isChecked()
