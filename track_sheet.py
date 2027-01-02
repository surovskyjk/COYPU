# The sheet of the line: map, curvature, cant, vertical alignment and speed on one chainage,
# with the name, the line samples and the values at the cursor in the column on the left
import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QPushButton, QSizePolicy, QToolButton,
                               QVBoxLayout, QWidget)

import design_look
import geometry_engine
import icons
import messages
import number_format
import plot_widgets
import profile_state
import track_elements
from plot_widgets import CoypuPlotWidget

# Rows of the sheet from the top, with the share of the height each of them asks for
ROW_MAP = "map"
ROW_CURVATURE = "curvature"
ROW_CANT = "cant"
ROW_PROFILE = "profile"
ROW_SPEED = "speed"
ROW_FORCES = "forces"
ROW_SLEW = "slew"
ROW_SHARES = {ROW_MAP: 0.215, ROW_CURVATURE: 0.125, ROW_CANT: 0.175, ROW_PROFILE: 0.085,
              ROW_SPEED: 0.40, ROW_FORCES: 0.16, ROW_SLEW: 0.13}
PLOT_ROWS = tuple(rowKey for rowKey in ROW_SHARES if rowKey != ROW_MAP)

# Rows shown until the user chooses others
DEFAULT_ROWS = (ROW_MAP, ROW_CURVATURE, ROW_CANT, ROW_PROFILE, ROW_SPEED)

# Smallest height at which the name and the first value of a row can be read
ROW_MIN_HEIGHTS = {ROW_MAP: 104, ROW_CURVATURE: 52, ROW_CANT: 76, ROW_PROFILE: 46, ROW_SPEED: 104,
                   ROW_FORCES: 76, ROW_SLEW: 52}

GRID_NONE = "none"
GRID_COARSE = "coarse"
GRID_FINE = "fine"
GRID_MODES = (GRID_NONE, GRID_COARSE, GRID_FINE)

# Width of the names and of the scale beside them, together the heading column of the sheet
NAME_WIDTH = 156
SCALE_WIDTH = 44
AXIS_ROW_HEIGHT = 56

# Series of each row: key, chainage array, value array and translation key
CANT_SERIES = [
    ("cant", "stationCant", "cant", "cant"),
    ("cantPossible", "stationCantPossible", "cantPossible", "cant_possible"),
    ("cDef100", "stationCantPossible", "cDef100", "cdef_100"),
    ("cDef130", "stationCantPossible", "cDef130", "cdef_130"),
    ("cDef150", "stationCantPossible", "cDef150", "cdef_150"),
    ("cDefK", "stationCantPossible", "cDefK", "cdef_K"),
    ("cantDef100", "stationCantPossible", "cantDef100", "cant_def_100"),
    ("cantDef130", "stationCantPossible", "cantDef130", "cant_def_130"),
    ("cantDef150", "stationCantPossible", "cantDef150", "cant_def_150"),
    ("cantDefK", "stationCantPossible", "cantDefK", "cant_def_K"),
]
CURVATURE_SERIES = [
    ("curvatureBaseline", "stationHorizontalBaseline", "curvatureBaseline", "curvature_baseline"),
    ("curvature", "stationHorizontal", "curvature", "curvature"),
]
SPEED_SERIES = [
    ("speedLimits", "stationSpeedLimits", "speedLimits", "speed_lim"),
    ("speedLimits100", "stationSpeed100", "speedLimits100", "speed_lim_100"),
    ("speedLimits130", "stationSpeed130", "speedLimits130", "speed_lim_130"),
    ("speedLimits150", "stationSpeed150", "speedLimits150", "speed_lim_150"),
    ("speedLimitsK", "stationSpeedK", "speedLimitsK", "speed_lim_K"),
]
FORCE_SERIES = [
    ("forceTraction", "kinematicsForceTractionKN", "vehicleTraction"),
    ("forceBraking", "kinematicsForceBrakingKN", "vehicleBraking"),
    ("forceResistance", "kinematicsForceResistanceKN", "vehicleResistance"),
]

# Row each switchable series stands in, used by the switches of the main window
SERIES_ROWS = {**{series[0]: ROW_CANT for series in CANT_SERIES},
               **{series[0]: ROW_CURVATURE for series in CURVATURE_SERIES},
               **{series[0]: ROW_SPEED for series in SPEED_SERIES}}

# Chainage and offset arrays feeding the row of the slews
SLEW_STATION_KEY = "slewProfileStationKm"
SLEW_OFFSET_KEY = "slewProfileOffsetMm"
SLEW_RANGE_HEADROOM = 1.25
SLEW_MIN_RANGE_MM = 10.0

# Station keys still on the imported chainage, projected onto the active one before plotting
BASELINE_STATION_KEYS = ("stationHorizontalBaseline",)

# Fixed scale of the cant from the manual, it grows only when a value does not fit
CANT_SCALE_MM = 160.0

# Room above the highest value of the other rows
SPEED_RANGE_HEADROOM = 1.15
CURVATURE_RANGE_HEADROOM = 1.6
FORCE_RANGE_HEADROOM = 1.1
PROFILE_RANGE_HEADROOM_M = 1.5

# Free strip on both sides of the line, as a part of its length
CHAINAGE_MARGIN = 0.012

# Handle of the cursor and how close the mouse has to be to take it
GRIP_SIZE = 10
GRIP_REACH = 9

# One press of an arrow key moves the cursor by this many pixels, a zoom step by this factor
CURSOR_KEY_STEP_PX = 3
ZOOM_FACTOR = 0.7

NOTE_FONT_PX = 12

# Lowest row whose scale is still written
SCALE_MIN_HEIGHT = 36

# Least free space on each side of a gradient in the large window
GRADIENT_LABEL_GAP_PX = 4

# Room a radius needs beside its curve
RADIUS_LABEL_PX = 19


# The warning sign of the manual as a symbol of a scatter plot, centred on its point
def warningSymbol():
    path = QPainterPath()
    path.setFillRule(Qt.FillRule.OddEvenFill)
    path.moveTo(0.0, -0.5)
    path.lineTo(0.5, 0.42)
    path.lineTo(-0.5, 0.42)
    path.closeSubpath()
    path.addRect(QRectF(-0.055, -0.19, 0.11, 0.28))
    path.addRect(QRectF(-0.055, 0.18, 0.11, 0.11))
    return path


def hasValues(values):
    return values is not None and len(values) > 0


