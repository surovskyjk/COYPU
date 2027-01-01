"""
Contrast guards for the dark theme. Every muted caption in the app is styled color: palette(mid),
so the palette must define it, and the KPI cards must stay readable on their own background.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QApplication

import theme_manager
import ui_kit

# WCAG puts readable body text at 4.5:1, muted secondary captions are held to a looser 3:1
MIN_CAPTION_CONTRAST = 3.0
MIN_BODY_CONTRAST = 4.5


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


# Relative luminance of a hex colour, per the WCAG definition
def relativeLuminance(hexColor):
    channels = []
    for offset in (1, 3, 5):
        value = int(hexColor[offset:offset + 2], 16) / 255.0
        channels.append(value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrastRatio(foregroundHex, backgroundHex):
    first = relativeLuminance(foregroundHex)
    second = relativeLuminance(backgroundHex)
    lighter, darker = max(first, second), min(first, second)
    return (lighter + 0.05) / (darker + 0.05)


@pytest.mark.parametrize("tokens", [theme_manager.LIGHT_TOKENS, theme_manager.DARK_TOKENS])
def testEveryThemeDefinesAMutedTextColour(tokens):
    assert "mutedText" in tokens


@pytest.mark.parametrize("tokens", [theme_manager.LIGHT_TOKENS, theme_manager.DARK_TOKENS])
def testCardTextIsReadableOnTheCardBackground(tokens):
    cardBackground = tokens["alternateBase"]
    assert contrastRatio(tokens["text"], cardBackground) >= MIN_BODY_CONTRAST
    assert contrastRatio(tokens["mutedText"], cardBackground) >= MIN_CAPTION_CONTRAST


@pytest.mark.parametrize("tokens", [theme_manager.LIGHT_TOKENS, theme_manager.DARK_TOKENS])
def testTableTextIsReadableOnTheTableBackground(tokens):
    assert contrastRatio(tokens["text"], tokens["base"]) >= MIN_BODY_CONTRAST
    assert contrastRatio(tokens["text"], tokens["window"]) >= MIN_BODY_CONTRAST


def testPaletteDefinesTheMutedRolesTheStylesheetsRelyOn(qtApplication):
    manager = theme_manager.ThemeManager()
    for mode, tokens in ((theme_manager.MODE_DARK, theme_manager.DARK_TOKENS),
                         (theme_manager.MODE_LIGHT, theme_manager.LIGHT_TOKENS)):
        manager.currentTokens = tokens
        palette = manager.buildPalette()
        for role in (QPalette.ColorRole.Mid, QPalette.ColorRole.Midlight,
                     QPalette.ColorRole.Dark, QPalette.ColorRole.PlaceholderText):
            assert palette.color(role).name() == tokens["mutedText"], f"{mode} {role}"


def testMetricCardStylesItsCaptionsExplicitly(qtApplication):
    card = ui_kit.MetricCard("caption")
    card.applyTheme(True, theme_manager.DARK_TOKENS)
    # Relying on the inherited palette is what made these captions vanish in dark mode
    assert theme_manager.DARK_TOKENS["mutedText"] in card.captionLabel.styleSheet()
    assert theme_manager.DARK_TOKENS["text"] in card.valueLabel.styleSheet()


def testMetricCardFallsBackToDarkTokensWithoutAThemeManager(qtApplication):
    card = ui_kit.MetricCard("caption")
    card.applyTheme(True)
    assert ui_kit.DARK_CARD_TOKENS["mutedText"] in card.captionLabel.styleSheet()


def testStyleSheetColoursTableCellsAndGroupBoxes(qtApplication):
    manager = theme_manager.ThemeManager()
    manager.currentTokens = theme_manager.DARK_TOKENS
    styleSheet = manager.buildStyleSheet()
    for selector in ("QTableWidget::item", "QTableView::item", "QGroupBox::title",
                     "QCheckBox", "QTextBrowser"):
        assert selector in styleSheet, f"missing rule for {selector}"
