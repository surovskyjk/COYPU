# Theme manager - OS theme detection, manual override and instant application
import sys

from pathlib import Path

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QGuiApplication, QPalette
from PySide6.QtWidgets import QApplication, QStyleFactory

import pyqtgraph as pg

import design_look
import icons
from coypu_ui import coypu_tokens

# Theme mode identifiers persisted in QSettings
MODE_AUTO = "auto"
MODE_LIGHT = "light"
MODE_DARK = "dark"

# Looks that refine the light mode. They are stored apart from the mode, so project files and
# presets keep the three mode values every released version understands
VARIANT_NONE = ""
VARIANTS = (VARIANT_NONE, design_look.THEME_PAPER, design_look.THEME_CONTRAST)

# Style the proxy wraps when the current one cannot be identified by name
DEFAULT_STYLE_KEY = "Fusion"


class ThemeManager(QObject):
    # Emitted after a theme switch so widgets can restyle themselves
    themeChanged = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        # The light theme is the default, the system is followed only when the user asks for it
        self.currentMode = MODE_LIGHT
        self.currentVariant = VARIANT_NONE
        self.currentAccent = design_look.DEFAULT_ACCENT
        self.currentSeriesPalette = design_look.DEFAULT_SERIES_PALETTE
        self.currentTokens = design_look.currentTokens()
        self.isDarkActive = False
        self.proxyStyle = None

        self.installProxyStyle()
        if QApplication.instance() is not None:
            design_look.installFont(QApplication.instance())

        # React to OS level colour scheme changes while running in auto mode
        styleHints = QGuiApplication.styleHints()
        if hasattr(styleHints, "colorSchemeChanged"):
            styleHints.colorSchemeChanged.connect(self.onSystemSchemeChanged)

    # Wrap the active style so the dock title bars get the generated glyphs
    def installProxyStyle(self):
        app = QApplication.instance()
        if app is None or self.proxyStyle is not None:
            return

        currentStyle = app.style()

        # Wrapping our own proxy again would make it delegate to itself
        if isinstance(currentStyle, icons.CoypuProxyStyle):
            self.proxyStyle = currentStyle
            return

        # The key overload gives the proxy a private base that setStyle cannot delete
        self.proxyStyle = icons.CoypuProxyStyle(self.resolveStyleKey(currentStyle))
        app.setStyle(self.proxyStyle)

    # Name of the style the proxy should wrap, falling back to a always present one
    def resolveStyleKey(self, currentStyle):
        availableKeys = {key.lower(): key for key in QStyleFactory.keys()}

        currentKey = currentStyle.objectName() if currentStyle is not None else ""
        return availableKeys.get(currentKey.lower(), DEFAULT_STYLE_KEY)

    # Return True when the operating system currently reports a dark scheme
    def detectSystemDark(self):
        # Qt does not clear a previous override synchronously, so ask the OS first
        registryValue = self.readWindowsAppsUseLightTheme()
        if registryValue is not None:
            return registryValue == 0

        styleHints = QGuiApplication.styleHints()
        if hasattr(styleHints, "colorScheme"):
            scheme = styleHints.colorScheme()
            if scheme == Qt.ColorScheme.Dark:
                return True
            if scheme == Qt.ColorScheme.Light:
                return False

        # Fallback for platforms that do not report a colour scheme
        palette = QGuiApplication.palette()
        return palette.color(QPalette.ColorRole.Window).lightness() < 128

    # Read the Windows personalisation flag, returns None on other platforms
    def readWindowsAppsUseLightTheme(self):
        if not sys.platform.startswith("win"):
            return None
        try:
            import winreg
            keyPath = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, keyPath) as registryKey:
                value, _ = winreg.QueryValueEx(registryKey, "AppsUseLightTheme")
                return int(value)
        except (OSError, ValueError):
            return None

    # Slot for the OS scheme signal, only relevant while the mode is auto
    def onSystemSchemeChanged(self, scheme=None):
        if self.currentMode == MODE_AUTO:
            self.applyTheme(MODE_AUTO)

    # Resolve the requested mode into an effective dark or light decision
    def resolveDark(self, mode):
        if mode == MODE_DARK:
            return True
        if mode == MODE_LIGHT:
            return False
        return self.detectSystemDark()

    # Theme of the manual that the mode and its variant stand for
    def resolveThemeName(self):
        if self.isDarkActive:
            return design_look.THEME_DARK
        if self.currentMode == MODE_LIGHT and self.currentVariant:
            return self.currentVariant
        return design_look.THEME_LIGHT

    # Change the accent and the chart colours, both are independent of the theme
    def applyColours(self, accent=None, seriesPalette=None):
        self.currentAccent = accent or self.currentAccent
        self.currentSeriesPalette = seriesPalette or self.currentSeriesPalette
        self.applyTheme(self.currentMode)

    # Apply a theme mode across the whole application and notify listeners. A caller that names
    # no variant, such as a project file, keeps the one the user has chosen
    def applyTheme(self, mode, variant=None):
        self.currentMode = mode
        if variant is not None:
            self.currentVariant = variant

        app = QApplication.instance()
        if app is None:
            return

        # Clear any previous override first so auto mode reads the real OS scheme
        styleHints = QGuiApplication.styleHints()
        if hasattr(styleHints, "setColorScheme"):
            if mode == MODE_AUTO:
                styleHints.setColorScheme(Qt.ColorScheme.Unknown)
            elif mode == MODE_DARK:
                styleHints.setColorScheme(Qt.ColorScheme.Dark)
            else:
                styleHints.setColorScheme(Qt.ColorScheme.Light)

        self.isDarkActive = self.resolveDark(mode)
        design_look.activeLook.apply(self.resolveThemeName(), self.currentAccent,
                                     self.currentSeriesPalette)
        self.currentTokens = design_look.currentTokens()

        # The dock buttons ask for their icons while the style sheet is applied, so the old ones go first
        icons.iconFactory.applyTheme()

        app.setPalette(coypu_tokens.palette(self.currentTokens))
        app.setStyleSheet(self.buildStyleSheet())
        self.applyPlotStyles()

        self.themeChanged.emit(mode)

    # Style sheet of the manual, followed by the few widgets only this application has
    def buildStyleSheet(self):
        tokens = self.currentTokens
        pictures = (Path(coypu_tokens.__file__).resolve().parent / "qt").as_posix()
        return coypu_tokens.style_sheet(tokens) + f"""
QDockWidget {{
    font-weight: 600;
}}
QDockWidget::title {{
    padding: 5px 24px 5px 8px;
}}
QTabBar::tab {{
    padding: 6px 12px 4px;
}}
QMenu::icon:checked {{
    background: {tokens['soft']};
    border: 1px solid {tokens['accent']};
    border-radius: {tokens['radius']['control']}px;
}}
QMainWindow::separator {{
    background: {tokens['lineStrong']};
    width: 1px;
    height: 1px;
}}
QMainWindow::separator:hover {{
    background: {tokens['accent']};
}}
#ribbonBar {{
    background: {tokens['surface']};
}}
#ribbonBar QTabBar::tab {{
    padding: 11px 11px 9px;
}}
#ribbonRow {{
    background: {tokens['sunken']};
    border-top: 1px solid {tokens['line']};
    border-bottom: 1px solid {tokens['lineStrong']};
}}
QFrame[ribbonSeparator="true"], QFrame[divider="true"] {{
    background: {tokens['line']};
    border: none;
}}
QLabel[appName="true"] {{
    font-size: 15px;
}}
QToolButton[ribbonCommand="true"] {{
    font-size: {tokens['size']['label']}px;
    padding: 4px 6px;
}}
QToolButton[ribbonCommand="true"][primary="true"]::menu-indicator {{
    image: url("{pictures}/down-dark.svg");
}}
QToolButton[ribbonCommand="true"]:focus {{
    padding: 3px 5px;
}}
QToolButton[ribbonCommand="true"][popupMode="2"] {{
    padding-right: 22px;
}}
QToolButton[ribbonCommand="true"][popupMode="2"]:focus {{
    padding-right: 21px;
}}
QToolButton[ribbonCommand="true"]::menu-indicator {{
    image: url("{pictures}/down-{'dark' if tokens['side'] == 'dark' else 'light'}.svg");
    subcontrol-origin: padding;
    subcontrol-position: bottom right;
    width: 14px;
    height: 14px;
    right: 8px;
    bottom: 10px;
}}
QToolButton[more="true"] {{
    padding: 2px 5px;
}}
QToolButton[more="true"]:focus {{
    padding: 1px 4px;
}}
QToolButton[more="true"]::menu-indicator {{
    image: none;
}}
QToolButton[square="true"] {{
    background: {tokens['surface']};
    border: 1px solid {tokens['lineStrong']};
    padding: 2px 3px;
}}
QToolButton[square="true"]:hover {{
    background: {tokens['hover']};
}}
QToolButton[square="true"]:disabled {{
    border-color: {tokens['line']};
}}
QToolButton[square="true"]:focus {{
    border: 2px solid {tokens['accent']};
    padding: 1px 2px;
}}
QAbstractItemView::indicator {{
    width: 16px;
    height: 16px;
    border: 1px solid {tokens['lineStrong']};
    border-radius: {tokens['radius']['control']}px;
    background: {tokens['surface']};
}}
QAbstractItemView::indicator:checked {{
    background: {tokens['fill']};
    border-color: {tokens['fill']};
    image: url("{pictures}/check.svg");
}}
QPushButton[compact="true"] {{
    padding: 3px 9px;
}}
QPushButton[compact="true"]:focus {{
    padding: 2px 8px;
}}
QPushButton[segment][compact="true"] {{
    padding: 3px 7px;
}}
QPushButton[segment][compact="true"]:focus {{
    padding: 2px 6px;
}}
QLabel[columnTitle="true"], QLabel[messageTitle="true"], QLabel[sheetTitle="true"] {{
    font-weight: 600;
}}
QLabel[sheetTitle="true"] {{
    font-size: {tokens['size']['label']}px;
}}
QWidget[panelBody="true"], QWidget[columnTitleBar="true"] {{
    background: {tokens['surface']};
}}
QWidget[sheetRow="true"] {{
    border: none;
    border-bottom: 1px solid {tokens['lineStrong']};
}}
QLabel[soft="true"], QLabel[property="symbol"], QLabel[property="unit"] {{
    color: {tokens['inkSoft']};
}}
QLabel[property="name"], QLabel[property="symbol"], QLabel[property="unit"] {{
    padding: 4px 0px;
}}
QLabel[property="unit"] {{
    font-size: {tokens['size']['note']}px;
}}
QLabel[property="number"] {{
    font-size: {tokens['size']['value']}px;
    font-weight: 600;
}}
QLabel[property="number"][outdated="true"] {{
    color: {tokens['inkSoft']};
    font-weight: 400;
}}
QFrame[message] QLabel {{
    background: transparent;
}}
QFrame[strip="true"] {{
    background: {tokens['sunken']};
    border: none;
    border-top: 1px solid {tokens['lineStrong']};
}}
QToolButton[header="true"] {{
    border: none;
    font-weight: 600;
    padding: 2px;
}}
QToolButton[header="true"]:checked {{
    background: transparent;
}}
QToolButton[header="true"]:focus {{
    border: 2px solid {tokens['accent']};
    padding: 0px;
}}
XmlCodeEditor, QPlainTextEdit[code="true"] {{
    font-family: Consolas, "DejaVu Sans Mono", monospace;
    font-size: {tokens['size']['note']}px;
    padding: 0px;
}}
MetricCard {{
    background: {tokens['sunken']};
    border: 1px solid {tokens['line']};
    border-radius: {tokens['radius']['panel']}px;
}}
FloatingCommandInput, #mapControlsPanel {{
    background: {tokens['surface']};
    border: 1px solid {tokens['lineStrong']};
    border-radius: {tokens['radius']['floating']}px;
}}
#mapControlsPanel QPushButton, #mapControlsPanel QComboBox {{
    font-size: {tokens['size']['label']}px;
    padding: 2px 8px;
}}
#mapControlsPanel QPushButton:focus, #mapControlsPanel QComboBox:focus {{
    padding: 1px 7px;
}}
QScrollArea, QScrollArea > QWidget > QWidget {{
    background: transparent;
}}
QTableView QLineEdit, QTableView QLineEdit:focus {{
    padding: 0px 6px;
}}
QHeaderView::section {{
    padding: 6px 4px;
}}
QDockWidget QComboBox, #ribbonBar QComboBox {{
    padding: 2px 8px;
}}
QDockWidget QComboBox:focus, #ribbonBar QComboBox:focus {{
    padding: 1px 7px;
}}
QStatusBar {{
    background: {tokens['sunken']};
    border-top: 1px solid {tokens['lineStrong']};
}}
QStatusBar::item {{
    border: none;
}}
QStatusBar QLabel {{
    padding: 0px 10px;
}}
QLabel[engineState="true"] {{
    color: {tokens['ink']};
    font-weight: 600;
}}
QStatusBar QLabel[warningCount="true"] {{
    color: {tokens['warning']};
}}
QLabel[errorState="true"] {{
    color: {tokens['error']};
}}
"""

    # Push the active colours into the pyqtgraph defaults
    def applyPlotStyles(self):
        tokens = self.currentTokens

        pg.setConfigOption("background", tokens["surface"])
        pg.setConfigOption("foreground", tokens["ink"])
