# Messages in the form of the manual: what happened, where, and what to do next. Used only where the user
# has to know before going on, everything else belongs to the status bar
from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QDialog, QFrame, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton,
                               QSizePolicy, QVBoxLayout, QWidget)

import design_look
from ui_kit import WindowButton, WindowFooter

KIND_ERROR = "error"
KIND_WARNING = "warning"
KIND_NEWS = ""
KIND_OUTDATED = "outdated"

MESSAGE_WIDTH = 440
DETAILS_HEIGHT = 110

# Signs of the manual with the colour each of them has
SIGN_SIZE = 16
SIGN_COLOURS = {"done": "accent", "waiting": "lineStrong", "running": "accent",
                KIND_WARNING: "warning", KIND_ERROR: "error", KIND_OUTDATED: "ink"}


# Paint one of the signs of the manual, a state is never told by its colour alone
def drawSign(painter, signName, rect):
    colour = design_look.currentTokens()[SIGN_COLOURS[signName]]
    QSvgRenderer(design_look.iconMarkup(f"signs/{signName}", colour).encode("utf-8")).render(painter, rect)


def signIcon(signName):
    pixmap = QPixmap(SIGN_SIZE * 2, SIGN_SIZE * 2)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    drawSign(painter, signName, QRectF(pixmap.rect()))
    painter.end()
    return QIcon(pixmap)


class SignLabel(QWidget):
    def __init__(self, signName, parent=None):
        super().__init__(parent)
        self.signName = signName
        self.setFixedSize(SIGN_SIZE, SIGN_SIZE + 2)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        drawSign(painter, self.signName, QRectF(0, 2, SIGN_SIZE, SIGN_SIZE))


# Message that stands in a panel: a sign, what happened, and one button under it
class PanelMessage(QFrame):
    buttonClicked = Signal()

    def __init__(self, kind, parent=None):
        super().__init__(parent)
        self.setProperty("message", kind)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 10, 10)
        layout.setSpacing(8)
        layout.addWidget(SignLabel(kind), 0, Qt.AlignmentFlag.AlignTop)
        textLayout = QVBoxLayout()
        textLayout.setSpacing(2)
        self.titleLabel = QLabel()
        self.titleLabel.setProperty("messageTitle", True)
        self.titleLabel.setWordWrap(True)
        self.textLabel = QLabel()
        self.textLabel.setWordWrap(True)
        self.button = QPushButton()
        self.button.setProperty("compact", True)
        self.button.clicked.connect(lambda checked=False: self.buttonClicked.emit())
        textLayout.addWidget(self.titleLabel)
        textLayout.addWidget(self.textLabel)
        textLayout.addWidget(self.button, 0, Qt.AlignmentFlag.AlignLeft)
        layout.addLayout(textLayout, 1)

    def setTexts(self, titleText, messageText, buttonText=""):
        self.titleLabel.setText(titleText)
        self.textLabel.setText(messageText)
        self.textLabel.setVisible(bool(messageText))
        self.button.setText(buttonText)
        self.button.setVisible(bool(buttonText))


# Nothing is here yet: what to do first, and the buttons that do it
class EmptyState(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setProperty("panelBody", True)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 12, 24, 12)
        layout.setSpacing(8)
        layout.addStretch(1)
        self.titleLabel = QLabel()
        self.titleLabel.setProperty("messageTitle", True)
        self.textLabel = QLabel()
        self.textLabel.setProperty("soft", True)
        for label in (self.titleLabel, self.textLabel):
            label.setWordWrap(True)
            label.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter)
            layout.addWidget(label)
        self.buttonLayout = QHBoxLayout()
        self.buttonLayout.setSpacing(8)
        self.buttonLayout.addStretch(1)
        self.buttonLayout.addStretch(1)
        layout.addLayout(self.buttonLayout)
        layout.addStretch(1)

    def addButton(self, handler):
        button = QPushButton()
        button.clicked.connect(lambda checked=False: handler())
        self.buttonLayout.insertWidget(self.buttonLayout.count() - 1, button)
        return button

    def setTexts(self, titleText, messageText=""):
        self.titleLabel.setText(titleText)
        self.textLabel.setText(messageText)
        self.textLabel.setVisible(bool(messageText))