class TrackSheetCanvas(CoypuPlotWidget):
    # Emitted by the arrow keys with Ctrl, minus one for the element before and plus one after
    elementStepRequested = Signal(int)

    # Emitted with the visible chainage range whenever it moves
    chainageRangeChanged = Signal(float, float)

    # Emitted when the cursor starts or stops following the mouse
    cursorHeldChanged = Signal(bool)

    def __init__(self, lan, parent=None):
        super().__init__(lan, parent)

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.ci.layout.setContentsMargins(0, 0, 0, 0)
        self.ci.layout.setSpacing(0)

        self.rowHeights = {}
        self.gridMode = GRID_COARSE
        self.fineGrids = {}
        self.fills = {}
        self.segmentGradients = []
        self.radiusLabels = []
        self.limitGuides = []
        self.cantScaleTop = CANT_SCALE_MM
        self.curvaturePeak = 1e-3
        self.chainageExtent = (0.0, 1.0)
        self.cursorKm = None
        self.isCursorHeld = False
        self.isGripDragged = False
        self.isRangeSyncing = False
        self.activeProfileKey = profile_state.DEFAULT_PROFILE_KEY

        self.slewGuides = []
        self.slewThresholdM = None
        self.slewStationKm = np.array([], dtype=float)
        self.slewOffsetMm = np.array([], dtype=float)

        for rowIndex, rowKey in enumerate(PLOT_ROWS):
            self.buildRow(rowKey, rowIndex)
        self.plotSlew = self.plotItems[ROW_SLEW]

        self.warningMarks = pg.ScatterPlotItem(size=17, symbol=warningSymbol(), pxMode=True)
        self.warningMarks.setZValue(20)
        self.plotItems[ROW_SPEED].addItem(self.warningMarks, ignoreBounds=True)

        self.setYRangeHandler(ROW_CURVATURE, self.applyCurvatureRange)
        self.setYRangeHandler(ROW_CANT, self.applyCantRange)
        self.setYRangeHandler(ROW_PROFILE, self.applyProfileRange)
        self.setYRangeHandler(ROW_SPEED, self.applySpeedRange)
        self.setYRangeHandler(ROW_FORCES, self.applyForceRange)
        self.setYRangeHandler(ROW_SLEW, self.applySlewRange)

        self.mouseProxy = pg.SignalProxy(self.scene().sigMouseMoved, rateLimit=60, slot=self.onMouseMoved)
        self.scene().sigMouseClicked.connect(self.onSceneClicked)

        self.updateLabels(lan)
        self.setGridMode(GRID_COARSE)
        self.applyTheme(False)

    # One plot without its own legend and chainage axis, the sheet has them once for all rows
    def buildRow(self, rowKey, rowIndex):
        plotItem = self.addPlotRow(rowKey, rowIndex, withLegend=False)
        plotItem.layout.setContentsMargins(0, 0, 0, 0)
        plotItem.hideAxis("bottom")
        plotItem.hideButtons()
        scale = plotItem.getAxis("left")
        scale.setWidth(SCALE_WIDTH)
        scaleFont = QFont(self.font())
        scaleFont.setPixelSize(NOTE_FONT_PX)
        scale.setStyle(tickFont=scaleFont, tickLength=0, tickTextOffset=6, autoExpandTextSpace=False,
                       hideOverlappingLabels=True)

        plotItem.vb.disableAutoRange()
        plotItem.vb.sigXRangeChanged.connect(self.onRowRangeChanged)
        fineGrid = pg.GridItem(textPen=None)
        fineGrid.setZValue(-20)
        plotItem.addItem(fineGrid, ignoreBounds=True)
        self.fineGrids[rowKey] = fineGrid

    # ---- rows -----------------------------------------------------------------------------

    # Show the given rows only, each in its height in pixels
    def setRowHeights(self, rowHeights):
        self.rowHeights = dict(rowHeights)
        for rowIndex, rowKey in enumerate(PLOT_ROWS):
            plotItem = self.plotItems[rowKey]
            isInLayout = plotItem in self.ci.items
            height = self.rowHeights.get(rowKey, 0)
            if height and not isInLayout:
                self.ci.addItem(plotItem, row=rowIndex, col=0)
            elif not height and isInLayout:
                self.ci.removeItem(plotItem)
            self.ci.layout.setRowFixedHeight(rowIndex, height)
            # Below this height the values of the scale would stand on each other
            plotItem.getAxis("left").setStyle(showValues=height >= SCALE_MIN_HEIGHT)
        self.applyCurvatureRange()
        self.viewport().update()

    def visibleRows(self):
        return [rowKey for rowKey in PLOT_ROWS if self.rowHeights.get(rowKey)]

    def setGridMode(self, gridMode):
        self.gridMode = gridMode if gridMode in GRID_MODES else GRID_COARSE
        for rowKey, plotItem in self.plotItems.items():
            # Curvature has words instead of numbers on its scale, so there is nothing to draw lines at
            plotItem.showGrid(x=False, y=self.gridMode == GRID_COARSE and rowKey != ROW_CURVATURE, alpha=0.35)
            plotItem.getAxis("left").setStyle(maxTickLevel=0)
            self.fineGrids[rowKey].setVisible(self.gridMode == GRID_FINE)

    # The menu of the plots switches the grid of the whole sheet
    def setGridVisible(self, plotKey, isVisible):
        self.setGridMode(GRID_COARSE if isVisible else GRID_NONE)

    # ---- chainage -------------------------------------------------------------------------

    # Every row shows the same stretch, whichever of them was moved
    def onRowRangeChanged(self, viewBox, xRange):
        if self.isRangeSyncing:
            return
        self.applyChainageRange(*xRange)

    def applyChainageRange(self, startKm, endKm):
        self.isRangeSyncing = True
        try:
            for plotItem in self.plotItems.values():
                plotItem.vb.setXRange(startKm, endKm, padding=0)
        finally:
            self.isRangeSyncing = False
        self.placeRadiusLabels()
        self.viewport().update()
        self.chainageRangeChanged.emit(startKm, endKm)

    def chainageRange(self):
        return tuple(self.plotItems[ROW_SPEED].vb.viewRange()[0])

    # Chainage the data covers, the whole line of the fit button
    def updateChainageExtent(self, dataStorage):
        lxml = (dataStorage or {}).get("LandXML") or {}
        stations = [np.asarray(values, dtype=float) for values in
                    (lxml.get("stationHorizontal"), lxml.get("stationVertical"),
                     dataStorage.get("stationSpeedLimits")) if hasValues(values)]
        finite = [values[np.isfinite(values)] for values in stations]
        finite = [values for values in finite if values.size]
        extent = ((float(min(values.min() for values in finite)), float(max(values.max() for values in finite)))
                  if finite else (0.0, 1.0))
        if extent[1] <= extent[0]:
            extent = (extent[0], extent[0] + 1.0)
        if extent != self.chainageExtent:
            self.chainageExtent = extent
            self.fitChainage()

    def fitChainage(self):
        startKm, endKm = self.chainageExtent
        margin = (endKm - startKm) * CHAINAGE_MARGIN
        self.applyChainageRange(startKm - margin, endKm + margin)

    # Zoom around the cursor while it is in view, around the middle otherwise
    def zoomChainage(self, factor):
        startKm, endKm = self.chainageRange()
        centre = self.cursorKm if self.cursorKm is not None and startKm <= self.cursorKm <= endKm else (startKm + endKm) / 2
        self.applyChainageRange(centre - (centre - startKm) * factor, centre + (endKm - centre) * factor)

    def resetPlotView(self, plotKey):
        self.fitChainage()
        self.yRangeHandlers[plotKey]()

    # Scroll the sheet so that a chainage stands in the middle, unless it can be seen already
    def revealChainage(self, stationKm):
        startKm, endKm = self.chainageRange()
        if not startKm <= stationKm <= endKm:
            half = (endKm - startKm) / 2
            self.applyChainageRange(stationKm - half, stationKm + half)

    # ---- cursor ---------------------------------------------------------------------------

    def setCursorStation(self, stationKm):
        self.cursorKm = float(stationKm)
        super().setCursorStation(stationKm)
        self.viewport().update(0, 0, self.viewport().width(), GRIP_SIZE + 2)

    # Move the cursor from here and tell everybody else
    def moveCursor(self, stationKm):
        startKm, endKm = self.chainageExtent
        stationKm = min(max(float(stationKm), startKm), endKm)
        self.setCursorStation(stationKm)
        self.cursorMoved.emit(stationKm)

    # A held cursor stays where it is while the mouse goes to the panels
    def setCursorHeld(self, isHeld):
        if self.isCursorHeld == bool(isHeld):
            return
        self.isCursorHeld = bool(isHeld)
        self.viewport().update()
        self.cursorHeldChanged.emit(self.isCursorHeld)

    def chainageAtX(self, x):
        rows = self.visibleRows()
        if not rows:
            return 0.0
        return float(self.plotItems[rows[0]].vb.mapSceneToView(self.mapToScene(int(x), 1)).x())

    def cursorX(self):
        rows = self.visibleRows()
        if not rows or self.cursorKm is None:
            return None
        startKm, endKm = self.chainageRange()
        if not startKm <= self.cursorKm <= endKm:
            return None
        return float(self.plotItems[rows[0]].vb.mapViewToScene(QPointF(self.cursorKm, 0)).x())

    def onMouseMoved(self, event):
        if self.isCursorHeld or self.isGripDragged:
            return
        for rowKey in self.visibleRows():
            viewBox = self.plotItems[rowKey].vb
            if viewBox.sceneBoundingRect().contains(event[0]):
                self.moveCursor(viewBox.mapSceneToView(event[0]).x())
                return

    # A click holds the cursor at its place, a click on the held cursor lets it go
    def onSceneClicked(self, event):
        if event.button() != Qt.MouseButton.LeftButton or self.cursorKm is None:
            return
        cursorX = self.cursorX()
        clickX = event.scenePos().x()
        if clickX < SCALE_WIDTH:
            return
        if self.isCursorHeld and cursorX is not None and abs(clickX - cursorX) <= GRIP_REACH:
            self.setCursorHeld(False)
            return
        self.moveCursor(self.chainageAtX(clickX))
        self.setCursorHeld(True)

    def mousePressEvent(self, event):
        cursorX = self.cursorX()
        if (event.button() == Qt.MouseButton.LeftButton and cursorX is not None
                and event.position().y() <= GRIP_SIZE + 4 and abs(event.position().x() - cursorX) <= GRIP_REACH):
            self.isGripDragged = True
            self.setCursorHeld(True)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.isGripDragged:
            self.moveCursor(self.chainageAtX(event.position().x()))
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self.isGripDragged:
            self.isGripDragged = False
            return
        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event):
        key = event.key()
        if key in (Qt.Key.Key_Left, Qt.Key.Key_Right):
            step = -1 if key == Qt.Key.Key_Left else 1
            if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                self.elementStepRequested.emit(step)
                return
            startKm, endKm = self.chainageRange()
            pixelKm = (endKm - startKm) / max(1, self.width() - SCALE_WIDTH)
            origin = self.cursorKm if self.cursorKm is not None else startKm
            self.setCursorHeld(True)
            self.moveCursor(origin + step * CURSOR_KEY_STEP_PX * pixelKm)
            self.revealChainage(self.cursorKm)
        elif key in (Qt.Key.Key_Plus, Qt.Key.Key_Equal):
            self.zoomChainage(ZOOM_FACTOR)
        elif key == Qt.Key.Key_Minus:
            self.zoomChainage(1.0 / ZOOM_FACTOR)
        elif key == Qt.Key.Key_Home:
            self.fitChainage()
        elif key == Qt.Key.Key_Escape:
            self.setCursorHeld(False)
        else:
            super().keyPressEvent(event)

    def focusInEvent(self, event):
        super().focusInEvent(event)
        self.viewport().update()

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        self.viewport().update()

    # Lines between the rows, the handle of the cursor and the focus lie over all plots
    def drawForeground(self, painter, rect):
        super().drawForeground(painter, rect)
        painter.save()
        painter.resetTransform()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        width, bottom = self.viewport().width(), 0
        painter.setPen(QPen(QColor(self.tokens["lineStrong"]), 1))
        for rowKey in self.visibleRows():
            bottom += self.rowHeights[rowKey]
            painter.drawLine(0, bottom - 1, width, bottom - 1)

        accent = QColor(self.tokens["accent"])
        cursorX = self.cursorX()
        if cursorX is not None:
            grip = QRectF(cursorX - GRIP_SIZE / 2, 0, GRIP_SIZE, GRIP_SIZE)
            painter.fillRect(grip, accent if self.isCursorHeld else QColor(self.tokens["surface"]))
            painter.setPen(QPen(accent, 2))
            painter.drawRect(grip.adjusted(1, 1, -1, -1))
        if self.hasFocus():
            painter.setPen(QPen(accent, 2))
            painter.drawRect(1, 1, width - 2, max(2, bottom - 3))
        painter.restore()

    # ---- texts and colours ----------------------------------------------------------------

    def updateLabels(self, lan):
        self.lan = lan
        for rowKey in PLOT_ROWS:
            self.plotTitles[rowKey] = rowTitle(lan, rowKey, self.speedUnitLabel())
            plotItem = self.plotItems[rowKey]
            # The captions are for the detached window, in the sheet they stand in the heading column
            plotItem.setLabel("left", self.plotTitles[rowKey])
            plotItem.getAxis("left").showLabel(False)
            plotItem.setLabel("bottom", lan.get("station", "Chainage"))
            plotItem.hideAxis("bottom")
        self.updateCurvatureScale()
        self.retranslateMenus(lan)

    # The scale of the curvature names the sides, the radii stand at the curves
    def updateCurvatureScale(self):
        # The words stand half their height from the edge of the row
        height = max(1, self.rowHeights.get(ROW_CURVATURE, 0))
        reach = self.curvatureReach() * max(0.0, 1.0 - 2.0 * NOTE_FONT_PX / height)
        self.plotItems[ROW_CURVATURE].getAxis("left").setTicks([[
            (reach, self.lan.get("sheetRight", "right")), (-reach, self.lan.get("sheetLeft", "left"))]])

    def applyTheme(self, isDark, tokens=None):
        super().applyTheme(isDark, tokens)
        for rowKey, plotItem in self.plotItems.items():
            plotItem.getAxis("left").setTextPen(self.tokens["inkSoft"])
            self.fineGrids[rowKey].setPen(pg.mkPen(self.tokens["gridMajor"]))
        for item, token in self.fills.values():
            item.setBrush(pg.mkBrush(self.tokens[token]))
        for label, _, _ in self.radiusLabels:
            label.setColor(self.tokens["ink"])
        self.warningMarks.setBrush(pg.mkBrush(self.tokens["warning"]))
        self.warningMarks.setPen(pg.mkPen(None))

    # Stations are named under the chainage, in the rows they are thin lines only
    def refreshStationMarkers(self):
        for rowKey, plotItem in self.plotItems.items():
            for marker in self.plotStationMarkers.get(rowKey, []):
                plotItem.removeItem(marker)
            self.plotStationMarkers[rowKey] = []
            if not self.showStationMarkers:
                continue
            for stationKm, _ in self.stationList:
                marker = self.buildMarker(plotItem, float(stationKm), 90, plot_widgets.STATION_MARKER_COLOR,
                                          "", "ink", penStyle=Qt.PenStyle.SolidLine)
                marker.setZValue(-10)
                self.plotStationMarkers[rowKey].append(marker)

    def buildMarker(self, plotItem, position, angle, color, label, labelColor, penStyle=Qt.PenStyle.DashLine):
        # Only drawn lines are needed here, a caption would lie over the data
        marker = super().buildMarker(plotItem, position, angle, color, "", labelColor, penStyle)
        marker.caption = label
        return marker

    # The large window has room for the gradient of every segment, the low row of the sheet has not
    def copyOverlaysTo(self, plotKey, targetWidget, targetKey):
        super().copyOverlaysTo(plotKey, targetWidget, targetKey)
        targetPlot = targetWidget.plotItems.get(targetKey)
        if plotKey != ROW_PROFILE or targetPlot is None:
            return
        captions = []
        for stationKm, elevation, gradient in self.segmentGradients:
            caption = pg.TextItem(f"{number_format.number(gradient, 2)} ‰", anchor=(0.5, 1.0),
                                  color=self.tokens["ink"])
            caption.setPos(stationKm, elevation)
            targetPlot.addItem(caption, ignoreBounds=True)
            captions.append(caption)

        def showFittingCaptions(*args):
            # Long segments come first, a closer look makes room for the short ones
            pixelKm = targetPlot.vb.viewPixelSize()[0]
            taken = []
            for caption in captions:
                halfWidth = (caption.boundingRect().width() / 2 + GRADIENT_LABEL_GAP_PX) * pixelKm
                low, high = caption.pos().x() - halfWidth, caption.pos().x() + halfWidth
                isFree = all(high <= start or low >= end for start, end in taken)
                caption.setVisible(isFree)
                if isFree:
                    taken.append((low, high))

        targetPlot.vb.sigRangeChanged.connect(showFittingCaptions)
        targetPlot.vb.sigResized.connect(showFittingCaptions)
        showFittingCaptions()

    # Middle of every segment of the vertical alignment with its gradient in per mille, longest first
    def readSegmentGradients(self, lxml):
        stations, elevations, slopes = (lxml.get(key) for key in ("stationVertical", "elevation", "slope"))
        if not (hasValues(stations) and hasValues(elevations) and hasValues(slopes)):
            return []
        points = list(zip(stations, elevations))
        segments = [(float(x2 - x1), (float(x1 + x2) / 2, float(y1 + y2) / 2, float(slope)))
                    for (x1, y1), (x2, y2), slope in zip(points, points[1:], slopes) if np.isfinite(slope)]
        return [segment for _, segment in sorted(segments, key=lambda entry: -entry[0])]

    # ---- data -----------------------------------------------------------------------------

    # One curve in the forms of the sheet. A fill token closes the area down to zero
    def drawSeries(self, rowKey, seriesKey, stations, values, name, isVisible=True, step=False,
                   styleKey=None, fillToken=None):
        item = self.setSeriesData(rowKey, seriesKey, stations, values, name=name,
                                  styleKey=sheetStyleKey(styleKey or seriesKey), step=step, isVisible=isVisible)
        if item is not None and fillToken:
            item.setFillLevel(0.0)
            item.setBrush(pg.mkBrush(self.tokens[fillToken]))
            self.fills[(rowKey, seriesKey)] = (item, fillToken)

    def clearRow(self, rowKey):
        for fillKey in [fillKey for fillKey in self.fills if fillKey[0] == rowKey]:
            del self.fills[fillKey]
        self.clearPlot(rowKey)

    # Replace everything in the sheet by the values the project holds now
    def updateData(self, dataStorage, visibility, activeProfileKey, envelopeM=None):
        dataStorage = dataStorage or {}
        self.activeProfileKey = activeProfileKey
        self.updateChainageExtent(dataStorage)
        lxml = dataStorage.get("LandXML") or {}
        self.updateCurvature(lxml, visibility)
        self.updateCant(dataStorage, lxml, visibility)
        self.updateProfile(lxml, visibility)
        self.updateSpeed(dataStorage, visibility)
        self.updateForces(dataStorage)
        self.updateSlewData(lxml, envelopeM)
        if self.cursorKm is not None:
            self.setCursorStation(self.cursorKm)

    def updateCurvature(self, lxml, visibility):
        self.clearRow(ROW_CURVATURE)
        peak = 1e-9
        for seriesKey, stationKey, valueKey, labelKey in CURVATURE_SERIES:
            stations, values = lxml.get(stationKey), lxml.get(valueKey)
            if not (hasValues(stations) and hasValues(values)):
                continue
            # Plotted on its own chainage the imported curve drifted off by the length every
            # reshaped curve gave up, so both curves are drawn where they stand on the ground
            if stationKey in BASELINE_STATION_KEYS:
                stations = geometry_engine.projectChainageKmArray(lxml, stations)
            finite = np.abs(np.asarray(values, dtype=float))
            finite = finite[np.isfinite(finite)]
            if finite.size:
                peak = max(peak, float(finite.max()))
            self.drawSeries(ROW_CURVATURE, seriesKey, stations, values, self.lan.get(labelKey, labelKey),
                            isVisible=visibility.get(seriesKey, True),
                            fillToken="soft" if seriesKey == "curvature" else None)
        self.curvaturePeak = peak
        self.applyCurvatureRange()
        self.buildRadiusLabels(lxml)

    # Radius at every circular curve, shown where there is room for it
    def buildRadiusLabels(self, lxml):
        plotItem = self.plotItems[ROW_CURVATURE]
        for label, _, _ in self.radiusLabels:
            plotItem.removeItem(label)
        self.radiusLabels = []
        starts, ends = track_elements.elementBounds(lxml)
        curvature = np.asarray(lxml.get("curvature", []), dtype=float)
        labelFont = QFont(self.font())
        labelFont.setPixelSize(NOTE_FONT_PX)
        for index in range(len(starts)):
            value = curvature[2 * index] if 2 * index < curvature.size else 0.0
            if str(lxml["geometryType"][2 * index]) != track_elements.TYPE_CURVE or not np.isfinite(value) or value == 0:
                continue
            label = pg.TextItem(number_format.number(abs(1.0 / value)), color=self.tokens["ink"],
                                anchor=(0.5, 0.85 if value > 0 else 0.15))
            label.setFont(labelFont)
            label.setPos((starts[index] + ends[index]) / 2.0, value)
            plotItem.addItem(label, ignoreBounds=True)
            self.radiusLabels.append((label, float(starts[index]), float(ends[index])))
        self.placeRadiusLabels()

    # The longest curves get their radius first, a caption that would touch another one stays hidden
    def placeRadiusLabels(self):
        startKm, endKm = self.chainageRange()
        pixelKm = (endKm - startKm) / max(1, self.width() - SCALE_WIDTH)
        taken = []
        for label, curveStart, curveEnd in sorted(self.radiusLabels, key=lambda entry: entry[1] - entry[2]):
            halfKm = (label.boundingRect().width() / 2.0 + 3.0) * pixelKm
            middle = (curveStart + curveEnd) / 2.0
            isFree = (startKm <= middle - halfKm and middle + halfKm <= endKm
                      and all(middle + halfKm < low or middle - halfKm > high for low, high in taken))
            label.setVisible(isFree)
            if isFree:
                taken.append((middle - halfKm, middle + halfKm))

    # A low row still has to leave room for the radii above and below the line
    def curvatureReach(self):
        height = max(1, self.rowHeights.get(ROW_CURVATURE, 0))
        freeShare = 1.0 - 2.0 * RADIUS_LABEL_PX / height
        return self.curvaturePeak * max(CURVATURE_RANGE_HEADROOM, 1.0 / max(0.25, freeShare))

    def applyCurvatureRange(self):
        reach = self.curvatureReach()
        self.plotItems[ROW_CURVATURE].vb.setYRange(-reach, reach, padding=0)
        self.updateCurvatureScale()

    def updateCant(self, dataStorage, lxml, visibility):
        self.clearRow(ROW_CANT)
        for guide in self.limitGuides:
            self.plotItems[ROW_CANT].removeItem(guide)
        self.limitGuides = []

        for seriesKey, stationKey, valueKey, labelKey in CANT_SERIES:
            stations, values = lxml.get(stationKey), lxml.get(valueKey)
            if not (hasValues(stations) and hasValues(values)):
                continue
            self.drawSeries(ROW_CANT, seriesKey, stations, track_elements.towardsCurve(lxml, stations, values),
                            self.lan.get(labelKey, labelKey), isVisible=visibility.get(seriesKey, True),
                            fillToken="seriesArea" if seriesKey in ("cant", "cantPossible") else None)
        for limit in sorted(set(self.cantLimits(dataStorage).values())):
            guide = self.buildMarker(self.plotItems[ROW_CANT], limit, 0, "ink", "", "ink",
                                     penStyle=Qt.PenStyle.SolidLine)
            self.limitGuides.append(guide)
        self.applyCantRange()

    # Limits of the cant and of the deficiency the active profile is designed for, in millimetres
    def cantLimits(self, dataStorage):
        maxCant = ((dataStorage or {}).get("settingsData") or {}).get("maxD", 150.0)
        limits = {"D": float(maxCant[0]) if isinstance(maxCant, (list, tuple)) else float(maxCant)}
        maxDeficiency = profile_state.PROFILE_CANT_DEFICIENCY_MM.get(self.activeProfileKey)
        if maxDeficiency is not None:
            limits["I"] = float(maxDeficiency)
        return limits

    def applyCantRange(self):
        low, high = self.valueRange(ROW_CANT)
        for guide in self.limitGuides:
            high = max(high, float(guide.value()))
        self.cantScaleTop = CANT_SCALE_MM if high <= CANT_SCALE_MM else float(np.ceil(high / 50.0) * 50.0)
        self.plotItems[ROW_CANT].vb.setYRange(min(0.0, low * 1.1), self.cantScaleTop * 1.03, padding=0)

    # Lowest and highest value of the visible curves of one row, both at least touch zero
    def valueRange(self, rowKey):
        low = high = 0.0
        for entry in self.plotSeries.get(rowKey, {}).values():
            finite = entry["y"][np.isfinite(entry["y"])]
            if entry["visible"] and finite.size:
                low, high = min(low, float(finite.min())), max(high, float(finite.max()))
        return low, high

    def updateProfile(self, lxml, visibility):
        self.clearRow(ROW_PROFILE)
        self.segmentGradients = self.readSegmentGradients(lxml or {})
        if hasValues(lxml.get("stationVertical")) and hasValues(lxml.get("elevation")):
            self.drawSeries(ROW_PROFILE, "profile", lxml["stationVertical"], lxml["elevation"],
                            self.lan.get("profile", "Profile"), isVisible=visibility.get("profile", True))
        self.applyProfileRange()

    def applyProfileRange(self):
        entry = self.plotSeries.get(ROW_PROFILE, {}).get("profile")
        finite = entry["y"][np.isfinite(entry["y"])] if entry else np.array([])
        low, high = (float(finite.min()), float(finite.max())) if finite.size else (0.0, 1.0)
        headroom = max(PROFILE_RANGE_HEADROOM_M, (high - low) * 0.12)
        self.plotItems[ROW_PROFILE].vb.setYRange(low - headroom, high + headroom, padding=0)

    def updateSpeed(self, dataStorage, visibility):
        self.clearRow(ROW_SPEED)
        limitFactor = 1.0 if self.useKmh else 1.0 / 3.6
        activeSeriesKey = profile_state.storageKeysFor(self.activeProfileKey)[1]
        for seriesKey, stationKey, valueKey, labelKey in SPEED_SERIES:
            stations, speeds = dataStorage.get(stationKey), dataStorage.get(valueKey)
            if not (hasValues(stations) and hasValues(speeds)):
                continue
            self.drawSeries(ROW_SPEED, seriesKey, stations, np.asarray(speeds, dtype=float) * limitFactor,
                            self.lan.get(labelKey, labelKey), step=True, isVisible=visibility.get(seriesKey, True),
                            styleKey="activeLimit" if seriesKey == activeSeriesKey else seriesKey)

        for vehicleIndex in range(dataStorage.get("num_vehicles", 1) or 1):
            stationsM = dataStorage.get(f"kinematicsStationM_{vehicleIndex}")
            speedsMs = dataStorage.get(f"kinematicsSpeedM_{vehicleIndex}")
            if not (hasValues(stationsM) and hasValues(speedsMs)):
                continue
            self.drawSeries(ROW_SPEED, f"simulated{vehicleIndex}", np.asarray(stationsM, dtype=float) / 1000.0,
                            np.asarray(speedsMs, dtype=float) * self.displaySpeedFactor(),
                            f"{self.lan.get('speedBase', 'Speed')} V{vehicleIndex + 1}",
                            styleKey=f"vehicleSpeed{vehicleIndex % plot_widgets.VEHICLE_FORM_COUNT}")

        drops = track_elements.shortSpeedDrops(dataStorage, self.activeProfileKey)
        self.applySpeedRange()
        offset = self.plotItems[ROW_SPEED].vb.viewRange()[1][1] * 0.06
        self.warningMarks.setData([(drop["startKm"] + drop["endKm"]) / 2.0 for drop in drops],
                                  [max(offset, drop["toKmh"] * limitFactor - offset) for drop in drops])

    # Steps of 40 km/h as on the timetable sheets, half of them when the range is small
    def applySpeedTicks(self, topSpeed):
        step = 40.0 if self.useKmh else 10.0
        if topSpeed <= 2 * step:
            step /= 2
        self.plotItems[ROW_SPEED].getAxis("left").setTickSpacing(levels=[(step, 0)])

    def applySpeedRange(self):
        peak = self.valueRange(ROW_SPEED)[1] or (100.0 if self.useKmh else 30.0)
        self.plotItems[ROW_SPEED].vb.setYRange(0.0, peak * SPEED_RANGE_HEADROOM, padding=0)
        self.applySpeedTicks(peak)

    def updateForces(self, dataStorage):
        self.clearRow(ROW_FORCES)
        for vehicleIndex in range(dataStorage.get("num_vehicles", 1) or 1):
            stationsM = dataStorage.get(f"kinematicsStationM_{vehicleIndex}")
            for seriesPrefix, storageKey, styleKey in FORCE_SERIES:
                forces = dataStorage.get(f"{storageKey}_{vehicleIndex}")
                if not (hasValues(stationsM) and hasValues(forces)):
                    continue
                self.drawSeries(ROW_FORCES, f"{seriesPrefix}{vehicleIndex}",
                                np.asarray(stationsM, dtype=float) / 1000.0, forces,
                                self.lan.get(seriesPrefix, seriesPrefix),
                                styleKey=f"{styleKey}{vehicleIndex % plot_widgets.VEHICLE_FORM_COUNT}")
        self.applyForceRange()

    def applyForceRange(self):
        low, high = self.valueRange(ROW_FORCES)
        if high <= low:
            high = 1.0
        self.plotItems[ROW_FORCES].vb.setYRange(low * FORCE_RANGE_HEADROOM, high * FORCE_RANGE_HEADROOM, padding=0)

    # Replace the lateral slew profile from the LandXML dictionary
    def updateSlewData(self, lxml, dMaxM=None):
        self.clearSlewGuides()
        self.clearRow(ROW_SLEW)
        self.slewStationKm = np.array([], dtype=float)
        self.slewOffsetMm = np.array([], dtype=float)
        if not lxml:
            return

        stations = lxml.get(SLEW_STATION_KEY)
        offsets = lxml.get(SLEW_OFFSET_KEY)
        if not (hasValues(stations) and hasValues(offsets)):
            return

        self.slewStationKm = np.asarray(stations, dtype=float)
        self.slewOffsetMm = np.asarray(offsets, dtype=float)
        self.slewThresholdM = dMaxM

        # Splitting on sign keeps the inward and outward halves individually coloured
        inwardValues = self.slewSideValues(isInward=True)
        outwardValues = self.slewSideValues(isInward=False)

        self.drawSeries(ROW_SLEW, "slewPositive", self.slewStationKm, inwardValues,
                           self.lan.get("slewInward", "Inward slew"))
        self.drawSeries(ROW_SLEW, "slewNegative", self.slewStationKm, outwardValues,
                           self.lan.get("slewOutward", "Outward slew"))

        self.buildSlewGuides(dMaxM)
        self.applySlewRange(dMaxM)

    # Offsets of one side of the slew profile. Each side is masked to its own sign, so a
    # profile crossing zero between two samples used to leave a gap in both halves. Extending
    # each side by a single sample across the crossing closes the line without moving a value.
    def slewSideValues(self, isInward):
        onSide = self.slewOffsetMm >= 0.0 if isInward else self.slewOffsetMm <= 0.0
        keep = onSide.copy()
        if keep.size > 1:
            keep[:-1] |= onSide[1:]
            keep[1:] |= onSide[:-1]
        return np.where(keep, self.slewOffsetMm, np.nan)

    # Zero line plus the two configured d_max envelope lines
    def buildSlewGuides(self, dMaxM):
        self.slewGuides.append(self.buildMarker(self.plotSlew, 0.0, 0, "lineStrong", "", "ink",
                                                penStyle=Qt.PenStyle.SolidLine))
        if not dMaxM:
            return

        thresholdMm = float(dMaxM) * 1000.0
        label = self.lan.get("slewThresholdLabel", "d_max")
        for position in (thresholdMm, -thresholdMm):
            self.slewGuides.append(
                self.buildMarker(self.plotSlew, position, 0, "ink", label, "ink",
                                 penStyle=Qt.PenStyle.SolidLine))

    # Drop the guide lines so a redraw never stacks them
    def clearSlewGuides(self):
        for guide in self.slewGuides:
            self.plotSlew.removeItem(guide)
            self.forgetMarker(guide)
        self.slewGuides = []

    # Symmetric range around zero so the sign of the slew stays readable at a glance
    def applySlewRange(self, dMaxM=None):
        # A view reset calls this with no argument, the stored envelope keeps the guides in frame
        dMaxM = self.slewThresholdM if dMaxM is None else dMaxM
        peak = SLEW_MIN_RANGE_MM
        if self.slewOffsetMm.size:
            finiteValues = self.slewOffsetMm[np.isfinite(self.slewOffsetMm)]
            if finiteValues.size:
                peak = max(peak, float(np.max(np.abs(finiteValues))))
        if dMaxM:
            peak = max(peak, float(dMaxM) * 1000.0)

        peak *= SLEW_RANGE_HEADROOM
        self.plotSlew.vb.setYRange(-peak, peak, padding=0)

    # Drop the slew curve entirely, used when an optimization is reverted
    def clearSlewPlot(self):
        self.clearSlewGuides()
        self.clearRow(ROW_SLEW)
        self.slewStationKm = np.array([], dtype=float)
        self.slewOffsetMm = np.array([], dtype=float)

    # Remove every curve, used by the clean actions
    def clearAll(self):
        for rowKey in PLOT_ROWS:
            self.clearRow(rowKey)
        self.clearSlewPlot()
        self.buildRadiusLabels({})
        self.warningMarks.setData([], [])


