"""Shared setup of all tests, run with: python -m pytest tests

Nothing a test does may reach the settings, the recovery files or the network of the computer it runs on.
"""
import copy
import ctypes
import os
import sys

import pytest

# No window on the screen, unless the caller asks for the real platform as GitHub does
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

# No tile, script or other request may leave the machine while the tests run
os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = (
    os.environ.get("QTWEBENGINE_CHROMIUM_FLAGS", "")
    + " --disable-gpu --host-resolver-rules=\"MAP * ~NOTFOUND\"").strip()

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

import default_values
import geometry_engine
import gui  # registers the web engine before the application exists
import messages
import number_format
import project_file
import readfile
import sample_line
import simulation_runner
import vehicle_catalog

# PySide6 6.10.2 crashes on Linux when a filter on the whole application meets the map's own
# objects. COYPU is released for Windows, so only a run elsewhere goes without that filter.
if sys.platform != "win32":
    QApplication.installEventFilter = lambda *_: None

EPSG = "EPSG:5514"
VEHICLE_NAMES = ("DMU BR 650 (CD 840)", "Generic BEMU", "Expres (230 km/h)")
# Station [km] and dwell time [s]
TRAIN_STOPS = [[10.2, 30.0], [11.6, 45.0], [13.3, 30.0]]


# Register the marker used by the solver performance guard so pytest stops warning about it
def pytest_configure(config):
    config.addinivalue_line("markers", "slow: timing sensitive test, skip on slow machines")


# Python takes the objects apart in no set order when it ends. Plots then often crash inside Qt, after
# every test has passed, and the run counts as failed. So the process ends with the result of the tests
# right after the report, as pyqtgraph.exit does. The workers of pytest-xdist end in their own way.
@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    session.config.testExitStatus = int(exitstatus)


@pytest.hookimpl(trylast=True)
def pytest_unconfigure(config):
    if hasattr(config, "testExitStatus") and not hasattr(config, "workerinput"):
        sys.stdout.flush()
        sys.stderr.flush()
        # Windows still unloads the Qt libraries after os._exit, and that is where it crashes there
        if sys.platform == "win32":
            kernel32 = ctypes.WinDLL("kernel32")
            kernel32.TerminateProcess.argtypes = (ctypes.c_void_p, ctypes.c_uint)
            kernel32.TerminateProcess(ctypes.c_void_p(-1), config.testExitStatus)
        os._exit(config.testExitStatus)


# The registry of the person running the tests holds their real layout, units and recent projects
@pytest.fixture(scope="session", autouse=True)
def isolatedSettings(tmp_path_factory):
    folder = tmp_path_factory.mktemp("settings")
    patcher = pytest.MonkeyPatch()
    patcher.setattr(gui, "QSettings",
                    lambda *_: QSettings(str(folder / "settings.ini"), QSettings.Format.IniFormat))
    patcher.setattr(project_file, "getWritableRoot", lambda: folder)
    # A snapshot saved by the window of one test would make the next window ask whether to restore it
    patcher.setattr(project_file, "AUTO_SAVE_INTERVAL_MS", 24 * 60 * 60 * 1000)
    yield
    patcher.undo()


# A window of an earlier test leaves its language behind, every test starts with English numbers
@pytest.fixture(autouse=True)
def englishNumbers(monkeypatch):
    monkeypatch.setattr(number_format, "activeLanguageCode", "en")


@pytest.fixture(scope="session")
def landXmlText():
    return sample_line.buildLandXml()


@pytest.fixture
def parsedLine(landXmlText):
    return readfile.ReadFile().ParseLandXML(landXmlText, EPSG)


def catalogVehicles():
    catalog = vehicle_catalog.VehicleCatalog()
    catalog.scanCatalog()
    return [catalog.vehicleByName(name).toVehicleSettings() for name in VEHICLE_NAMES]


# The test line with its cant design finished and three catalog vehicles waiting for a run
def buildDesignedStorage(landXmlText):
    storage = {"settingsData": copy.deepcopy(default_values.defVal),
               "LandXML": readfile.ReadFile().ParseLandXML(landXmlText, EPSG)}
    storage["settingsData"]["vehicles"] = catalogVehicles()
    storage["settingsData"]["trainStops"] = copy.deepcopy(TRAIN_STOPS)
    geometry_engine.GeometryCalculator(storage).runCalculationLoop()
    return storage


@pytest.fixture
def designedStorage(landXmlText):
    return buildDesignedStorage(landXmlText)


# Both directions of the V130 and V150 profiles, computed once because the run is the slow part
@pytest.fixture(scope="session")
def simulation(landXmlText):
    storage = buildDesignedStorage(landXmlText)
    workerStorage = simulation_runner.buildSimulationStorage(storage, TRAIN_STOPS)
    for key in ("stationSpeed130", "speedLimits130", "stationSpeed150", "speedLimits150"):
        workerStorage.setdefault(key, storage[key])
    return storage, simulation_runner.runMultiProfilePipeline(workerStorage, ["130", "150"])


@pytest.fixture(scope="session")
def application():
    instance = QApplication.instance() or QApplication(["COYPU"])
    instance.setStyle("Fusion")
    yield instance


# A message window waits for a click that never comes, so every one is recorded and closed at once
@pytest.fixture(autouse=True)
def shownMessages(monkeypatch):
    shown = []
    monkeypatch.setattr(messages.MessageWindow, "exec",
                        lambda window: shown.append(f"{window.titleLabel.text()} | {window.textLabel.text()}"))
    return shown
