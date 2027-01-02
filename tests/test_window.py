# The real main window: load a line, design, simulate, save and open again, in all three languages
import numpy as np
import pytest
from PySide6.QtCore import QEventLoop, QSettings, QTimer
from PySide6.QtWidgets import QDialog, QMessageBox

import gui
import gui_overlay
import project_file
import sample_line


# A main window that keeps its settings and recovery files in a temporary folder, and turns every
# message box into a test failure instead of waiting for a click that never comes
@pytest.fixture
def openWindow(application, monkeypatch, tmp_path, shownMessages):
    messages = []

    def recordMessage(*arguments, **_):
        messages.append(" | ".join(str(part) for part in arguments if isinstance(part, str)))
        return QMessageBox.StandardButton.No

    for name in ("critical", "warning", "information", "question"):
        monkeypatch.setattr(QMessageBox, name, recordMessage)
    monkeypatch.setattr(QMessageBox, "exec", lambda box: messages.append(box.text()))
    monkeypatch.setattr(QDialog, "exec", lambda dialog: messages.append(type(dialog).__name__))
    # The one dialog the workflow does meet: which sections of the speed file to load, here all
    monkeypatch.setattr(gui_overlay.TTPSelectSectionDialog, "exec",
                        lambda dialog: dialog.loadAllCheckBox.setChecked(True) or 1)
    settingsPath = str(tmp_path / "settings.ini")
    monkeypatch.setattr(gui, "QSettings", lambda *_: QSettings(settingsPath, QSettings.Format.IniFormat))
    monkeypatch.setattr(project_file, "getWritableRoot", lambda: tmp_path)

    windows = []

    def create():
        window = gui.MainWindow()
        window.show()
        windows.append(window)
        application.processEvents()
        return window

    yield create
    for window in windows:
        window.clearProjectModified()
        window.close()
        window.deleteLater()
    application.processEvents()
    assert messages + shownMessages == []


# Wait for the train simulation, which runs on its own thread
def simulate(window):
    loop = QEventLoop()
    window.vehicleCalculationFinished.connect(loop.quit)
    window.simulationController.simulationFailed.connect(loop.quit)
    QTimer.singleShot(120000, loop.quit)
    window.calculateTrainSpeed()
    loop.exec()


# The saved unit is applied while the window is built, which once marked an untouched project as changed
@pytest.mark.parametrize("savedUnitsKmh", [None, True, False])
def test_new_window_has_no_unsaved_changes(application, openWindow, tmp_path, savedUnitsKmh):
    if savedUnitsKmh is not None:
        settings = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
        settings.setValue("units/kmh", savedUnitsKmh)
        settings.sync()
    window = openWindow()
    assert window.toggleUnitsAction.isChecked() is (savedUnitsKmh is not False)
    assert not window.isProjectModified
    window.toggleUnitsAction.trigger()
    assert window.isProjectModified


def test_first_window_fits_the_usable_screen(application, openWindow):
    window = openWindow()
    assert window.screen().availableGeometry().contains(window.frameGeometry())


def test_whole_workflow(application, openWindow, landXmlText, tmp_path):
    window = openWindow()
    window.parseLandXML(landXmlText, "line.xml")
    window.parseXMLTTP(sample_line.buildTtpXml(), "speeds.xml")
    assert set(window.dataStorage["speedLimits"]) == {80, 100}
    window.calculateGeometry()
    assert np.max(window.dataStorage["speedLimits150"]) == 120
    simulate(window)
    times = window.dataStorage["kinematicsTimeS_0"]
    assert times[-1] > 60
    window.generateGeometryReport()
    window.generateVehicleReport(0)

    for language in ("cz", "de", "en"):
        window.changeLanguage(language)
        application.processEvents()

    projectPath = tmp_path / "line.coypu"
    assert window.writeProjectTo(str(projectPath))

    reopened = openWindow()
    assert reopened.loadProjectFile(str(projectPath))
    application.processEvents()
    for key in ("stationSpeed150", "speedLimits150", "speedLimits", "kinematicsTimeS_0",
                "kinematicsSpeedM_0"):
        assert np.asarray(reopened.dataStorage[key]) == pytest.approx(window.dataStorage[key]), key
    for key in ("stationHorizontal", "curvature", "cantPossible", "cDef150"):
        assert np.asarray(reopened.dataStorage["LandXML"][key]) == pytest.approx(
            window.dataStorage["LandXML"][key]), key