# Forms of the sheet where they differ from the plain charts, registered beside the others
# so that a detached window draws the same lines
plot_widgets.SERIES_STYLES.update({
    "sheet:curvature": {"colour": "ink", "width": 1.25},
    "sheet:curvatureBaseline": {"colour": "inkSoft", "width": 1, "dash": 1},
    "sheet:cant": {"colour": "inkSoft", "width": 1, "dash": 2},
    "sheet:cantPossible": {"colour": "inkSoft", "width": 1.25},
    "sheet:cDef100": {"colour": "ink", "width": 1.5, "dash": 2},
    "sheet:cDef130": {"colour": "ink", "width": 1.5, "dash": 3},
    "sheet:cDef150": {"colour": "ink", "width": 1.5, "dash": 1},
    "sheet:cDefK": {"colour": "ink", "width": 1},
    "sheet:profile": {"colour": "ink", "width": 1.75},
    "sheet:activeLimit": {"colour": "ink", "width": 1.5},
})


def sheetStyleKey(seriesKey):
    sheetKey = f"sheet:{seriesKey}"
    return sheetKey if sheetKey in plot_widgets.SERIES_STYLES else seriesKey


# Name of a row with the unit of its scale
def rowTitle(lan, rowKey, speedUnit):
    title = lan.get(f"sheetRow{rowKey[0].upper()}{rowKey[1:]}", rowKey)
    units = {ROW_CANT: "mm", ROW_PROFILE: lan.get("sheetUnitProfile", "m a.s.l."),
             ROW_SPEED: speedUnit, ROW_FORCES: "kN", ROW_SLEW: "mm"}
    return f"{title} [{units[rowKey]}]" if rowKey in units else title


