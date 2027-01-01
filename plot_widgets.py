# Shared pyqtgraph plotting infrastructure used by every plot dock and popup
import numpy as np
import pyqtgraph as pg
import pyqtgraph.exporters
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction, QActionGroup
from PySide6.QtWidgets import QFileDialog, QMenu, QToolBar

import design_look
import icons
import number_format

# Vehicles that can be drawn together, one form per MAX_VEHICLES slot
VEHICLE_FORM_COUNT = 5

# Batch variants told apart on one plot before the forms start to repeat
VARIANT_FORM_COUNT = 10

# Form of every series: "colour" is a position in the chart colours of the active look or the name
# of a token, "dash" is a position in its line patterns. Two series of one plot always differ in
# the pattern or the width as well, so a black and white print stays readable
SERIES_STYLES = {
    "cant": {"colour": 0, "width": 2},
    "cantPossible": {"colour": 0, "width": 2, "dash": 1},
    "cDef100": {"colour": 1, "width": 1.5, "dash": 1},
    "cDef130": {"colour": 1, "width": 1.5, "dash": 2},
    "cDef150": {"colour": 1, "width": 1.5, "dash": 3},
    "cDefK": {"colour": 1, "width": 1.5},
    "cantDef100": {"colour": 2, "width": 1.5, "dash": 1},
    "cantDef130": {"colour": 2, "width": 1.5, "dash": 2},
    "cantDef150": {"colour": 2, "width": 1.5, "dash": 3},
    "cantDefK": {"colour": 2, "width": 1.5},
    "curvature": {"colour": 3, "width": 3},
    "curvatureBaseline": {"colour": 3, "width": 1, "dash": 1},
    "speedLimits": {"colour": 1, "width": 1.5},
    "speedLimits100": {"colour": 2, "width": 1.5, "dash": 1},
    "speedLimits130": {"colour": 2, "width": 1.5, "dash": 2},
    "speedLimits150": {"colour": 2, "width": 1.5, "dash": 3},
    "speedLimitsK": {"colour": 2, "width": 1.5},
    "slewPositive": {"colour": 0, "width": 2},
    "slewNegative": {"colour": 1, "width": 2, "dash": 1},
    "profile": {"colour": 0, "width": 2},
}

# Speed is the thick line of a vehicle, the permitted speed the thin one. Forces keep one colour
# per kind and take the pattern from the vehicle
for vehicleSlot in range(VEHICLE_FORM_COUNT):
    slotColour, slotDash = vehicleSlot % 4, vehicleSlot % 4
    slotWidth = 2 if vehicleSlot < 4 else 3
    SERIES_STYLES[f"vehicleSpeed{vehicleSlot}"] = {"colour": slotColour, "width": slotWidth, "dash": slotDash}
    SERIES_STYLES[f"vehicleLimit{vehicleSlot}"] = {"colour": slotColour if vehicleSlot else "ink", "width": 1,
                                                   "dash": slotDash}
    for forceSlot, forceName in enumerate(("vehicleTraction", "vehicleBraking", "vehicleResistance")):
        SERIES_STYLES[f"{forceName}{vehicleSlot}"] = {"colour": forceSlot, "width": slotWidth - vehicleSlot % 2,
                                                      "dash": (forceSlot + vehicleSlot) % 4}

