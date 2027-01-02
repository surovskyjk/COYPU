# Small shared widgets used by the vehicle catalog, purge dialog and statistics dock
from PySide6.QtCore import QRect, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QPushButton,
                               QScrollArea, QStackedWidget, QStyle, QStyledItemDelegate, QTableWidgetItem,
                               QToolButton, QVBoxLayout, QWidget)

import design_look

# Room a window leaves for its title bar and the edge of the screen
SCREEN_MARGIN = QSize(32, 64)

# Free space beside the text of a column heading
HEADING_PADDING_PX = 24

# List of the parts of a window on its left side
PAGE_LIST_WIDTH_PX = 250
PAGE_LIST_MARGIN_X_PX = 14
PAGE_LIST_MARGIN_Y_PX = 7
NOTE_ROLE = Qt.ItemDataRole.UserRole + 1


# English captions of the three stopping patterns, used when a locale lacks the entry
DEFAULT_PATTERN_CAPTIONS = {"Os": "Os (local)", "Sp": "Sp (semi-fast)", "Ex": "Ex (express)"}


# Caption of one stopping pattern from the translation, with the English text as fallback
def patternCaptionFor(lan, patternKey):
    return lan.get(f"stopPattern{patternKey}", DEFAULT_PATTERN_CAPTIONS.get(patternKey, patternKey))


# Plural neutral count text such as "stops: 6", so no language needs a plural form
def stopsCountText(lan, count):
    return lan.get("stopsCountLabel", "stops: {count}").format(count=count)


# Compact KPI tile showing a bold value, a muted caption and an optional sub caption
class MetricCard(QFrame):
    def __init__(self, captionText="", parent=None):
        super().__init__(parent)

        self.setFrameShape(QFrame.Shape.StyledPanel)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(2)

        self.captionLabel = QLabel(captionText)
        self.captionLabel.setProperty("role", "note")

        self.valueLabel = QLabel("-")
        self.valueLabel.setProperty("role", "value")
        self.valueLabel.setWordWrap(True)

        self.subLabel = QLabel("")
        self.subLabel.setProperty("role", "note")
        self.subLabel.setWordWrap(True)
        self.subLabel.setVisible(False)

        layout.addWidget(self.captionLabel)
        layout.addWidget(self.valueLabel)
        layout.addWidget(self.subLabel)

    # Replace the caption shown above the value
    def setCaption(self, captionText):
        self.captionLabel.setText(captionText)

    # Replace the bold value and the optional muted sub caption below it
    def setValue(self, valueText, subText=""):
        self.valueLabel.setText(valueText)
        self.subLabel.setText(subText)
        self.subLabel.setVisible(bool(subText))


# Checkable header that shows or hides a content widget built lazily on first expand
class CollapsibleSection(QWidget):
    expandedChanged = Signal(bool)

    def __init__(self, titleText="", parent=None, contentFactory=None, startExpanded=False):
        super().__init__(parent)

        self.contentFactory = contentFactory
        self.contentWidget = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        self.headerButton = QToolButton()
        self.headerButton.setText(titleText)
        self.headerButton.setCheckable(True)
        self.headerButton.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.headerButton.setArrowType(Qt.ArrowType.RightArrow)
        self.headerButton.setProperty("header", True)
        self.headerButton.toggled.connect(self.onToggled)

        self.contentHost = QWidget()
        self.contentHostLayout = QVBoxLayout(self.contentHost)
        self.contentHostLayout.setContentsMargins(4, 2, 4, 4)
        self.contentHost.setVisible(False)

        layout.addWidget(self.headerButton)
        layout.addWidget(self.contentHost)

        if startExpanded:
            self.headerButton.setChecked(True)

    # Replace the caption on the collapsible header
    def setTitle(self, titleText):
        self.headerButton.setText(titleText)

    # Embed a widget immediately instead of waiting for the first expand
    def setContentWidget(self, widget):
        self.contentWidget = widget
        self.contentHostLayout.addWidget(widget)

    # Build the content widget on demand and toggle its visibility
    def onToggled(self, isExpanded):
        self.headerButton.setArrowType(
            Qt.ArrowType.DownArrow if isExpanded else Qt.ArrowType.RightArrow)

        if isExpanded and self.contentWidget is None and self.contentFactory is not None:
            self.contentWidget = self.contentFactory()
            self.contentHostLayout.addWidget(self.contentWidget)

        self.contentHost.setVisible(isExpanded)
        self.expandedChanged.emit(isExpanded)

    # Programmatically expand or collapse the section
    def setExpanded(self, isExpanded):
        self.headerButton.setChecked(bool(isExpanded))

    def isExpanded(self):
        return self.headerButton.isChecked()


