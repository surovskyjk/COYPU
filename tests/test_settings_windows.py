# Windows with a list on the left: vehicles with the catalog, limits of the standard, and variants

import copy

import pytest

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

import batch_config
import batch_dialog
import default_values
import gui_overlay
import number_format
import vehicle_dialog
from translation_manager import TranslationManager
from vehicle_catalog import MAX_VEHICLES, VehicleCatalog


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def lan(qtApplication):
    previousLanguage = number_format.activeLanguageCode
    number_format.setLanguage("en")
    yield TranslationManager().getLanguage("en")
    number_format.setLanguage(previousLanguage)


@pytest.fixture
def settings():
    return copy.deepcopy(default_values.defVal)


@pytest.fixture
def vehicleWindow(lan, settings):
    catalog = VehicleCatalog()
    catalog.scanCatalog()
    return vehicle_dialog.VehicleSettingsDialog(settings, lan, catalog=catalog)


def vehicleNames(window):
    return [vehicle["trainParam"][0][0] for vehicle in window.getSettings()["vehicles"]]


def chooseInCatalog(window, name):
    row = [window.catalogList.item(index).text() for index in range(window.catalogList.count())].index(name)
    window.catalogList.setCurrentRow(row)


def test_catalogVehicleIsAddedWithItsOwnValues(vehicleWindow):
    vehicleWindow.pages.widget(0).inputDirectionLabelForward.setText("Out")
    chooseInCatalog(vehicleWindow, "DMU CD 810")
    vehicleWindow.btnAddFromCatalog.click()

    first, added = vehicleWindow.getSettings()["vehicles"]
    expected = vehicleWindow.catalog.vehicleByName("DMU CD 810").toVehicleSettings()
    for key in ("trainRes", "trainTrac", "trainParam"):
        assert added[key] == expected[key]
    # The names of the runs belong to the first vehicle only
    assert first["directionLabels"]["forward"] == "Out"
    assert added["directionLabels"]["forward"] == ""
    assert vehicleWindow.pages.currentIndex() == vehicleWindow.vehicleList.currentRow() == 1


def test_removedVehicleIsTheShownOne(vehicleWindow):
    chooseInCatalog(vehicleWindow, "DMU CD 810")
    vehicleWindow.btnAddFromCatalog.click()
    vehicleWindow.btnCopyVehicle.click()
    vehicleWindow.pages.widget(2).inputVehicleName.setText("Last")
    vehicleWindow.vehicleList.setCurrentRow(1)
    vehicleWindow.btnRemoveVehicle.click()

    assert vehicleNames(vehicleWindow) == ["Generic BEMU", "Last"]
    assert vehicleWindow.pages.currentIndex() == vehicleWindow.vehicleList.currentRow()
    assert vehicleWindow.vehicleList.item(1).text() == "2 · Last"


def test_replacedVehicleKeepsItsPlace(vehicleWindow):
    vehicleWindow.btnCopyVehicle.click()
    vehicleWindow.vehicleList.setCurrentRow(0)
    chooseInCatalog(vehicleWindow, "Expres (230 km/h)")
    vehicleWindow.btnReplaceFromCatalog.click()
    assert vehicleNames(vehicleWindow) == ["Expres (230 km/h)", "Generic BEMU"]


def test_vehicleCountStaysInItsLimits(vehicleWindow):
    assert not vehicleWindow.btnRemoveVehicle.isEnabled()
    for _ in range(MAX_VEHICLES + 2):
        vehicleWindow.copyVehicle()
    assert vehicleWindow.pages.count() == MAX_VEHICLES
    assert not vehicleWindow.btnCopyVehicle.isEnabled()


def test_baselineTrioSetsThreeVehicles(vehicleWindow, settings, monkeypatch):
    monkeypatch.setattr(QMessageBox, "question", staticmethod(lambda *args: QMessageBox.StandardButton.Yes))
    vehicleWindow.loadBaselineTrio()
    assert vehicleNames(vehicleWindow) == settings["baselineVehicleNames"]


def test_hiddenCatalogEntryIsNotChosen(vehicleWindow):
    chooseInCatalog(vehicleWindow, "Expres (230 km/h)")
    vehicleWindow.catalogSearch.setText("810")
    assert vehicleWindow.chosenCatalogVehicle() is None
    assert not vehicleWindow.btnAddFromCatalog.isEnabled()


def test_limitsSurviveExportAndImport(lan, settings, tmp_path, monkeypatch):
    path = str(tmp_path / "limits.csv")
    monkeypatch.setattr(QFileDialog, "getSaveFileName", staticmethod(lambda *args: (path, "")))
    monkeypatch.setattr(QFileDialog, "getOpenFileName", staticmethod(lambda *args: (path, "")))
    window = gui_overlay.GeometrySettingsDialog(settings, lan)
    before = window.getSettings()
    window.exportGeometryCSV()
    window.tableI.item(0, 2).setText("81")
    assert window.getSettings()["I"][0][2] == 81
    window.importGeometryCSV()
    assert window.getSettings() == before


@pytest.fixture
def variantWindow(lan, settings):
    window = batch_dialog.BatchProcessingDialog(settings, batch_config.BatchConfigStore(), lan)
    window.trackSources.append({"filePath": "/made-up.xml", "fileName": "made-up.xml", "alignmentIndex": 0})
    for label in ("Os", "Sp"):
        window.appendStopsProfile(label, "", [["A", 1.0, 30.0], ["B", 2.0, 30.0]])
    return window


def test_variantTableListsWhatIsCalculated(variantWindow):
    variantWindow.addOptimizationScenarioRow()
    specs = batch_config.expandVariantSpecs(variantWindow.collectConfigData())
    table = variantWindow.variantTable
    assert table.rowCount() == len(specs) == 12
    assert [table.item(row, 1).text() for row in range(12)] == [spec["stopsProfileLabel"] for spec in specs]
    assert [table.item(row, 2).text() for row in range(12)] == [spec["approachLabel"] for spec in specs]


def test_longVariantTableIsShortened(variantWindow):
    variantWindow.sweepEnabledCheck.setChecked(True)
    variantWindow.sweepMaxInput.setText("150")
    variantWindow.sweepStepInput.setText("1")
    assert variantWindow.variantTable.rowCount() == batch_dialog.MAX_LISTED_VARIANTS + 1


def test_onlyMistakesAreShownAsErrors(lan, settings, variantWindow):
    emptyWindow = batch_dialog.BatchProcessingDialog(settings, batch_config.BatchConfigStore(), lan)
    assert not emptyWindow.variantPreviewLabel.property("errorState")
    variantWindow.sweepEnabledCheck.setChecked(True)
    variantWindow.sweepStepInput.setText("0")
    assert variantWindow.variantPreviewLabel.property("errorState")
