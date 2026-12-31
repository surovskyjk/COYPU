# Small shared widgets used by the vehicle catalog, purge dialog and statistics dock
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QLabel, QToolButton, QVBoxLayout, QWidget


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