# Small sample of a line or of an area, drawn with the pen the row uses
class SampleLabel(QLabel):
    WIDTH, HEIGHT = 20, 10

    def __init__(self, parent=None):
        super().__init__(parent)
        self.seriesKey = None
        self.fillToken = None
        self.setFixedSize(self.WIDTH, self.HEIGHT)

    def setSeries(self, seriesKey, fillToken=None):
        self.seriesKey, self.fillToken = seriesKey, fillToken
        self.redraw()

    def redraw(self):
        if self.seriesKey is None:
            return
        ratio = self.devicePixelRatioF()
        pixmap = QPixmap(int(self.WIDTH * ratio), int(self.HEIGHT * ratio))
        pixmap.setDevicePixelRatio(ratio)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        pen = plot_widgets.penFor(self.seriesKey)
        pen.setCosmetic(False)
        painter.setPen(pen)
        if self.fillToken:
            painter.setBrush(QColor(design_look.currentTokens()[self.fillToken]))
            painter.drawRect(QRectF(1, 1, self.WIDTH - 3, self.HEIGHT - 2))
        else:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            painter.drawLine(QPointF(0, self.HEIGHT / 2), QPointF(self.WIDTH, self.HEIGHT / 2))
        painter.end()
        self.setPixmap(pixmap)