# Button of a window that Enter presses only while it has the focus itself
class WindowButton(QPushButton):
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setAutoDefault(False)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.click()
            return
        super().keyPressEvent(event)


# Bottom row of a window: other commands on the left, then the main button and the one that changes nothing.
# QDialogButtonBox is not used, it orders and names the buttons by the operating system.
class WindowFooter(QWidget):
    def __init__(self, window, lan, mainText="", onMain=None, others=(), cancelText="", onCancel=None,
                 isLoss=False, isEnterMain=False):
        super().__init__(window)
        self.isLoss = isLoss
        self.isEnterMain = isEnterMain
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(8)
        for button in others:
            layout.addWidget(button)
        layout.addStretch(1)

        self.mainButton = None
        if mainText:
            self.mainButton = WindowButton(mainText)
            # Deleting is never the button that stands out
            self.mainButton.setProperty("primary", not isLoss)
            self.mainButton.clicked.connect(lambda checked=False: onMain())
            layout.addWidget(self.mainButton)
        self.cancelButton = WindowButton(cancelText or lan.get("windowCancel", "Cancel"))
        self.cancelButton.clicked.connect(lambda checked=False: (onCancel or window.reject)())
        layout.addWidget(self.cancelButton)

    # The window fits the screen, and Enter in a field only confirms the value of the field
    def showEvent(self, event):
        super().showEvent(event)
        window = self.window()
        for button in window.findChildren(QPushButton):
            button.setAutoDefault(False)
            button.setDefault(False)
        if self.isEnterMain and self.mainButton is not None:
            self.mainButton.setDefault(True)
        if self.isLoss:
            self.cancelButton.setFocus()
        available = window.screen().availableGeometry().size() - SCREEN_MARGIN
        # A size set for short texts must not squeeze the longer ones of another language
        needed = window.minimumSize().expandedTo(window.minimumSizeHint()).boundedTo(available)
        window.setMinimumSize(needed)
        window.resize(window.size().expandedTo(needed).boundedTo(available))


# Page that scrolls when the window is lower or narrower than its content, returns the layout to fill
def scrolledPage(outerLayout):
    page = QWidget()
    layout = QVBoxLayout(page)
    layout.setContentsMargins(0, 0, 8, 0)
    scrollArea = QScrollArea()
    scrollArea.setWidgetResizable(True)
    scrollArea.setFrameShape(QFrame.Shape.NoFrame)
    scrollArea.setWidget(page)
    outerLayout.addWidget(scrollArea, 1)
    return layout


# Row of buttons under a table or a list, as wide as their texts
def buttonRow(*buttons):
    layout = QHBoxLayout()
    for button in buttons:
        layout.addWidget(button)
    layout.addStretch(1)
    return layout


# Table cell with a number, its digits stand under each other
def numberItem(text):
    item = QTableWidgetItem(text)
    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    return item


# Headings of number columns stand over the digits, and no heading of the table is cut
def fitHeadings(table, numberColumns=()):
    header = table.horizontalHeader()
    table.ensurePolished()
    font = header.font()
    font.setBold(True)
    metrics = QFontMetrics(font)
    for column in numberColumns:
        table.horizontalHeaderItem(column).setTextAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    widest = max(metrics.horizontalAdvance(table.horizontalHeaderItem(column).text())
                 for column in range(table.columnCount()))
    header.setMinimumSectionSize(widest + HEADING_PADDING_PX)


# No cell of the columns is cut, and a heading in more lines is cut in no word. A narrow table scrolls sideways
def fitColumns(table, columns):
    header = table.horizontalHeader()
    table.ensurePolished()
    font = header.font()
    font.setBold(True)
    metrics = QFontMetrics(font)
    texts = [table.item(row, column).text() for row in range(table.rowCount()) for column in columns
             if table.item(row, column) is not None]
    for column in range(table.columnCount()):
        if table.horizontalHeaderItem(column) is not None:
            texts += table.horizontalHeaderItem(column).text().replace("\u00ad", "- ").split()
    header.setMinimumSectionSize(
        max((metrics.horizontalAdvance(text) for text in texts), default=0) + HEADING_PADDING_PX)


# The table is as tall as its rows, so a long window scrolls in one place only
def showAllRows(table):
    table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    header = table.horizontalHeader()
    rows = sum(table.rowHeight(row) for row in range(table.rowCount()))
    table.setFixedHeight(header.sizeHint().height() + rows + 2 * table.frameWidth())
    table.setMinimumWidth(header.minimumSectionSize() * table.columnCount()
                          + table.verticalHeader().sizeHint().width() + 2 * table.frameWidth())


