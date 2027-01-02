# Right column of the main window: the element at the cursor, what to check, and the summary of the run.
# Here is also the strip with the calculation, which opens under the sheet
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea,
                               QSizePolicy, QToolButton, QVBoxLayout, QWidget)

import icons
import messages
import number_format
import track_elements
from ui_kit import CollapsibleSection


# Heading of a column that is the title bar of its dock at the same time, so it can still be dragged out
class ColumnTitleBar(QWidget):
    def __init__(self, titleText="", parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setProperty("columnTitleBar", True)
        self.rowLayout = QHBoxLayout(self)
        self.rowLayout.setContentsMargins(14, 8, 10, 2)
        self.rowLayout.setSpacing(4)
        self.titleLabel = QLabel(titleText)
        self.titleLabel.setProperty("columnTitle", True)
        self.titleLabel.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.rowLayout.addWidget(self.titleLabel, 1)

    def setTitle(self, titleText):
        self.titleLabel.setText(titleText)
        self.titleLabel.setToolTip(titleText)

    def addButton(self, iconName, handler):
        button = QToolButton()
        button.setProperty("square", True)
        button.iconName = iconName
        button.setIcon(icons.makeIcon(iconName))
        button.clicked.connect(lambda checked=False: handler())
        self.rowLayout.addWidget(button)
        return button


# Rows of name, symbol, value and unit with a thin line under each
class PropertyTable(QWidget):
    # Symbols of the calculated values, only these can be out of date
    def __init__(self, calculatedSymbols=(), parent=None):
        super().__init__(parent)
        self.calculatedSymbols = calculatedSymbols
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setHorizontalSpacing(5)
        self.grid.setVerticalSpacing(0)
        self.grid.setColumnStretch(0, 1)
        self.rowLabels = []
        self.isOutdated = False

    # Numbers of an out of date result are grey and thinner, the message beside them says why
    def setOutdated(self, isOutdated):
        if self.isOutdated == isOutdated:
            return
        self.isOutdated = isOutdated
        for labels, _ in self.rowLabels:
            self.styleNumber(labels)

    def styleNumber(self, labels):
        label = labels[2]
        isOutdated = self.isOutdated and labels[1].text() in {f"<i>{symbol}</i>" for symbol in self.calculatedSymbols}
        if label.property("outdated") == isOutdated:
            return
        label.setProperty("outdated", isOutdated)
        label.style().unpolish(label)
        label.style().polish(label)

    def setRows(self, rows):
        while len(self.rowLabels) < len(rows):
            rowIndex = len(self.rowLabels) * 2
            labels = [QLabel() for _ in range(4)]
            for column, (label, role) in enumerate(zip(labels, ("name", "symbol", "number", "unit"))):
                label.setProperty("property", role)
                label.setTextFormat(Qt.TextFormat.RichText if role == "symbol" else Qt.TextFormat.PlainText)
                if role == "number":
                    label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.grid.addWidget(label, rowIndex, column)
            labels[0].setWordWrap(True)
            line = QFrame()
            line.setProperty("divider", True)
            line.setFixedHeight(1)
            self.grid.addWidget(line, rowIndex + 1, 0, 1, 4)
            self.rowLabels.append((labels, line))
        for rowIndex, (labels, line) in enumerate(self.rowLabels):
            isUsed = rowIndex < len(rows)
            for label in (*labels, line):
                label.setVisible(isUsed)
            if isUsed:
                name, symbol, value, unit = rows[rowIndex]
                # A name in place of a number is long, it must not push the units of the others out of the panel
                isName = symbol is None
                symbol = symbol or ""
                self.grid.addWidget(labels[2], rowIndex * 2, 1 if isName else 2, 1, 3 if isName else 1)
                labels[2].setWordWrap(isName)
                labels[1].setVisible(not isName)
                labels[3].setVisible(not isName)
                labels[0].setText(name)
                # The word km belongs to the number, every other symbol is a quantity
                labels[1].setText(symbol if symbol == "km" else f"<i>{symbol}</i>")
                labels[1].setAlignment(Qt.AlignmentFlag.AlignVCenter | (
                    Qt.AlignmentFlag.AlignRight if symbol == "km" else Qt.AlignmentFlag.AlignLeft))
                labels[2].setText(value)
                labels[3].setText(unit)
                self.styleNumber(labels)
                labels[2].setAccessibleName(f"{name} {value} {unit}")


# Message about a place on the line, with a button that goes there
class CheckMessage(messages.PanelMessage):
    goRequested = Signal(float)

    def __init__(self, parent=None):
        super().__init__(messages.KIND_WARNING, parent)
        self.targetKm = None
        self.goButton = self.button
        self.buttonClicked.connect(lambda: self.goRequested.emit(self.targetKm))

    def setMessage(self, titleText, messageText, targetKm=None, buttonText=""):
        self.targetKm = targetKm
        self.setTexts(titleText, messageText, buttonText if targetKm is not None else "")


def scrollable(content):
    scrollArea = QScrollArea()
    scrollArea.setWidgetResizable(True)
    scrollArea.setFrameShape(QFrame.Shape.NoFrame)
    scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    scrollArea.setWidget(content)
    scrollArea.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    return scrollArea


# Span such as "0 to 64" for a value that changes along the element, one number otherwise
def pairText(lan, pair):
    if pair is None:
        return number_format.NO_VALUE_TEXT
    first, last = (number_format.number(value) for value in pair)
    return first if first == last else lan.get("elementSpan", "{first} to {last}").format(first=first, last=last)


class ElementPanel(QWidget):
    # Emitted with the chainage the cursor should go to
    goRequested = Signal(float)

    # Emitted by the button beside a cant design that is out of date
    recalculateRequested = Signal()

    # Emitted when the strip with the calculation should open or close
    verifyToggled = Signal(bool)

    MAX_MESSAGES = 3

    def __init__(self, lan, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setProperty("panelBody", True)
        self.lan = lan
        self.info = None
        self.dataStorage = {}
        self.profileKey = "150"
        self.useKmh = True

        self.titleBar = ColumnTitleBar()
        self.previousButton = self.titleBar.addButton("left", lambda: self.step(-1))
        self.nextButton = self.titleBar.addButton("right", lambda: self.step(1))

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(14, 0, 14, 8)
        layout.setSpacing(8)
        self.emptyLabel = QLabel()
        self.emptyLabel.setWordWrap(True)
        self.emptyLabel.setProperty("soft", True)
        self.table = PropertyTable()
        self.verifyButton = QPushButton()
        self.verifyButton.setCheckable(True)
        self.verifyButton.setProperty("compact", True)
        self.verifyButton.toggled.connect(self.verifyToggled)
        self.outdatedMessage = messages.PanelMessage(messages.KIND_OUTDATED)
        self.outdatedMessage.buttonClicked.connect(self.recalculateRequested)
        self.outdatedMessage.hide()
        layout.addWidget(self.outdatedMessage)
        layout.addWidget(self.emptyLabel)
        layout.addWidget(self.table)
        layout.addWidget(self.verifyButton, 0, Qt.AlignmentFlag.AlignLeft)
        self.messages = [CheckMessage() for _ in range(self.MAX_MESSAGES)]
        for message in self.messages:
            message.goRequested.connect(self.goRequested)
            message.hide()
            layout.addWidget(message)
        self.moreLabel = QLabel()
        self.moreLabel.setProperty("role", "note")
        self.moreLabel.setWordWrap(True)
        self.moreLabel.hide()
        layout.addWidget(self.moreLabel)
        layout.addStretch(1)

        rootLayout = QVBoxLayout(self)
        rootLayout.setContentsMargins(0, 0, 0, 0)
        rootLayout.addWidget(scrollable(content))
        self.updateTexts(lan)

    # Go to the middle of the neighbouring element
    def step(self, direction):
        lxml = self.dataStorage.get("LandXML") or {}
        count = track_elements.elementCount(lxml)
        if not count:
            return
        index = 0 if self.info is None else self.info["index"] + direction
        target = track_elements.elementInfo(self.dataStorage, min(max(index, 0), count - 1), self.profileKey)
        self.goRequested.emit(target["middleKm"])

    def showElement(self, dataStorage, stationKm, profileKey, useKmh):
        self.dataStorage, self.profileKey, self.useKmh = dataStorage or {}, profileKey, useKmh
        lxml = self.dataStorage.get("LandXML") or {}
        self.info = track_elements.elementInfo(
            self.dataStorage, track_elements.elementIndexAt(lxml, stationKm), profileKey)
        self.refresh()

    def refresh(self):
        lan, info = self.lan, self.info
        hasLine = track_elements.elementCount(self.dataStorage.get("LandXML") or {}) > 0
        self.previousButton.setEnabled(hasLine and (info is None or info["index"] > 0))
        self.nextButton.setEnabled(hasLine and (info is None or info["index"] < info["count"] - 1))
        self.emptyLabel.setVisible(info is None)
        self.table.setVisible(info is not None)
        self.verifyButton.setVisible(info is not None)
        self.verifyButton.setEnabled(track_elements.verifyDeficiency(info) is not None)
        if info is None:
            self.titleBar.setTitle(lan.get("elementTitle", "Element"))
            self.emptyLabel.setText(lan.get("elementPick", "Point at the sheet to see an element.") if hasLine
                                    else lan.get("elementNoLine", "Load the geometry of a line first."))
            return

        self.titleBar.setTitle(lan.get("elementHeading", "Element {index} of {count}, {type}").format(
            index=info["index"] + 1, count=info["count"], type=lan.get(f"elementType{info['type']}", info["type"])))
        limitUnit = lan.get("elementLimitUnit", "of {limit} mm")
        speedFactor = 1.0 if self.useKmh else 1.0 / 3.6
        rows = [
            (lan.get("elementStart", "Start"), "km" if self.useKmh else "",
             number_format.number(info["startKm"], 3) if self.useKmh else number_format.number(info["startKm"] * 1000.0, 1), "" if self.useKmh else "m"),
            (lan.get("elementLength", "Length"), "L", number_format.number(info["lengthM"], 1), "m"),
            (lan.get("elementRadius", "Radius"), "R",
             number_format.number(info["radiusM"]) if info["radiusM"] else
             "∞" if info["type"] == track_elements.TYPE_LINE else number_format.NO_VALUE_TEXT, "m"),
            (lan.get("elementCant", "Cant"), lan.get("symbolCant", "D"), pairText(lan, info["cantMm"]),
             limitUnit.format(limit=number_format.number(info["maxCantMm"]))),
        ]
        if info["maxDeficiencyMm"] is not None:
            rows.append((lan.get("elementDeficiency", "Deficiency"), lan.get("symbolDeficiency", "I"),
                         pairText(lan, info["deficiencyMm"]),
                         limitUnit.format(limit=number_format.number(info["maxDeficiencyMm"]))))
        rows.append((lan.get("elementSpeed", "Permitted speed"), "V",
                     number_format.NO_VALUE_TEXT if info["speedKmh"] is None
                     else number_format.number(info["speedKmh"] * speedFactor, 0 if self.useKmh else 1),
                     lan.get("unitKmh", "km/h") if self.useKmh else lan.get("unitMs", "m/s")))
        self.table.setRows(rows)

    # The cant and the speed of the element belong to a design made before the last change
    def setOutdated(self, isOutdated, titleText="", messageText="", buttonText=""):
        self.outdatedMessage.setTexts(titleText, messageText, buttonText)
        self.outdatedMessage.setVisible(isOutdated)
        self.table.setOutdated(isOutdated)

    # Messages as (title, text, chainage or None, caption of the button)
    def setMessages(self, messages):
        for message, content in zip(self.messages, messages):
            message.setMessage(*content)
        for index, message in enumerate(self.messages):
            message.setVisible(index < len(messages))
        hiddenCount = len(messages) - self.MAX_MESSAGES
        self.moreLabel.setVisible(hiddenCount > 0)
        self.moreLabel.setText(self.lan.get("checkMore", "More places to check: {count}").format(count=hiddenCount))

    def updateTexts(self, lan):
        self.lan = lan
        self.table.calculatedSymbols = (lan.get("symbolCant", "D"), lan.get("symbolDeficiency", "I"), "V")
        self.verifyButton.setText(lan.get("elementVerify", "Verify the calculation"))
        for button, languageKey, fallback in ((self.previousButton, "elementPrevious", "Element before"),
                                              (self.nextButton, "elementNext", "Element after")):
            button.setToolTip(f"{lan.get(languageKey, fallback)}")
            button.setAccessibleName(lan.get(languageKey, fallback))
        self.refresh()

    def applyTheme(self):
        for button in (self.previousButton, self.nextButton):
            button.setIcon(icons.makeIcon(button.iconName))


# Summary of the run on top, everything else the statistics know one click below it
class RunPanel(QWidget):
    # Emitted by the button beside a run that is out of date
    recalculateRequested = Signal()

    def __init__(self, lan, statisticsWidget, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setProperty("panelBody", True)
        self.titleBar = ColumnTitleBar()
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(14, 0, 14, 8)
        layout.setSpacing(8)
        self.table = PropertyTable(("t", "v"))
        self.detailSection = CollapsibleSection()
        self.detailSection.setContentWidget(statisticsWidget)
        statisticsWidget.setMinimumHeight(560)
        self.outdatedMessage = messages.PanelMessage(messages.KIND_OUTDATED)
        self.outdatedMessage.buttonClicked.connect(self.recalculateRequested)
        self.outdatedMessage.hide()
        self.emptyLabel = QLabel()
        self.emptyLabel.setWordWrap(True)
        self.emptyLabel.setProperty("soft", True)
        self.emptyButton = QPushButton()
        self.emptyButton.setProperty("compact", True)
        self.emptyButton.clicked.connect(lambda checked=False: self.emptyAction.trigger())
        self.emptyAction = None
        layout.addWidget(self.outdatedMessage)
        layout.addWidget(self.emptyLabel)
        layout.addWidget(self.emptyButton, 0, Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self.table)
        layout.addWidget(self.detailSection)
        layout.addStretch(1)
        rootLayout = QVBoxLayout(self)
        rootLayout.setContentsMargins(0, 0, 0, 0)
        rootLayout.addWidget(scrollable(content))
        self.setEmpty("")
        self.updateTexts(lan)

    # Without a run there are no figures, so the panel says what to do first. An empty text shows the figures
    def setEmpty(self, messageText, action=None, buttonText=""):
        self.emptyAction = action
        self.emptyLabel.setText(messageText)
        self.emptyLabel.setVisible(bool(messageText))
        self.emptyButton.setText(buttonText)
        self.emptyButton.setVisible(action is not None)
        self.table.setVisible(not messageText)
        self.detailSection.setVisible(not messageText)

    def setOutdated(self, isOutdated, titleText="", messageText="", buttonText=""):
        self.outdatedMessage.setTexts(titleText, messageText, buttonText)
        self.outdatedMessage.setVisible(isOutdated)
        self.table.setOutdated(isOutdated)

    def updateTexts(self, lan):
        self.titleBar.setTitle(lan.get("runTitle", "Run"))
        self.detailSection.setTitle(lan.get("runDetails", "Statistics in detail"))


# The calculation of one element, formula first, then with numbers, then the rounding
class VerificationStrip(QFrame):
    closeRequested = Signal()

    def __init__(self, lan, parent=None):
        super().__init__(parent)
        self.setProperty("strip", True)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 10, 8)
        self.textLabel = QLabel()
        self.textLabel.setTextFormat(Qt.TextFormat.RichText)
        self.textLabel.setWordWrap(True)
        self.textLabel.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.textLabel, 1)
        self.closeButton = QToolButton()
        self.closeButton.setProperty("square", True)
        self.closeButton.clicked.connect(self.closeRequested)
        layout.addWidget(self.closeButton, 0, Qt.AlignmentFlag.AlignTop)
        self.updateTexts(lan)
        self.applyTheme()

    def showElement(self, info, standardName):
        lan = self.lan
        result = track_elements.verifyDeficiency(info)
        if result is None:
            self.textLabel.setText(lan.get("verifyNothing", "Choose a curve with a finished cant design."))
            return
        symbolD, symbolI = lan.get("symbolCant", "D"), lan.get("symbolDeficiency", "I")
        speed, radius = number_format.number(info["speedKmh"]), number_format.number(info["radiusM"], 1)
        factor = number_format.number(track_elements.CANT_EQUATION_FACTOR, 1)
        title = lan.get("verifyTitle", "Cant deficiency of element {index}").format(index=info["index"] + 1)
        formula = f"<i>{symbolI}</i> = {factor} · <i>V</i>² / <i>R</i> − <i>{symbolD}</i>"
        numbers = (f"<i>{symbolI}</i> = {factor} · {speed}² / {radius} − {number_format.number(info['cantMm'][0])}"
                   f" = {number_format.number(result, 2)} mm")
        rounded = lan.get("verifyRounded", "stored as {value} mm, limit {limit} mm").format(
            value=number_format.number(info["deficiencyMm"][0]), limit=number_format.number(info["maxDeficiencyMm"]))
        rule = lan.get("verifyRule", "Speed in km/h, radius in m, cant in mm. The speed is rounded down to the step "
                                     "of the design. Standard of the project: {standard}.").format(standard=standardName)
        self.textLabel.setText(f"<b>{title}</b><br>{formula}<br>{numbers}, <b>{rounded}</b><br>{rule}")

    def updateTexts(self, lan):
        self.lan = lan
        self.closeButton.setToolTip(lan.get("verifyClose", "Close the calculation"))
        self.closeButton.setAccessibleName(lan.get("verifyClose", "Close the calculation"))

    def applyTheme(self):
        self.closeButton.setIcon(icons.makeIcon("close"))
