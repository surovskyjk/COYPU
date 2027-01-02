import pytest
from PySide6.QtGui import QFontMetrics
from PySide6.QtWidgets import QHeaderView, QTableWidget, QTableWidgetItem

from ui_kit import HEADING_PADDING_PX, fitColumns


@pytest.fixture
def table(application):
    table = QTableWidget(1, 3)
    table.setHorizontalHeaderLabels(["Name", "Höchst\u00adgeschwindigkeit [km/h]", "Zeit [min:s]"])
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    for column, text in enumerate(("A", "120", "1:20")):
        table.setItem(0, column, QTableWidgetItem(text))
    return table


def widestOf(table, text):
    font = table.horizontalHeader().font()
    font.setBold(True)
    return QFontMetrics(font).horizontalAdvance(text) + HEADING_PADDING_PX


def testLongestPartOfAHeadingFits(table):
    fitColumns(table, range(3))
    assert table.horizontalHeader().minimumSectionSize() == widestOf(table, "geschwindigkeit")


def testLongestCellFits(table):
    table.item(0, 2).setText("Fahrzeug nicht zugelassen")
    fitColumns(table, range(3))
    assert table.horizontalHeader().minimumSectionSize() == widestOf(table, "Fahrzeug nicht zugelassen")


def testNarrowTableScrollsInsteadOfCutting(table, application):
    table.item(0, 2).setText("Fahrzeug nicht zugelassen")
    fitColumns(table, range(3))
    table.resize(200, 120)
    table.show()
    application.processEvents()
    assert all(table.columnWidth(column) >= table.horizontalHeader().minimumSectionSize() for column in range(3))
    table.close()