class MessageWindow(QDialog):
    def __init__(self, lan, kind, titleText, messageText="", details="", actions=(), parent=None):
        super().__init__(parent)
        self.chosenAction = None
        # The heading stands in the window itself, the bar above it only says whose window it is
        self.setWindowTitle("COYPU Speed")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 12)
        layout.setSpacing(10)

        bodyLayout = QHBoxLayout()
        bodyLayout.setSpacing(10)
        if kind:
            bodyLayout.addWidget(SignLabel(kind), 0, Qt.AlignmentFlag.AlignTop)
        textLayout = QVBoxLayout()
        textLayout.setSpacing(4)
        self.titleLabel = QLabel(titleText)
        self.titleLabel.setProperty("messageTitle", True)
        self.textLabel = QLabel(messageText)
        self.textLabel.setVisible(bool(messageText))
        for label in (self.titleLabel, self.textLabel):
            label.setTextFormat(Qt.TextFormat.PlainText)
            label.setWordWrap(True)
            label.setMinimumWidth(MESSAGE_WIDTH)
            label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
            textLayout.addWidget(label)
        self.textLabel.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        bodyLayout.addLayout(textLayout, 1)
        layout.addLayout(bodyLayout)

        self.detailsView = QPlainTextEdit(details)
        self.detailsView.setReadOnly(True)
        self.detailsView.setFixedHeight(DETAILS_HEIGHT)
        self.detailsView.setAccessibleName(lan.get("messageDetails", "Details"))
        self.detailsView.hide()
        layout.addWidget(self.detailsView)
        layout.addStretch(1)

        others = []
        if details:
            self.detailsButton = WindowButton(lan.get("messageDetails", "Details"))
            self.detailsButton.setCheckable(True)
            self.detailsButton.toggled.connect(self.showDetails)
            others.append(self.detailsButton)
        self.footer = WindowFooter(self, lan, others=others, cancelText=lan.get("dialogClose", "Close"))
        self.actionButtons = []
        for caption, action in actions:
            button = WindowButton(caption)
            button.clicked.connect(lambda checked=False, chosen=action: self.choose(chosen))
            self.footer.layout().insertWidget(self.footer.layout().count() - 1, button)
            self.actionButtons.append(button)
        layout.addWidget(self.footer)
        (self.actionButtons or [self.footer.cancelButton])[0].setFocus()

    def showDetails(self, isShown):
        self.detailsView.setVisible(isShown)
        self.adjustSize()

    def choose(self, action):
        self.chosenAction = action
        self.accept()


# Show a message and return the action of the button that was clicked, None when it was only closed
def tell(parent, lan, kind, titleText, messageText="", details="", actions=()):
    window = MessageWindow(lan or {}, kind, titleText, messageText, str(details), actions, parent)
    window.exec()
    chosenAction = window.chosenAction
    window.deleteLater()
    return chosenAction


# A command could not be finished. The reason from the program is kept for those who ask for it
def tellFailure(parent, lan, titleText, messageText="", details="", actions=()):
    return tell(parent, lan, KIND_ERROR, titleText, messageText, details, actions)


# A file could not be read, True when the user wants to choose another one
def tellUnreadableFile(parent, lan, filePath, details="", messageText=""):
    lan = lan or {}
    text = messageText or lan.get("fileUnreadableText", "Choose another file, or check it in the program that wrote it.")
    return bool(tellFailure(parent, lan, lan.get("fileUnreadable", "The file cannot be read"),
                            f"{filePath}\n{text}" if filePath else text, details,
                            ((lan.get("chooseAnotherFile", "Choose another file…"), True),)))


# A file could not be written, True when the user wants to save it somewhere else
def tellUnwritableFile(parent, lan, filePath, details=""):
    lan = lan or {}
    text = lan.get("fileUnwritableText", "Close the file in other programs, or save it somewhere else.")
    return bool(tellFailure(parent, lan, lan.get("fileUnwritable", "The file was not saved"), f"{filePath}\n{text}",
                            details, ((lan.get("saveElsewhere", "Save elsewhere…"), True),)))
