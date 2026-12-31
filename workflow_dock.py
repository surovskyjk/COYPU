# Left column of the main window: the steps of the work with their results, and the rows of the sheet
from PySide6.QtCore import QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QAbstractButton, QButtonGroup, QCheckBox, QFrame, QHBoxLayout, QLabel,
                               QPushButton, QScrollArea, QSizePolicy, QToolButton, QVBoxLayout, QWidget)

import design_look
import icons
import track_sheet

# Steps from the file to the report, in the order of the work
STEP_GEOMETRY = "geometry"
STEP_STOPS = "stops"
STEP_VEHICLE = "vehicle"
STEP_CANT = "cant"
STEP_RUN = "run"
STEP_REPORT = "report"
STEP_KEYS = (STEP_GEOMETRY, STEP_STOPS, STEP_VEHICLE, STEP_CANT, STEP_RUN, STEP_REPORT)

# State of a step, named after the sign of the manual, with the colour that sign has
STATE_DONE = "done"
STATE_WAITING = "waiting"
STATE_WARNING = "warning"
STATE_COLOURS = {STATE_DONE: "accent", STATE_WAITING: "lineStrong", STATE_WARNING: "warning"}

STEP_HEIGHT = 46
STEP_HEIGHT_COMPACT = 41
COMPACT_BELOW_PX = 640
SIGN_SIZE = 16


# Paint one of the signs of the manual, a state is never told by its colour alone
def drawSign(painter, signName, rect):
    colour = design_look.currentTokens()[STATE_COLOURS[signName]]
    QSvgRenderer(design_look.iconMarkup(f"signs/{signName}", colour).encode("utf-8")).render(painter, rect)


class StepButton(QAbstractButton):
    def __init__(self, isLast, parent=None):
        super().__init__(parent)
        self.isLast = isLast
        self.state = STATE_WAITING
        self.resultText = ""
        self.isCurrent = False
        self.isCompact = False
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def sizeHint(self):
        return QSize(180, STEP_HEIGHT_COMPACT if self.isCompact else STEP_HEIGHT)

    def setCompact(self, isCompact):
        if self.isCompact != isCompact:
            self.isCompact = isCompact
            self.updateGeometry()

    def setStep(self, state, resultText, isCurrent):
        self.state, self.resultText, self.isCurrent = state, resultText, isCurrent
        self.setAccessibleDescription(resultText)
        self.setToolTip(resultText)
        self.update()

    def paintEvent(self, event):
        tokens = design_look.currentTokens()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        if self.isCurrent or self.underMouse():
            painter.fillRect(self.rect(), QColor(tokens["soft"] if self.isCurrent else tokens["hover"]))
        signRect = QRectF(14, 6, SIGN_SIZE, SIGN_SIZE)
        if not self.isLast:
            painter.setPen(QPen(QColor(tokens["lineStrong"]), 2))
            painter.drawLine(QPointF(22, signRect.bottom() + 3), QPointF(22, self.height() - 1))
        drawSign(painter, self.state, signRect)

        nameFont, noteFont = QFont(self.font()), QFont(self.font())
        nameFont.setPixelSize(tokens["size"]["text"])
        nameFont.setWeight(QFont.Weight.DemiBold if self.isCurrent else QFont.Weight.Normal)
        noteFont.setPixelSize(tokens["size"]["note"])
        left, width = 42, self.width() - 50
        painter.setFont(nameFont)
        painter.setPen(QColor(tokens["ink"]))
        painter.drawText(QRectF(left, 3, width, 20), Qt.AlignmentFlag.AlignVCenter, self.text())
        painter.setFont(noteFont)
        painter.setPen(QColor(tokens["inkSoft"]))
        painter.drawText(QRectF(left, 22, width, 17), Qt.AlignmentFlag.AlignVCenter,
                         painter.fontMetrics().elidedText(self.resultText, Qt.TextElideMode.ElideRight, int(width)))
        if self.hasFocus():
            painter.setPen(QPen(QColor(tokens["accent"]), 2))
            painter.drawRect(QRectF(self.rect()).adjusted(1, 1, -1, -1))


class WorkflowStepperWidget(QWidget):
    # Emitted with the key of the step the user clicked
    stepTriggered = Signal(str)

    def __init__(self, lan, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 4)
        layout.setSpacing(0)
        self.stepButtons = {}
        for stepKey in STEP_KEYS:
            button = StepButton(stepKey == STEP_KEYS[-1])
            # Every step stays enabled so any action can be retriggered at any time
            button.clicked.connect(lambda checked=False, key=stepKey: self.stepTriggered.emit(key))
            layout.addWidget(button)
            self.stepButtons[stepKey] = button
        self.updateTexts(lan)

    def setCompact(self, isCompact):
        for button in self.stepButtons.values():
            button.setCompact(isCompact)

    # Show the state and the result of every step, the furthest one reached is the current one
    def setSteps(self, steps):
        reached = [stepKey for stepKey in STEP_KEYS if steps[stepKey][0] != STATE_WAITING]
        # The vehicle is always set, so without a line the work still starts at the geometry
        hasLine = steps[STEP_GEOMETRY][0] != STATE_WAITING
        currentKey = reached[-1] if hasLine and reached else STEP_GEOMETRY
        for stepKey, button in self.stepButtons.items():
            button.setStep(*steps[stepKey], stepKey == currentKey)

    def updateTexts(self, lan):
        for stepKey, button in self.stepButtons.items():
            button.setText(lan.get(f"step{stepKey.capitalize()}", stepKey))