# The first four variants take a colour and a pattern each, the next ones mix them and get thinner
for variantSlot in range(VARIANT_FORM_COUNT):
    SERIES_STYLES[f"variant{variantSlot}"] = {
        "colour": variantSlot % 4, "dash": (variantSlot + variantSlot // 4) % 4,
        "width": (2, 1.25, 3)[variantSlot // 4]}

# Interaction mode identifiers exposed through the plot context menu
MODE_BOX_ZOOM = "boxZoom"
MODE_PAN = "pan"
MODE_AXIS_LOCK = "axisLock"

# Token of a line that belongs to no series
FALLBACK_COLOR = "inkSoft"

# Thin lines of stations, so nobody takes them for the cursor
STATION_MARKER_COLOR = "lineStrong"

# The cursor shared by every plot
CURSOR_LINE_WIDTH = 2

# Captions of vertical markers hug the bottom axis, clear of a top corner legend
MARKER_LABEL_POSITION_VERTICAL = 0.02

# Captions of horizontal markers sit at the right end, clear of a left corner legend
MARKER_LABEL_POSITION_HORIZONTAL = 0.98

# Fraction of the visible range past which a caption flips to the other side
MARKER_FLIP_FRACTION = 0.75

# Above this many visible curves the legend wraps into a second column, and then a third
LEGEND_SINGLE_COLUMN_MAX = 6
LEGEND_TWO_COLUMN_MAX = 12

# Hard ceiling on legend columns, past this the labels themselves become unreadable
LEGEND_MAX_COLUMNS = 3

# Legend placement offsets, negative values anchor to the opposite plot edge
LEGEND_OFFSETS = {
    "topLeft": (10, 10),
    "topRight": (-10, 10),
    "bottomLeft": (10, -10),
    "bottomRight": (-10, -10),
}


# Colour of the active look by a position in the chart colours or by the name of a token
def resolveColor(color):
    tokens = design_look.currentTokens()
    if color is None:
        color = FALLBACK_COLOR
    if isinstance(color, int):
        return tokens["series"][color]
    # Anything else is already a colour Qt understands
    return tokens[color] if isinstance(color, str) and color in tokens else color


# Pen of one series from the shared style table, in the colours of the active look
def penFor(seriesKey, width=None, alpha=None):
    style = SERIES_STYLES.get(seriesKey, {})
    penWidth = width if width is not None else style.get("width", 2)

    pen = pg.mkPen(resolveColor(style.get("colour")), width=penWidth)
    # The patterns are in pixels, Qt counts them in widths of the pen
    dashPattern = design_look.currentTokens()["dash"][style.get("dash", 0)]
    if dashPattern:
        pen.setCapStyle(Qt.PenCapStyle.FlatCap)
        pen.setDashPattern([length / penWidth for length in dashPattern])
    if alpha is not None:
        penColor = pen.color()
        penColor.setAlphaF(float(alpha))
        pen.setColor(penColor)
    return pen


# Colour of one series, for a caption that belongs to its line
def seriesColor(seriesKey):
    return resolveColor(SERIES_STYLES.get(seriesKey, {}).get("colour"))


# Translate a matplotlib style line style string into a Qt pen style
def penStyleFromLineStyle(lineStyle):
    if lineStyle == "--":
        return Qt.PenStyle.DashLine
    if lineStyle == ":":
        return Qt.PenStyle.DotLine
    if lineStyle == "-.":
        return Qt.PenStyle.DashDotLine
    return Qt.PenStyle.SolidLine


# Translate a matplotlib marker character into a pyqtgraph symbol
def symbolFromMarker(marker):
    markerMap = {"o": "o", "s": "s", "^": "t", "v": "t1", "d": "d", "+": "+", "x": "x"}
    return markerMap.get(marker)


class LocalAxisItem(pg.AxisItem):
    # Values stay in the unit the axis names, never scaled by a power of ten in the caption
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.enableAutoSIPrefix(False)

    # Tick values with the decimal mark, thousands and minus sign of the active language
    def tickStrings(self, values, scale, spacing):
        return [number_format.localise(text) for text in super().tickStrings(values, scale, spacing)]


class FractionAxisItem(LocalAxisItem):
    # Render curvature tick values as a one over radius fraction
    def tickStrings(self, values, scale, spacing):
        labels = []
        for value in values:
            if abs(value) < 1e-9:
                labels.append("0")
                continue
            sign = number_format.MINUS_SIGN if value < 0 else ""
            labels.append(f"{sign}1/{number_format.number(abs(int(round(1.0 / value))))}")
        return labels


class CoypuPlotWidget(pg.GraphicsLayoutWidget):
    # Emitted with the chainage in kilometres whenever a tracked plot is hovered
    cursorMoved = Signal(float)

    def __init__(self, lan, parent=None):
        super().__init__(parent)

        self.lan = lan
        self.isDark = False
        self.tokens = design_look.currentTokens()

        self.plotItems = {}
        self.plotLegends = {}
        self.plotSeries = {}
        self.plotCrosshairs = {}
        self.plotStationMarkers = {}
        self.plotRightViews = {}
        self.plotMenus = {}
        self.plotTitles = {}

        self.stationList = []
        self.showStationMarkers = True
        self.managedMarkers = []
        self.anchoredPlots = set()
        self.highlightedSeries = {}
        self.cursorAxis = "x"
        self.mouseProxy = None
        self.readoutLabel = None

        # Active unit system, km/h and km when true, m/s and m when false
        self.useKmh = False
        self.readoutPlotKey = None
        self.detachedWindows = []

        # Plot keys currently re-entering syncZeroAlignment, guards against feedback loops
        self.zeroLockBusy = set()
        # Plot keys whose secondary axis keeps its zero line locked to the primary axis
        self.zeroLockedPlots = set()
        # Span the secondary axis keeps relative to the primary, so proportion survives a vertical zoom
        self.zeroLockRatios = {}
        # Plot keys the user explicitly released for vertical zoom, every plot is chainage only by default
        self.verticalZoomPlots = set()
        # Callbacks restoring the vertical range a plot wants, registered by the owning dock
        self.yRangeHandlers = {}
        # Interaction mode in force per plot, so releasing the vertical axis can re-apply it
        self.plotModes = {}

    # Register a plot row and wire its legend, crosshair and context menu
    def addPlotRow(self, plotKey, row, leftLabel="", bottomLabel="", rightAxis=None,
                   withLegend=True, withCrosshair=True, legendCorner="topLeft"):
        axisItems = {side: LocalAxisItem(side) for side in ("left", "bottom")}
        if rightAxis == "fraction":
            axisItems["right"] = FractionAxisItem("right")

        plotItem = self.addPlot(row=row, col=0, axisItems=axisItems)
        plotItem.showGrid(x=True, y=True, alpha=0.3)
        plotItem.setLabel("left", leftLabel)
        plotItem.setLabel("bottom", bottomLabel)
        # No implicit auto range padding, every explicit setYRange call stays exact
        plotItem.vb.setDefaultPadding(0.0)
        # Navigation runs along the chainage axis, so the vertical scale never moves by accident
        plotItem.vb.setMouseEnabled(x=True, y=False)

        self.plotItems[plotKey] = plotItem
        self.plotSeries[plotKey] = {}
        self.plotStationMarkers[plotKey] = []
        self.highlightedSeries[plotKey] = None
        self.plotModes[plotKey] = MODE_PAN

        if withLegend:
            # Tight vertical spacing keeps the legend compact over the data
            legend = plotItem.addLegend(offset=LEGEND_OFFSETS.get(legendCorner, (10, 10)),
                                        verSpacing=-6, horSpacing=6, labelTextSize=f"{design_look.sizePx('note')}px")
            legend.layout.setContentsMargins(2, 1, 2, 1)
            self.plotLegends[plotKey] = legend

        if withCrosshair:
            crosshair = pg.InfiniteLine(angle=90 if self.cursorAxis == "x" else 0, movable=False)
            plotItem.addItem(crosshair, ignoreBounds=True)
            self.plotCrosshairs[plotKey] = crosshair

        self.installPlotContextMenu(plotKey)
        return plotItem

    # Attach a second view box so a plot can carry an independent right hand axis
    def addRightAxis(self, plotKey, label=""):
        plotItem = self.plotItems[plotKey]
        rightView = pg.ViewBox()

        plotItem.showAxis("right")
        plotItem.scene().addItem(rightView)
        plotItem.getAxis("right").linkToView(rightView)
        rightView.setXLink(plotItem)
        plotItem.setLabel("right", label)

        # The secondary view sits over the primary one, taking the wheel here would detach its zero line
        rightView.setMouseEnabled(x=False, y=False)
        rightView.disableAutoRange()

        self.plotRightViews[plotKey] = rightView
        plotItem.vb.sigResized.connect(lambda vb, key=plotKey: self.syncRightView(key))
        self.syncRightView(plotKey)
        return rightView

    # Drop the secondary view box so a redraw without one starts clean
    def removeRightAxis(self, plotKey):
        self.zeroLockRatios.pop(plotKey, None)
        rightView = self.plotRightViews.pop(plotKey, None)
        if rightView is None:
            return

        plotItem = self.plotItems.get(plotKey)
        if plotItem is not None:
            plotItem.scene().removeItem(rightView)
            plotItem.hideAxis("right")

    # Keep the secondary view box aligned with the primary one after a resize
    def syncRightView(self, plotKey):
        plotItem = self.plotItems.get(plotKey)
        rightView = self.plotRightViews.get(plotKey)
        if plotItem is None or rightView is None:
            return
        rightView.setGeometry(plotItem.vb.sceneBoundingRect())
        rightView.linkedViewChanged(plotItem.vb, rightView.XAxis)

    # Keep the zero line of a secondary axis locked onto the zero line of its primary axis
    def enableZeroLock(self, plotKey):
        plotItem = self.plotItems.get(plotKey)
        rightView = self.plotRightViews.get(plotKey)
        if plotItem is None or rightView is None:
            return

        # Connect only once per plot, a rebuilt right view is picked up by lookup at sync time
        if plotKey not in self.zeroLockedPlots:
            plotItem.vb.sigYRangeChanged.connect(
                lambda viewBox, viewRange, key=plotKey: self.syncZeroAlignment(key))
            self.zeroLockedPlots.add(plotKey)

        self.captureZeroLockRatio(plotKey)
        self.syncZeroAlignment(plotKey)

    # Freeze the span ratio the two axes currently show, so a later zoom scales them together
    def captureZeroLockRatio(self, plotKey):
        plotItem = self.plotItems.get(plotKey)
        rightView = self.plotRightViews.get(plotKey)
        if plotItem is None or rightView is None:
            return

        primaryLow, primaryHigh = plotItem.vb.viewRange()[1]
        secondaryLow, secondaryHigh = rightView.viewRange()[1]
        primarySpan = primaryHigh - primaryLow
        secondarySpan = secondaryHigh - secondaryLow
        if primarySpan <= 0 or secondarySpan <= 0:
            return

        self.zeroLockRatios[plotKey] = secondarySpan / primarySpan

    # Re-anchor the secondary Y range so zero sits at the same fraction of both views
    def syncZeroAlignment(self, plotKey):
        if plotKey in self.zeroLockBusy:
            return

        plotItem = self.plotItems.get(plotKey)
        rightView = self.plotRightViews.get(plotKey)
        if plotItem is None or rightView is None:
            return

        primaryLow, primaryHigh = plotItem.vb.viewRange()[1]
        primarySpan = primaryHigh - primaryLow
        secondaryLow, secondaryHigh = rightView.viewRange()[1]
        secondarySpan = secondaryHigh - secondaryLow
        if primarySpan <= 0 or secondarySpan <= 0:
            return

        # Scaling the secondary by the captured ratio keeps curvature in proportion with cant at any zoom
        ratio = self.zeroLockRatios.get(plotKey)
        if ratio is not None and ratio > 0:
            secondarySpan = primarySpan * ratio

        # Zero of the secondary axis lands on the same view fraction as zero of the primary axis
        zeroFraction = (0.0 - primaryLow) / primarySpan
        newLow = -zeroFraction * secondarySpan

        self.zeroLockBusy.add(plotKey)
        try:
            rightView.setYRange(newLow, newLow + secondarySpan, padding=0)
        finally:
            self.zeroLockBusy.discard(plotKey)

    # Add or replace one curve, the registry keeps everything needed to redraw it
    def setSeriesData(self, plotKey, seriesKey, x, y, name="", styleKey=None,
                      width=None, step=False, symbol=None, onRight=False,
                      isVisible=True, alpha=None):
        plotItem = self.plotItems.get(plotKey)
        if plotItem is None:
            return None

        xValues = np.asarray(x, dtype=float)
        yValues = np.asarray(y, dtype=float)
        if xValues.size == 0 or yValues.size == 0:
            return None

        formKey = styleKey or seriesKey
        pen = penFor(formKey, width=width, alpha=alpha)

        plotArgs = {"pen": pen, "connect": "finite", "name": name or None}
        if step:
            plotArgs["stepMode"] = "right"
        if symbol:
            plotArgs["symbol"] = symbol
            plotArgs["symbolSize"] = 5
            plotArgs["symbolBrush"] = pen.color()
            plotArgs["symbolPen"] = pen.color()

        item = pg.PlotDataItem(xValues, yValues, **plotArgs)

        targetView = self.plotRightViews.get(plotKey) if onRight else None
        if targetView is not None:
            targetView.addItem(item)
        else:
            plotItem.addItem(item)

        item.setVisible(bool(isVisible))
        self.plotSeries[plotKey][seriesKey] = {
            "item": item,
            "name": name,
            "pen": pen,
            "form": (formKey, width, alpha),
            "step": step,
            "symbol": symbol,
            "onRight": onRight,
            "x": xValues,
            "y": yValues,
            "visible": bool(isVisible),
        }

        self.rebuildLegend(plotKey)
        return item

    # Drop every curve and annotation from one plot
    def clearPlot(self, plotKey):
        plotItem = self.plotItems.get(plotKey)
        if plotItem is None:
            return

        rightView = self.plotRightViews.get(plotKey)
        for entry in self.plotSeries.get(plotKey, {}).values():
            if entry["onRight"] and rightView is not None:
                rightView.removeItem(entry["item"])
            else:
                plotItem.removeItem(entry["item"])

        self.plotSeries[plotKey] = {}
        self.highlightedSeries[plotKey] = None
        self.rebuildLegend(plotKey)

    # Toggle one curve and refresh the legend so hidden series disappear from it
    def setSeriesVisible(self, plotKey, seriesKey, isVisible):
        entry = self.plotSeries.get(plotKey, {}).get(seriesKey)
        if entry is None:
            return
        entry["visible"] = bool(isVisible)
        entry["item"].setVisible(bool(isVisible))
        self.rebuildLegend(plotKey)

    # Rebuild the legend from the currently visible curves of one plot
    def rebuildLegend(self, plotKey):
        legend = self.plotLegends.get(plotKey)
        if legend is None:
            return

        legend.clear()
        visibleEntries = [entry for entry in self.plotSeries.get(plotKey, {}).values()
                          if entry["visible"] and entry["name"]]

        # A single tall column overflows the short dock rows, so long legends wrap instead of clipping
        legend.setColumnCount(self.legendColumnCount(len(visibleEntries)))
        for entry in visibleEntries:
            legend.addItem(entry["item"], entry["name"])

    # How many columns a legend needs to stay inside its plot row
    def legendColumnCount(self, entryCount):
        if entryCount <= LEGEND_SINGLE_COLUMN_MAX:
            return 1
        if entryCount <= LEGEND_TWO_COLUMN_MAX:
            return 2
        return LEGEND_MAX_COLUMNS

    # Store the stop list and redraw the vertical station indicators
    def setStations(self, stations):
        self.stationList = list(stations or [])
        self.refreshStationMarkers()

    # Draw one labelled vertical line per station on every registered plot
    def refreshStationMarkers(self):
        for plotKey, plotItem in self.plotItems.items():
            for marker in self.plotStationMarkers.get(plotKey, []):
                plotItem.removeItem(marker)
                self.forgetMarker(marker)
            self.plotStationMarkers[plotKey] = []

            if not self.showStationMarkers:
                continue

            for stationKm, stationName in self.stationList:
                marker = self.buildMarker(plotItem, float(stationKm), 90, STATION_MARKER_COLOR,
                                          stationName, "ink")
                self.plotStationMarkers[plotKey].append(marker)

        self.updateMarkerAnchors()

    # Create one marker line whose caption is kept inside the plot at all times
    def buildMarker(self, plotItem, position, angle, color, label, labelColor,
                    penStyle=Qt.PenStyle.DashLine):
        isVertical = angle == 90

        labelOpts = None
        if label:
            # Captions stay horizontal, a rotated caption is taller than a stacked plot
            labelPosition = (MARKER_LABEL_POSITION_VERTICAL if isVertical
                             else MARKER_LABEL_POSITION_HORIZONTAL)
            labelOpts = {"position": labelPosition, "color": resolveColor(labelColor),
                         "fill": None, "anchor": (0.0, 1.0)}

        marker = pg.InfiniteLine(pos=float(position), angle=angle, movable=False,
                                 pen=pg.mkPen(resolveColor(color), width=1, style=penStyle),
                                 label=label or None, labelOpts=labelOpts)
        plotItem.addItem(marker, ignoreBounds=True)
        # Names of the colours, read again when the look changes
        marker.colourRoles = (color, labelColor, penStyle)
        # Text for a detached window, also where this plot does not draw it
        marker.caption = label

        if label:
            self.managedMarkers.append((plotItem, marker, isVertical))
            self.trackPlotRange(plotItem)

        return marker

    # Give one marker line and its caption the colours of the active look
    def recolourMarker(self, item):
        roles = getattr(item, "colourRoles", None)
        if roles is None:
            return
        color, labelColor, penStyle = roles
        item.setPen(pg.mkPen(resolveColor(color), width=1, style=penStyle))
        if getattr(item, "label", None) is not None:
            item.label.setColor(resolveColor(labelColor))

    # Drop a marker from the anchor bookkeeping when its plot is cleared
    def forgetMarker(self, marker):
        self.managedMarkers = [entry for entry in self.managedMarkers if entry[1] is not marker]

    # Recompute the caption anchors whenever the visible range of a plot changes
    def trackPlotRange(self, plotItem):
        if plotItem in self.anchoredPlots:
            return
        self.anchoredPlots.add(plotItem)
        plotItem.vb.sigRangeChanged.connect(lambda *args: self.updateMarkerAnchors())

    # Flip each caption away from the view edge it would otherwise overflow
    def updateMarkerAnchors(self):
        for plotItem, marker, isVertical in self.managedMarkers:
            label = getattr(marker, "label", None)
            if label is None:
                continue

            xRange, yRange = plotItem.vb.viewRange()
            low, high = xRange if isVertical else yRange
            span = high - low
            fraction = 0.5 if span <= 0 else (float(marker.value()) - low) / span

            if isVertical:
                # Near the right edge the caption is drawn to the left of the line
                anchorX = 1.0 if fraction > MARKER_FLIP_FRACTION else 0.0
                anchor = (anchorX, 1.0)
            else:
                # Near the top edge the caption drops below its horizontal line
                anchorY = 0.0 if fraction > MARKER_FLIP_FRACTION else 1.0
                anchor = (1.0, anchorY)

            # Both slots are set because pyqtgraph picks one of them on every update
            label.anchors = [anchor, anchor]
            label.setAnchor(anchor)

    # Show or hide the station indicators across every plot
    def setStationMarkersVisible(self, isVisible):
        self.showStationMarkers = bool(isVisible)
        # Every plot's menu shows the shared state, setChecked emits toggled and not triggered
        for parts in self.plotMenus.values():
            parts["stationAction"].setChecked(self.showStationMarkers)
        self.refreshStationMarkers()

    # Apply the active theme to the canvas, the axes and the crosshairs
    def applyTheme(self, isDark, tokens=None):
        self.isDark = isDark
        self.tokens = tokens or design_look.currentTokens()
        foreground = self.tokens["ink"]

        self.setBackground(self.tokens["surface"])

        for plotItem in self.plotItems.values():
            for axisName in ("left", "bottom", "right", "top"):
                axis = plotItem.getAxis(axisName)
                if axis is None:
                    continue
                axis.setPen(self.tokens["lineStrong"])
                axis.setTextPen(foreground)

        crosshairPen = pg.mkPen(color=self.tokens["accent"], width=CURSOR_LINE_WIDTH)
        for crosshair in self.plotCrosshairs.values():
            crosshair.setPen(crosshairPen)

        if self.readoutLabel is not None:
            self.readoutLabel.setColor(foreground)

        # Every curve takes its colour from the look, so all of them need a new pen
        for seriesMap in self.plotSeries.values():
            for entry in seriesMap.values():
                formKey, width, alpha = entry["form"]
                entry["pen"] = penFor(formKey, width=width, alpha=alpha)
                entry["item"].setPen(entry["pen"])
                if entry["symbol"]:
                    entry["item"].setSymbolPen(pg.mkPen(entry["pen"].color()))
                    entry["item"].setSymbolBrush(entry["pen"].color())

        for plotItem in self.plotItems.values():
            for item in plotItem.items:
                self.recolourMarker(item)

        for plotKey, seriesKey in self.highlightedSeries.items():
            if seriesKey is not None:
                self.highlightSeries(plotKey, seriesKey)

        # The captions keep the colour they were created with, so the legends are built again
        for plotKey, legend in self.plotLegends.items():
            legend.setLabelTextColor(foreground)
            self.rebuildLegend(plotKey)

        self.refreshStationMarkers()

    # Save the whole canvas as a high resolution raster image, callable without a toolbar
    def exportSceneImage(self, filePath, widthMultiplier=3):
        exporter = pg.exporters.ImageExporter(self.scene())
        exporter.parameters()["width"] = int(self.width() * widthMultiplier)
        exporter.export(filePath)

    # Save the whole canvas as a vector SVG image, callable without a toolbar
    def exportSceneVector(self, filePath):
        exporter = pg.exporters.SVGExporter(self.scene())
        exporter.export(filePath)

    # Save a single plot row as a high resolution raster image, e.g. one variant-overlay panel of several
    def exportPlotItemImage(self, plotKey, filePath, widthMultiplier=3):
        plotItem = self.plotItems.get(plotKey)
        if plotItem is None:
            return
        exporter = pg.exporters.ImageExporter(plotItem)
        exporter.parameters()["width"] = int(self.width() * widthMultiplier)
        exporter.export(filePath)

    # Save a single plot row as a vector SVG image
    def exportPlotItemVector(self, plotKey, filePath):
        plotItem = self.plotItems.get(plotKey)
        if plotItem is None:
            return
        exporter = pg.exporters.SVGExporter(plotItem)
        exporter.export(filePath)

    # Start reporting the chainage under the mouse from every tracked plot
    def enableCursorTracking(self, readoutPlotKey=None):
        self.readoutPlotKey = readoutPlotKey or next(iter(self.plotItems), None)
        if self.readoutPlotKey is not None:
            self.readoutLabel = pg.TextItem(anchor=(0, 1))
            self.plotItems[self.readoutPlotKey].addItem(self.readoutLabel, ignoreBounds=True)

        # A signal proxy keeps the crosshair responsive without flooding the event loop
        self.mouseProxy = pg.SignalProxy(self.scene().sigMouseMoved, rateLimit=60,
                                         slot=self.onMouseMoved)

    # Hit test every plot so hovering any of them drives the shared crosshair
    def onMouseMoved(self, event):
        position = event[0]

        for plotKey, plotItem in self.plotItems.items():
            # A row currently taken out of the layout has no scene and must be skipped
            if plotItem.scene() is None:
                continue
            if not plotItem.sceneBoundingRect().contains(position):
                continue

            mousePoint = plotItem.vb.mapSceneToView(position)
            value = float(mousePoint.x()) if self.cursorAxis == "x" else float(mousePoint.y())

            self.setCursorStation(value)
            self.updateReadout(value)
            self.cursorMoved.emit(value)
            return

    # Switch the widget between km/h, km and m/s, m without touching the plotted data
    def setUnitSystem(self, useKmh):
        self.useKmh = bool(useKmh)

    # Multiplier turning an internal m/s speed into the displayed unit
    def displaySpeedFactor(self):
        return 3.6 if self.useKmh else 1.0

    # Multiplier turning an internal kilometre chainage into the displayed unit
    def displayDistanceFactor(self):
        return 1.0 if self.useKmh else 1000.0

    def speedUnitLabel(self):
        return self.lan.get("unitKmh", "km/h") if self.useKmh else self.lan.get("unitMs", "m/s")

    def distanceUnitLabel(self):
        return self.lan.get("unitKm", "km") if self.useKmh else self.lan.get("unitM", "m")

    # Chainage formatted in the active distance unit, used by every readout
    def formatChainage(self, stationKm):
        if self.useKmh:
            return number_format.chainage(stationKm)
        return f"{number_format.number(stationKm * 1000.0, 1)} {self.distanceUnitLabel()}"

    # Value of one registered curve at a chainage, NaN outside the range it actually covers
    def seriesValueAt(self, plotKey, seriesKey, stationKm):
        entry = self.plotSeries.get(plotKey, {}).get(seriesKey)
        if entry is None or entry["x"].size < 2:
            return float("nan")
        return float(np.interp(stationKm, entry["x"], entry["y"],
                               left=float("nan"), right=float("nan")))

    # Move the readout label to the top of its plot at the current chainage
    def updateReadout(self, value):
        if self.readoutLabel is None or self.readoutPlotKey is None:
            return
        viewRange = self.plotItems[self.readoutPlotKey].vb.viewRange()
        self.readoutLabel.setPos(value, viewRange[1][1])
        self.readoutLabel.setText(self.formatChainage(value))

    # Drive every crosshair from an external source such as the map
    def setCursorStation(self, stationKm):
        for crosshair in self.plotCrosshairs.values():
            crosshair.setPos(float(stationKm))

    # Extend the native view box menu instead of replacing it
    def installPlotContextMenu(self, plotKey):
        plotItem = self.plotItems[plotKey]
        viewBox = plotItem.vb
        menu = viewBox.menu
        lan = self.lan

        menu.addSeparator()

        expandAction = QAction(lan.get("plotExpand", "Expand / Detach to large window"), menu)
        expandAction.setIcon(icons.makeIcon("expand"))
        expandAction.triggered.connect(lambda checked=False, key=plotKey: self.openDetachedWindow(key))
        menu.addAction(expandAction)

        modeMenu = QMenu(lan.get("plotInteraction", "Interaction mode"), menu)
        modeGroup = QActionGroup(modeMenu)
        modeGroup.setExclusive(True)
        modeDefinitions = [
            (MODE_BOX_ZOOM, lan.get("plotModeBoxZoom", "Rectangular box zoom")),
            (MODE_PAN, lan.get("plotModePan", "Mouse drag pan")),
            (MODE_AXIS_LOCK, lan.get("plotModeAxisLock", "Axis lock")),
        ]
        for modeKey, modeLabel in modeDefinitions:
            modeAction = QAction(modeLabel, modeMenu)
            modeAction.setCheckable(True)
            modeAction.setChecked(modeKey == MODE_PAN)
            modeAction.triggered.connect(
                lambda checked=False, key=plotKey, mode=modeKey: self.setInteractionMode(key, mode))
            modeGroup.addAction(modeAction)
            modeMenu.addAction(modeAction)
        menu.addMenu(modeMenu)

        verticalZoomAction = QAction(lan.get("plotVerticalZoom", "Vertical zoom"), menu)
        verticalZoomAction.setCheckable(True)
        verticalZoomAction.setChecked(False)
        verticalZoomAction.setToolTip(lan.get(
            "plotVerticalZoomTip",
            "Navigation follows the chainage axis, enable this to rescale the vertical axis as well"))
        verticalZoomAction.triggered.connect(
            lambda checked, key=plotKey: self.setVerticalZoomEnabled(key, checked))
        menu.addAction(verticalZoomAction)

        resetViewAction = QAction(lan.get("plotResetFitY", "Reset view / Fit Y"), menu)
        resetViewAction.setIcon(icons.makeIcon("resetView"))
        resetViewAction.triggered.connect(lambda checked=False, key=plotKey: self.resetPlotView(key))
        menu.addAction(resetViewAction)

        gridAction = QAction(lan.get("plotToggleGrid", "Toggle grid lines"), menu)
        gridAction.setCheckable(True)
        gridAction.setChecked(True)
        gridAction.setIcon(icons.makeIcon("grid"))
        gridAction.triggered.connect(
            lambda checked, key=plotKey: self.setGridVisible(key, checked))
        menu.addAction(gridAction)

        stationAction = QAction(lan.get("plotToggleStations", "Toggle station markers"), menu)
        stationAction.setCheckable(True)
        stationAction.setChecked(True)
        stationAction.setIcon(icons.makeIcon("station"))
        stationAction.triggered.connect(
            lambda checked: self.setStationMarkersVisible(checked))
        menu.addAction(stationAction)

        highlightMenu = QMenu(lan.get("plotHighlight", "Highlight series"), menu)
        highlightMenu.aboutToShow.connect(
            lambda key=plotKey, target=highlightMenu: self.buildHighlightMenu(key, target))
        menu.addMenu(highlightMenu)

        self.plotMenus[plotKey] = {
            "menu": menu,
            "modeMenu": modeMenu,
            "highlightMenu": highlightMenu,
            "expandAction": expandAction,
            "gridAction": gridAction,
            "stationAction": stationAction,
            "verticalZoomAction": verticalZoomAction,
            "resetViewAction": resetViewAction,
            "modeActions": modeGroup.actions(),
        }

    # Populate the highlight submenu from the curves the plot currently holds
    def buildHighlightMenu(self, plotKey, highlightMenu):
        highlightMenu.clear()
        lan = self.lan

        noneAction = QAction(lan.get("plotHighlightNone", "No highlight"), highlightMenu)
        noneAction.triggered.connect(lambda checked=False, key=plotKey: self.highlightSeries(key, None))
        highlightMenu.addAction(noneAction)
        highlightMenu.addSeparator()

        for seriesKey, entry in self.plotSeries.get(plotKey, {}).items():
            if not entry["visible"]:
                continue
            label = entry["name"] or seriesKey
            seriesAction = QAction(label, highlightMenu)
            seriesAction.setCheckable(True)
            seriesAction.setChecked(self.highlightedSeries.get(plotKey) == seriesKey)
            seriesAction.triggered.connect(
                lambda checked=False, key=plotKey, target=seriesKey: self.highlightSeries(key, target))
            highlightMenu.addAction(seriesAction)

    # Emphasise one curve by fading every other curve of the same plot
    def highlightSeries(self, plotKey, seriesKey):
        self.highlightedSeries[plotKey] = seriesKey

        for currentKey, entry in self.plotSeries.get(plotKey, {}).items():
            pen = pg.mkPen(entry["pen"])
            penColor = pen.color()

            if seriesKey is None:
                entry["item"].setPen(pen)
                continue
            if currentKey == seriesKey:
                penColor.setAlphaF(1.0)
                pen.setWidthF(max(entry["pen"].widthF() + 1, 3))
            else:
                penColor.setAlphaF(0.25)

            pen.setColor(penColor)
            entry["item"].setPen(pen)

    # Switch a plot between box zoom, drag pan and a fully locked view
    def setInteractionMode(self, plotKey, mode):
        plotItem = self.plotItems.get(plotKey)
        if plotItem is None:
            return
        viewBox = plotItem.vb
        self.plotModes[plotKey] = mode

        # Vertical navigation stays off unless the user released it for this plot
        isVerticalEnabled = plotKey in self.verticalZoomPlots

        if mode == MODE_BOX_ZOOM:
            viewBox.setMouseMode(pg.ViewBox.RectMode)
            viewBox.setMouseEnabled(x=True, y=isVerticalEnabled)
        elif mode == MODE_AXIS_LOCK:
            viewBox.setMouseEnabled(x=False, y=False)
        else:
            viewBox.setMouseMode(pg.ViewBox.PanMode)
            viewBox.setMouseEnabled(x=True, y=isVerticalEnabled)

    # Release or re-lock the vertical axis of one plot, re-applying its current interaction mode
    def setVerticalZoomEnabled(self, plotKey, isEnabled):
        if isEnabled:
            self.verticalZoomPlots.add(plotKey)
        else:
            self.verticalZoomPlots.discard(plotKey)
        self.setInteractionMode(plotKey, self.plotModes.get(plotKey, MODE_PAN))

    # Register the routine that restores the vertical range a plot wants after a reset
    def setYRangeHandler(self, plotKey, handler):
        self.yRangeHandlers[plotKey] = handler

        # Owning the vertical policy rules out auto ranging, which would fight it on every redraw
        plotItem = self.plotItems.get(plotKey)
        if plotItem is not None:
            plotItem.vb.disableAutoRange(axis="y")

    # Re-fit one plot, the chainage axis to the data and the vertical axis to its own policy
    def resetPlotView(self, plotKey):
        plotItem = self.plotItems.get(plotKey)
        if plotItem is None:
            return

        plotItem.vb.enableAutoRange(axis="x")
        handler = self.yRangeHandlers.get(plotKey)
        if handler is not None:
            handler()
        else:
            # Without a dock supplied policy the data extent is the best available vertical fit
            plotItem.vb.enableAutoRange(axis="y")
            plotItem.vb.disableAutoRange(axis="y")

        if plotKey in self.zeroLockedPlots:
            self.captureZeroLockRatio(plotKey)
            self.syncZeroAlignment(plotKey)

    # Shift is the explicit opt in for a vertical zoom while the axis is otherwise locked
    def wheelEvent(self, event):
        if not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier):
            super().wheelEvent(event)
            return

        released = [key for key, plotItem in self.plotItems.items()
                    if key not in self.verticalZoomPlots and self.plotModes.get(key, MODE_PAN) != MODE_AXIS_LOCK]
        for plotKey in released:
            self.plotItems[plotKey].vb.setMouseEnabled(x=True, y=True)
        try:
            super().wheelEvent(event)
        finally:
            for plotKey in released:
                self.plotItems[plotKey].vb.setMouseEnabled(x=True, y=False)

    # Show or hide the grid of a single plot
    def setGridVisible(self, plotKey, isVisible):
        plotItem = self.plotItems.get(plotKey)
        if plotItem is not None:
            plotItem.showGrid(x=bool(isVisible), y=bool(isVisible), alpha=0.3)

    # Collect the drawable descriptors of one plot for the detached window
    def buildSeriesDescriptors(self, plotKey):
        primary = []
        secondary = []

        for entry in self.plotSeries.get(plotKey, {}).values():
            if not entry["visible"]:
                continue
            descriptor = {
                "x": entry["x"],
                "y": entry["y"],
                "label": entry["name"],
                "form": entry["form"],
                "step": entry["step"],
                "marker": entry["symbol"],
            }
            if entry["onRight"]:
                secondary.append(descriptor)
            else:
                primary.append(descriptor)

        return primary, secondary

    # Open the current plot in a standalone high resolution window
    def openDetachedWindow(self, plotKey):
        import gui_overlay

        plotItem = self.plotItems.get(plotKey)
        if plotItem is None:
            return None

        primary, secondary = self.buildSeriesDescriptors(plotKey)
        title = self.plotTitles.get(plotKey, plotKey)

        window = gui_overlay.PopupPlotWindow(title, self.window(), self.lan)
        window.drawData(
            primary,
            xlabel=plotItem.getAxis("bottom").labelText,
            ylabel=plotItem.getAxis("left").labelText,
            title=title,
            secondarySeries=secondary or None,
            secondaryYlabel=plotItem.getAxis("right").labelText if secondary else "",
            # A secondary axis must keep its zero on the primary zero here too, not only in the dock
            symmetricYlim=bool(secondary),
        )
        window.applyTheme(self.isDark, self.tokens)
        # The popup canvas starts empty, so the stations, stops and guides are handed over as well
        self.copyOverlaysTo(plotKey, window.plotWidget, "main")
        window.show()

        # Keeping a reference prevents the window from being garbage collected
        self.detachedWindows.append(window)
        return window

    # Reproduce the marker lines and captions of one plot on a plot of another canvas
    def copyOverlaysTo(self, plotKey, targetWidget, targetKey):
        plotItem = self.plotItems.get(plotKey)
        targetPlot = targetWidget.plotItems.get(targetKey)
        if plotItem is None or targetPlot is None:
            return

        # Stations travel as data, so the target draws them itself and its own toggle keeps working
        targetWidget.setStationMarkersVisible(self.showStationMarkers)
        targetWidget.setStations(self.stationList)

        # The cursor items follow the mouse, the station markers were handed over just above
        skippedItems = [self.plotCrosshairs.get(plotKey), self.readoutLabel]
        skippedItems.extend(self.plotStationMarkers.get(plotKey, []))

        for item in plotItem.items:
            if not item.isVisible() or any(item is skipped for skipped in skippedItems):
                continue
            if hasattr(item, "colourRoles"):
                # Stop lines and threshold guides a dock drew itself, rebuilt with the same look
                targetWidget.buildMarker(
                    targetPlot, item.value(), item.angle, item.colourRoles[0],
                    item.caption, *item.colourRoles[1:])
            elif isinstance(item, pg.TextItem):
                # Free captions such as the profile gradients
                anchor = item.anchor
                caption = pg.TextItem(item.toPlainText(), anchor=(anchor.x(), anchor.y()),
                                      color=item.color)
                caption.setPos(item.pos())
                targetPlot.addItem(caption, ignoreBounds=True)

        targetWidget.updateMarkerAnchors()

    # Refresh the context menu captions after a language change
    def retranslateMenus(self, lan):
        self.lan = lan
        for plotKey, parts in self.plotMenus.items():
            parts["expandAction"].setText(lan.get("plotExpand", "Expand / Detach to large window"))
            parts["modeMenu"].setTitle(lan.get("plotInteraction", "Interaction mode"))
            parts["gridAction"].setText(lan.get("plotToggleGrid", "Toggle grid lines"))
            parts["stationAction"].setText(lan.get("plotToggleStations", "Toggle station markers"))
            parts["highlightMenu"].setTitle(lan.get("plotHighlight", "Highlight series"))
            parts["verticalZoomAction"].setText(lan.get("plotVerticalZoom", "Vertical zoom"))
            parts["verticalZoomAction"].setToolTip(lan.get(
                "plotVerticalZoomTip",
                "Navigation follows the chainage axis, enable this to rescale the vertical axis as well"))
            parts["resetViewAction"].setText(lan.get("plotResetFitY", "Reset view / Fit Y"))

            modeLabels = [lan.get("plotModeBoxZoom", "Rectangular box zoom"),
                          lan.get("plotModePan", "Mouse drag pan"),
                          lan.get("plotModeAxisLock", "Axis lock")]
            for modeAction, modeLabel in zip(parts["modeActions"], modeLabels):
                modeAction.setText(modeLabel)


class PlotNavigationToolbar(QToolBar):
    def __init__(self, plotWidget, lan, parent=None):
        super().__init__(parent)

        self.plotWidget = plotWidget
        self.lan = lan
        self.setIconSize(icons.ribbonIconSize())
        self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)

        self.zoomInAction = self.addAction(icons.makeIcon("zoomIn"),
                                           lan.get("plotZoomIn", "Zoom in"))
        self.zoomInAction.triggered.connect(lambda: self.scaleView(0.75))

        self.zoomOutAction = self.addAction(icons.makeIcon("zoomOut"),
                                            lan.get("plotZoomOut", "Zoom out"))
        self.zoomOutAction.triggered.connect(lambda: self.scaleView(1.33))

        self.panAction = self.addAction(icons.makeIcon("pan"), lan.get("plotModePan", "Pan"))
        self.panAction.setCheckable(True)
        self.panAction.setChecked(True)
        self.panAction.triggered.connect(self.togglePanMode)

        self.resetAction = self.addAction(icons.makeIcon("resetView"),
                                          lan.get("plotResetView", "Reset view"))
        self.resetAction.triggered.connect(self.resetView)

        self.addSeparator()

        self.exportAction = self.addAction(icons.makeIcon("exportImage"),
                                           lan.get("plotExportHighRes", "High resolution export"))
        self.exportAction.triggered.connect(self.exportHighRes)

    # Zoom every plot of the attached widget along the chainage axis
    def scaleView(self, factor):
        for plotKey, plotItem in self.plotWidget.plotItems.items():
            # Only a plot the user released for vertical zoom is scaled on both axes
            verticalFactor = factor if plotKey in self.plotWidget.verticalZoomPlots else 1.0
            plotItem.vb.scaleBy((factor, verticalFactor))

    # Switch between drag pan and rectangular box zoom on every plot
    def togglePanMode(self, isChecked):
        mode = MODE_PAN if isChecked else MODE_BOX_ZOOM
        for plotKey in self.plotWidget.plotItems:
            self.plotWidget.setInteractionMode(plotKey, mode)

    # Restore the automatic range of every plot, through the same path as the context menu entry
    def resetView(self):
        for plotKey in self.plotWidget.plotItems:
            self.plotWidget.resetPlotView(plotKey)

    # Save the whole plot canvas as a high resolution raster or vector image
    def exportHighRes(self):
        filePath, _ = QFileDialog.getSaveFileName(
            self, self.lan.get("plotExportHighRes", "High resolution export"),
            "plot.png", "PNG (*.png);;SVG (*.svg);;JPEG (*.jpg)")
        if not filePath:
            return

        if filePath.lower().endswith(".svg"):
            self.plotWidget.exportSceneVector(filePath)
        else:
            self.plotWidget.exportSceneImage(filePath)

    # Refresh the toolbar captions after a language change
    def retranslate(self, lan):
        self.lan = lan
        self.zoomInAction.setText(lan.get("plotZoomIn", "Zoom in"))
        self.zoomOutAction.setText(lan.get("plotZoomOut", "Zoom out"))
        self.panAction.setText(lan.get("plotModePan", "Pan"))
        self.resetAction.setText(lan.get("plotResetView", "Reset view"))
        self.exportAction.setText(lan.get("plotExportHighRes", "High resolution export"))