# Draws a name and a soft note under it, and a caption of a group as the note alone
class PageItemDelegate(QStyledItemDelegate):
    # Name and note, each as (text, font, whether it is soft)
    def linesOf(self, option, index):
        nameFont = QFont(option.font)
        noteFont = QFont(option.font)
        noteFont.setPixelSize(design_look.currentTokens()["size"]["note"])
        isGroup = not index.flags() & Qt.ItemFlag.ItemIsSelectable
        nameFont.setPixelSize(design_look.currentTokens()["size"]["text"])
        nameFont.setBold(bool(option.state & QStyle.StateFlag.State_Selected))
        lines = [(index.data(), noteFont if isGroup else nameFont, isGroup)]
        if index.data(NOTE_ROLE):
            lines.append((index.data(NOTE_ROLE), noteFont, True))
        return lines

    def heightOf(self, text, font, width):
        return QFontMetrics(font).boundingRect(QRect(0, 0, width, 1000), Qt.TextFlag.TextWordWrap, text).height()

    def sizeHint(self, option, index):
        width = PAGE_LIST_WIDTH_PX - 2 * PAGE_LIST_MARGIN_X_PX
        # Measured as if selected, so the list does not move when another item is chosen
        option.state |= QStyle.StateFlag.State_Selected
        height = sum(self.heightOf(text, font, width) for text, font, _ in self.linesOf(option, index))
        return QSize(PAGE_LIST_WIDTH_PX, height + 2 * PAGE_LIST_MARGIN_Y_PX)

    def paint(self, painter, option, index):
        tokens = design_look.currentTokens()
        painter.save()
        if option.state & QStyle.StateFlag.State_Selected:
            painter.fillRect(option.rect, QColor(tokens["soft"]))
            if option.state & QStyle.StateFlag.State_HasFocus:
                painter.setPen(QColor(tokens["accent"]))
                painter.drawRect(option.rect.adjusted(1, 1, -2, -2))
        elif option.state & QStyle.StateFlag.State_MouseOver and index.flags() & Qt.ItemFlag.ItemIsSelectable:
            painter.fillRect(option.rect, QColor(tokens["hover"]))
        area = option.rect.adjusted(PAGE_LIST_MARGIN_X_PX, PAGE_LIST_MARGIN_Y_PX, -PAGE_LIST_MARGIN_X_PX, 0)
        for text, font, isSoft in self.linesOf(option, index):
            painter.setFont(font)
            painter.setPen(QColor(tokens["inkSoft" if isSoft else "ink"]))
            height = self.heightOf(text, font, area.width())
            painter.drawText(QRect(area.left(), area.top(), area.width(), height), Qt.TextFlag.TextWordWrap, text)
            area.setTop(area.top() + height)
        painter.restore()


# List of names with notes under them, for the left side of a window
class NoteList(QListWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setItemDelegate(PageItemDelegate(self))

    def addEntry(self, name, note="", value=None):
        item = QListWidgetItem(name, self)
        item.setData(Qt.ItemDataRole.UserRole, value)
        self.setNote(item, note)
        return item

    def addGroup(self, caption):
        item = QListWidgetItem(caption, self)
        item.setFlags(Qt.ItemFlag.NoItemFlags)

    def setNote(self, item, note):
        item.setData(NOTE_ROLE, note)
        item.setData(Qt.ItemDataRole.AccessibleTextRole, ", ".join(text for text in (item.text(), note) if text))


# Parts of a window in a list on the left, the chosen part on the right
class PageList(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        self.names = NoteList()
        self.names.setFixedWidth(PAGE_LIST_WIDTH_PX)
        self.pages = QStackedWidget()
        layout.addWidget(self.names)
        # A window can add something under the pages that stays visible for all of them
        self.rightLayout = QVBoxLayout()
        self.rightLayout.addWidget(self.pages, 1)
        layout.addLayout(self.rightLayout, 1)
        self.names.currentItemChanged.connect(self.onItemChanged)

    # New part with its heading, returns the layout of its page and its item in the list
    def addPage(self, name, note="", explanation=""):
        host = QWidget()
        hostLayout = QVBoxLayout(host)
        hostLayout.setContentsMargins(0, 0, 0, 0)
        heading = QLabel(name)
        heading.setProperty("role", "title")
        heading.setWordWrap(True)
        hostLayout.addWidget(heading)
        if explanation:
            explanationLabel = QLabel(explanation)
            explanationLabel.setProperty("role", "note")
            explanationLabel.setWordWrap(True)
            hostLayout.addWidget(explanationLabel)
        pageLayout = scrolledPage(hostLayout)
        item = self.names.addEntry(name, note, self.pages.addWidget(host))
        if self.names.currentItem() is None:
            self.names.setCurrentItem(item)
        return pageLayout, item

    def onItemChanged(self, current, _previous):
        if current is not None and current.data(Qt.ItemDataRole.UserRole) is not None:
            self.pages.setCurrentIndex(current.data(Qt.ItemDataRole.UserRole))