# One line of the heading column: sample, symbol, value and unit, or a plain note
class ReadoutLine(QWidget):
    def __init__(self, priority, parent=None):
        super().__init__(parent)
        # The line with the highest number leaves first when the row is low
        self.priority = priority
        self.isUsed = False
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        self.sample = SampleLabel()
        self.sample.hide()
        self.text = QLabel()
        self.text.setTextFormat(Qt.TextFormat.RichText)
        layout.addWidget(self.sample)
        layout.addWidget(self.text, 1)

    def setValue(self, symbol, value, unit="", seriesKey=None, fillToken=None, isOutdated=False):
        tokens = design_look.currentTokens()
        soft = f"color:{tokens['inkSoft']}"
        isWord = symbol == "km"
        symbolText = f"<span style='{soft}'>{symbol}</span>" if isWord else f"<i style='{soft}'>{symbol}</i>"
        weight = f"font-weight:400;{soft}" if isOutdated else "font-weight:600"
        self.text.setText(f"{symbolText} <span style='font-size:{tokens['size']['value']}px;{weight}'>{value}"
                          f"</span> <span style='{soft}'>{unit}</span>")
        self.sample.setVisible(seriesKey is not None)
        if seriesKey is not None:
            self.sample.setSeries(sheetStyleKey(seriesKey), fillToken)
        self.isUsed = True

    def setNote(self, noteText):
        tokens = design_look.currentTokens()
        self.sample.hide()
        self.text.setText(f"<span style='color:{tokens['inkSoft']};font-size:{tokens['size']['note']}px'>{noteText}</span>")
        self.isUsed = bool(noteText)


