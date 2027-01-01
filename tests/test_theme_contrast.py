"""
Contrast guards for every look: text, muted captions and KPI cards must stay readable on the
grounds they stand on, and the palette must carry the same colours for what Qt draws itself.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QApplication

import design_look
import theme_manager
import ui_kit
from coypu_ui import coypu_tokens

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


@pytest.fixture(params=design_look.THEMES)
def tokens(request):
    return coypu_tokens.tokens(request.param)


def testTextIsReadableOnEveryGround(tokens):
    for ground in ("ground", "surface", "sunken", "hover", "soft"):
        assert contrastRatio(tokens["ink"], tokens[ground]) >= MIN_BODY_CONTRAST, ground


def testMutedCaptionsAreReadableWhereTheyStand(tokens):
    for ground in ("ground", "surface", "sunken"):
        assert contrastRatio(tokens["inkSoft"], tokens[ground]) >= MIN_CAPTION_CONTRAST, ground


def testPaletteCarriesTheTextColoursOfTheLook(qtApplication, tokens):
    palette = coypu_tokens.palette(tokens)
    for role, ground in ((QPalette.ColorRole.WindowText, QPalette.ColorRole.Window),
                         (QPalette.ColorRole.Text, QPalette.ColorRole.Base),
                         (QPalette.ColorRole.ButtonText, QPalette.ColorRole.Button)):
        assert contrastRatio(palette.color(role).name(), palette.color(ground).name()) >= MIN_BODY_CONTRAST
    placeholder = palette.color(QPalette.ColorRole.PlaceholderText).name()
    assert contrastRatio(placeholder, palette.color(QPalette.ColorRole.Base).name()) >= MIN_CAPTION_CONTRAST


# Relying on the inherited palette is what once made these captions vanish in dark mode
def testMetricCardIsReadableInTheDarkLook(qtApplication):
    manager = theme_manager.ThemeManager()
    card = ui_kit.MetricCard("caption")
    try:
        manager.applyTheme(theme_manager.MODE_DARK)
        tokens = design_look.currentTokens()
        assert tokens["side"] == "dark"
        for label in (card.captionLabel, card.valueLabel):
            label.ensurePolished()
            colour = label.palette().color(label.foregroundRole()).name()
            assert contrastRatio(colour, tokens["surface"]) >= MIN_CAPTION_CONTRAST
    finally:
        manager.applyTheme(theme_manager.MODE_LIGHT)


def testStyleSheetColoursTableCellsAndGroupBoxes(qtApplication):
    styleSheet = theme_manager.ThemeManager().buildStyleSheet()
    for selector in ("QTableView::item", "QGroupBox::title", "QCheckBox"):
        assert selector in styleSheet, f"missing rule for {selector}"