class SheetRowList(QWidget):
    rowToggled = Signal(str, bool)
    gridChanged = Signal(str)

    def __init__(self, lan, rowMenus, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 8, 8, 8)
        layout.setSpacing(1)
        self.titleLabel = QLabel()
        self.titleLabel.setProperty("columnTitle", True)
        layout.addWidget(self.titleLabel)

        self.boxes = {}
        self.moreButtons = {}
        self.rowHosts = {}
        for rowKey in track_sheet.ROW_SHARES:
            host = QWidget()
            hostLayout = QHBoxLayout(host)
            hostLayout.setContentsMargins(0, 0, 0, 0)
            hostLayout.setSpacing(2)
            box = QCheckBox()
            box.toggled.connect(lambda isChecked, key=rowKey: self.rowToggled.emit(key, isChecked))
            hostLayout.addWidget(box, 1)
            moreButton = QToolButton()
            moreButton.setProperty("more", True)
            moreButton.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
            if rowKey in rowMenus:
                moreButton.setMenu(rowMenus[rowKey])
                hostLayout.addWidget(moreButton)
            layout.addWidget(host)
            self.boxes[rowKey], self.moreButtons[rowKey], self.rowHosts[rowKey] = box, moreButton, host

        self.gridLabel = QLabel()
        self.gridLabel.setProperty("role", "note")
        layout.addSpacing(5)
        layout.addWidget(self.gridLabel)
        segments = QHBoxLayout()
        segments.setSpacing(0)
        self.gridGroup = QButtonGroup(self)
        self.gridButtons = {}
        for gridMode, segment in zip(track_sheet.GRID_MODES, ("first", "middle", "last")):
            button = QPushButton()
            button.setCheckable(True)
            button.setProperty("segment", segment)
            button.setProperty("compact", True)
            button.clicked.connect(lambda checked=False, mode=gridMode: self.gridChanged.emit(mode))
            self.gridGroup.addButton(button)
            self.gridButtons[gridMode] = button
            segments.addWidget(button)
        segments.addStretch(1)
        layout.addLayout(segments)
        layout.addStretch(1)
        self.updateTexts(lan)
        self.applyTheme()

    # Adopt the state of the sheet without sending it back
    def syncState(self, rows, gridMode, availableRows):
        for rowKey, box in self.boxes.items():
            box.blockSignals(True)
            box.setChecked(rows[rowKey])
            box.blockSignals(False)
            self.rowHosts[rowKey].setVisible(rowKey in availableRows)
        self.gridButtons[gridMode].setChecked(True)

    def applyTheme(self):
        for moreButton in self.moreButtons.values():
            moreButton.setIcon(icons.makeIcon("more"))

    def updateTexts(self, lan):
        self.titleLabel.setText(lan.get("sheetListTitle", "On the sheet"))
        self.gridLabel.setText(lan.get("sheetGrid", "Grid"))
        for rowKey, box in self.boxes.items():
            box.setText(lan.get(f"sheetRow{rowKey[0].upper()}{rowKey[1:]}", rowKey))
            self.moreButtons[rowKey].setToolTip(lan.get("sheetRowMore", "What the row shows"))
            self.moreButtons[rowKey].setAccessibleName(f'{box.text()}, {lan.get("sheetRowMore", "What the row shows")}')
        for gridMode, button in self.gridButtons.items():
            button.setText(lan.get(f"sheetGrid{gridMode.capitalize()}", gridMode))


class LeftColumnWidget(QWidget):
    def __init__(self, lan, rowMenus, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setProperty("panelBody", True)
        self.workflow = WorkflowStepperWidget(lan)
        self.rowList = SheetRowList(lan, rowMenus)
        content = QWidget()
        contentLayout = QVBoxLayout(content)
        contentLayout.setContentsMargins(0, 0, 0, 0)
        contentLayout.setSpacing(0)
        contentLayout.addWidget(self.workflow)
        divider = QFrame()
        divider.setProperty("divider", True)
        divider.setFixedHeight(1)
        contentLayout.addWidget(divider)
        contentLayout.addWidget(self.rowList, 1)
        scrollArea = QScrollArea()
        scrollArea.setWidgetResizable(True)
        scrollArea.setFrameShape(QFrame.Shape.NoFrame)
        scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scrollArea.setWidget(content)
        scrollArea.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        rootLayout = QVBoxLayout(self)
        rootLayout.setContentsMargins(0, 0, 0, 0)
        rootLayout.addWidget(scrollArea)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.workflow.setCompact(self.height() < COMPACT_BELOW_PX)

    def updateTexts(self, lan):
        self.workflow.updateTexts(lan)
        self.rowList.updateTexts(lan)