# Heading of one row, its lines give way one by one when the row gets lower
class RowHeading(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setProperty("sheetRow", True)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.lines = {}
        self.extra = None
        self.layout_ = QVBoxLayout(self)
        self.layout_.setContentsMargins(12, 4, 0, 2)
        self.layout_.setSpacing(1)
        self.title = QLabel()
        self.title.setProperty("sheetTitle", True)
        self.layout_.addWidget(self.title)
        self.layout_.addStretch(1)

    def line(self, lineKey, priority):
        if lineKey not in self.lines:
            readoutLine = ReadoutLine(priority)
            self.lines[lineKey] = readoutLine
            self.layout_.insertWidget(self.layout_.count() - (1 if self.extra is None else 2), readoutLine)
        return self.lines[lineKey]

    def setExtra(self, widget):
        self.extra = widget
        self.layout_.insertWidget(self.layout_.count() - 1, widget, 0, Qt.AlignmentFlag.AlignLeft)

    def hideLines(self, lineKeys):
        for lineKey in lineKeys:
            if lineKey in self.lines:
                self.lines[lineKey].isUsed = False

    # Keep the lines that fit into the height, the least important ones go first
    def fit(self):
        available = self.height() - self.title.sizeHint().height() - 6
        extraHeight = self.extra.sizeHint().height() + 1 if self.extra is not None else 0
        used = [readoutLine for readoutLine in self.lines.values() if readoutLine.isUsed]
        heights = {readoutLine: readoutLine.sizeHint().height() + 1 for readoutLine in used}
        kept, rest = [], available - extraHeight
        for readoutLine in sorted(used, key=lambda entry: entry.priority):
            if heights[readoutLine] <= rest:
                kept.append(readoutLine)
                rest -= heights[readoutLine]
        for readoutLine in self.lines.values():
            readoutLine.setVisible(readoutLine in kept)


# Chainage under the sheet with the stations as rings on its line
class ChainageAxis(QWidget):
    # Smallest distance of two numbers in pixels
    MIN_TICK_PX = 34

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(AXIS_ROW_HEIGHT)
        self.rangeKm = (0.0, 1.0)
        self.stations = []

    def setRange(self, startKm, endKm):
        self.rangeKm = (startKm, endKm)
        self.update()

    def setStations(self, stations):
        self.stations = list(stations or [])
        self.update()

    def tickStep(self):
        startKm, endKm = self.rangeKm
        smallest = (endKm - startKm) * self.MIN_TICK_PX / max(1, self.width() - SCALE_WIDTH)
        step = 10.0 ** np.floor(np.log10(max(smallest, 1e-6)))
        for factor in (1, 2, 5, 10):
            if step * factor >= smallest:
                return float(step * factor)
        return float(step * 10)

    def paintEvent(self, event):
        tokens = design_look.currentTokens()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        font = QFont(self.font())
        font.setPixelSize(NOTE_FONT_PX)
        painter.setFont(font)
        metrics = painter.fontMetrics()
        startKm, endKm = self.rangeKm
        width = self.width() - SCALE_WIDTH
        if endKm <= startKm or width <= 0:
            return

        def place(stationKm):
            return SCALE_WIDTH + (stationKm - startKm) / (endKm - startKm) * width

        painter.setPen(QPen(QColor(tokens["lineStrong"]), 1))
        painter.drawLine(QPointF(SCALE_WIDTH - 0.5, 0), QPointF(SCALE_WIDTH - 0.5, self.height()))
        painter.setPen(QPen(QColor(tokens["ink"]), 1))
        painter.drawLine(QPointF(SCALE_WIDTH, 5.5), QPointF(self.width(), 5.5))
        step = self.tickStep()
        decimals = max(0, int(-np.floor(np.log10(step) + 1e-9)))
        lastRight = SCALE_WIDTH - 40.0
        for tick in np.arange(np.ceil(startKm / step - 1e-9), np.floor(endKm / step + 1e-9) + 1) * step:
            x = place(tick)
            painter.drawLine(QPointF(x, 6), QPointF(x, 11))
            text = number_format.number(tick + 0.0, decimals)
            textWidth = metrics.horizontalAdvance(text)
            left = min(x - textWidth / 2.0, self.width() - textWidth - 1)
            if left > lastRight + 6:
                painter.drawText(QPointF(left, 25), text)
                lastRight = left + textWidth

        # The names of the end stations come first, the others fill what is left between them
        inView = [(place(km), name) for km, name in sorted(self.stations) if startKm <= km <= endKm]
        order = [0, len(inView) - 1] + list(range(1, len(inView) - 1)) if len(inView) > 1 else range(len(inView))
        taken = []
        painter.setPen(QColor(tokens["inkSoft"]))
        for index in order:
            x, name = inView[index]
            textWidth = metrics.horizontalAdvance(name)
            left = min(max(x - textWidth / 2.0, SCALE_WIDTH + 4), self.width() - textWidth - 2)
            if all(left + textWidth + 8 < low or left - 8 > high for low, high in taken):
                painter.drawText(QPointF(left, 43), name)
                taken.append((left, left + textWidth))
        painter.setPen(QPen(QColor(tokens["ink"]), 1.75))
        painter.setBrush(QColor(tokens["surface"]))
        for x, _ in inView:
            painter.drawEllipse(QPointF(x, 5.5), 4, 4)


class TrackSheetWidget(QWidget):
    # Emitted when the user switches a row on or off, or changes the grid
    rowsChanged = Signal()

    # Asked by the sheet without a line, handled by the main window
    loadRequested = Signal()
    openRequested = Signal()

    def __init__(self, mapWidget, lan, refreshCallback, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setProperty("panelBody", True)
        self.lan = lan
        self.mapWidget = mapWidget
        self.refreshCallback = refreshCallback
        self.dataStorage = {}
        self.epsgCode = ""
        self.rows = {rowKey: rowKey in DEFAULT_ROWS for rowKey in ROW_SHARES}
        self.isMapEnlarged = False
        self.isDirty = False
        self.isRefreshScheduled = False
        self.shownHeights = {}

        self.canvas = TrackSheetCanvas(lan)
        self.axis = ChainageAxis()
        self.canvas.chainageRangeChanged.connect(self.axis.setRange)
        self.canvas.cursorHeldChanged.connect(lambda isHeld: self.updateHoldHint())

        self.headingColumn = QWidget()
        self.headingColumn.setFixedWidth(NAME_WIDTH)
        self.headings = {}
        for rowKey in ROW_SHARES:
            heading = RowHeading(self.headingColumn if rowKey != ROW_MAP else self)
            heading.setFixedWidth(NAME_WIDTH)
            # The line under the map belongs to its whole row, not to the heading only
            heading.setProperty("sheetRow", rowKey != ROW_MAP)
            self.headings[rowKey] = heading

        # The layers and tools of the map open from its heading, not over the picture
        self.layersButton = QPushButton()
        self.layersButton.setProperty("compact", True)
        self.layersButton.clicked.connect(self.openMapControls)
        self.headings[ROW_MAP].setExtra(self.layersButton)
        self.mapWidget.controlsPanel.setParent(self, Qt.WindowType.Popup)
        self.mapWidget.controlsPanel.hide()

        self.mapFrame = QWidget()
        mapLayout = QHBoxLayout(self.mapFrame)
        mapLayout.setContentsMargins(0, 0, 0, 0)
        mapLayout.setSpacing(0)
        mapLayout.addWidget(self.headings[ROW_MAP], 0, Qt.AlignmentFlag.AlignTop)
        mapLayout.addSpacing(SCALE_WIDTH - 1)
        self.mapFrame.setProperty("sheetRow", True)
        mapLayout.addWidget(self.mapWidget, 1)

        plotFrame = QWidget()
        plotLayout = QHBoxLayout(plotFrame)
        plotLayout.setContentsMargins(0, 0, 0, 0)
        plotLayout.setSpacing(0)
        plotLayout.addWidget(self.headingColumn)
        plotLayout.addWidget(self.canvas, 1)

        self.axisHeading = QWidget()
        self.axisHeading.setFixedWidth(NAME_WIDTH)
        axisHeadingLayout = QVBoxLayout(self.axisHeading)
        axisHeadingLayout.setContentsMargins(12, 3, 2, 3)
        axisHeadingLayout.setSpacing(2)
        self.axisTitle = QLabel()
        self.axisTitle.setProperty("sheetTitle", True)
        axisHeadingLayout.addWidget(self.axisTitle)
        buttonRow = QHBoxLayout()
        buttonRow.setSpacing(4)
        self.zoomOutButton = self.squareButton("remove", lambda: self.canvas.zoomChainage(1.0 / ZOOM_FACTOR))
        self.zoomInButton = self.squareButton("append", lambda: self.canvas.zoomChainage(ZOOM_FACTOR))
        self.fitButton = self.squareButton("resetView", self.canvas.fitChainage)
        for button in (self.zoomOutButton, self.zoomInButton, self.fitButton):
            buttonRow.addWidget(button)
        buttonRow.addStretch(1)
        axisHeadingLayout.addLayout(buttonRow)

        axisFrame = QWidget()
        axisLayout = QHBoxLayout(axisFrame)
        axisLayout.setContentsMargins(0, 0, 0, 0)
        axisLayout.setSpacing(0)
        axisLayout.addWidget(self.axisHeading)
        axisLayout.addWidget(self.axis, 1)
        axisFrame.setFixedHeight(AXIS_ROW_HEIGHT)

        rootLayout = QVBoxLayout(self)
        rootLayout.setContentsMargins(0, 0, 0, 0)
        rootLayout.setSpacing(0)
        rootLayout.addWidget(self.mapFrame)
        rootLayout.addWidget(plotFrame, 1)
        rootLayout.addWidget(axisFrame)
        self.plotFrame, self.axisFrame = plotFrame, axisFrame

        # Without a line the scales would show numbers of nothing, so the way to a line stands there instead
        self.isCantOutdated = self.isRunOutdated = False
        self.isEmpty = False
        self.emptyState = messages.EmptyState(self)
        self.loadButton = self.emptyState.addButton(self.loadRequested.emit)
        self.openButton = self.emptyState.addButton(self.openRequested.emit)
        self.emptyState.hide()
        self.updateTexts(lan)

    def squareButton(self, iconName, handler):
        button = QToolButton()
        button.setProperty("square", True)
        button.iconName = iconName
        button.setIcon(icons.makeIcon(iconName))
        button.clicked.connect(lambda checked=False: handler())
        return button

    # ---- rows -----------------------------------------------------------------------------

    def setRowVisible(self, rowKey, isVisible):
        if self.rows.get(rowKey) == bool(isVisible):
            return
        self.rows[rowKey] = bool(isVisible)
        self.layoutRows()
        self.updateReadouts()
        self.rowsChanged.emit()

    def setMapEnlarged(self, isEnlarged):
        self.isMapEnlarged = bool(isEnlarged)
        if self.isMapEnlarged:
            self.setRowVisible(ROW_MAP, True)
        self.layoutRows()

    def setGridMode(self, gridMode):
        self.canvas.setGridMode(gridMode)
        self.rowsChanged.emit()

    # Share the height between the visible rows, none of them below the height it can be read at
    def layoutRows(self):
        available = self.height() - AXIS_ROW_HEIGHT
        shown = [rowKey for rowKey in ROW_SHARES if self.rows[rowKey]]
        if self.isMapEnlarged:
            shown = [ROW_MAP]
        heights = {}
        pending, rest = list(shown), max(0, available)
        while pending:
            shares = sum(ROW_SHARES[rowKey] for rowKey in pending)
            tooLow = [rowKey for rowKey in pending
                      if rest * ROW_SHARES[rowKey] / shares < ROW_MIN_HEIGHTS[rowKey]]
            if not tooLow or len(tooLow) == len(pending):
                for rowKey in pending:
                    heights[rowKey] = int(rest * ROW_SHARES[rowKey] / shares)
                break
            for rowKey in tooLow:
                heights[rowKey] = ROW_MIN_HEIGHTS[rowKey]
                rest -= heights[rowKey]
                pending.remove(rowKey)
        # Whole pixels leave a remainder, the last row takes it
        if heights:
            lastRow = shown[-1]
            heights[lastRow] = max(0, heights[lastRow] + available - sum(heights.values()))
        self.shownHeights = heights

        mapHeight = heights.get(ROW_MAP, 0)
        self.mapFrame.setVisible(bool(mapHeight))
        self.mapFrame.setFixedHeight(max(1, mapHeight))
        self.headings[ROW_MAP].setFixedHeight(max(1, mapHeight - 1))
        plotHeights = {rowKey: height for rowKey, height in heights.items() if rowKey != ROW_MAP}
        self.plotFrame.setVisible(bool(plotHeights) or not mapHeight)
        self.canvas.setRowHeights(plotHeights)
        top = 0
        for rowKey in PLOT_ROWS:
            heading = self.headings[rowKey]
            heading.setVisible(rowKey in plotHeights)
            if rowKey in plotHeights:
                heading.setFixedHeight(plotHeights[rowKey])
                heading.move(0, top)
                top += plotHeights[rowKey]
        for rowKey in shown:
            self.headings[rowKey].fit()
        self.placeEmptyState()

    def setEmpty(self, isEmpty):
        self.isEmpty = bool(isEmpty)
        self.placeEmptyState()

    # The message covers the charts and the scale of chainage, the map above keeps its tools
    def placeEmptyState(self):
        mapHeight = self.shownHeights.get(ROW_MAP, 0)
        hasCharts = self.height() - mapHeight > AXIS_ROW_HEIGHT
        self.emptyState.setVisible(self.isEmpty and hasCharts)
        if self.isEmpty and hasCharts:
            self.emptyState.setGeometry(NAME_WIDTH, mapHeight + 1, max(0, self.width() - NAME_WIDTH),
                                        self.height() - mapHeight - 1)
            self.emptyState.raise_()

    # Values of a design or a run from before the last change are grey at the cursor too
    def setOutdated(self, isCantOutdated, isRunOutdated):
        if (isCantOutdated, isRunOutdated) != (self.isCantOutdated, self.isRunOutdated):
            self.isCantOutdated, self.isRunOutdated = isCantOutdated, isRunOutdated
            self.updateReadouts()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.layoutRows()

    def openMapControls(self):
        panel = self.mapWidget.controlsPanel
        panel.adjustSize()
        panel.move(self.layersButton.mapToGlobal(self.layersButton.rect().bottomLeft()))
        panel.show()

    # ---- deferred drawing -----------------------------------------------------------------

    # Several requests of one action end in a single drawing, and a hidden sheet waits until it is seen
    def requestUpdate(self):
        self.isDirty = True
        if self.isVisible() and not self.isRefreshScheduled:
            self.isRefreshScheduled = True
            QTimer.singleShot(0, self.runScheduledRefresh)

    def runScheduledRefresh(self):
        self.isRefreshScheduled = False
        if self.isDirty and self.isVisible():
            self.isDirty = False
            self.refreshCallback()

    def showEvent(self, event):
        super().showEvent(event)
        self.layoutRows()
        if self.isDirty:
            self.requestUpdate()

    def updateData(self, dataStorage, visibility, activeProfileKey, envelopeM, stations, epsgCode):
        self.dataStorage = dataStorage or {}
        self.epsgCode = epsgCode
        self.canvas.updateData(self.dataStorage, visibility, activeProfileKey, envelopeM)
        self.setStations(stations)
        self.updateReadouts()

    def setStations(self, stations):
        self.canvas.setStations(stations)
        self.axis.setStations(stations)

    # ---- values at the cursor -------------------------------------------------------------

    def setCursorStation(self, stationKm):
        self.canvas.setCursorStation(stationKm)
        self.updateReadouts()

    # Value of a stored array at the cursor, None where it says nothing
    def valueAt(self, stations, values, stationKm):
        if stationKm is None or not (hasValues(stations) and hasValues(values)) or len(stations) != len(values):
            return None
        stations, values = np.asarray(stations, dtype=float), np.asarray(values, dtype=float)
        # A run against the chainage stores its samples from the highest one down
        if stations[0] > stations[-1]:
            stations, values = stations[::-1], values[::-1]
        value = float(np.interp(stationKm, stations, values, left=np.nan, right=np.nan))
        return value if np.isfinite(value) else None

    def text(self, value, decimals=0):
        return number_format.NO_VALUE_TEXT if value is None else number_format.number(value, decimals)

    def updateReadouts(self):
        km, lan, storage = self.canvas.cursorKm, self.lan, self.dataStorage
        lxml = storage.get("LandXML") or {}
        # Without a line the cursor stands nowhere, whatever chainage it was left at
        if not (hasValues(lxml.get("stationHorizontal")) or hasValues(storage.get("stationSpeedLimits"))):
            km = None
        speedUnit = self.canvas.speedUnitLabel()
        speedFactor = 1.0 if self.canvas.useKmh else 1.0 / 3.6

        mapHeading = self.headings[ROW_MAP]
        if self.canvas.useKmh:
            mapHeading.line("km", 0).setValue("km", number_format.NO_VALUE_TEXT if km is None
                                              else number_format.number(km, 3))
        else:
            mapHeading.line("km", 0).setValue("", self.text(None if km is None else km * 1000.0, 1), "m")
        elevation = self.valueAt(lxml.get("stationVertical"), lxml.get("elevation"), km)
        mapHeading.line("elevation", 1).setNote(
            "" if elevation is None else f"{number_format.number(elevation, 1)} {lan.get('sheetUnitElevation', 'm a.s.l.')}")
        mapHeading.line("system", 2).setNote(
            lan.get("sheetSystemJtsk", "S-JTSK") if self.epsgCode == "EPSG:5514" else self.epsgCode)

        info = track_elements.elementInfo(storage, track_elements.elementIndexAt(lxml, km), self.canvas.activeProfileKey)
        curvatureHeading = self.headings[ROW_CURVATURE]
        curvature = self.valueAt(lxml.get("stationHorizontal"), lxml.get("curvature"), km)
        isStraight = curvature is None or abs(curvature) < 1e-7
        curvatureHeading.line("radius", 0).setValue(
            "R", number_format.NO_VALUE_TEXT if curvature is None else "∞" if isStraight
            else number_format.number(abs(1.0 / curvature)), "m")
        curvatureHeading.line("kind", 1).setNote(elementCaption(lan, info) if info else "")

        limits = self.canvas.cantLimits(storage)
        cantHeading = self.headings[ROW_CANT]
        designed = lxml.get("cantPossible")
        hasDesign = hasValues(designed)
        cantStations = lxml.get("stationCantPossible") if hasDesign else lxml.get("stationCant")
        cantValues = designed if hasDesign else lxml.get("cant")
        cant = self.signedValueAt(lxml, cantStations, cantValues, km)
        cantHeading.line("cant", 0).setValue(lan.get("symbolCant", "D"), self.text(cant), "mm",
                                             "cantPossible" if hasDesign else "cant", "seriesArea",
                                             isOutdated=hasDesign and self.isCantOutdated)
        profileKey = self.canvas.activeProfileKey
        if profileKey != "TTP":
            deficiency = self.signedValueAt(lxml, lxml.get("stationCantPossible"), lxml.get(f"cDef{profileKey}"), km)
            cantHeading.line("deficiency", 1).setValue(
                lan.get("symbolDeficiency", "I"), self.text(deficiency), "mm", f"cDef{profileKey}",
                isOutdated=self.isCantOutdated)
        else:
            cantHeading.hideLines(["deficiency"])
        cantHeading.line("limits", 2).setNote(self.limitText(limits))

        profileHeading = self.headings[ROW_PROFILE]
        profileHeading.line("gradient", 0).setValue("s", self.text(self.gradientAt(lxml, km), 1), "‰")

        self.updateSpeedReadouts(km, info, speedFactor, speedUnit)

        forcesHeading = self.headings[ROW_FORCES]
        stationsKm = self.runStationsKm(0)
        for priority, (seriesPrefix, storageKey, styleKey) in enumerate(FORCE_SERIES):
            forcesHeading.line(seriesPrefix, priority).setValue(
                lan.get(f"symbol{seriesPrefix[0].upper()}{seriesPrefix[1:]}", "F"),
                self.text(self.valueAt(stationsKm, storage.get(f"{storageKey}_0"), km), 1), "kN", f"{styleKey}0")

        slew = self.valueAt(self.canvas.slewStationKm, self.canvas.slewOffsetMm, km)
        self.headings[ROW_SLEW].line("slew", 0).setValue(
            lan.get("slewShort", "dy"), number_format.NO_VALUE_TEXT if slew is None
            else number_format.number(slew, 1, True), "mm")
        for rowKey in self.shownHeights:
            self.headings[rowKey].fit()

    # Calculated speed of every vehicle, the permitted one and the time since the start
    def updateSpeedReadouts(self, km, info, speedFactor, speedUnit):
        lan, storage = self.lan, self.dataStorage
        heading = self.headings[ROW_SPEED]
        vehicleCount = storage.get("num_vehicles", 1) or 1
        heading.line("runNote", 4).setNote(lan.get("sheetSpeedRun", "Calculated"))
        for vehicleIndex in range(plot_widgets.VEHICLE_FORM_COUNT):
            lineKey = f"run{vehicleIndex}"
            if vehicleIndex >= vehicleCount:
                heading.hideLines([lineKey])
                continue
            speed = self.valueAt(self.runStationsKm(vehicleIndex), storage.get(f"kinematicsSpeedM_{vehicleIndex}"), km)
            symbol = "v" if vehicleCount == 1 else f"v<sub>{vehicleIndex + 1}</sub>"
            heading.line(lineKey, 0 if vehicleIndex == 0 else 6 + vehicleIndex).setValue(
                symbol, self.text(None if speed is None else speed * self.canvas.displaySpeedFactor(),
                                  0 if self.canvas.useKmh else 1), speedUnit, f"vehicleSpeed{vehicleIndex}",
                isOutdated=self.isRunOutdated)
        heading.line("limitNote", 3).setNote(lan.get("sheetSpeedPermitted", "Permitted"))
        limit = (track_elements.permittedSpeedAt(storage, self.canvas.activeProfileKey, km)
                 if km is not None else None)
        heading.line("limit", 1).setValue("V", self.text(None if limit is None else limit * speedFactor,
                                                         0 if self.canvas.useKmh else 1), speedUnit, "activeLimit",
                                          isOutdated=self.isCantOutdated)
        heading.line("timeNote", 5).setNote(lan.get("sheetTimeSinceStart", "Time since the start"))
        seconds = self.valueAt(self.runStationsKm(0), storage.get("kinematicsTimeS_0"), km)
        if seconds is None:
            heading.line("time", 2).setValue("t", number_format.NO_VALUE_TEXT, lan.get("unitMinS", "min:s"))
        else:
            withHours = number_format.needsHours([seconds])
            heading.line("time", 2).setValue("t", number_format.runningTime(seconds, withHours=withHours),
                                             number_format.runningTimeUnit(lan, withHours),
                                             isOutdated=self.isRunOutdated)

    def runStationsKm(self, vehicleIndex):
        stationsM = self.dataStorage.get(f"kinematicsStationM_{vehicleIndex}")
        return np.asarray(stationsM, dtype=float) / 1000.0 if hasValues(stationsM) else None

    def signedValueAt(self, lxml, stations, values, km):
        if not (hasValues(stations) and hasValues(values)) or len(stations) != len(values):
            return None
        return self.valueAt(stations, track_elements.towardsCurve(lxml, stations, values), km)

    # Gradient of the segment under the cursor in the direction of the chainage
    def gradientAt(self, lxml, km):
        stations, slopes = lxml.get("stationVertical"), lxml.get("slope")
        if km is None or not (hasValues(stations) and hasValues(slopes)):
            return None
        index = int(np.searchsorted(np.asarray(stations, dtype=float), km, side="right") - 1)
        return float(slopes[index]) if 0 <= index < len(slopes) and np.isfinite(slopes[index]) else None

    # The limits, and the scale when it is the fixed one or had to grow
    def limitText(self, limits):
        lan = self.lan
        cantLimit, deficiencyLimit = limits["D"], limits.get("I", limits["D"])
        if cantLimit == deficiencyLimit:
            limitPart = lan.get("sheetLimitOne", "limit {limit}").format(limit=number_format.number(cantLimit))
        else:
            # Two limits leave no room for the word that tells a fixed scale
            return lan.get("sheetLimitTwo", "limits {cant} and {deficiency}, 0–{top}").format(
                cant=number_format.number(cantLimit), deficiency=number_format.number(deficiencyLimit),
                top=number_format.number(self.canvas.cantScaleTop))
        scaleKey, scaleText = (("sheetScaleFixed", "fixed 0–{top}") if self.canvas.cantScaleTop == CANT_SCALE_MM
                               else ("sheetScaleGrown", "scale 0–{top}"))
        return f"{limitPart}, {lan.get(scaleKey, scaleText).format(top=number_format.number(self.canvas.cantScaleTop))}"

    # ---- texts and colours ----------------------------------------------------------------

    def updateHoldHint(self):
        key = "sheetCursorHeldTip" if self.canvas.isCursorHeld else "sheetCursorTip"
        self.canvas.setAccessibleDescription(self.lan.get(key, ""))

    def updateTexts(self, lan):
        self.lan = lan
        self.emptyState.setTexts(lan.get("sheetEmpty", "The project has no line yet"),
                                 lan.get("sheetEmptyText", "Load a LandXML file with the geometry, or open a saved project."))
        self.loadButton.setText(lan.get("loadLineButton", "Load LandXML…"))
        self.openButton.setText(lan.get("openProject", "Open project…"))
        self.canvas.updateLabels(lan)
        self.canvas.setAccessibleName(lan.get("viewSheet", "Sheet of the line"))
        self.updateHoldHint()
        for rowKey, heading in self.headings.items():
            heading.title.setText(rowTitle(lan, rowKey, self.canvas.speedUnitLabel()))
        self.axisTitle.setText(f'{lan.get("sheetChainage", "Chainage")} [km]')
        self.layersButton.setText(lan.get("sheetLayers", "Layers"))
        self.layersButton.setToolTip(lan.get("sheetLayersTip", "Base map, railways, colours and measuring"))
        for button, languageKey, fallback in ((self.zoomOutButton, "plotZoomOut", "Zoom out"),
                                              (self.zoomInButton, "plotZoomIn", "Zoom in"),
                                              (self.fitButton, "sheetWholeLine", "Whole line")):
            button.setToolTip(lan.get(languageKey, fallback))
            button.setAccessibleName(lan.get(languageKey, fallback))
        self.updateReadouts()

    def setUnitSystem(self, useKmh):
        self.canvas.setUnitSystem(useKmh)
        self.updateTexts(self.lan)

    def applyTheme(self, isDark, tokens=None):
        self.canvas.applyTheme(isDark, tokens)
        for button in (self.zoomOutButton, self.zoomInButton, self.fitButton):
            button.setIcon(icons.makeIcon(button.iconName))
        self.layersButton.setIcon(icons.makeIcon("layers"))
        self.axis.update()
        self.updateReadouts()


# Name of an element with its side, such as "right curve"
def elementCaption(lan, info):
    captions = {track_elements.TYPE_LINE: ("elemLine", "Straight"),
                track_elements.TYPE_SPIRAL: ("elemSpiral", "Transition curve"),
                track_elements.TYPE_CURVE: ("elemCurve", "Circular curve")}
    languageKey, fallback = captions.get(info["type"], (info["type"], info["type"]))
    if info["type"] == track_elements.TYPE_CURVE and info["isRight"] is not None:
        return lan.get("sheetCurveRight" if info["isRight"] else "sheetCurveLeft", lan.get(languageKey, fallback))
    return lan.get(languageKey, fallback)
