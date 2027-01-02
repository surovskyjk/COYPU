# PySide6 imports
from PySide6.QtCore import QLibraryInfo, QSettings, QTranslator, QSize, Qt, QTimer, QUrl, QEvent, Signal
from PySide6.QtWidgets import (QApplication, QMainWindow, QPushButton, QWidget,
                                QVBoxLayout, QLabel, QPlainTextEdit, QFileDialog,
                                QSplitter, QMessageBox, QStyle, QMenu, QStackedWidget,
                                QStatusBar, QLineEdit, QTextEdit, QComboBox, QAbstractItemView,
                                QToolButton, QProgressBar, QDialog)
from PySide6.QtGui import (QAction, QActionGroup, QIcon, QCursor, QDesktopServices, QKeySequence,
                           QShortcut)

# pyqtgraph imports
import pyqtgraph as pg

# numpy import for data handling
import numpy as np

import json
import re
import unicodedata
from pathlib import Path
from xml.etree import ElementTree
# Local imports
import messages
import readfile
import result_state
import basemap_key
import gui_overlay
from map_viewer import MapWidget
import default_values
import geometry_engine
import vehicle_engine
import vehicle_catalog
import source_stack
import theme_manager
import icons
from theme_manager import ThemeManager
from lazy_dock import LazyDockWidget
import app_version
import track_elements
import track_sheet
import workflow_dock
from ribbon import RibbonBar, SERIES_TOGGLE_PROPERTY
from side_panels import ColumnTitleBar, ElementPanel, RunPanel, VerificationStrip
from track_sheet import TrackSheetWidget, BASELINE_STATION_KEYS
from workflow_dock import LeftColumnWidget
from kinematics_dock import KinematicsPlotWidget
from help_dock import HelpWidget
from track_stats_dock import TrackStatisticsWidget
from scenario_matrix_dock import ScenarioMatrixDialog, ScenarioMatrixWidget
from ui_kit import patternCaptionFor
from xml_editor import XmlCodeEditor
from translation_manager import TranslationManager
from shortcut_manager import ShortcutManager
import optimization_runner
import profile_state
import simulation_runner
import scenario_matrix
import stops_model
from profile_state import ProfileSelectorBar
import slew_report
from settings_dialog import ShortcutSettingsDialog
from vehicle_dialog import VehicleSettingsDialog, VehicleCatalogDialog
from purge_dialog import PurgeDataDialog
from floating_command_input import FloatingCommandInput
import batch_config
import batch_results
import batch_metrics
import batch_runner
import landxml_merger
import design_look
import landxml_seam
import number_format
import plot_widgets
from batch_dialog import BatchProcessingDialog
from variant_dashboard import VariantDashboardWidget
import report_formats
import batch_export
import presets_manager
import project_file
import project_metadata
import landxml_exporter
from project_metadata import ProjectMetadataDialog
from resource_paths import getWritableRoot
import tempfile
from datetime import datetime
import copy

# Central viewport page indices
VIEW_MAP = 0
VIEW_REPORT = 1
VIEW_DASHBOARD = 2

# Number of the arrangement of the panels. A saved arrangement with another number is left alone,
# so files and settings of the older window neither break this one nor are lost
LAYOUT_VERSION = 1

# Size of the first window, and the room left for its title bar and the edge of the screen
FIRST_WINDOW_SIZE = QSize(1400, 900)
FIRST_WINDOW_MARGIN = QSize(32, 64)

# Widths of the two columns beside the sheet, and the height the element takes of the right one
LEFT_COLUMN_WIDTH = 210
RIGHT_COLUMN_WIDTH = 268
ELEMENT_PANEL_HEIGHT = 470
STATUS_BAR_HEIGHT = 30
RUN_PANEL_HEIGHT = 230

# Part of the status bar a long message may take
ENGINE_STATUS_SHARE = 0.55

# A typed chainage such as "km 6,45" or "6.45"
CHAINAGE_PATTERN = re.compile(r"^(?:km\s*)?(\d+(?:[.,]\d+)?)$", re.IGNORECASE)

# The page of the map learns its new size with a delay
MAP_RESIZE_WAIT_MS = 250

# How long a transient status bar confirmation stays visible in milliseconds
SERIES_STATUS_TIMEOUT = 4000

# Vector icon assigned to each ribbon action, regenerated on every theme switch
ACTION_ICONS = {
    "openFileAction": "file",
    "autodetectXMLAction": "import",
    "openParseLandXMLAction": "file",
    "openParseXMLTTPAction": "file",
    "appendAutodetectXMLAction": "add",
    "appendLandXMLAction": "file",
    "appendXMLTTPAction": "file",
    "exitAction": "close",
    "helpAction": "help",
    "openCoypuFeederAction": "link",
    "openShortcutSettingsAction": "settings",
    "calculateGeometryAction": "calculate",
    "calculateGeometryIAction": "check",
    "calculateTrainSpeedAction": "calculate",
    "cleanTTPDataAction": "cleanPart",
    "cleanLandXMLDataAction": "cleanPart",
    "cleanDataAction": "clean",
    "cleanCalculatedCantsAction": "cleanPart",
    "cleanCalculatedSpeedsAction": "cleanPart",
    "mapSettingsAction": "layers",
    "geometrySettingsAction": "settings",
    "vehicleSettingsAction": "vehicle",
    "reverseDirectionAction": "direction",
    "scenarioMatrixAction": "scenario",
    "scheduleSettingsAction": "time",
    "stopsSettingsAction": "stop",
    "speedSettingsAction": "edit",
    "designApproachAction": "guide",
    "alignmentOptimizationAction": "alignment",
    "clearOptimizationAction": "undo",
    "slewReportAction": "measure",
    "toggleSlewPlotAction": "style",
    "includeSlewSectionAction": "layers",
    "showMapAction": "alignment",
    "showReportAction": "report",
    "resetLayoutAction": "home",
    "foldAllAction": "foldAll",
    "unfoldAllAction": "unfoldAll",
    "reportGeometryAction": "report",
    "exportGeometryReportAction": "export",
    "openBatchProcessingAction": "batch",
    "showDashboardAction": "dashboard",
    "exportBatchArchiveAction": "export",
    "reportVehicleButton": "report",
    "exportVehicleButton": "export",
    "exportPresetsAction": "export",
    "importPresetsAction": "import",
    "newProjectAction": "newProject",
    "openProjectAction": "open",
    "saveProjectAction": "save",
    "saveProjectAsAction": "saveAs",
    "projectPropertiesAction": "project",
    "exportLandXmlAction": "export",
    "recentProjectsButton": "time",
    "lookButton": "settings",
    "openVehicleCatalogAction": "library",
    "openPurgeDialogAction": "clean",
    "loadBatchVariantAction": "import",
    "loadMenuButton": "import",
    "appendMenuButton": "add",
    "clearMenuButton": "delete",
    "helpMenuButton": "help",
    "clearResultsMenuButton": "delete",
    "geometryExportButton": "export",
    "panelsMenuButton": "show",
    "xmlMenuButton": "file",
    "presetsMenuButton": "settings",
    "aboutAction": "help",
}

# Geometry arrays kept as a muted baseline once an optimization moves the active alignment
# geometryType and curvatureSign carry no plot of their own, they let the D+I pass rerun on the import
BASELINE_COMPARISON_KEYS = ("stationHorizontal", "curvature", "alignmentCoordinates",
                            "geometryType", "curvatureSign")

# Suffix marking a baseline copy, never cleared by a recalculation
BASELINE_KEY_SUFFIX = "Baseline"

# Bookkeeping entries of the baseline cache, never copied back into the data storage
BASELINE_CACHE_META_KEYS = ("LandXML", "runSignature", "sourceRevision", "hasBaselineResults")

# Optimizer provenance describing the geometry change itself, not a cant or speed result
OPTIMIZATION_STATE_KEYS = ("optimizationSummary", "slewProfileStationKm", "slewProfileOffsetMm",
                           "chainageMapBaselineKm", "chainageMapActiveKm")

# Design speed profiles the geometry engine derives, cleared whenever the active geometry moves
OPTIMIZED_PROFILE_SUFFIXES = ("100", "130", "150", "K")

# Translation key of every choice of the look, in the order the menu offers them
LOOK_THEME_KEYS = {
    (theme_manager.MODE_AUTO, theme_manager.VARIANT_NONE): "themeAuto",
    (theme_manager.MODE_LIGHT, theme_manager.VARIANT_NONE): "lookVariantLight",
    (theme_manager.MODE_LIGHT, design_look.THEME_PAPER): "lookVariantPaper",
    (theme_manager.MODE_DARK, theme_manager.VARIANT_NONE): "lookVariantDark",
    (theme_manager.MODE_LIGHT, design_look.THEME_CONTRAST): "lookVariantContrast",
}
LOOK_ACCENT_KEYS = {"blue": "lookAccentBlue", "teal": "lookAccentTeal",
                    "violet": "lookAccentViolet", "graphite": "lookAccentGraphite"}
LOOK_SERIES_KEYS = {"calm": "lookSeriesCalm", "colourful": "lookSeriesColourful",
                    "mono": "lookSeriesMono"}

# Series whose line sample stands on each toggle, the kinematics ones show the first vehicle
SERIES_SAMPLES = {
    "toggleCantAction": "cant",
    "toggleCantPossibleAction": "cantPossible",
    "toggleCDef100Action": "cDef100",
    "toggleCDef130Action": "cDef130",
    "toggleCDef150Action": "cDef150",
    "toggleCDefKAction": "cDefK",
    "toggleCantDef100Action": "cantDef100",
    "toggleCantDef130Action": "cantDef130",
    "toggleCantDef150Action": "cantDef150",
    "toggleCantDefKAction": "cantDefK",
    "toggleCurvatureAction": "curvature",
    "toggleCurvatureBaselineAction": "curvatureBaseline",
    "toggleSpeedAction": "speedLimits",
    "toggleSpeed100Action": "speedLimits100",
    "toggleSpeed130Action": "speedLimits130",
    "toggleSpeed150Action": "speedLimits150",
    "toggleSpeedKAction": "speedLimitsK",
    "toggleProfileAction": "profile",
    "toggleKinematicsSpeedLimitTrackAction": "vehicleSpeed0",
    "toggleKinematicsSpeedLimitTimeAction": "vehicleSpeed0",
    "toggleKinematicsDistanceTimeAction": "vehicleSpeed0",
    "toggleKinematicsForcesAction": "vehicleTraction0",
}

# Switches of the plots over time, their panel is a separate one
KINEMATICS_TOGGLES = ("toggleKinematicsSpeedLimitTrackAction", "toggleKinematicsSpeedLimitTimeAction",
                      "toggleKinematicsDistanceTimeAction", "toggleKinematicsForcesAction")

# Docks in the order the menu of the panels offers them
PANEL_DOCKS = ("dockWorkflow", "dockElement", "dockTrackStats", "dockKinematics", "dockScenarioMatrix",
               "dockHelp")
XML_DOCKS = ("dockLandXmlRaw", "dockLandXmlParsed", "dockTtpRaw", "dockTtpParsed")


class MainWindow(QMainWindow):
    LAYOUT_VERSION = LAYOUT_VERSION

    # Emitted once a cant and speed design finished, whichever loop produced it
    geometryCalculationFinished = Signal()

    # Emitted once a vehicle kinematics run finished
    vehicleCalculationFinished = Signal()

    def __init__(self):
        super().__init__()

        # Window settings
        self.isRestoringSession = False
        self.placeFirstWindow()
        self.translationManager = TranslationManager()
        self.currentLanguage = "en"
        self.qtTranslator = None
        self.applyLanguageFormat()
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.setWindowTitle(lan["app_title"])

        # Other default settings
        self.epsgInput = "EPSG:5514"

        # Empty dictionaries for data to be loaded and plotted
        self.dataStorage = {}

        # Import default values to dataStorage
        self.dataStorage["settingsData"] = {}
        self.dataStorage["settingsData"] = copy.deepcopy(default_values.defVal)

        # Persistent settings store for layout, theme and language
        self.appSettings = QSettings("COYPU", "COYPU")

        # Right-click context menu keeps popup dialogs alive in this list
        self.popupWindows = []

        self.themeManager = ThemeManager(self)
        self.shortcutManager = ShortcutManager()
        self.presetManager = presets_manager.PresetManager()

        # Native .coypu project state: metadata header, current file and the unsaved changes flag
        self.projectMetadata = project_metadata.buildDefaultMetadata()
        self.currentProjectPath = None
        self.isProjectModified = False
        self.projectFileManager = project_file.ProjectFileManager()
        self.recentProjectsStore = project_file.RecentProjectsStore(self.appSettings)
        self.autoSaveTimer = QTimer(self)
        self.autoSaveTimer.setInterval(project_file.AUTO_SAVE_INTERVAL_MS)
        self.autoSaveTimer.timeout.connect(self.performAutoSave)

        # Batch processing: config presets, the last run's results, and the isolated-thread controller
        self.batchConfigStore = batch_config.BatchConfigStore()
        self.batchResults = batch_results.BatchResultStore()
        self.batchController = batch_runner.BatchController(self)
        self.batchController.variantStarted.connect(self.onBatchVariantStarted)
        self.batchController.variantFinished.connect(self.onBatchVariantFinished)
        self.batchController.batchFinished.connect(self.onBatchFinished)
        self.batchController.batchFailed.connect(self.onBatchFailed)
        self.batchMergedLandXml = None

        # Alignment optimization: the isolated-thread controller, the revert cache and the report window
        self.optimizationController = optimization_runner.OptimizationController(self)
        self.optimizationController.optimizationFinished.connect(self.onOptimizationFinished)
        self.optimizationController.optimizationFailed.connect(self.onOptimizationFailed)
        self.optimizationController.progressChanged.connect(self.onOptimizationProgress)
        self.baselineAlignmentCache = None
        self.slewReportWindow = None
        # Modeless review of an appended file's seam, open until the user appends or cancels
        self.pendingSeamDialog = None

        # Shared active speed profile driving the ribbon, the graphs dock and the statistics dock
        self.profileState = profile_state.ProfileStateManager(self)
        self.profileState.activeProfileChanged.connect(self.onActiveProfileChanged)
        self.profileState.availableProfilesChanged.connect(self.onAvailableProfilesChanged)

        # Multi profile kinematics on an isolated thread, plus the cache every selector projects from
        self.simulationController = simulation_runner.SimulationController(self)
        self.simulationController.simulationFinished.connect(self.onSimulationFinished)
        self.simulationController.simulationFailed.connect(self.onSimulationFailed)
        self.simulationController.progressChanged.connect(self.onSimulationProgress)
        # Inputs the results on screen were calculated with, and the steps whose last calculation failed
        self.designCalculatedWith = None
        self.runCalculatedWith = None
        self.runStartedWith = None
        self.failedSteps = set()
        self.simulationResultsByProfile = {}

        # Scenario matrix on its own isolated thread, results land in dataStorage and the matrix dock
        self.scenarioMatrixController = scenario_matrix.ScenarioMatrixController(self)
        self.scenarioMatrixController.matrixFinished.connect(self.onScenarioMatrixFinished)
        self.scenarioMatrixController.matrixFailed.connect(self.onScenarioMatrixFailed)
        self.scenarioMatrixController.progressChanged.connect(self.onScenarioMatrixProgress)

        # State the group speed columns were last evaluated for, so two D+I passes are not repeated
        self.optimizationImpactSignatureCache = None

        # Reports and the statistics dock follow every calculation instead of waiting to be reopened
        self.geometryCalculationFinished.connect(self.onCalculationFinished)
        self.vehicleCalculationFinished.connect(self.onCalculationFinished)

        # Set while a report is rebuilt in the background, so the central view is left alone
        self.isReportRefreshSilent = False
        self.isWorkflowRefreshScheduled = False

        # Whichever geometry loop the user last ran, replayed against the optimized geometry
        self.lastCalculationMode = "design"

        # Lines behind the currently displayed geometry report, reused by every export format
        self.lastGeometryReportLines = []

        # Vehicle whose report is on screen, so a recalculation can refresh the same one
        self.lastVehicleReportIndex = None

        # Batch variant currently pulled into the viewport, cleared by a revert or a new project
        self.loadedBatchVariantId = None

        # Provenance for imported files and the folder based vehicle library
        self.sourceStack = source_stack.SourceStack()
        self.vehicleCatalog = vehicle_catalog.VehicleCatalog()
        self.vehicleCatalog.scanCatalog()

        self.buildActions()
        self.shortcutManager.applyShortcuts(self)
        self.buildCentralViews()
        self.buildDocks()

        # Icons need the dock toggle actions, so they are assigned after buildDocks
        self.applyActionIcons()

        self.buildRibbon()
        self.buildStatusBar()
        self.connectCursorSignals()
        self.connectMapSignals()
        self.connectProfileSignals()

        self.buildFloatingCommandInput()

        self.themeManager.themeChanged.connect(self.onThemeChanged)
        self.restoreSession()
        self.updateWindowTitle()
        self.autoSaveTimer.start()

        # Deferred so the main window is already visible when the recovery question appears
        QTimer.singleShot(0, self.promptRecoveryIfAvailable)

    # The first window stays within the part of the screen that the task bar leaves free
    def placeFirstWindow(self):
        available = self.screen().availableGeometry()
        size = FIRST_WINDOW_SIZE.boundedTo(available.size() - FIRST_WINDOW_MARGIN)
        self.resize(size)
        frameHeight = size.height() + FIRST_WINDOW_MARGIN.height() // 2
        self.move(available.x() + (available.width() - size.width()) // 2,
                  available.y() + (available.height() - frameHeight) // 2)

    # Create every QAction once and keep a named reference for translation
    def buildActions(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        style = self.style()

        # Native project actions
        self.newProjectAction = QAction(lan.get("newProject", "New Project"), self)
        self.newProjectAction.triggered.connect(self.newProject)

        self.openProjectAction = QAction(lan.get("openProject", "Open Project..."), self)
        self.openProjectAction.triggered.connect(self.openProject)

        self.saveProjectAction = QAction(
            style.standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton),
            lan.get("saveProject", "Save Project"), self)
        self.saveProjectAction.triggered.connect(self.saveProject)

        self.saveProjectAsAction = QAction(lan.get("saveProjectAs", "Save Project As..."), self)
        self.saveProjectAsAction.triggered.connect(self.saveProjectAs)

        self.projectPropertiesAction = QAction(
            lan.get("projectProperties", "Project Properties..."), self)
        self.projectPropertiesAction.triggered.connect(self.openProjectProperties)

        self.exportLandXmlAction = QAction(
            lan.get("exportLandXml", "Export Alignment to LandXML..."), self)
        self.exportLandXmlAction.triggered.connect(self.exportLandXml)

        # Recent projects live in their own menu button, rebuilt whenever the list changes
        self.recentProjectsMenu = QMenu(self)
        self.recentProjectsButton = self.buildMenuButton(
            lan.get("recentProjects", "Recent Projects"), self.recentProjectsMenu)

        # File actions
        self.openFileAction = QAction(lan["open_file"], self)
        self.openFileAction.triggered.connect(self.openFile)

        self.autodetectXMLAction = QAction(
            style.standardIcon(QStyle.StandardPixmap.SP_DirOpenIcon), lan["autodetect"], self)
        self.autodetectXMLAction.setStatusTip(lan["autodetect_tip"])
        self.autodetectXMLAction.triggered.connect(self.openAutodetectXML)

        self.appendAutodetectXMLAction = QAction(
            style.standardIcon(QStyle.StandardPixmap.SP_FileLinkIcon),
            lan.get("append_autodetect", "Append Autodetect"), self)
        self.appendAutodetectXMLAction.setStatusTip(lan.get("append_autodetect_tip", "Autodetect and append"))
        self.appendAutodetectXMLAction.triggered.connect(self.appendAutodetectXML)

        self.openParseLandXMLAction = QAction(lan["open_parse_landxml"], self)
        self.openParseLandXMLAction.triggered.connect(self.openLandXML)

        self.appendLandXMLAction = QAction(lan.get("append_landxml", "Append LandXML"), self)
        self.appendLandXMLAction.triggered.connect(self.appendLandXML)

        self.openParseXMLTTPAction = QAction(lan["open_parse_xmlttp"], self)
        self.openParseXMLTTPAction.triggered.connect(self.openXMLTTP)

        self.appendXMLTTPAction = QAction(lan.get("append_xmlttp", "Append XML TTP"), self)
        self.appendXMLTTPAction.triggered.connect(self.appendXMLTTP)

        self.exitAction = QAction(lan["exit"], self)
        self.exitAction.triggered.connect(self.close)

        self.helpAction = QAction(
            style.standardIcon(QStyle.StandardPixmap.SP_DialogHelpButton), lan["help"], self)
        self.helpAction.triggered.connect(self.openHelp)

        # Opens the Coypu Feeder companion project page in the system browser
        self.openCoypuFeederAction = QAction(lan.get("openCoypuFeeder", "Coypu Feeder"), self)
        self.openCoypuFeederAction.triggered.connect(self.openCoypuFeeder)

        # Calculate actions
        self.calculateGeometryAction = QAction(lan["calculate_geometry"], self)
        self.calculateGeometryAction.triggered.connect(self.calculateGeometry)

        self.calculateGeometryIAction = QAction(lan["calculate_geometry_I"], self)
        self.calculateGeometryIAction.triggered.connect(self.calculateGeometryI)

        self.calculateTrainSpeedAction = QAction(
            style.standardIcon(QStyle.StandardPixmap.SP_MediaPlay), lan["calculate_train_speed"], self)
        self.calculateTrainSpeedAction.triggered.connect(self.calculateTrainSpeed)

        # Clean actions
        self.cleanTTPDataAction = QAction(lan["cleanTTP"], self)
        self.cleanTTPDataAction.triggered.connect(self.cleanTTPData)

        self.cleanLandXMLDataAction = QAction(lan["cleanLandXML"], self)
        self.cleanLandXMLDataAction.triggered.connect(self.cleanLandXMLData)

        self.cleanDataAction = QAction(
            QIcon.fromTheme("user-trash", style.standardIcon(QStyle.StandardPixmap.SP_TrashIcon)),
            lan["cleanAll"], self)
        self.cleanDataAction.triggered.connect(self.cleanData)

        self.cleanCalculatedCantsAction = QAction(lan["cleanCants"], self)
        self.cleanCalculatedCantsAction.triggered.connect(self.cleanCalculatedCants)

        self.cleanCalculatedSpeedsAction = QAction(lan["cleanSpeeds"], self)
        self.cleanCalculatedSpeedsAction.triggered.connect(self.cleanCalculatedSpeeds)

        self.openPurgeDialogAction = QAction(
            QIcon.fromTheme("edit-clear-all", style.standardIcon(QStyle.StandardPixmap.SP_DialogResetButton)),
            lan.get("purgeData", "Purge Data..."), self)
        self.openPurgeDialogAction.triggered.connect(self.openPurgeDialog)

        # Batch processing actions
        self.openBatchProcessingAction = QAction(lan.get("batchTitle", "Batch Processing"), self)
        self.openBatchProcessingAction.triggered.connect(self.openBatchProcessing)

        self.exportBatchArchiveAction = QAction(lan.get("exportBatchArchive", "Export batch reports to ZIP..."), self)
        self.exportBatchArchiveAction.triggered.connect(self.exportBatchArchive)

        # Settings actions
        self.mapSettingsAction = QAction(
            QIcon.fromTheme("internet-web-browser",
                            style.standardIcon(QStyle.StandardPixmap.SP_DriveNetIcon)),
            lan["mapSettings"], self)
        self.mapSettingsAction.triggered.connect(self.openMapSettings)

        self.geometrySettingsAction = QAction(lan["geometrySettings"], self)
        self.geometrySettingsAction.triggered.connect(self.openGeometrySettings)

        self.vehicleSettingsAction = QAction(
            QIcon.fromTheme("preferences-system",
                            style.standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView)),
            lan.get("vehicleSettings", "Vehicle Settings"), self)
        self.vehicleSettingsAction.triggered.connect(self.openVehicleSettings)

        self.openVehicleCatalogAction = QAction(
            QIcon.fromTheme("view-list-details",
                            style.standardIcon(QStyle.StandardPixmap.SP_FileDialogListView)),
            lan.get("vehicleCatalog", "Vehicle Catalog"), self)
        self.openVehicleCatalogAction.triggered.connect(self.openVehicleCatalog)

        self.stopsSettingsAction = QAction(
            QIcon.fromTheme("appointment-new",
                            style.standardIcon(QStyle.StandardPixmap.SP_DialogResetButton)),
            lan.get("stopsSettings", "Stops Settings"), self)
        self.stopsSettingsAction.triggered.connect(self.openStopsSettings)

        self.speedSettingsAction = QAction(lan.get("speedSettings", "Speed Limits Settings"), self)
        self.speedSettingsAction.triggered.connect(self.openSpeedSettings)

        self.openShortcutSettingsAction = QAction(lan.get("shortcutSettings", "Shortcuts"), self)
        self.openShortcutSettingsAction.triggered.connect(self.openShortcutSettings)

        self.exportPresetsAction = QAction(lan.get("exportPresets", "Export Presets..."), self)
        self.exportPresetsAction.triggered.connect(self.exportPresets)

        self.importPresetsAction = QAction(lan.get("importPresets", "Import Presets..."), self)
        self.importPresetsAction.triggered.connect(self.importPresets)

        self.designApproachAction = QAction(lan["designApproach"], self)
        self.designApproachAction.triggered.connect(self.openDesignApproach)

        self.alignmentOptimizationAction = QAction(lan.get("alignmentOptimization", "Alignment Optimization"), self)
        self.alignmentOptimizationAction.triggered.connect(self.openAlignmentOptimization)

        # triggered carries a checked flag, so the revert slot deliberately takes no arguments
        self.clearOptimizationAction = QAction(lan.get("clearOptimization", "Clear Optimization"), self)
        self.clearOptimizationAction.triggered.connect(self.revertToBaselineAlignment)
        self.clearOptimizationAction.setEnabled(False)

        self.slewReportAction = QAction(lan.get("slewReport", "Slew Report"), self)
        self.slewReportAction.triggered.connect(self.openSlewReport)
        self.slewReportAction.setEnabled(False)

        self.toggleSlewPlotAction = QAction(lan.get("toggleSlewPlot", "Toggle Slew Plot"), self)
        self.toggleSlewPlotAction.setCheckable(True)
        self.toggleSlewPlotAction.setProperty(SERIES_TOGGLE_PROPERTY, True)
        self.toggleSlewPlotAction.toggled.connect(self.onSlewPlotToggled)
        self.toggleSlewPlotAction.setEnabled(False)

        # Both directions are always simulated, the toggle only chooses which one the plots show
        self.reverseDirectionAction = QAction(lan.get("viewReverseDirection",
                                                       "Show reverse direction"), self)
        self.reverseDirectionAction.setCheckable(True)
        self.reverseDirectionAction.setProperty(SERIES_TOGGLE_PROPERTY, True)
        self.reverseDirectionAction.setToolTip(lan.get(
            "viewReverseDirectionTip",
            "Show the run from the highest chainage towards the lowest, both directions are simulated"))
        self.reverseDirectionAction.toggled.connect(self.onRunDirectionToggled)

        # Selector of the active stopping pattern, kept in step with the Stops Settings dialog
        self.ribbonPatternLabel = QLabel()
        self.ribbonPatternLabel.setProperty("role", "note")
        self.ribbonPatternCombo = QComboBox()
        self.ribbonPatternCombo.currentIndexChanged.connect(self.onRibbonPatternChanged)

        self.scenarioMatrixAction = QAction(lan.get("scenarioMatrix", "Scenario matrix..."), self)
        self.scenarioMatrixAction.triggered.connect(self.openScenarioMatrix)

        self.scheduleSettingsAction = QAction(lan.get("scheduleSettings", "Timetable margins..."), self)
        self.scheduleSettingsAction.triggered.connect(self.openScheduleSettings)

        self.includeSlewSectionAction = QAction(lan.get("includeSlewSection", "Append Slew Summary"), self)
        self.includeSlewSectionAction.setCheckable(True)
        self.includeSlewSectionAction.setChecked(True)
        self.includeSlewSectionAction.setProperty(SERIES_TOGGLE_PROPERTY, True)

        self.toggleUnitsAction = QAction(self)
        self.toggleUnitsAction.setCheckable(True)
        self.toggleUnitsAction.setChecked(False)
        self.toggleUnitsAction.setProperty(SERIES_TOGGLE_PROPERTY, True)
        self.toggleUnitsAction.toggled.connect(self.onUnitsToggled)
        self.updateUnitsActionLabel()

        # Language actions, one per translation file discovered at startup
        self.languageActions = {}
        for langCode, displayName in self.translationManager.availableLanguages():
            languageAction = QAction(displayName, self)
            languageAction.triggered.connect(lambda checked=False, code=langCode: self.changeLanguage(code))
            self.languageActions[langCode] = languageAction

        # Theme override actions behave as a single exclusive choice
        self.themeGroup = QActionGroup(self)
        self.themeGroup.setExclusive(True)

        self.themeAutoAction = QAction(lan.get("themeAuto", "System default (auto)"), self)
        self.themeLightAction = QAction(lan.get("themeLight", "Always light"), self)
        self.themeDarkAction = QAction(lan.get("themeDark", "Always dark"), self)
        for action, mode in ((self.themeAutoAction, theme_manager.MODE_AUTO),
                             (self.themeLightAction, theme_manager.MODE_LIGHT),
                             (self.themeDarkAction, theme_manager.MODE_DARK)):
            action.setCheckable(True)
            action.setData(mode)
            self.themeGroup.addAction(action)
            action.triggered.connect(lambda checked=False, m=mode: self.applyThemeMode(m))
        self.themeLightAction.setChecked(True)

        # Variant of the light theme, accent and chart colours, three choices in one menu
        self.lookMenu = QMenu(self)
        self.lookButton = self.buildMenuButton("", self.lookMenu)
        self.lookChoices = (
            (LOOK_THEME_KEYS, "groupTheme", lambda value: self.applyThemeMode(*value)),
            (LOOK_SERIES_KEYS, "lookSeries", lambda value: self.applyLookColours(seriesPalette=value)),
            (LOOK_ACCENT_KEYS, "lookAccent", lambda value: self.applyLookColours(accent=value)),
        )

        # Central viewport switching actions
        self.viewGroup = QActionGroup(self)
        self.viewGroup.setExclusive(True)

        self.showMapAction = QAction(
            QIcon.fromTheme("internet-web-browser",
                            style.standardIcon(QStyle.StandardPixmap.SP_DriveNetIcon)),
            lan.get("viewSheet", "Track sheet"), self)
        self.showMapAction.setCheckable(True)
        self.showMapAction.setChecked(True)
        self.showMapAction.triggered.connect(self.showMapView)
        self.viewGroup.addAction(self.showMapAction)

        self.showReportAction = QAction(
            style.standardIcon(QStyle.StandardPixmap.SP_FileDialogContentsView),
            lan.get("viewReport", "Report"), self)
        self.showReportAction.setCheckable(True)
        self.showReportAction.triggered.connect(self.showReportView)
        self.viewGroup.addAction(self.showReportAction)

        self.showDashboardAction = QAction(
            style.standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView),
            lan.get("viewDashboard", "Variant comparison"), self)
        self.showDashboardAction.setCheckable(True)
        self.showDashboardAction.triggered.connect(self.showDashboardView)

        # Pulls one finished batch variant back into the standard viewport tabs
        self.batchVariantCombo = QComboBox()
        self.batchVariantCombo.setMinimumWidth(180)
        self.batchVariantLabel = QLabel(lan.get("batchVariantSelector", "Batch variant"))
        self.batchVariantLabel.setProperty("role", "note")
        self.batchVariantCombo.setToolTip(lan.get("batchVariantSelector", "Batch variant"))
        # Shared profile switcher shown in the Simulation ribbon tab, mirrored by both docks
        self.ribbonProfileSelector = ProfileSelectorBar(lan, isCompact=True)

        self.loadBatchVariantAction = QAction(lan.get("batchLoadVariant", "Load variant into viewport"), self)
        self.loadBatchVariantAction.triggered.connect(self.loadSelectedBatchVariant)
        self.refreshBatchVariantSelector()
        self.viewGroup.addAction(self.showDashboardAction)

        # Layout action, the tooltip spells out what the short caption hides
        self.resetLayoutAction = QAction(lan.get("resetLayout", "Reset Layout"), self)
        self.resetLayoutAction.setToolTip(
            lan.get("resetLayoutTip", "Restore Default Window Layout"))
        self.resetLayoutAction.triggered.connect(self.resetLayout)

        # XML folding actions
        self.foldAllAction = QAction(lan.get("foldAll", "Fold all"), self)
        self.foldAllAction.triggered.connect(self.foldAllXml)
        self.unfoldAllAction = QAction(lan.get("unfoldAll", "Unfold all"), self)
        self.unfoldAllAction.triggered.connect(self.unfoldAllXml)

        self.aboutAction = QAction(lan.get("aboutApplication", "About the application..."), self)
        self.aboutAction.triggered.connect(self.showAbout)

        # Rows of the sheet follow the active speed profile until the user picks other series
        self.mainSeriesAction = QAction(lan.get("mainSeriesOnly", "Main series only"), self)
        self.mainSeriesAction.setCheckable(True)
        self.mainSeriesAction.setChecked(True)
        self.mainSeriesAction.triggered.connect(lambda checked=False: self.sheetWidget.requestUpdate())

        # Report actions
        self.reportGeometryAction = QAction(lan.get("reportGeometry", "Report - Geometry"), self)
        self.reportGeometryAction.triggered.connect(self.generateGeometryReport)

        # Vehicle report menu, rebuilt whenever the active vehicle count or names change
        self.reportVehicleMenu = QMenu(self)
        self.reportVehicleButton = self.buildMenuButton(
            lan.get("vehicleReportButton", "Vehicle Report"), self.reportVehicleMenu)

        self.exportVehicleMenu = QMenu(self)
        self.exportVehicleButton = self.buildMenuButton(
            lan.get("vehicleExportButton", "Export Vehicle Report"), self.exportVehicleMenu)

        self.rebuildVehicleReportMenus()
        self.rebuildRecentProjectsMenu()

        self.exportGeometryReportAction = QAction(
            style.standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton),
            lan.get("exportGeometryReport", "Export Geometry Report"), self)
        self.exportGeometryReportAction.triggered.connect(self.exportGeometryReport)

        self.buildSeriesActions()
        self.refreshPatternCombo()

    # Build the menu of the look again, in the active language and with the values in force ticked
    def rebuildLookMenu(self, lan):
        self.lookButton.setText(lan.get("groupLook", "Look"))
        # The old submenus go later, one of them may be reporting the choice just now
        for oldMenu in self.lookMenu.findChildren(QMenu):
            oldMenu.deleteLater()
        self.lookMenu.clear()

        def addChoices(titleKey, choices, currentValue, onChosen):
            choiceMenu = self.lookMenu.addMenu(lan.get(titleKey, titleKey))
            choiceGroup = QActionGroup(choiceMenu)
            for value, caption in choices:
                action = choiceMenu.addAction(caption)
                action.setCheckable(True)
                action.setChecked(value == currentValue)
                action.triggered.connect(
                    lambda checked=False, chosen=value: onChosen(chosen))
                choiceGroup.addAction(action)

        # The variant refines the light mode only, elsewhere it waits for its return
        currentMode = self.themeManager.currentMode
        currentTheme = (currentMode, self.themeManager.currentVariant
                        if currentMode == theme_manager.MODE_LIGHT else theme_manager.VARIANT_NONE)
        currentValues = (currentTheme, self.themeManager.currentSeriesPalette, self.themeManager.currentAccent)
        for (languageKeys, titleKey, onChosen), currentValue in zip(self.lookChoices, currentValues):
            addChoices(titleKey, [(value, lan.get(languageKey, languageKey))
                                  for value, languageKey in languageKeys.items()], currentValue, onChosen)
        self.lookMenu.addSeparator()
        addChoices("groupLanguage", self.translationManager.availableLanguages(),
                   self.currentLanguage, self.changeLanguage)
        addChoices("groupUnits", ((True, lan.get("unitKmh", "km/h")), (False, lan.get("unitMs", "m/s"))),
                   self.isKmhUnits(), self.toggleUnitsAction.setChecked)

    # Create the checkable series visibility actions used by the View ribbon tab
    def buildSeriesActions(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)

        # Each entry maps an attribute name to its language key
        seriesDefinitions = [
            ("toggleCantAction", "cant"),
            ("toggleCantPossibleAction", "cant_possible"),
            ("toggleCDef100Action", "cdef_100"),
            ("toggleCDef130Action", "cdef_130"),
            ("toggleCDef150Action", "cdef_150"),
            ("toggleCDefKAction", "cdef_K"),
            ("toggleCantDef100Action", "cant_def_100"),
            ("toggleCantDef130Action", "cant_def_130"),
            ("toggleCantDef150Action", "cant_def_150"),
            ("toggleCantDefKAction", "cant_def_K"),
            ("toggleCurvatureAction", "curvature"),
            ("toggleCurvatureBaselineAction", "curvature_baseline"),
            ("toggleSpeedAction", "speed_lim"),
            ("toggleSpeed100Action", "speed_lim_100"),
            ("toggleSpeed130Action", "speed_lim_130"),
            ("toggleSpeed150Action", "speed_lim_150"),
            ("toggleSpeedKAction", "speed_lim_K"),
            ("toggleProfileAction", "profile"),
            ("toggleKinematicsSpeedLimitTrackAction", "kinematicsSpeedLimitTrack"),
            ("toggleKinematicsSpeedLimitTimeAction", "kinematicsSpeedLimitTime"),
            ("toggleKinematicsDistanceTimeAction", "kinematicsDistanceTime"),
            ("toggleKinematicsForcesAction", "kinematicsForces"),
        ]

        # Keyed by attribute name so updateTexts can retranslate them generically
        self.seriesActionKeys = {}

        for attributeName, languageKey in seriesDefinitions:
            action = QAction(lan.get(languageKey, languageKey), self)

            # Every series toggles on its own, they are deliberately not exclusive
            action.setCheckable(True)
            action.setChecked(True)
            action.setProperty(SERIES_TOGGLE_PROPERTY, True)
            action.triggered.connect(
                lambda isChecked=False, name=attributeName: self.onSeriesToggled(name, isChecked))
            setattr(self, attributeName, action)
            self.seriesActionKeys[attributeName] = languageKey

    # The user switched a series by hand, from now on the choice is theirs
    def onSeriesToggled(self, attributeName, isChecked):
        if attributeName in KINEMATICS_TOGGLES:
            plotKey = dict(zip(KINEMATICS_TOGGLES, ("tachoTrack", "tachoTime", "distTime", "forces")))[attributeName]
            self.kinematicsWidget.setPlotVisible(plotKey, isChecked)
        else:
            self.mainSeriesAction.setChecked(False)
            self.sheetWidget.requestUpdate()
        self.announceSeriesToggle(getattr(self, attributeName), isChecked)

    # Show one permitted speed, one cant and its deficiency, those of the active speed profile
    def syncMainSeries(self):
        if not self.mainSeriesAction.isChecked():
            return
        profileKey = self.profileState.activeProfileKey
        hasDesign = track_elements.hasValues(self.dataStorage.get("LandXML", {}).get("cantPossible"))
        shownSeries = {"cantPossible" if hasDesign else "cant", f"cDef{profileKey}", "curvature",
                       "curvatureBaseline", "profile",
                       "speedLimits" if profileKey == "TTP" else f"speedLimits{profileKey}"}
        for attributeName, seriesKey in SERIES_SAMPLES.items():
            if attributeName not in KINEMATICS_TOGGLES:
                getattr(self, attributeName).setChecked(seriesKey in shownSeries)

    # Report the new visibility of a data series in the status bar
    def announceSeriesToggle(self, action, isChecked):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        stateText = (lan.get("seriesShown", "shown") if isChecked
                     else lan.get("seriesHidden", "hidden"))
        self.showStatusMessage(f"{action.text()}: {stateText}")

    # Sync the units button's caption and tooltip to whichever unit system is currently active
    def updateUnitsActionLabel(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.toggleUnitsAction.setText(lan.get("groupUnits", "Units"))
        self.toggleUnitsAction.setToolTip(
            lan.get("unitsKmhTip", "Units: km/h, km") if self.toggleUnitsAction.isChecked()
            else lan.get("unitsMsTip", "Units: m/s, m"))

    # Refresh the button label and every view that displays a speed or a distance
    def onUnitsToggled(self, checked):
        self.updateUnitsActionLabel()
        self.rebuildLookMenu(self.translationManager.getLanguage(self.currentLanguage))
        self.refreshUnitDependentViews()
        # Units read from the settings at the start are no change of the project
        if self.isRestoringSession:
            return
        self.markProjectModified()
        if getattr(self, "statusBarWidget", None) is not None:
            lan = self.translationManager.getLanguage(self.currentLanguage)
            stateText = lan.get("unitsKmhTip", "Units: km/h, km") if checked \
                else lan.get("unitsMsTip", "Units: m/s, m")
            self.showStatusMessage(stateText)

    # True while the km/h and km unit system is selected
    def isKmhUnits(self):
        return self.toggleUnitsAction.isChecked()

    # Caption of the active speed unit, shared by the reports and the map legend
    def speedUnitLabel(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        return lan.get("unitKmh", "km/h") if self.isKmhUnits() else lan.get("unitMs", "m/s")

    # Caption of the active distance unit
    def distanceUnitLabel(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        return lan.get("unitKm", "km") if self.isKmhUnits() else lan.get("unitM", "m")

    # Turn an internal km/h speed into the displayed unit
    def convertSpeedForDisplay(self, speedKmh):
        return float(speedKmh) if self.isKmhUnits() else float(speedKmh) / 3.6

    # Every plot axis, table column, readout and report that carries a unit
    def refreshUnitDependentViews(self):
        useKmh = self.isKmhUnits()
        self.sheetWidget.setUnitSystem(useKmh)
        self.kinematicsWidget.setUnitSystem(useKmh)

        self.plotKinematics()
        self.plotCant()
        self.plotSpeedLimits()
        self.mapWidget.setUnitSystem(useKmh)
        self.updateMapWithSpeeds()
        self.refreshGeometryReport()
        self.refreshVehicleReport()
        self.refreshSlewReportWindow()

    # Give every ribbon action its line icon or the sample of its data series
    def applyActionIcons(self):
        for attributeName, iconName in ACTION_ICONS.items():
            action = getattr(self, attributeName, None)
            if action is not None:
                action.setIcon(icons.makeIcon(iconName))

        for attributeName, seriesKey in SERIES_SAMPLES.items():
            action = getattr(self, attributeName, None)
            if action is not None:
                action.setIcon(icons.makeLineSample(plot_widgets.penFor(seriesKey)))

    # Every dock of the main window in a stable order, empty before buildDocks runs
    def allDocks(self):
        return tuple(getattr(self, name) for name in PANEL_DOCKS + XML_DOCKS if hasattr(self, name))

    # Build the central stacked viewport holding the map and the report page
    def buildCentralViews(self):
        self.centralStack = QStackedWidget()

        # View 1 is the sheet of the line, the map and every plot over one chainage
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.mapWidget = MapWidget(self, lan)
        self.mapWidget.mapFailed.connect(self.onMapFailed)
        self.sheetWidget = TrackSheetWidget(self.mapWidget, lan, self.refreshSheet)
        self.verificationStrip = VerificationStrip(lan)
        self.verificationStrip.hide()
        sheetPage = QWidget()
        sheetLayout = QVBoxLayout(sheetPage)
        sheetLayout.setContentsMargins(0, 0, 0, 0)
        sheetLayout.setSpacing(0)
        sheetLayout.addWidget(self.sheetWidget, 1)
        sheetLayout.addWidget(self.verificationStrip)
        self.centralStack.addWidget(sheetPage)

        # View 2 is the generated calculation report
        reportPage = QWidget()
        reportLayout = QVBoxLayout(reportPage)
        reportLayout.setContentsMargins(0, 0, 0, 0)
        reportLayout.setSpacing(0)

        self.reportSplitter = QSplitter(Qt.Orientation.Horizontal)
        self.reportGeometryWidget = QPlainTextEdit()
        self.reportGeometryWidget.setReadOnly(True)
        self.reportSplitter.addWidget(self.reportGeometryWidget)
        self.reportVehicleTable = pg.TableWidget(sortable=False)
        self.reportSplitter.addWidget(self.reportVehicleTable)
        self.reportVehicleTable.hide()
        reportLayout.addWidget(self.reportSplitter)

        self.centralStack.addWidget(reportPage)

        # View 3 is the variant comparison dashboard, populated once a batch has run
        self.variantDashboardWidget = VariantDashboardWidget(self.translationManager.getLanguage(self.currentLanguage))
        self.variantDashboardWidget.runRequested.connect(self.openBatchProcessing)
        self.centralStack.addWidget(self.variantDashboardWidget)

        self.centralStack.currentChanged.connect(lambda index: self.updateStatusFacts())
        self.setCentralWidget(self.centralStack)

    # Menu of the series one row of the sheet can show
    def buildRowMenus(self):
        self.enlargeMapAction = QAction(self)
        self.enlargeMapAction.setCheckable(True)
        self.enlargeMapAction.toggled.connect(self.onMapEnlarged)
        rowMenus = {rowKey: QMenu(self) for rowKey in track_sheet.ROW_SHARES if rowKey != track_sheet.ROW_SLEW}
        rowMenus[track_sheet.ROW_MAP].addAction(self.enlargeMapAction)
        rowMenus[track_sheet.ROW_MAP].addAction(self.mapSettingsAction)
        for rowKey in (track_sheet.ROW_CANT, track_sheet.ROW_SPEED):
            rowMenus[rowKey].addAction(self.mainSeriesAction)
            rowMenus[rowKey].addSeparator()
        for attributeName, seriesKey in SERIES_SAMPLES.items():
            rowKey = (track_sheet.ROW_FORCES if attributeName in KINEMATICS_TOGGLES
                      else track_sheet.SERIES_ROWS.get(seriesKey, track_sheet.ROW_PROFILE))
            rowMenus[rowKey].addAction(getattr(self, attributeName))
        return rowMenus

    # Build every dockable panel and arrange the default layout
    def buildDocks(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)

        self.setDockNestingEnabled(True)
        self.setDockOptions(QMainWindow.DockOption.AllowNestedDocks |
                            QMainWindow.DockOption.AllowTabbedDocks |
                            QMainWindow.DockOption.AnimatedDocks)
        # Both columns reach down to the status bar, panels at the bottom open under the sheet only
        self.setCorner(Qt.Corner.BottomLeftCorner, Qt.DockWidgetArea.LeftDockWidgetArea)
        self.setCorner(Qt.Corner.BottomRightCorner, Qt.DockWidgetArea.RightDockWidgetArea)

        def addDock(attributeName, widget, area, refreshCallback=None):
            dock = LazyDockWidget("", attributeName, refreshCallback)
            dock.setWidget(widget)
            self.addDockWidget(area, dock)
            setattr(self, attributeName, dock)
            return dock

        leftArea = Qt.DockWidgetArea.LeftDockWidgetArea
        rightArea = Qt.DockWidgetArea.RightDockWidgetArea
        bottomArea = Qt.DockWidgetArea.BottomDockWidgetArea

        # Left column - steps of the work and the rows of the sheet
        self.leftColumn = LeftColumnWidget(lan, self.buildRowMenus())
        self.leftColumn.workflow.stepTriggered.connect(self.onWorkflowStep)
        self.leftColumn.rowList.rowToggled.connect(self.onSheetRowToggled)
        self.leftColumn.rowList.gridChanged.connect(self.sheetWidget.setGridMode)
        addDock("dockWorkflow", self.leftColumn, leftArea)
        self.workflowTitleBar = ColumnTitleBar()
        self.dockWorkflow.setTitleBarWidget(self.workflowTitleBar)

        # Right column - the element at the cursor and the summary of the run
        self.elementPanel = ElementPanel(lan)
        self.elementPanel.goRequested.connect(self.goToChainage)
        self.elementPanel.verifyToggled.connect(self.onVerifyToggled)
        self.verificationStrip.closeRequested.connect(lambda: self.elementPanel.verifyButton.setChecked(False))
        addDock("dockElement", self.elementPanel, rightArea)
        self.dockElement.setTitleBarWidget(self.elementPanel.titleBar)
        focusChain = (self.elementPanel.previousButton, self.elementPanel.nextButton, self.elementPanel.verifyButton,
                      self.elementPanel.messages[0].goButton)
        for first, second in zip(focusChain, focusChain[1:]):
            QWidget.setTabOrder(first, second)

        self.trackStatsWidget = TrackStatisticsWidget(lan)
        self.trackStatsWidget.vehicleCombo.currentIndexChanged.connect(lambda index: self.refreshRunTable())
        self.sheetWidget.loadRequested.connect(self.openAutodetectXML)
        self.sheetWidget.openRequested.connect(self.openProject)
        self.runPanel = RunPanel(lan, self.trackStatsWidget)
        self.elementPanel.recalculateRequested.connect(lambda: self.recalculateStep(workflow_dock.STEP_CANT))
        self.runPanel.recalculateRequested.connect(lambda: self.recalculateStep(workflow_dock.STEP_RUN))
        addDock("dockTrackStats", self.runPanel, rightArea, self.refreshTrackStatsDock)
        self.dockTrackStats.setTitleBarWidget(self.runPanel.titleBar)
        self.splitDockWidget(self.dockElement, self.dockTrackStats, Qt.Orientation.Vertical)

        # Everything below opens on demand, from the menus of the tab View
        self.kinematicsWidget = KinematicsPlotWidget(lan)
        addDock("dockKinematics", self.kinematicsWidget, bottomArea, self.renderKinematics)

        # Raw and scheduled travel times over pattern, tier, vehicle and direction
        self.scenarioMatrixWidget = ScenarioMatrixWidget(lan)
        self.scenarioMatrixWidget.runRequested.connect(self.openScenarioMatrix)
        self.scenarioMatrixWidget.marginsRequested.connect(self.openScheduleSettings)
        self.scenarioMatrixWidget.rerunRequested.connect(self.rerunScenarioMatrix)
        addDock("dockScenarioMatrix", self.scenarioMatrixWidget, bottomArea, self.refreshScenarioMatrixDock)

        # Documentation panel rendering the project README
        self.helpWidget = HelpWidget(lan)
        addDock("dockHelp", self.helpWidget, bottomArea)

        # XML source viewers with folding support and the parsed tables
        self.textboxRawLandXML = XmlCodeEditor()
        addDock("dockLandXmlRaw", self.textboxRawLandXML, bottomArea)
        self.tableLandXML = pg.TableWidget(sortable=False)
        addDock("dockLandXmlParsed", self.tableLandXML, bottomArea, self.renderTableLandXML)
        self.textboxRawTTP = XmlCodeEditor()
        addDock("dockTtpRaw", self.textboxRawTTP, bottomArea)
        self.tableTTP = pg.TableWidget(sortable=False)
        addDock("dockTtpParsed", self.tableTTP, bottomArea)

        for dock in (self.dockScenarioMatrix, self.dockHelp, *(getattr(self, name) for name in XML_DOCKS)):
            self.tabifyDockWidget(self.dockKinematics, dock)
            dock.hide()
        self.dockKinematics.hide()

        self.updateDockTexts(lan)
        self.sheetWidget.rowsChanged.connect(self.onSheetRowsChanged)
        self.sheetWidget.canvas.elementStepRequested.connect(self.elementPanel.step)

        # Snapshot of the freshly built arrangement used by the reset action
        self.defaultLayoutState = self.saveState(LAYOUT_VERSION)
        self.defaultGeometry = self.saveGeometry()

    def updateDockTexts(self, lan):
        for attributeName, languageKey, fallback in (
                ("dockWorkflow", "dockWorkflow", "Workflow"), ("dockElement", "elementTitle", "Element"),
                ("dockTrackStats", "dockTrackStats", "Track Statistics"),
                ("dockKinematics", "dockKinematics", "Plots - Kinematics"),
                ("dockScenarioMatrix", "dockScenarioMatrix", "Scenario matrix"),
                ("dockHelp", "dockHelp", "Help"),
                ("dockLandXmlRaw", "dockLandXmlRaw", "LandXML - source"),
                ("dockLandXmlParsed", "dockLandXmlParsed", "LandXML - data"),
                ("dockTtpRaw", "dockTtpRaw", "XML TTP - source"),
                ("dockTtpParsed", "dockTtpParsed", "XML TTP - data")):
            dock = getattr(self, attributeName)
            dock.setWindowTitle(lan.get(languageKey, fallback))
            dock.setLanguage(lan)
        self.workflowTitleBar.setTitle(lan.get("dockWorkflow", "Workflow"))
        self.enlargeMapAction.setText(lan.get("sheetMapWhole", "Map over the whole sheet"))

    # Give both columns the width they are designed for, the sheet takes the rest
    def applyColumnSizes(self):
        self.resizeDocks([self.dockWorkflow, self.dockElement], [LEFT_COLUMN_WIDTH, RIGHT_COLUMN_WIDTH],
                         Qt.Orientation.Horizontal)
        self.resizeDocks([self.dockElement, self.dockTrackStats], [ELEMENT_PANEL_HEIGHT, RUN_PANEL_HEIGHT],
                         Qt.Orientation.Vertical)

    # The map takes the whole sheet and shows the whole line in its new size
    def onMapEnlarged(self, isEnlarged):
        self.sheetWidget.setMapEnlarged(isEnlarged)
        if self.mapWidget.alignment:
            QTimer.singleShot(MAP_RESIZE_WAIT_MS, self.mapWidget.fitToTrackExtent)

    # The list on the left and the rows of the sheet always say the same
    def onSheetRowToggled(self, rowKey, isChecked):
        if rowKey == track_sheet.ROW_SLEW:
            self.toggleSlewPlotAction.setChecked(isChecked)
        else:
            self.sheetWidget.setRowVisible(rowKey, isChecked)

    def onSheetRowsChanged(self):
        rows = self.sheetWidget.rows
        availableRows = [rowKey for rowKey in rows
                         if rowKey != track_sheet.ROW_SLEW or self.toggleSlewPlotAction.isEnabled()]
        self.leftColumn.rowList.syncState(rows, self.sheetWidget.canvas.gridMode, availableRows)
        if not rows[track_sheet.ROW_MAP]:
            self.enlargeMapAction.setChecked(False)
        self.updateStatusFacts()

    # Assemble the ribbon tabs from the previously created actions
    def buildRibbon(self):
        self.commandLineEdit = QLineEdit()
        self.commandLineEdit.returnPressed.connect(self.executeCommandLine)
        self.focusCommandShortcut = QShortcut(QKeySequence("Ctrl+K"), self)
        self.focusCommandShortcut.activated.connect(self.focusCommandLine)
        self.ribbonBar = RibbonBar(self.commandLineEdit, self.lookButton)

        def menuButton(attributeName, sections):
            menu = QMenu(self)
            for index, section in enumerate(sections):
                if index:
                    menu.addSeparator()
                for action in section:
                    menu.addAction(action)
            button = self.buildMenuButton("", menu)
            setattr(self, attributeName, button)
            return button

        project = self.ribbonBar.addPage("project", "", "ribbonProject")
        project.addAction(self.newProjectAction, "shortNewProject")
        project.addAction(self.openProjectAction, "shortOpenProject")
        project.addAction(self.saveProjectAction, "shortSaveProject")
        project.addAction(self.saveProjectAsAction, "shortSaveProjectAs")
        project.addMenu(self.recentProjectsButton, "shortRecentProjects")
        project.addSeparator()
        project.addMenu(menuButton("loadMenuButton", (
            (self.autodetectXMLAction, self.openParseLandXMLAction, self.openParseXMLTTPAction),
            (self.openFileAction,))), "shortLoadData", mainIcon="import")
        project.addMenu(menuButton("appendMenuButton", (
            (self.appendAutodetectXMLAction, self.appendLandXMLAction, self.appendXMLTTPAction),)), "shortAppendData")
        project.addMenu(menuButton("clearMenuButton", (
            (self.openPurgeDialogAction,),
            (self.cleanLandXMLDataAction, self.cleanTTPDataAction, self.cleanDataAction))), "shortPurge")
        project.addSeparator()
        project.addAction(self.projectPropertiesAction, "shortProjectProperties")
        project.addAction(self.exportLandXmlAction, "shortExportLandXml")
        project.addSeparator()
        project.addMenu(menuButton("helpMenuButton", ((self.helpAction, self.aboutAction),)), "shortHelp")
        project.addAction(self.openCoypuFeederAction, "shortCoypuFeeder")
        project.addAction(self.exitAction, "shortExit")

        geometry = self.ribbonBar.addPage("geometry", "", "ribbonGeometry")
        geometry.addAction(self.calculateGeometryAction, "shortCalcDesign", mainIcon="calculate")
        geometry.addAction(self.calculateGeometryIAction, "shortCalcAsBuilt")
        geometry.addSeparator()
        geometry.addAction(self.geometrySettingsAction, "shortLimits")
        geometry.addAction(self.designApproachAction, "shortApproach")
        geometry.addAction(self.speedSettingsAction, "shortSpeeds")
        geometry.addSeparator()
        geometry.addAction(self.alignmentOptimizationAction, "shortOptimize")
        geometry.addAction(self.clearOptimizationAction, "shortClearOptimize")
        geometry.addAction(self.slewReportAction, "shortSlewReport")
        geometry.addSeparator()
        geometry.addAction(self.reportGeometryAction, "shortReport")
        geometry.addMenu(menuButton("geometryExportButton", (
            (self.exportGeometryReportAction,), (self.includeSlewSectionAction,))), "shortExport")
        geometry.addMenu(menuButton("clearResultsMenuButton", (
            (self.cleanCalculatedCantsAction, self.cleanCalculatedSpeedsAction),)), "shortPurge")

        simulation = self.ribbonBar.addPage("simulation", "", "ribbonSimulation")
        simulation.addAction(self.calculateTrainSpeedAction, "shortRunSimulation", mainIcon="calculate")
        simulation.addSelector(self.ribbonPatternLabel, self.ribbonPatternCombo)
        simulation.addSelector(self.ribbonProfileSelector.captionLabel, self.ribbonProfileSelector.profileCombo)
        simulation.addAction(self.reverseDirectionAction, "shortRunDirection")
        simulation.addSeparator()
        simulation.addAction(self.vehicleSettingsAction, "shortVehicles")
        simulation.addAction(self.openVehicleCatalogAction, "shortVehicleCatalog")
        simulation.addAction(self.stopsSettingsAction, "shortStops")
        simulation.addAction(self.scheduleSettingsAction, "shortSchedule")
        simulation.addAction(self.scenarioMatrixAction, "shortScenarioMatrix")
        simulation.addSeparator()
        simulation.addMenu(self.reportVehicleButton, "shortReport")
        simulation.addMenu(self.exportVehicleButton, "shortExport")

        batch = self.ribbonBar.addPage("batch", "", "ribbonBatch")
        batch.addAction(self.openBatchProcessingAction, "shortBatch", mainIcon="batch")
        batch.addSeparator()
        batch.addAction(self.showDashboardAction, "shortDashboard")
        batch.addSelector(self.batchVariantLabel, self.batchVariantCombo)
        batch.addAction(self.loadBatchVariantAction, "shortLoadVariant")
        batch.addSeparator()
        batch.addAction(self.exportBatchArchiveAction, "shortBatchExport")

        view = self.ribbonBar.addPage("view", "", "ribbonView")
        view.addAction(self.showMapAction, "viewSheet")
        view.addAction(self.showReportAction, "viewReport")
        view.addAction(self.showDashboardAction, "shortDashboard")
        view.addSeparator()
        view.addMenu(menuButton("panelsMenuButton", (
            [getattr(self, name).toggleViewAction() for name in PANEL_DOCKS],)), "groupPanels")
        view.addMenu(menuButton("xmlMenuButton", (
            [getattr(self, name).toggleViewAction() for name in XML_DOCKS],
            (self.foldAllAction, self.unfoldAllAction))), "shortXmlSource")
        view.addAction(self.resetLayoutAction, "shortResetLayout")
        view.addSeparator()
        view.addAction(self.mapSettingsAction, "shortMap")
        view.addAction(self.openShortcutSettingsAction, "shortShortcuts")
        view.addMenu(menuButton("presetsMenuButton", (
            (self.importPresetsAction, self.exportPresetsAction),)), "groupPresets")

        # Menus of the steps on the left, for a step with more than one action
        self.stepMenus = {}
        for stepKey, actions in (
                (workflow_dock.STEP_GEOMETRY, (self.autodetectXMLAction, self.openParseLandXMLAction,
                                               self.openParseXMLTTPAction)),
                (workflow_dock.STEP_CANT, (self.calculateGeometryAction, self.calculateGeometryIAction,
                                           self.alignmentOptimizationAction)),
                (workflow_dock.STEP_REPORT, (self.reportGeometryAction, self.exportGeometryReportAction,
                                             self.reportVehicleMenu.menuAction(),
                                             self.exportVehicleMenu.menuAction()))):
            self.stepMenus[stepKey] = QMenu(self)
            self.stepMenus[stepKey].addActions(actions)

        # A shortcut works whatever tab is open, not only while the button of its command can be seen
        for command in self.shortcutManager.commands:
            action = getattr(self, command.get("action", ""), None)
            if action is not None:
                self.addAction(action)

        self.ribbonBar.orderFocus()

        # The ribbon replaces the classic menu bar at the top of the window
        self.setMenuWidget(self.ribbonBar)

    # Build the status bar showing the state of the engine and the facts every value depends on
    def buildStatusBar(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)

        self.statusBarWidget = QStatusBar()
        self.statusBarWidget.setSizeGripEnabled(False)
        self.statusBarWidget.setFixedHeight(STATUS_BAR_HEIGHT)
        self.setStatusBar(self.statusBarWidget)

        self.engineStatusText = ""
        self.statusEngineLabel = QLabel()
        self.statusEngineLabel.setProperty("engineState", True)
        self.statusChainageLabel = QLabel()
        self.statusSystemLabel = QLabel()
        self.statusStandardLabel = QLabel()
        self.statusWarningsLabel = QLabel()
        self.statusWarningsLabel.setProperty("warningCount", True)

        # Work is reported here and never by a window, with the button that stops it where it can be stopped
        self.statusProgress = QProgressBar()
        self.statusProgress.setMaximumWidth(140)
        self.statusProgress.setTextVisible(False)
        self.statusProgress.hide()
        self.stopWorkHandler = None
        self.statusStopButton = QPushButton(lan.get("workStop", "Stop"))
        self.statusStopButton.setProperty("compact", True)
        self.statusStopButton.clicked.connect(lambda checked=False: self.stopWork())
        self.statusStopButton.hide()

        for label in (self.statusEngineLabel, self.statusSystemLabel, self.statusStandardLabel,
                      self.statusWarningsLabel):
            self.statusBarWidget.addWidget(label)
        self.statusBarWidget.addPermanentWidget(self.statusProgress)
        self.statusBarWidget.addPermanentWidget(self.statusStopButton)
        self.statusBarWidget.addPermanentWidget(self.statusChainageLabel)
        self.setEngineStatus(lan.get("statusReady", "Ready"))
        self.updateStatusChainage(None)

    # Connect the crosshair signals so graphs, profile, map and status bar stay in sync
    def connectCursorSignals(self):
        self.sheetWidget.canvas.cursorMoved.connect(self.onCursorMoved)
        self.mapWidget.cursorMoved.connect(self.onCursorMoved)
        self.variantDashboardWidget.cursorMoved.connect(self.onCursorMoved)

    # Keep the map settings dialog and the floating map controls in agreement
    def connectMapSignals(self):
        self.mapWidget.controlsPanel.drawModeChanged.connect(self.onMapDrawModeChanged)
        self.mapWidget.setStations(self.collectStations())

    # Remember the style chosen from the floating map controls
    def onMapDrawModeChanged(self, drawMode):
        self.dataStorage.setdefault("settingsData", {})["mapDrawMode"] = drawMode

    # Push the scheduled stops into every view that can show them
    def refreshStations(self):
        stations = self.collectStations()
        self.mapWidget.setStations(stations)
        self.sheetWidget.setStations(stations)
        self.dockTrackStats.requestUpdate()

    # Propagate a chainage to every view regardless of which one produced it
    def onCursorMoved(self, stationKm):
        self.updateStatusChainage(stationKm)
        self.sheetWidget.setCursorStation(stationKm)
        self.showElementAt(stationKm)
        self.mapWidget.setCursorStation(stationKm)
        self.variantDashboardWidget.setCursorStation(stationKm)

    # Render the chainage readout in the status bar
    def updateStatusChainage(self, stationKm):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        label = lan.get("statusChainage", "Chainage")
        if stationKm is None:
            self.statusChainageLabel.setText(f"{label}: {number_format.NO_VALUE_TEXT}")
            return

        if self.isKmhUnits():
            self.statusChainageLabel.setText(f"{label}: {number_format.chainage(stationKm)}")
        else:
            self.statusChainageLabel.setText(
                f"{label}: {number_format.number(stationKm * 1000.0, 1)} {self.distanceUnitLabel()}")

    # Render the core engine state in the status bar
    # Show the progress of a long calculation, and the button that stops it if it has a handler
    def startWork(self, stepCount, stopHandler=None, stopTip=""):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.statusProgress.setMaximum(max(stepCount, 1))
        self.statusProgress.setValue(0)
        self.statusProgress.show()
        self.stopWorkHandler = stopHandler
        self.statusStopButton.setText(lan.get("workStop", "Stop"))
        self.statusStopButton.setToolTip(stopTip or lan.get("matrixCancelTip", "Stops after the current pass"))
        self.statusStopButton.setEnabled(True)
        self.statusStopButton.setVisible(stopHandler is not None)

    # The engines finish the pass they are in, so the button says that it was heard
    def stopWork(self):
        if self.stopWorkHandler is None:
            return
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.statusStopButton.setEnabled(False)
        self.statusStopButton.setText(lan.get("workStopping", "Stopping…"))
        self.stopWorkHandler()

    # Words and bar of one finished pass, which is the number of the one that follows
    def showWork(self, languageKey, fallback, completedCount, totalCount, label=""):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.statusProgress.setMaximum(max(totalCount, 1))
        self.statusProgress.setValue(completedCount)
        text = lan.get(languageKey, fallback).format(index=min(completedCount + 1, totalCount), count=totalCount)
        self.setEngineStatus(f"{text}, {label}" if label else text)

    def endWork(self):
        self.stopWorkHandler = None
        self.statusProgress.hide()
        self.statusStopButton.hide()

    def setEngineStatus(self, text):
        self.engineStatusText = text
        self.showEngineText(text)

    def showEngineText(self, text):
        self.statusEngineLabel.setToolTip(text)
        # A long message must not widen the window, all of it stands in the tooltip
        self.statusEngineLabel.setText(self.statusEngineLabel.fontMetrics().elidedText(
            text, Qt.TextElideMode.ElideRight, int(self.width() * ENGINE_STATUS_SHARE)))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "engineStatusText"):
            self.showEngineText(self.statusEngineLabel.toolTip())

    # Short confirmation in place of the state, which returns after a while
    def showStatusMessage(self, text, timeoutMs=SERIES_STATUS_TIMEOUT):
        self.showEngineText(text)

        def restoreState():
            if self.statusEngineLabel.toolTip() == text:
                self.showEngineText(self.engineStatusText)
        QTimer.singleShot(timeoutMs, restoreState)

    # Coordinate system, standard and the number of places to check
    def updateStatusFacts(self):
        if not hasattr(self, "statusSystemLabel"):
            return
        self.statusSystemLabel.setText(str(self.epsgInput))
        self.statusStandardLabel.setText(self.projectMetadata.get("targetStandard", ""))
        checkCount = len(self.collectChecks())
        self.statusWarningsLabel.setText(self.countText("statusWarnings", checkCount))
        self.statusWarningsLabel.setVisible(checkCount > 0)
        # The sheet shows the chainage itself, elsewhere the status bar has to
        self.statusChainageLabel.setVisible(self.centralStack.currentIndex() != VIEW_MAP
                                            or not self.sheetWidget.rows[track_sheet.ROW_MAP])

    # Text with a number in it, in the form the language uses after that number
    def countText(self, languageKey, count):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        form = "One" if count == 1 else "Few" if 2 <= count <= 4 else "Many"
        return lan.get(f"{languageKey}{form}", "{count}").format(count=count)

    # Resolve and trigger a typed alias or command name, showing feedback in the status bar
    def runTypedCommand(self, typedText):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        targetKm = None if self.shortcutManager.resolveAction(self, typedText) else self.findPlace(typedText)
        if targetKm is not None:
            self.goToChainage(targetKm)
        elif self.shortcutManager.executeTypedCommand(self, typedText):
            self.showStatusMessage(
                f'{lan.get("commandExecuted", "Command executed:")} {typedText}')
        else:
            self.showStatusMessage(
                f'{lan.get("commandUnknown", "Unknown command:")} {typedText}')

    # Chainage of a typed kilometre or of the station whose name starts with or holds the text
    def findPlace(self, typedText):
        starts, ends = track_elements.elementBounds(self.dataStorage.get("LandXML"))
        typedChainage = CHAINAGE_PATTERN.match(typedText.strip())
        if typedChainage and starts.size:
            stationKm = float(typedChainage.group(1).replace(",", "."))
            return stationKm if starts[0] <= stationKm <= ends[-1] else None

        def plain(text):
            decomposed = unicodedata.normalize("NFKD", text.strip().lower())
            return "".join(character for character in decomposed if not unicodedata.combining(character))

        needle = plain(typedText)
        if not needle:
            return None
        stations = [(plain(name), stationKm) for stationKm, name in self.collectStations()]
        for fits in (str.startswith, str.__contains__):
            for name, stationKm in stations:
                if fits(name, needle):
                    return stationKm
        return None

    # Show a chainage on the sheet and leave the cursor standing there
    def goToChainage(self, stationKm):
        self.showMapView()
        self.sheetWidget.canvas.revealChainage(stationKm)
        self.sheetWidget.canvas.moveCursor(stationKm)
        self.sheetWidget.canvas.setCursorHeld(True)

    # Panel of the element under the cursor, drawn again only when the element or its values changed
    def showElementAt(self, stationKm, isForced=False):
        lxml = self.dataStorage.get("LandXML") or {}
        shownIndex = self.elementPanel.info["index"] if self.elementPanel.info else None
        if not isForced and shownIndex == track_elements.elementIndexAt(lxml, stationKm):
            return
        self.elementPanel.showElement(self.dataStorage, stationKm, self.profileState.activeProfileKey,
                                      self.isKmhUnits())
        self.verificationStrip.showElement(self.elementPanel.info, self.projectMetadata.get("targetStandard", ""))

    def onVerifyToggled(self, isChecked):
        self.verificationStrip.setVisible(isChecked)

    def focusCommandLine(self):
        self.commandLineEdit.setFocus(Qt.FocusReason.ShortcutFocusReason)
        self.commandLineEdit.selectAll()

    # Resolve and trigger a typed alias or command name from the command field of the header
    def executeCommandLine(self):
        typedText = self.commandLineEdit.text()
        self.runTypedCommand(typedText)
        self.commandLineEdit.clear()

    # Build the floating HUD command input and install the global keypress interceptor
    def buildFloatingCommandInput(self):
        self.floatingCommandInput = FloatingCommandInput(self.shortcutManager, self)
        self.floatingCommandInput.commandSubmitted.connect(self.runTypedCommand)
        QApplication.instance().installEventFilter(self)

    # Types of focused widgets that already accept free text, never hijacked by the floating HUD
    def isTextEntryWidget(self, widget):
        textEntryTypes = (QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QAbstractItemView)
        return isinstance(widget, textEntryTypes)

    # Decide whether a keypress should open the floating command HUD instead of reaching its widget
    def shouldInterceptForFloatingInput(self, event):
        if not self.shortcutManager.floatingInputEnabled:
            return False
        if QApplication.activeModalWidget() is not None:
            return False
        if event.modifiers() not in (Qt.KeyboardModifier.NoModifier, Qt.KeyboardModifier.ShiftModifier):
            return False
        if not event.text().isalnum():
            return False
        return not self.isTextEntryWidget(QApplication.focusWidget())

    # Show the floating HUD near the cursor, seeded with the character that triggered it
    def startFloatingCommandInput(self, initialCharacter):
        self.floatingCommandInput.openAt(QCursor.pos(), initialCharacter)

    # Intercept alphanumeric keypresses application-wide to launch the floating command HUD
    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.KeyPress and self.shouldInterceptForFloatingInput(event):
            self.startFloatingCommandInput(event.text())
            return True
        return super().eventFilter(watched, event)

    # Apply a theme mode and remember the choice for the next session
    def applyThemeMode(self, mode, variant=theme_manager.VARIANT_NONE):
        self.themeManager.applyTheme(mode, variant)
        self.saveLook()

    # Apply the accent or the chart colours and remember the choice for the next session
    def applyLookColours(self, accent=None, seriesPalette=None):
        self.themeManager.applyColours(accent, seriesPalette)
        self.saveLook()

    # The variant has a key of its own, an older version reading theme/mode still finds light
    def saveLook(self):
        self.appSettings.setValue("theme/mode", self.themeManager.currentMode)
        self.appSettings.setValue("theme/variant", self.themeManager.currentVariant)
        self.appSettings.setValue("theme/accent", self.themeManager.currentAccent)
        self.appSettings.setValue("theme/series", self.themeManager.currentSeriesPalette)

    # Look of the previous session. A user without one starts in the light theme
    def restoreLook(self):
        def savedChoice(settingKey, choices, defaultValue):
            savedValue = self.appSettings.value(settingKey, defaultValue)
            return savedValue if savedValue in choices else defaultValue

        savedMode = savedChoice("theme/mode", (theme_manager.MODE_AUTO, theme_manager.MODE_LIGHT,
                                               theme_manager.MODE_DARK), theme_manager.MODE_LIGHT)
        self.themeManager.currentAccent = savedChoice(
            "theme/accent", design_look.ACCENTS, design_look.DEFAULT_ACCENT)
        self.themeManager.currentSeriesPalette = savedChoice(
            "theme/series", design_look.SERIES_PALETTES, design_look.DEFAULT_SERIES_PALETTE)
        self.themeManager.applyTheme(savedMode, savedChoice(
            "theme/variant", theme_manager.VARIANTS, theme_manager.VARIANT_NONE))

    # React to a theme switch by restyling widgets that hold their own colours
    def onThemeChanged(self, mode):
        isDark = self.themeManager.isDarkActive
        tokens = self.themeManager.currentTokens

        # The theme manager dropped the old icons, new ones match the new foreground colour
        self.applyActionIcons()

        for editor in (self.textboxRawLandXML, self.textboxRawTTP):
            editor.applyTheme(isDark, tokens)

        self.sheetWidget.applyTheme(isDark, tokens)
        self.elementPanel.applyTheme()
        self.verificationStrip.applyTheme()
        self.leftColumn.rowList.applyTheme()
        self.ribbonBar.applyTheme()
        self.kinematicsWidget.applyTheme(isDark, tokens)
        self.helpWidget.applyTheme(isDark, tokens)
        self.mapWidget.applyTheme(isDark, tokens)
        self.variantDashboardWidget.applyTheme(isDark, tokens)
        for action in self.themeGroup.actions():
            action.setChecked(action.data() == self.themeManager.currentMode)
        self.rebuildLookMenu(self.translationManager.getLanguage(self.currentLanguage))

    # A page or script failure belongs in the status bar, it is not the user's mistake
    def onMapFailed(self, message):
        self.setEngineStatus(message)

    # Switch the central viewport to the sheet of the line
    def showMapView(self):
        self.centralStack.setCurrentIndex(VIEW_MAP)
        self.showMapAction.setChecked(True)

    # Switch the central viewport to the report page
    def showReportView(self):
        self.requestWorkflowRefresh()
        self.showReportParts()
        # A background refresh rebuilds the text without pulling the user away from their current view
        if self.isReportRefreshSilent:
            return
        self.centralStack.setCurrentIndex(VIEW_REPORT)
        self.showReportAction.setChecked(True)

    # Only a report that exists takes room, two of them stand side by side in halves
    def showReportParts(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.reportGeometryWidget.setPlaceholderText(lan.get(
            "reportEmpty", "No report yet. Create one with Report on the Geometry or the Simulation tab."))
        hasRunReport = self.reportVehicleTable.columnCount() > 0
        hasGeometryReport = bool(self.reportGeometryWidget.toPlainText())
        wasSideBySide = not self.reportVehicleTable.isHidden() and not self.reportGeometryWidget.isHidden()
        self.reportVehicleTable.setVisible(hasRunReport)
        self.reportGeometryWidget.setVisible(hasGeometryReport or not hasRunReport)
        if hasRunReport and hasGeometryReport and not wasSideBySide:
            self.reportSplitter.setSizes([1000, 1000])

    # Switch the central viewport to the variant comparison dashboard
    def showDashboardView(self):
        self.centralStack.setCurrentIndex(VIEW_DASHBOARD)
        self.showDashboardAction.setChecked(True)

    # Collapse every node in both XML source viewers
    def foldAllXml(self):
        self.textboxRawLandXML.foldAll()
        self.textboxRawTTP.foldAll()

    # Expand every node in both XML source viewers
    def unfoldAllXml(self):
        self.textboxRawLandXML.unfoldAll()
        self.textboxRawTTP.unfoldAll()

    # Push the current data into the sheet
    def refreshSheet(self):
        self.syncMainSeries()
        self.sheetWidget.updateData(self.dataStorage, self.seriesVisibility(), self.profileState.activeProfileKey,
                                    self.optimizationEnvelopeM(), self.collectStations(), self.epsgInput)
        # The cursor starts at the beginning of the line, and after a new line it may stand off it
        canvas = self.sheetWidget.canvas
        starts, ends = track_elements.elementBounds(self.dataStorage.get("LandXML"))
        if starts.size and (canvas.cursorKm is None or not starts[0] <= canvas.cursorKm <= ends[-1]):
            canvas.moveCursor(starts[0])
        self.showElementAt(canvas.cursorKm, isForced=True)

    # Configured d_max of the applied optimization, drives the slew plot threshold lines
    def optimizationEnvelopeM(self):
        summary = self.dataStorage.get("LandXML", {}).get("optimizationSummary") or {}
        return summary.get("dMaxM")

    # Everything that must follow a finished calculation, wired to both calculation signals
    def onCalculationFinished(self):
        self.profileState.refreshAvailability(self.dataStorage)
        self.refreshOptimizationImpact()
        self.refreshGeometryReport()
        self.refreshVehicleReport()
        self.refreshTrackStatsDock()
        self.dockScenarioMatrix.requestUpdate()
        self.requestWorkflowRefresh()

    # Rebuild the geometry report in place, but only once the user has actually opened it
    def refreshGeometryReport(self):
        if not self.lastGeometryReportLines:
            return
        self.isReportRefreshSilent = True
        try:
            self.generateGeometryReport()
        finally:
            self.isReportRefreshSilent = False

    # Rebuild the vehicle report in place for whichever vehicle was last shown
    def refreshVehicleReport(self):
        if self.lastVehicleReportIndex is None:
            return
        self.isReportRefreshSilent = True
        try:
            self.generateVehicleReport(self.lastVehicleReportIndex)
        finally:
            self.isReportRefreshSilent = False

    # Recompute the Track Statistics dock from the current data storage
    def refreshTrackStatsDock(self):
        self.trackStatsWidget.updateStatistics(self.dataStorage, self.getVehicleName,
                                               self.isKmhUnits(),
                                               self.profileState.activeProfileKey)
        self.refreshRunTable()

    # The four figures of the run of the vehicle chosen in the statistics
    def refreshRunTable(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        stats = self.trackStatsWidget
        vehicleIndex = max(0, stats.vehicleCombo.currentIndex())
        lengthKm = stats.computeTrackLength(self.dataStorage)
        speeds, stations = stats.resolveActualSpeedArrays(self.dataStorage, vehicleIndex)
        peak = stats.globalMax(speeds, stations)
        totalTime = (batch_metrics.computeTravelTimeSections(self.dataStorage, vehicleIndex)[0]
                     if speeds is not None else None)
        withHours = number_format.needsHours([totalTime])
        rows = [
            (lan.get("elementLength", "Length"), "L", number_format.NO_VALUE_TEXT if lengthKm is None
             else stats.formatDesignDistance(lengthKm), stats.actualDistanceUnitLabel()),
            (lan.get("runTime", "Running time"), "t", number_format.runningTime(totalTime, withHours=withHours),
             number_format.runningTimeUnit(lan, withHours)),
            (lan.get("runStops", "Stops"), "", str(len(self.collectStations())), ""),
            (lan.get("runTopSpeed", "Highest speed"), "v",
             number_format.NO_VALUE_TEXT if peak is None else stats.formatActualSpeed(peak[0]),
             stats.actualSpeedUnitLabel()),
        ]
        if stats.vehicleCombo.count() > 1:
            rows.insert(0, (lan.get("vehicle", "Vehicle"), None, self.getVehicleName(vehicleIndex)
                            or str(vehicleIndex + 1), ""))
        self.runPanel.table.setRows(rows)

    # Steps, messages and the status bar follow the data. Several changes at once end in one pass
    def requestWorkflowRefresh(self):
        if not self.isWorkflowRefreshScheduled:
            self.isWorkflowRefreshScheduled = True
            QTimer.singleShot(0, self.refreshWorkflow)

    def setStepFailed(self, stepKey, hasFailed):
        (self.failedSteps.add if hasFailed else self.failedSteps.discard)(stepKey)
        self.requestWorkflowRefresh()

    # What the results on screen were calculated with is unknown in an opened project, so they count as current
    def adoptCalculatedInputs(self):
        self.failedSteps.clear()
        self.designCalculatedWith = result_state.designInputs(self.dataStorage, self.lastCalculationMode == "asBuilt")
        self.runCalculatedWith = result_state.runInputs(self.dataStorage, self.projectedTrainStops())

    # Names of the inputs that changed after the calculation of a step, empty for a current result
    def outdatedParts(self, stepKey):
        if stepKey == workflow_dock.STEP_CANT:
            if not track_elements.hasValues((self.dataStorage.get("LandXML") or {}).get("cantPossible")):
                return []
            calculatedWith, current = self.designCalculatedWith, result_state.designInputs(
                self.dataStorage, self.lastCalculationMode == "asBuilt")
        else:
            if not self.hasRunResults():
                return []
            calculatedWith, current = self.runCalculatedWith, result_state.runInputs(
                self.dataStorage, self.projectedTrainStops())
        lan = self.translationManager.getLanguage(self.currentLanguage)
        return [lan.get(f"part{part.capitalize()}", part) for part in result_state.changedParts(calculatedWith, current)]

    def hasRunResults(self):
        return any(track_elements.hasValues(self.dataStorage.get(f"kinematicsStationM_{index}"))
                   for index in range(vehicle_catalog.MAX_VEHICLES))

    def outdatedText(self, parts):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        return lan.get("outdatedText", "Changed after the calculation: {parts}.").format(parts=", ".join(parts))

    def recalculateStep(self, stepKey):
        if stepKey == workflow_dock.STEP_RUN:
            self.calculateTrainSpeed()
        elif self.lastCalculationMode == "asBuilt":
            self.calculateGeometryI()
        else:
            self.calculateGeometry()

    # An out of date result is not written to a file. True when the result of the step is current
    def confirmCurrentResults(self, stepKey):
        parts = self.outdatedParts(stepKey)
        if not parts:
            return True
        lan = self.translationManager.getLanguage(self.currentLanguage)
        if messages.tell(self, lan, messages.KIND_OUTDATED, lan.get("outdatedExport", "The result is out of date"),
                         f'{self.outdatedText(parts)} {lan.get("outdatedExportText", "Calculate it again before you save it to a file.")}',
                         actions=((lan.get("calculateAgain", "Calculate again"), True),)):
            self.recalculateStep(stepKey)
        return False

    # A command needs a result that is not there yet
    def tellNoResults(self, stepKey):
        if not self.requireLine():
            return
        lan = self.translationManager.getLanguage(self.currentLanguage)
        action = self.calculateTrainSpeedAction if stepKey == workflow_dock.STEP_RUN else self.calculateGeometryAction
        if stepKey == workflow_dock.STEP_CANT and track_elements.hasValues(self.dataStorage["LandXML"].get("cantPossible")):
            action = self.reportGeometryAction
        if messages.tell(self, lan, messages.KIND_NEWS, lan.get("no_data", "No data available. Calculate values first."),
                         actions=((action.text(), True),)):
            action.trigger()

    # Places the user should look at, as the panel of the element shows them
    def collectChecks(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        lxml = self.dataStorage.get("LandXML") or {}
        profileKey = self.profileState.activeProfileKey
        speedFactor = 1.0 if self.isKmhUnits() else 1.0 / 3.6
        checks = []
        for drop in track_elements.shortSpeedDrops(self.dataStorage, profileKey):
            elementIndex = track_elements.elementIndexAt(lxml, (drop["startKm"] + drop["endKm"]) / 2)
            title = (lan.get("checkPlace", "Check the speed") if elementIndex is None
                     else lan.get("checkElement", "Check element {index}").format(index=elementIndex + 1))
            text = lan.get("checkShortDrop", "{profile} falls from {before} to {after} {unit} over {length} m.").format(
                profile=profile_state.profileShortName(profileKey),
                before=number_format.number(drop["fromKmh"] * speedFactor),
                after=number_format.number(drop["toKmh"] * speedFactor),
                # The invisible joiner keeps km/h on one line
                unit=self.speedUnitLabel().replace("/", "\u2060/\u2060"),
                length=number_format.number(max(1.0, drop["lengthM"])))
            middleKm = (drop["startKm"] + drop["endKm"]) / 2
            checks.append((title, text, middleKm, lan.get("checkGo", "Go to {place}").format(
                place=number_format.chainage(middleKm))))
        if self.unconvergedProfiles():
            checks.append((lan.get("checkDesign", "Check the cant design"),
                           lan.get("checkNotConverged", "The design is provisional for {profiles}.").format(
                               profiles=", ".join(self.unconvergedProfiles())), None, ""))
        for vehicleIndex, warningKey in self.collectSimulationWarnings():
            checks.append((lan.get("checkRun", "Check the run"),
                           f"{self.getVehicleName(vehicleIndex) or vehicleIndex + 1}: "
                           f"{self.simulationWarningTexts().get(warningKey, warningKey)}", None, ""))
        return checks

    # State and result of every step, read from the data so a reopened project shows them too
    def refreshWorkflow(self):
        self.isWorkflowRefreshScheduled = False
        lan = self.translationManager.getLanguage(self.currentLanguage)
        lxml = self.dataStorage.get("LandXML") or {}
        done, waiting, warning = (workflow_dock.STATE_DONE, workflow_dock.STATE_WAITING, workflow_dock.STATE_WARNING)
        checks = self.collectChecks()
        elementCount = track_elements.elementCount(lxml)
        stopCount = len(self.collectStations())
        vehicles = profile_state.vehicleSettingsList(self.dataStorage)
        names = [self.getVehicleName(index) for index in range(len(vehicles))]
        hasDesign = track_elements.hasValues(lxml.get("cantPossible"))
        hasRun = self.hasRunResults()
        hasReport = bool(hasDesign and self.lastGeometryReportLines) or bool(
            hasRun and self.lastVehicleReportIndex is not None)
        checkText = lan.get("stepDoneCheck", "Done, {count} to check").format(count=len(checks))
        doneText = lan.get("stepDone", "Done")
        steps = {
            workflow_dock.STEP_GEOMETRY: (done, self.countText("stepElements", elementCount)) if elementCount
            else (waiting, lan.get("stepGeometryWaiting", "Load LandXML")),
            workflow_dock.STEP_STOPS: (done, self.countText("stepStops", stopCount)) if stopCount
            else (waiting, lan.get("stepStopsWaiting", "None yet")),
            workflow_dock.STEP_VEHICLE: (done, ", ".join(name or f'{lan.get("vehicle", "Vehicle")} {index + 1}' for index, name in enumerate(names)))
            if vehicles else (waiting, lan.get("stepVehicleWaiting", "None yet")),
            workflow_dock.STEP_CANT: (warning, lan.get("stepProvisional", "Provisional")) if self.unconvergedProfiles()
            else (done, "V100, V130, V150, VK") if hasDesign else (waiting, lan.get("stepCantWaiting", "Not yet")),
            workflow_dock.STEP_RUN: (waiting, lan.get("stepRunWaiting", "Not yet")) if not hasRun
            else (warning, checkText) if checks else (done, doneText),
            workflow_dock.STEP_REPORT: (done, doneText) if hasReport
            else (waiting, lan.get("stepReportWaiting", "Not created yet")),
        }
        # A result that is out of date keeps its numbers and loses its tick
        outdatedParts = {stepKey: self.outdatedParts(stepKey)
                         for stepKey in (workflow_dock.STEP_CANT, workflow_dock.STEP_RUN)}
        outdatedTitle = lan.get("outdatedTitle", "Out of date")
        for stepKey, parts in outdatedParts.items():
            if parts:
                steps[stepKey] = (workflow_dock.STATE_OUTDATED, f'{outdatedTitle}, {", ".join(parts)}')
        if hasReport and any(outdatedParts.values()):
            steps[workflow_dock.STEP_REPORT] = (workflow_dock.STATE_OUTDATED, outdatedTitle)
        for stepKey in self.failedSteps:
            steps[stepKey] = (workflow_dock.STATE_ERROR, lan.get("stepFailed", "Failed"))
        if self.simulationController.isRunning():
            steps[workflow_dock.STEP_RUN] = (workflow_dock.STATE_RUNNING, lan.get("stepRunning", "Running, {index} of {count}").format(
                index=min(self.statusProgress.value() + 1, self.statusProgress.maximum()), count=self.statusProgress.maximum()))
        self.leftColumn.workflow.setSteps(steps)
        calculateAgain = lan.get("calculateAgain", "Calculate again")
        for panel, stepKey, titleText in (
                (self.elementPanel, workflow_dock.STEP_CANT, lan.get("outdatedCant", "The cant design is out of date")),
                (self.runPanel, workflow_dock.STEP_RUN, lan.get("outdatedRun", "The run is out of date"))):
            parts = outdatedParts[stepKey]
            panel.setOutdated(bool(parts), titleText, self.outdatedText(parts), calculateAgain)
        self.sheetWidget.setOutdated(bool(outdatedParts[workflow_dock.STEP_CANT]), bool(outdatedParts[workflow_dock.STEP_RUN]))
        self.refreshEmptyStates(elementCount, hasRun)
        self.elementPanel.setMessages(checks)
        self.updateStatusFacts()

    # What to do first where there is nothing to show yet
    def refreshEmptyStates(self, elementCount, hasRun):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        hasSpeedFile = track_elements.hasValues(self.dataStorage.get("speedLimits"))
        self.sheetWidget.setEmpty(not elementCount and not hasSpeedFile)
        if not elementCount:
            self.runPanel.setEmpty(lan.get("elementNoLine", "Load the geometry of a line first."))
        elif hasRun or self.simulationController.isRunning():
            self.runPanel.setEmpty("")
        elif any(profile_state.hasProfileData(self.dataStorage, profileKey) for profileKey in profile_state.PROFILE_KEYS):
            self.runPanel.setEmpty(lan.get("runEmpty", "The run is not calculated yet."), self.calculateTrainSpeedAction,
                                   lan.get("calculateRunButton", "Calculate the run"))
        else:
            self.runPanel.setEmpty(lan.get("runNeedsCant", "The run needs permitted speeds, design the cant first."),
                                   self.calculateGeometryAction, lan.get("designCantButton", "Design the cant"))

    # Map every series toggle action onto the series key used by the plots
    def seriesVisibility(self):
        visibilityKeys = {
            "cant": self.toggleCantAction,
            "cantPossible": self.toggleCantPossibleAction,
            "cDef100": self.toggleCDef100Action,
            "cDef130": self.toggleCDef130Action,
            "cDef150": self.toggleCDef150Action,
            "cDefK": self.toggleCDefKAction,
            "cantDef100": self.toggleCantDef100Action,
            "cantDef130": self.toggleCantDef130Action,
            "cantDef150": self.toggleCantDef150Action,
            "cantDefK": self.toggleCantDefKAction,
            "curvature": self.toggleCurvatureAction,
            "curvatureBaseline": self.toggleCurvatureBaselineAction,
            "profile": self.toggleProfileAction,
            "speedLimits": self.toggleSpeedAction,
            "speedLimits100": self.toggleSpeed100Action,
            "speedLimits130": self.toggleSpeed130Action,
            "speedLimits150": self.toggleSpeed150Action,
            "speedLimitsK": self.toggleSpeedKAction,
            "kinematicsSpeedLimitTrack": self.toggleKinematicsSpeedLimitTrackAction,
            "kinematicsSpeedLimitTime": self.toggleKinematicsSpeedLimitTimeAction,
            "kinematicsDistanceTime": self.toggleKinematicsDistanceTimeAction,
            "kinematicsForces": self.toggleKinematicsForcesAction,
        }
        return {seriesKey: action.isChecked() for seriesKey, action in visibilityKeys.items()}

    # Scheduled stops are entered against the imported chainage, so they follow the active alignment
    def projectedTrainStops(self):
        lxml = self.dataStorage.get("LandXML", {})
        projectedStops = []
        for stop in self.dataStorage.get("settingsData", {}).get("trainStops", []):
            projectedStop = list(stop)
            try:
                projectedStop[0] = geometry_engine.projectChainageKm(lxml, float(stop[0]))
            except (IndexError, ValueError, TypeError):
                continue
            projectedStops.append(projectedStop)
        return projectedStops

    # Build the chainage and name pairs of every scheduled stop, on the active stationing
    def collectStations(self):
        stations = []
        for stop in self.projectedTrainStops():
            try:
                stationKm = float(stop[0])
            except (IndexError, ValueError, TypeError):
                continue
            stations.append((stationKm, str(stop[2]) if len(stop) > 2 else ""))
        return stations

    # Dispatchers keep the existing call sites while honouring the lazy docks
    def plotCant(self):
        self.sheetWidget.requestUpdate()
        self.dockTrackStats.requestUpdate()

    def plotCurvature(self):
        self.sheetWidget.requestUpdate()

    def plotSpeedLimits(self):
        self.sheetWidget.requestUpdate()
        self.dockTrackStats.requestUpdate()

    def plotProfile(self):
        self.sheetWidget.requestUpdate()

    def plotKinematics(self):
        self.dockKinematics.requestUpdate()
        self.sheetWidget.requestUpdate()
        self.dockTrackStats.requestUpdate()

    # Run the action belonging to a workflow step, or offer them when the step has more
    def onWorkflowStep(self, stepKey):
        if stepKey in self.stepMenus:
            button = self.leftColumn.workflow.stepButtons[stepKey]
            self.stepMenus[stepKey].popup(button.mapToGlobal(button.rect().topRight()))
            return
        {workflow_dock.STEP_STOPS: self.openStopsSettings,
         workflow_dock.STEP_VEHICLE: self.openVehicleSettings,
         workflow_dock.STEP_RUN: self.calculateTrainSpeed}[stepKey]()

    # Restore geometry, dock state, theme and language from the previous session
    def restoreSession(self):
        savedLanguage = self.appSettings.value("ui/language", "en")
        if savedLanguage in self.translationManager.availableLanguageCodes():
            self.currentLanguage = savedLanguage
            self.applyLanguageFormat()

        savedGeometry = self.appSettings.value("layout/geometry")
        if savedGeometry is not None:
            self.restoreGeometry(savedGeometry)

        # The older window keeps its arrangement under layout/state, this one has a key of its own
        savedState = self.appSettings.value("layout/sheetState")
        if savedState is None or not self.restoreState(savedState, LAYOUT_VERSION):
            QTimer.singleShot(0, self.applyColumnSizes)
        self.restoreSheetRows()

        self.restoreLook()

        savedUnitsKmh = self.appSettings.value("units/kmh", True, type=bool)
        self.isRestoringSession = True
        self.toggleUnitsAction.setChecked(savedUnitsKmh)
        self.isRestoringSession = False

        self.updateTexts()

    # Persist geometry and dock state so the next launch reopens the same layout
    def saveSession(self):
        self.appSettings.setValue("layout/geometry", self.saveGeometry())
        self.appSettings.setValue("layout/sheetState", self.saveState(LAYOUT_VERSION))
        self.appSettings.setValue("sheet/rows", ",".join(
            rowKey for rowKey, isShown in self.sheetWidget.rows.items()
            if isShown and rowKey != track_sheet.ROW_SLEW))
        self.appSettings.setValue("sheet/grid", self.sheetWidget.canvas.gridMode)
        self.appSettings.setValue("ui/language", self.currentLanguage)
        self.saveLook()
        self.appSettings.setValue("units/kmh", self.toggleUnitsAction.isChecked())


    # Rows and grid the user left on the sheet. The slews are left out, they belong to a project
    def restoreSheetRows(self):
        savedRows = self.appSettings.value("sheet/rows")
        if isinstance(savedRows, str) and savedRows:
            for rowKey in track_sheet.ROW_SHARES:
                if rowKey != track_sheet.ROW_SLEW:
                    self.sheetWidget.setRowVisible(rowKey, rowKey in savedRows.split(","))
        savedGrid = self.appSettings.value("sheet/grid")
        if savedGrid in track_sheet.GRID_MODES:
            self.sheetWidget.setGridMode(savedGrid)
        self.onSheetRowsChanged()

    # Window title carries the project file name and an asterisk while changes are unsaved
    def updateWindowTitle(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        projectName = (Path(self.currentProjectPath).name if self.currentProjectPath
                       else lan.get("untitledProject", "Untitled.coypu"))
        title = f"{lan['app_title']} – {projectName}{' *' if self.isProjectModified else ''}"
        self.setWindowTitle(title)
        lineName = " ".join(str(self.projectMetadata.get(key, "")).strip()
                            for key in ("lineNumber", "lineName")).strip()
        shownName = lineName or Path(projectName).stem
        self.ribbonBar.setProjectName(f"{shownName} *" if self.isProjectModified else shownName)

    # Flag the project as dirty, called by every operation that changes persisted state
    def markProjectModified(self):
        if not self.isProjectModified:
            self.isProjectModified = True
            self.updateWindowTitle()
        self.requestWorkflowRefresh()

    # Clear the dirty flag after a successful save, a load or a fresh project
    def clearProjectModified(self):
        self.isProjectModified = False
        self.updateWindowTitle()
        self.requestWorkflowRefresh()

    # Switch the central viewport to a saved index, keeping the ribbon toggle in sync
    def restoreCentralView(self, viewIndex):
        viewHandlers = {VIEW_MAP: self.showMapView, VIEW_REPORT: self.showReportView,
                        VIEW_DASHBOARD: self.showDashboardView}
        viewHandlers.get(viewIndex, self.showMapView)()

    # Extended project metadata, reachable from the ribbon, the HUD and every new project
    def openProjectProperties(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        dialog = ProjectMetadataDialog(self.projectMetadata, lan, self)
        if dialog.exec():
            self.projectMetadata = dialog.getMetadata()
            self.markProjectModified()
            self.showStatusMessage(
                lan.get("statusMetadataSaved", "Project properties updated"))

    # Ask before throwing away unsaved work, returning False when the user backs out
    def confirmDiscardChanges(self):
        if not self.isProjectModified:
            return True

        lan = self.translationManager.getLanguage(self.currentLanguage)
        answer = QMessageBox.question(
            self, lan.get("unsavedChangesTitle", "Unsaved changes"),
            lan.get("unsavedChangesPrompt",
                    "This project has unsaved changes. Save them before continuing?"),
            QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard
            | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Save)

        if answer == QMessageBox.StandardButton.Cancel:
            return False
        if answer == QMessageBox.StandardButton.Save:
            return self.saveProject()
        return True

    # Start an empty project and immediately ask for its identification
    def newProject(self):
        if self.raisePendingSeamReview() or self.warnIfCalculationRunning():
            return
        if not self.confirmDiscardChanges():
            return
        # Rebuilding the map inside the closing confirm dialog crashes the embedded web view
        QTimer.singleShot(0, self.startNewProject)

    # Wipe every dataset, forget the current file and prompt for the new project metadata
    def startNewProject(self):
        self.performCompleteReset()
        self.mapWidget.clearViewState()
        self.currentProjectPath = None
        self.projectMetadata = project_metadata.buildDefaultMetadata()
        self.discardRecoverySnapshot()
        self.clearProjectModified()
        self.openProjectProperties()

    # File name suggested by the Save As dialog, derived from the project title
    def suggestProjectFileName(self):
        title = self.projectMetadata.get("projectTitle", "").strip()
        slug = batch_export.slugifyLabel(title) if title else "untitled"
        return f"{slug}{project_file.PROJECT_EXTENSION}"

    # Save to the current file, falling back to Save As while the project has no path yet
    def saveProject(self):
        if not self.currentProjectPath:
            return self.saveProjectAs()
        return self.writeProjectTo(self.currentProjectPath)

    # Ask for a target path and save the project there, adopting it as the current file
    def saveProjectAs(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        suggestedPath = (self.currentProjectPath if self.currentProjectPath
                         else self.suggestProjectFileName())
        filepath, _ = QFileDialog.getSaveFileName(
            self, lan.get("saveProjectAs", "Save Project As..."), suggestedPath,
            lan.get("projectFileFilter", "COYPU Project (*.coypu)"))
        if not filepath:
            return False
        if not filepath.lower().endswith(project_file.PROJECT_EXTENSION):
            filepath += project_file.PROJECT_EXTENSION
        return self.writeProjectTo(filepath)

    # Build the Karto dataset text and point the payload at it only when it exists, a failure is announced
    def prepareKartoDataset(self, payload, announceFailure):
        kartoDataset = self.projectFileManager.collectKartoDataset(self)
        if kartoDataset:
            self.projectFileManager.attachKartoPointer(payload)
        elif announceFailure:
            lan = self.translationManager.getLanguage(self.currentLanguage)
            self.showStatusMessage(
                lan.get("statusKartoFailed", "The Karto dataset could not be built, the project was saved without it"),
                SERIES_STATUS_TIMEOUT * 2)
        return kartoDataset

    # Serialize the whole live project into one .coypu archive
    def writeProjectTo(self, filepath):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        try:
            payload = self.projectFileManager.buildProjectPayload(self)
            rawAssets = self.projectFileManager.collectRawAssets(self)
            kartoDataset = self.prepareKartoDataset(payload, True)
            self.projectFileManager.writeProjectArchive(filepath, payload, rawAssets, kartoDataset)
        except Exception as saveError:
            self.setEngineStatus(lan.get("projectNotSaved", "The project was not saved"))
            nextStep = messages.tellFailure(
                self, lan, lan.get("projectNotSaved", "The project was not saved"),
                f'{filepath}\n{lan.get("projectNotSavedText", "Your changes are only in the memory so far.")}', saveError,
                ((lan.get("saveElsewhere", "Save elsewhere…"), self.saveProjectAs),
                 (lan.get("tryAgain", "Try again"), lambda: self.writeProjectTo(filepath))))
            return bool(nextStep and nextStep())

        self.currentProjectPath = str(filepath)
        self.recentProjectsStore.rememberProject(filepath)
        self.rebuildRecentProjectsMenu()
        self.discardRecoverySnapshot()
        self.clearProjectModified()
        self.showStatusMessage(
            lan.get("statusProjectSaved", "Project saved"))
        self.setEngineStatus(f"{lan.get('statusProjectSaved', 'Project saved')}: {filepath}")
        return True

    # Pick a .coypu archive and load it over the current session
    def openProject(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        if self.warnIfCalculationRunning() or not self.confirmDiscardChanges():
            return
        filepath, _ = QFileDialog.getOpenFileName(
            self, lan.get("openProject", "Open Project..."), "",
            lan.get("projectFileFilter", "COYPU Project (*.coypu)"))
        if not filepath:
            return
        # Deferred so the closing file dialog never overlaps the folium rebuild
        QTimer.singleShot(0, lambda: self.loadProjectFile(filepath))

    # Read one .coypu archive and rebuild every dataset, dock, plot and the map from it
    def loadProjectFile(self, filepath, adoptPath=True):
        if self.raisePendingSeamReview() or self.warnIfCalculationRunning():
            return False
        lan = self.translationManager.getLanguage(self.currentLanguage)
        try:
            payload, rawAssets = self.projectFileManager.readProjectArchive(filepath)
            self.projectFileManager.applyProjectPayload(self, payload, rawAssets)
        except Exception as loadError:
            if messages.tellUnreadableFile(
                    self, lan, filepath, loadError,
                    lan.get("projectUnreadableText", "Choose another project, or a backup of this one.")):
                QTimer.singleShot(0, self.openProject)
            return False

        if adoptPath:
            self.currentProjectPath = str(filepath)
            self.recentProjectsStore.rememberProject(filepath)

        self.refreshAfterProjectLoad()
        self.adoptCalculatedInputs()
        self.clearProjectModified()
        self.showStatusMessage(
            lan.get("statusProjectLoaded", "Project loaded"))
        self.setEngineStatus(f"{lan.get('statusProjectLoaded', 'Project loaded')}: {filepath}")
        return True

    # Rebuild every table, source viewer, plot and the map from freshly loaded project data
    def refreshAfterProjectLoad(self):
        lxml = self.dataStorage.get("LandXML", {})
        self.seedProfileCacheFromStorage()

        self.updateTableLandXML(lxml)
        self.tableTTP.setData({
            "stationSpeedLimits": self.dataStorage.get("stationSpeedLimits", []),
            "speedLimits": self.dataStorage.get("speedLimits", []),
        })
        self.refreshLandXmlSourceText()
        self.refreshTtpSourceText()
        self.reportGeometryWidget.setPlainText("\n".join(self.lastGeometryReportLines))

        self.rebuildVehicleReportMenus()
        self.rebuildRecentProjectsMenu()
        self.refreshPatternCombo()
        self.refreshStations()
        self.updateOptimizationActionState()
        self.toggleSlewPlotAction.setChecked(bool(lxml.get("slewProfileOffsetMm") is not None
                                                  and len(lxml.get("slewProfileOffsetMm", [])) > 0))
        self.applyStoredRunDirection()
        self.plotCant()
        self.plotCurvature()
        self.plotProfile()
        self.plotSpeedLimits()
        self.plotKinematics()
        self.refreshTrackStatsDock()
        self.dockScenarioMatrix.requestUpdate()

        if lxml.get("alignmentCoordinates"):
            self.updateMapWithSpeeds()
        else:
            self.mapWidget.resetMap()

        self.updateTexts()

    # Rebuild the recent projects submenu from the persisted list, newest first
    def rebuildRecentProjectsMenu(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.recentProjectsMenu.clear()

        recentPaths = self.recentProjectsStore.recentProjects()
        if not recentPaths:
            emptyAction = self.recentProjectsMenu.addAction(
                lan.get("recentProjectsEmpty", "No recent projects"))
            emptyAction.setEnabled(False)
            return

        for projectPath in recentPaths:
            entryAction = self.recentProjectsMenu.addAction(Path(projectPath).name)
            entryAction.setToolTip(projectPath)
            entryAction.triggered.connect(
                lambda checked=False, path=projectPath: self.openRecentProject(path))

        self.recentProjectsMenu.addSeparator()
        clearAction = self.recentProjectsMenu.addAction(
            lan.get("recentProjectsClear", "Clear list"))
        clearAction.triggered.connect(self.clearRecentProjects)

    # Open one entry of the recent projects submenu with the usual unsaved changes guard
    def openRecentProject(self, projectPath):
        if self.warnIfCalculationRunning() or not self.confirmDiscardChanges():
            return
        QTimer.singleShot(0, lambda: self.loadProjectFile(projectPath))

    # Forget every remembered project, used when the list points at moved files
    def clearRecentProjects(self):
        self.recentProjectsStore.clearProjects()
        self.rebuildRecentProjectsMenu()

    # File name suggested by the LandXML export dialog
    def suggestExportFileName(self):
        title = self.projectMetadata.get("projectTitle", "").strip()
        slug = batch_export.slugifyLabel(title) if title else "alignment"
        return f"COYPU_{slug}.xml"

    # Write the merged alignment, its optimized cant and its vertical profile as LandXML 1.2
    def exportLandXml(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        lxml = self.dataStorage.get("LandXML", {})
        if len(lxml.get("stationHorizontal", [])) == 0:
            self.requireLine()
            return
        if not self.confirmCurrentResults(workflow_dock.STEP_CANT):
            return

        filepath, _ = QFileDialog.getSaveFileName(
            self, lan.get("exportLandXml", "Export Alignment to LandXML..."),
            self.suggestExportFileName(), lan.get("landXmlFileFilter", "LandXML (*.xml)"))
        if not filepath:
            return

        try:
            elementCount = landxml_exporter.exportAlignmentToFile(
                filepath, lxml, self.projectMetadata, self.dataStorage.get("settingsData", {}))
        except Exception as exportError:
            if messages.tellUnwritableFile(self, lan, filepath, exportError):
                self.exportLandXml()
            return

        successText = lan.get("landXmlExportDone", "Alignment exported to LandXML")
        elementsText = lan.get("landXmlExportElements", "Geometry elements")
        self.setEngineStatus(f"{successText}: {filepath}. {elementsText}: {elementCount}")

    # Path the background recovery snapshot is written to for the current project
    def recoverySnapshotPath(self):
        return project_file.recoveryPathFor(self.currentProjectPath)

    # Background recovery snapshot, skipped whenever there is nothing unsaved to protect
    def performAutoSave(self):
        if not self.isProjectModified:
            return

        lan = self.translationManager.getLanguage(self.currentLanguage)
        snapshotPath = self.recoverySnapshotPath()
        try:
            payload = self.projectFileManager.buildProjectPayload(self)
            rawAssets = self.projectFileManager.collectRawAssets(self)
            kartoDataset = self.prepareKartoDataset(payload, False)
            self.projectFileManager.writeProjectArchive(snapshotPath, payload, rawAssets, kartoDataset)
        except Exception:
            # A failed snapshot must never interrupt the user, the next tick simply tries again
            return

        self.appSettings.setValue(project_file.RECOVERY_PATH_SETTING, str(snapshotPath))
        self.showStatusMessage(
            lan.get("statusAutoSaved", "Recovery snapshot saved"))

    # Delete the recovery snapshot and its marker once the work is safely saved or discarded
    def discardRecoverySnapshot(self):
        storedPath = self.appSettings.value(project_file.RECOVERY_PATH_SETTING, "")
        candidatePaths = {str(self.recoverySnapshotPath())}
        if storedPath:
            candidatePaths.add(str(storedPath))

        for candidatePath in candidatePaths:
            try:
                Path(candidatePath).unlink(missing_ok=True)
            except OSError:
                continue
        self.appSettings.remove(project_file.RECOVERY_PATH_SETTING)

    # Offer the snapshot a crashed session left behind, once, right after startup
    def promptRecoveryIfAvailable(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        storedPath = self.appSettings.value(project_file.RECOVERY_PATH_SETTING, "")
        candidatePath = Path(storedPath) if storedPath else project_file.recoveryPathFor(None)
        if not candidatePath.is_file():
            return

        promptText = lan.get("recoveryPrompt",
                             "An unsaved recovery snapshot was found. Restore it?")
        answer = QMessageBox.question(
            self, lan.get("recoveryTitle", "Recover Project"),
            f"{promptText}\n{candidatePath}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes)
        if answer != QMessageBox.StandardButton.Yes:
            self.discardRecoverySnapshot()
            return

        if not self.loadProjectFile(str(candidatePath), adoptPath=False):
            return

        # A snapshot is not the project file itself, so the restored work stays unsaved
        self.currentProjectPath = self.originalProjectPathFor(candidatePath)
        self.markProjectModified()

    # Project file a recovery snapshot belongs to, or None for the untitled snapshot
    def originalProjectPathFor(self, snapshotPath):
        snapshotText = str(snapshotPath)
        if not snapshotText.endswith(project_file.RECOVERY_SUFFIX):
            return None
        originalPath = Path(snapshotText[:-len(project_file.RECOVERY_SUFFIX)])
        return str(originalPath) if originalPath.is_file() else None

    # Return every dock to the arrangement captured right after construction
    def resetLayout(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)

        answer = QMessageBox.question(
            self, lan.get("resetLayout", "Reset Layout"),
            lan.get("resetLayoutConfirm",
                    "Are you sure you want to reset all windows and docks "
                    "to their default layout?"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if answer != QMessageBox.StandardButton.Yes:
            return

        # Rebuilding the dock layout inside the closing dialog crashes the web view
        QTimer.singleShot(0, self.applyDefaultLayout)

    # Restore the captured default arrangement and confirm it in the status bar
    def applyDefaultLayout(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)

        self.restoreGeometry(self.defaultGeometry)
        self.restoreState(self.defaultLayoutState, LAYOUT_VERSION)
        QTimer.singleShot(0, self.applyColumnSizes)
        self.enlargeMapAction.setChecked(False)
        for rowKey in track_sheet.ROW_SHARES:
            if rowKey != track_sheet.ROW_SLEW:
                self.sheetWidget.setRowVisible(rowKey, rowKey in track_sheet.DEFAULT_ROWS)
        self.sheetWidget.setGridMode(track_sheet.GRID_COARSE)
        self.showStatusMessage(
            lan.get("statusLayoutReset", "Window layout restored to defaults"))

    def closeEvent(self, event):
        if not self.confirmDiscardChanges():
            event.ignore()
            return
        if self.batchController.isRunning():
            self.batchController.cancelBatch()
            self.batchController.waitForFinish()
        if self.optimizationController.isRunning():
            self.optimizationController.cancelOptimization()
            self.optimizationController.waitForFinish()
        if self.simulationController.isRunning():
            self.simulationController.cancelSimulation()
            self.simulationController.waitForFinish()
        if self.scenarioMatrixController.isRunning():
            self.scenarioMatrixController.cancelMatrix()
            self.scenarioMatrixController.waitForFinish()
        self.autoSaveTimer.stop()
        self.discardRecoverySnapshot()
        self.saveSession()
        super().closeEvent(event)

    # Change language function
    # Numbers and the standard Qt buttons follow the language, call before any text is built
    def applyLanguageFormat(self):
        number_format.setLanguage(self.currentLanguage)
        application = QApplication.instance()
        if self.qtTranslator is not None:
            application.removeTranslator(self.qtTranslator)
        self.qtTranslator = QTranslator(self)
        languagePart = number_format.qtLocaleName().split("_")[0]
        if self.qtTranslator.load(f"qtbase_{languagePart}",
                                  QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)):
            application.installTranslator(self.qtTranslator)

    def changeLanguage(self, langCode):
        self.currentLanguage = langCode
        self.applyLanguageFormat()
        self.appSettings.setValue("ui/language", langCode)
        self.updateTexts()

    def updateTexts(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)

        self.updateWindowTitle()

        # Native project actions
        self.newProjectAction.setText(lan.get("newProject", "New Project"))
        self.openProjectAction.setText(lan.get("openProject", "Open Project..."))
        self.saveProjectAction.setText(lan.get("saveProject", "Save Project"))
        self.saveProjectAsAction.setText(lan.get("saveProjectAs", "Save Project As..."))
        self.projectPropertiesAction.setText(lan.get("projectProperties", "Project Properties..."))
        self.exportLandXmlAction.setText(lan.get("exportLandXml", "Export Alignment to LandXML..."))
        self.rebuildRecentProjectsMenu()

        # File actions
        self.openFileAction.setText(lan["open_file"])
        self.autodetectXMLAction.setText(lan["autodetect"])
        self.autodetectXMLAction.setStatusTip(lan["autodetect_tip"])
        self.appendAutodetectXMLAction.setText(lan.get("append_autodetect", "Append Autodetect"))
        self.appendAutodetectXMLAction.setStatusTip(lan.get("append_autodetect_tip", "Autodetect and append"))
        self.openParseLandXMLAction.setText(lan["open_parse_landxml"])
        self.appendLandXMLAction.setText(lan.get("append_landxml", "Append LandXML"))
        self.openParseXMLTTPAction.setText(lan["open_parse_xmlttp"])
        self.appendXMLTTPAction.setText(lan.get("append_xmlttp", "Append XML TTP"))
        self.exitAction.setText(lan["exit"])
        self.helpAction.setText(lan["help"])
        self.openCoypuFeederAction.setText(lan.get("openCoypuFeeder", "Coypu Feeder"))

        # Calculate actions
        self.calculateGeometryAction.setText(lan["calculate_geometry"])
        self.calculateGeometryIAction.setText(lan["calculate_geometry_I"])
        self.calculateTrainSpeedAction.setText(lan["calculate_train_speed"])

        # Clean actions
        self.cleanTTPDataAction.setText(lan["cleanTTP"])
        self.cleanLandXMLDataAction.setText(lan["cleanLandXML"])
        self.cleanDataAction.setText(lan["cleanAll"])
        self.cleanCalculatedCantsAction.setText(lan["cleanCants"])
        self.cleanCalculatedSpeedsAction.setText(lan["cleanSpeeds"])

        # Batch processing actions
        self.openBatchProcessingAction.setText(lan.get("batchTitle", "Batch Processing"))
        self.exportBatchArchiveAction.setText(lan.get("exportBatchArchive", "Export batch reports to ZIP..."))

        # Settings actions
        self.mapSettingsAction.setText(lan["mapSettings"])
        self.commandLineEdit.setPlaceholderText(lan.get("commandFieldHint", "Command, station or km (Ctrl K)"))
        self.commandLineEdit.setAccessibleName(lan.get("commandFieldHint", "Command, station or km (Ctrl K)"))
        self.refreshBatchVariantSelector()
        self.geometrySettingsAction.setText(lan["geometrySettings"])
        self.openShortcutSettingsAction.setText(lan.get("shortcutSettings", "Shortcuts"))
        self.vehicleSettingsAction.setText(lan.get("vehicleSettings", "Vehicle Settings"))
        self.stopsSettingsAction.setText(lan.get("stopsSettings", "Stops Settings"))
        self.speedSettingsAction.setText(lan.get("speedSettings", "Speed Limits Settings"))
        self.designApproachAction.setText(lan["designApproach"])
        self.alignmentOptimizationAction.setText(lan.get("alignmentOptimization", "Alignment Optimization"))
        self.clearOptimizationAction.setText(lan.get("clearOptimization", "Clear Optimization"))
        self.slewReportAction.setText(lan.get("slewReport", "Slew Report"))
        self.toggleSlewPlotAction.setText(lan.get("toggleSlewPlot", "Toggle Slew Plot"))
        self.includeSlewSectionAction.setText(lan.get("includeSlewSection", "Append Slew Summary"))
        self.reverseDirectionAction.setText(lan.get("viewReverseDirection", "Show reverse direction"))
        self.reverseDirectionAction.setToolTip(lan.get(
            "viewReverseDirectionTip",
            "Show the run from the highest chainage towards the lowest, both directions are simulated"))
        self.scenarioMatrixAction.setText(lan.get("scenarioMatrix", "Scenario matrix..."))
        self.scheduleSettingsAction.setText(lan.get("scheduleSettings", "Timetable margins..."))
        if self.statusStopButton.isEnabled():
            self.statusStopButton.setText(lan.get("workStop", "Stop"))
        self.refreshPatternCombo()
        if self.slewReportWindow is not None:
            self.slewReportWindow.updateTexts(lan)
        self.updateUnitsActionLabel()
        self.exportPresetsAction.setText(lan.get("exportPresets", "Export Presets..."))
        self.importPresetsAction.setText(lan.get("importPresets", "Import Presets..."))

        # Theme, view and layout actions
        self.themeAutoAction.setText(lan.get("themeAuto", "System default (auto)"))
        self.themeLightAction.setText(lan.get("themeLight", "Always light"))
        self.themeDarkAction.setText(lan.get("themeDark", "Always dark"))
        self.rebuildLookMenu(lan)
        self.showMapAction.setText(lan.get("viewSheet", "Track sheet"))
        self.showReportAction.setText(lan.get("viewReport", "Report"))
        self.showDashboardAction.setText(lan.get("viewDashboard", "Variant comparison"))
        self.loadBatchVariantAction.setText(lan.get("batchLoadVariant", "Load variant into viewport"))
        self.batchVariantCombo.setToolTip(lan.get("batchVariantSelector", "Batch variant"))
        self.resetLayoutAction.setText(lan.get("resetLayout", "Reset Layout"))
        self.resetLayoutAction.setToolTip(
            lan.get("resetLayoutTip", "Restore Default Window Layout"))
        self.foldAllAction.setText(lan.get("foldAll", "Fold all"))
        self.unfoldAllAction.setText(lan.get("unfoldAll", "Unfold all"))

        # Series visibility actions are translated from their recorded keys
        for attributeName, languageKey in self.seriesActionKeys.items():
            getattr(self, attributeName).setText(lan.get(languageKey, languageKey))

        # Report actions
        self.reportGeometryAction.setText(lan.get("reportGeometry", "Report - Geometry"))
        self.exportGeometryReportAction.setText(lan.get("exportGeometryReport", "Export Geometry Report"))
        self.rebuildVehicleReportMenus()

        # Dock titles
        self.updateDockTexts(lan)

        # Child widgets holding their own captions
        self.leftColumn.updateTexts(lan)
        self.elementPanel.updateTexts(lan)
        self.runPanel.updateTexts(lan)
        self.verificationStrip.updateTexts(lan)
        self.aboutAction.setText(lan.get("aboutApplication", "About the application..."))
        self.mainSeriesAction.setText(lan.get("mainSeriesOnly", "Main series only"))
        self.batchVariantLabel.setText(lan.get("batchVariantSelector", "Batch variant"))
        for profileSelector in self.profileSelectors():
            profileSelector.updateTexts(lan)
        self.onAvailableProfilesChanged()
        self.sheetWidget.updateTexts(lan)
        self.sheetWidget.requestUpdate()
        self.kinematicsWidget.updateLabels(lan)
        self.trackStatsWidget.updateTexts(lan)
        self.scenarioMatrixWidget.updateTexts(lan)
        self.helpWidget.updateTexts(lan)
        self.mapWidget.updateTexts(lan)
        self.variantDashboardWidget.updateLabels(lan)
        self.ribbonBar.retranslate(lan)

        self.setEngineStatus(lan.get("statusReady", "Ready"))
        self.updateStatusChainage(self.sheetWidget.canvas.cursorKm)
        self.refreshTrackStatsDock()
        self.requestWorkflowRefresh()

    def getVehicleName(self, vehicleIndex):
        # trainParam[0][0] from vehicle settings, returns an empty string when not available
        vehicles = self.dataStorage.get("settingsData", {}).get("vehicles", [])
        try:
            return str(vehicles[vehicleIndex]["trainParam"][0][0]).strip()
        except (IndexError, KeyError, TypeError):
            return ""

    # Button that opens a menu, the ribbon gives it its form
    def buildMenuButton(self, text, menu):
        button = QToolButton()
        button.setText(text)
        button.setMenu(menu)
        return button

    # Rebuild the per-vehicle report and export menus from the currently active vehicle slots
    def rebuildVehicleReportMenus(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        activeCount = len(self.dataStorage.get("settingsData", {}).get("vehicles", [])) or 1

        self.reportVehicleMenu.setTitle(lan.get("vehicleReportButton", "Vehicle Report"))
        self.exportVehicleMenu.setTitle(lan.get("vehicleExportButton", "Export Vehicle Report"))

        self.reportVehicleMenu.clear()
        self.exportVehicleMenu.clear()
        for vehicleIndex in range(activeCount):
            caption = self.getVehicleName(vehicleIndex) or f'{lan.get("vehicle", "Vehicle")} {vehicleIndex + 1}'

            reportAction = self.reportVehicleMenu.addAction(caption)
            reportAction.triggered.connect(
                lambda checked=False, index=vehicleIndex: self.generateVehicleReport(index))

            exportAction = self.exportVehicleMenu.addAction(caption)
            exportAction.triggered.connect(
                lambda checked=False, index=vehicleIndex: self.exportVehicleReport(index))

    def getFileContent(self):
        filepath, _ = QFileDialog.getOpenFileName(self, self.translationManager.getLanguage(self.currentLanguage).get("openFileTitle", "Open file"), "", "All Files (*);;Text Files (*.txt);;XML Files (*.xml)")

        # If cancelled, do nothing
        if not filepath:
            return None, None

        # Read file content, the reader reports a failure as a text in place of the content
        fileContent = readfile.ReadFile().Read(filepath)
        if fileContent is None or fileContent.startswith("Error"):
            if messages.tellUnreadableFile(self, self.translationManager.getLanguage(self.currentLanguage),
                                           filepath, fileContent or ""):
                return self.getFileContent()
            return None, None
        return fileContent, Path(filepath).name

    # The file holds nothing this command can use. Another one is chosen with the same command
    def tellUnusableFile(self, fileName, textKey, fallback, retry, details=""):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        if messages.tellUnreadableFile(self, lan, fileName, details, lan.get(textKey, fallback)):
            retry()

    # A command that needs a line says so and offers the way to one, True when there is a line
    def requireLine(self):
        if track_elements.elementCount(self.dataStorage.get("LandXML") or {}):
            return True
        lan = self.translationManager.getLanguage(self.currentLanguage)
        if messages.tell(self, lan, messages.KIND_NEWS, lan.get("needLine", "Load the geometry of the line first"),
                         lan.get("needLineText", "This command works with the elements of a loaded line."),
                         actions=((lan.get("loadLineButton", "Load LandXML…"), True),)):
            self.openAutodetectXML()
        return False

    def openFile(self):
        fileContent, _ = self.getFileContent()
        if fileContent is not None:
            self.textboxRawLandXML.setXmlText(fileContent)

    def openAutodetectXML(self):
        fileContent, fileName = self.getFileContent()
        if fileContent is None:
            return

        xmlType = readfile.ReadFile().XMLType(fileContent)
        if xmlType == 1:
            self.parseLandXML(fileContent, fileName)
        elif xmlType == 2:
            self.parseXMLTTP(fileContent, fileName)
        else:
            self.tellUnusableFile(fileName, "unknown_xml_file", "Unknown XML format. Choose a LandXML or an XML TTP file.",
                                  self.openAutodetectXML)

    def appendAutodetectXML(self):
        fileContent, fileName = self.getFileContent()
        if fileContent is None:
            return

        xmlType = readfile.ReadFile().XMLType(fileContent)
        if xmlType == 1:
            self.appendLandXMLContent(fileContent, fileName)
        elif xmlType == 2:
            self.appendXMLTTPContent(fileContent, fileName)
        else:
            self.tellUnusableFile(fileName, "unknown_xml_file", "Unknown XML format. Choose a LandXML or an XML TTP file.",
                                  self.appendAutodetectXML)

    def openLandXML(self):
        fileContent, fileName = self.getFileContent()
        self.parseLandXML(fileContent, fileName)

    def openXMLTTP(self):
        fileContent, fileName = self.getFileContent()
        self.parseXMLTTP(fileContent, fileName)

    # There is nothing to attach a speed file to, so the first one is loaded instead
    def tellMissingSpeedFile(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        if messages.tell(self, lan, messages.KIND_NEWS, lan.get("needSpeedFile", "Load a file with speeds first"),
                         lan.get("needSpeedFileText", "Another file can be attached only to speeds that are already loaded."),
                         actions=((lan.get("loadSpeedFileButton", "Load XML TTP…"), True),)):
            self.openXMLTTP()

    def appendXMLTTP(self):
        if "stationSpeedLimits" not in self.dataStorage or len(self.dataStorage.get("stationSpeedLimits", [])) == 0:
            self.tellMissingSpeedFile()
            return

        fileContent, fileName = self.getFileContent()
        if not fileContent:
            return
        self.appendXMLTTPContent(fileContent, fileName)

    # Speeds of an XML TTP file, or None after the user was told that there are none in it
    def readSpeedFile(self, fileContent, fileName, retry):
        details = ""
        try:
            speedData = readfile.ReadFile().ParseXMLTTP(fileContent)
        except ElementTree.ParseError as parseError:
            speedData, details = {}, str(parseError)
        if len(speedData.get("speedLimits", [])):
            return speedData
        self.tellUnusableFile(fileName, "fileNoSpeeds", "The file holds no speeds. Choose an XML TTP file.", retry, details)
        return None

    # Elements of a LandXML file, or None after the user was told that there are none in it
    def readLineFile(self, fileContent, fileName, alignmentIndex, retry):
        details = ""
        try:
            lineData = readfile.ReadFile().ParseLandXML(fileContent, self.epsgInput, alignmentIndex)
        except ElementTree.ParseError as parseError:
            lineData, details = {}, str(parseError)
        if len(lineData.get("stationHorizontal", [])):
            return lineData
        self.tellUnusableFile(fileName, "fileNoLine", "The file holds no alignment. Choose a LandXML file.", retry, details)
        return None

    def appendXMLTTPContent(self, fileContent, fileName=None):
        if "stationSpeedLimits" not in self.dataStorage or len(self.dataStorage.get("stationSpeedLimits", [])) == 0:
            self.tellMissingSpeedFile()
            return

        XMLTTPData = self.readSpeedFile(fileContent, fileName, self.appendXMLTTP)
        if XMLTTPData is None:
            return
        newStations = XMLTTPData["stationSpeedLimits"]
        newSpeeds = XMLTTPData["speedLimits"]

        validMask = (newSpeeds != 0) & ~np.isnan(newSpeeds)
        newStations = newStations[validMask]
        newSpeeds = newSpeeds[validMask]

        lan = self.translationManager.getLanguage(self.currentLanguage)
        sections = self.TTPSections(newStations)
        
        if len(sections) > 0:
            sectionsInfo = []
            for i, section in enumerate(sections):
                sectionsInfo.append(number_format.chainageRange(section["stationStart"], section["stationEnd"]))

            HasLandXML = "stationHorizontal" in self.dataStorage.get("LandXML",{}) and len(self.dataStorage.get("LandXML",{}).get("stationHorizontal")) > 0

            dialog = gui_overlay.TTPSelectSectionDialog(sectionsInfo, HasLandXML, lan, self)
            if dialog.exec():
                selectedSectionIDs, cropToLandXML, loadAll = dialog.getSelectedSection()
            else:
                return
        else:
            selectedSectionIDs = []
            HasLandXML = False
            cropToLandXML = False
            loadAll = True

        stationsRaw = np.array(newStations)
        speedLimitsRaw = np.array(newSpeeds)

        if not loadAll:
            if not selectedSectionIDs:
                return
            tempStations = []
            tempSpeedLimits = []
            for sectionID in sorted(selectedSectionIDs):
                currentSection = sections[sectionID]
                startID = currentSection["startID"]
                endID = currentSection["endID"]+1
                secSt = stationsRaw[startID:endID]
                secSp = speedLimitsRaw[startID:endID]
                # Correct reversed (descending km) sections so that
                # getSpeedLimitAt() post-step semantics give the right limit.
                secSt, secSp = self.correctReversedTTPSection(secSt, secSp)
                tempStations.append(secSt)
                tempSpeedLimits.append(secSp)
            stationsRaw = np.concatenate(tempStations)
            speedLimitsRaw = np.concatenate(tempSpeedLimits)

            # Sort by station so the step plot is always monotonically increasing
            sortIdx = np.argsort(stationsRaw, kind='stable')
            stationsRaw    = stationsRaw[sortIdx]
            speedLimitsRaw = speedLimitsRaw[sortIdx]

        else:
            # loadAll=True — correct any reversed sections in the raw data.
            allSections = self.TTPSections(stationsRaw)
            tempStations = []
            tempSpeedLimits = []
            for section in allSections:
                secSt = stationsRaw[section["startID"]:section["endID"] + 1]
                secSp = speedLimitsRaw[section["startID"]:section["endID"] + 1]
                secSt, secSp = self.correctReversedTTPSection(secSt, secSp)
                tempStations.append(secSt)
                tempSpeedLimits.append(secSp)
            stationsRaw = np.concatenate(tempStations)
            speedLimitsRaw = np.concatenate(tempSpeedLimits)
            sortIdx = np.argsort(stationsRaw, kind='stable')
            stationsRaw    = stationsRaw[sortIdx]
            speedLimitsRaw = speedLimitsRaw[sortIdx]

        if cropToLandXML and HasLandXML:
            LandXMLMin = np.nanmin(self.dataStorage.get("LandXML",{}).get("stationHorizontal"))
            LandXMLMax = np.nanmax(self.dataStorage.get("LandXML",{}).get("stationHorizontal"))
            if not (np.isnan(LandXMLMin) or np.isnan(LandXMLMax)):
                beforeMinMask = stationsRaw <= LandXMLMin
                if np.any(beforeMinMask):
                    lastBefore = np.where(beforeMinMask)[0][-1]
                    speedLimitAtMin = speedLimitsRaw[lastBefore]
                else:
                    speedLimitAtMin = speedLimitsRaw[0] if len(speedLimitsRaw) > 0 else 0
                
                validMask = (stationsRaw > LandXMLMin) & (stationsRaw < LandXMLMax)
                stationsInside = stationsRaw[validMask]
                speedLimitsInside = speedLimitsRaw[validMask]
                
                stationsCropped = [LandXMLMin]
                speedLimitsCropped = [speedLimitAtMin]
                stationsCropped.extend(stationsInside.tolist())
                speedLimitsCropped.extend(speedLimitsInside.tolist())
                if stationsCropped[-1] < LandXMLMax:
                    stationsCropped.append(LandXMLMax)
                    speedLimitsCropped.append(speedLimitsCropped[-1])
                stationsRaw = np.array(stationsCropped, dtype=float)
                speedLimitsRaw = np.array(speedLimitsCropped, dtype=float)

        if len(stationsRaw) == 0:
            return

        # Cache this file's resolved contribution before merging, enables a later selective purge
        self.recordTtpSource(fileName, stationsRaw, speedLimitsRaw, fileContent)

        oldStations = self.dataStorage["stationSpeedLimits"]
        oldSpeeds = self.dataStorage["speedLimits"]
        mergedStations, mergedSpeeds = self.mergeTtpArrays(oldStations, oldSpeeds, stationsRaw, speedLimitsRaw)

        self.dataStorage["stationSpeedLimits"] = mergedStations
        self.dataStorage["speedLimits"] = mergedSpeeds

        TTPData = {
            "stationSpeedLimits": mergedStations,
            "speedLimits": mergedSpeeds
        }
        self.tableTTP.setData(TTPData)

        self.cleanCalculatedSpeeds()
        self.plotSpeedLimits()
        self.updateMapWithSpeeds()

    def appendLandXML(self):
        if "LandXML" not in self.dataStorage or len(self.dataStorage.get("LandXML", {}).get("stationHorizontal", [])) == 0:
            self.requireLine()
            return

        fileContent, fileName = self.getFileContent()
        if not fileContent:
            return
        self.appendLandXMLContent(fileContent, fileName)

    def appendLandXMLContent(self, fileContent, fileName=None):
        if self.raisePendingSeamReview():
            return
        if "LandXML" not in self.dataStorage or len(self.dataStorage.get("LandXML", {}).get("stationHorizontal", [])) == 0:
            self.requireLine()
            return

        alignments = readfile.ReadFile().GetAlignments(fileContent)
        selectedIdx = 0
        if len(alignments) > 1:
            lan = self.translationManager.getLanguage(self.currentLanguage)
            dialog = gui_overlay.AlignmentSelectDialog(alignments, lan, self)
            if dialog.exec():
                selectedIdx = dialog.getSelectedIndex()
            else:
                return

        newLandXMLData = self.readLineFile(fileContent, fileName, selectedIdx, self.appendLandXML)
        if newLandXMLData is None:
            return

        # A seam that overlaps, leaves a gap or steps sideways is shown before anything is merged
        report = landxml_seam.analyzeSeam(self.dataStorage["LandXML"], newLandXMLData, self.epsgInput)
        if not report["needsAttention"]:
            self.commitLandXMLAppend(fileName, newLandXMLData, fileContent)
            return

        lan = self.translationManager.getLanguage(self.currentLanguage)
        dialog = gui_overlay.SeamResolutionDialog(report, lan, self)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.showOnMapRequested.connect(lambda: self.showSeamOnMap(report, newLandXMLData))
        dialog.finished.connect(
            lambda result: self.onSeamReviewFinished(result, fileName, newLandXMLData, fileContent))
        self.pendingSeamDialog = dialog
        dialog.show()

    # The file is recorded only once it is actually merged, so a cancelled review leaves no trace
    def commitLandXMLAppend(self, fileName, newLandXMLData, fileContent):
        # Cache this file's resolved contribution before merging, enables a later selective purge
        self.recordLandXMLSource(fileName, newLandXMLData, fileContent)
        self.mergeLandXMLData(newLandXMLData)

    def onSeamReviewFinished(self, result, fileName, newLandXMLData, fileContent):
        self.pendingSeamDialog = None
        isAccepted = result == QDialog.DialogCode.Accepted
        # An accepted append redraws the map itself, a second rebuild just for the preview is wasted
        self.mapWidget.clearSeamPreview(redraw=not isAccepted)
        if isAccepted:
            self.commitLandXMLAppend(fileName, newLandXMLData, fileContent)

    # The file being appended drawn dashed next to the alignment, the map framed on the seam
    def showSeamOnMap(self, report, newLandXMLData):
        if "existingEndXY" not in report:
            return
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.showMapView()

        incomingEdgeKey = "seamMarkerIncomingStart" if report["isAppend"] else "seamMarkerIncomingEnd"
        seamPoints = [(report["existingEndXY"], lan.get("seamMarkerExisting", "Existing alignment at the seam"), "existing"),
                      (report["incomingStartXY"], lan.get(incomingEdgeKey, "Edge of the new file"), "incoming")]
        if report["overlapM"] > landxml_seam.OVERLAP_NOTICE_M:
            seamPoints.append((report["incomingAtSeamXY"],
                               lan.get("seamMarkerIncomingAtSeam", "New file at the seam chainage"), "atSeam"))
        latitudes, longitudes = readfile.transformToLatLon([point[0] for point, _, _ in seamPoints],
                                                           [point[1] for point, _, _ in seamPoints], self.epsgInput)
        markers = [(float(lat), float(lon), tooltip, role)
                   for lat, lon, (_, tooltip, role) in zip(latitudes, longitudes, seamPoints)]
        polylines = [points for points, _ in newLandXMLData.get("alignmentCoordinates", [])]
        self.mapWidget.setSeamPreview(polylines, markers)

        # S-JTSK mirrors both axes, so the box is framed from all four of its corners
        minX, minY, maxX, maxY = report["zoomBoxXY"]
        cornerLats, cornerLons = readfile.transformToLatLon([minX, minX, maxX, maxX], [minY, maxY, minY, maxY],
                                                            self.epsgInput)
        self.mapWidget.zoomToBounds(float(np.min(cornerLats)), float(np.min(cornerLons)),
                                    float(np.max(cornerLats)), float(np.max(cornerLons)))

    # A seam review holds a parse against the alignment as it stood, so anything that would change
    # the alignment first brings the open review back to the front instead of running underneath it
    def raisePendingSeamReview(self):
        if self.pendingSeamDialog is None:
            return False
        self.pendingSeamDialog.raise_()
        self.pendingSeamDialog.activateWindow()
        return True

    def mergeLandXMLData(self, newData):
        if len(newData.get("stationHorizontal", [])) == 0:
            return

        mergedData = self.mergedLandXmlData(self.dataStorage.get("LandXML", {}), newData)
        self.dataStorage["LandXML"] = mergedData
        self.updateTableLandXML(mergedData)

        self.cleanCalculatedCants()
        self.cleanCalculatedSpeeds()

        self.plotCant()
        self.plotCurvature()
        self.plotProfile()
        self.mapWidget.drawAlignment(mergedData.get("alignmentCoordinates",[]), mergedData)

    # Overlap merge of one parsed segment onto an alignment, touching neither the storage nor the
    # views, so the imported alignment can also be replayed silently from the source stack. The
    # seam itself is reviewed before an interactive append, see appendLandXMLContent.
    def mergedLandXmlData(self, oldData, newData):
        isAppend, cropStation = landxml_seam.mergeDirection(oldData, newData)

        # The existing alignment wins the overlap. The incoming element crossing the seam used to
        # keep its full geometry under a span clamped to the seam, so it lay on top of the existing
        # element. It is cut at the seam now, and the crop below keeps it with a matching span.
        newData = landxml_seam.trimIncomingAtSeam(oldData, newData, self.epsgInput)

        stationMap = {
            "cant": "stationCant",
            "stationCant": "stationCant",
            "stationHorizontal": "stationHorizontal",
            "geometryType": "stationHorizontal",
            "radius": "stationHorizontal",
            "curvature": "stationHorizontal",
            "curvatureSign": "stationHorizontal",
            "stationVertical": "stationVertical",
            "elevation": "stationVertical"
        }

        # One keep decision per element, taken once so the element stream, the per type geometry
        # arrays and the per element polylines all drop exactly the same elements at the overlap.
        # Cropping only the element stream would leave the type arrays long, and every element past
        # the seam would then read the coordinates of a neighbour. The seam tolerance drops an element
        # that clears the crop by rounding dust alone, which would otherwise survive with its station
        # span clamped to zero while its coordinates stayed full length.
        newStationHorizontal = np.asarray(newData.get("stationHorizontal", []), dtype=float)
        elementKeepPairs = np.zeros(len(newStationHorizontal), dtype=bool)
        seamToleranceKm = landxml_merger.SEAM_TOLERANCE_KM
        for i in range(0, len(newStationHorizontal), 2):
            endIdx = min(i + 1, len(newStationHorizontal) - 1)
            if isAppend:
                keep = newStationHorizontal[endIdx] > cropStation + seamToleranceKm
            else:
                keep = newStationHorizontal[i] < cropStation - seamToleranceKm
            elementKeepPairs[i] = keep
            elementKeepPairs[endIdx] = keep
        elementKeep = elementKeepPairs[::2]
        typeMasks = landxml_merger.elementTypeMasks(newData.get("geometryType", []), elementKeep)

        def mergeArrays(key):
            if key not in oldData or key not in newData:
                return oldData.get(key, newData.get(key, []))
            
            oldArr = oldData[key]
            newArr = newData[key]

            if key in ["keyStations", "keyTypes", "keyX", "keyY", "keyLat", "keyLon"]:
                newStations = np.array(newData["keyStations"])
                mask = newStations > cropStation if isAppend else newStations < cropStation
            elif key in stationMap:
                sKey = stationMap[key]
                newStations = np.array(newData[sKey])
                
                if sKey == "stationHorizontal":
                    # Pole definovaná v párech (počátek-konec segmentu) sdílejí jedno rozhodnutí na prvek
                    mask = elementKeepPairs
                            
                    if key == "stationHorizontal":
                        if isinstance(newArr, np.ndarray): newArr = np.copy(newArr)
                        else: newArr = list(newArr)
                            
                        for i in range(0, len(newStations), 2):
                            if mask[i]:
                                if isAppend and newArr[i] < cropStation: newArr[i] = cropStation
                                elif not isAppend and (i+1) < len(newArr) and newArr[i+1] > cropStation: newArr[i+1] = cropStation
                else:
                    mask = newStations > cropStation if isAppend else newStations < cropStation
            elif key in landxml_merger.ELEMENT_TYPE_OF_KEY:
                mask = typeMasks[landxml_merger.ELEMENT_TYPE_OF_KEY[key]]
            else:
                if isinstance(oldArr, np.ndarray) and isinstance(newArr, np.ndarray):
                    if isAppend: return np.concatenate((oldArr, newArr))
                    else: return np.concatenate((newArr, oldArr))
                elif isinstance(oldArr, list) and isinstance(newArr, list):
                    if isAppend: return oldArr + newArr
                    else: return newArr + oldArr
                return oldArr

            if isinstance(newArr, np.ndarray):
                newArrCropped = newArr[mask]
                if isAppend:
                    return np.concatenate((oldArr, newArrCropped))
                else:
                    return np.concatenate((newArrCropped, oldArr))
            elif isinstance(newArr, list):
                newArrCropped = [item for i, item in enumerate(newArr) if mask[i]]
                if isAppend:
                    return oldArr + newArrCropped
                else:
                    return newArrCropped + oldArr
            return oldArr

        mergedData = {}
        allKeys = set(list(oldData.keys()) + list(newData.keys()))
        for k in allKeys:
            # The map polylines and the dense chainage list are rebuilt from the merged elements below
            if k not in optimization_runner.DISPLAY_LANDXML_KEYS:
                mergedData[k] = mergeArrays(k)

        if "stationVertical" in mergedData and "elevation" in mergedData:
            deltaZ = np.diff(np.array(mergedData["elevation"], dtype=float))
            deltaX = np.diff(np.array(mergedData["stationVertical"], dtype=float))
            mergedData["slope"] = np.zeros_like(deltaX)
            valid = deltaX != 0
            mergedData["slope"][valid] = deltaZ[valid] / deltaX[valid]

        # Rebuilt rather than spliced, so every polyline stays at its element's index and each
        # element's samples end on its own span, whatever an earlier merge left behind
        readfile.ReadFile().alignmentCoordinates(mergedData, self.epsgInput, "EPSG:4326")
        return mergedData

    # Cache one imported LandXML file's resolved contribution, enables a later selective purge
    def recordLandXMLSource(self, fileName, landXmlData, rawText=""):
        stations = landXmlData.get("stationHorizontal", [])
        if len(stations) == 0:
            return
        stationStart = float(np.nanmin(stations))
        stationEnd = float(np.nanmax(stations))
        self.sourceStack.addEntry(source_stack.LANDXML_KIND, fileName or "LandXML.xml",
                                  copy.deepcopy(landXmlData), stationStart, stationEnd, rawText)
        self.refreshLandXmlSourceText()
        self.markProjectModified()

    # Cache one imported TTP file's resolved contribution, enables a later selective purge
    def recordTtpSource(self, fileName, stations, speedLimits, rawText=""):
        if len(stations) == 0:
            return
        stationStart = float(np.nanmin(stations))
        stationEnd = float(np.nanmax(stations))
        payload = (np.array(stations, dtype=float), np.array(speedLimits, dtype=float))
        self.sourceStack.addEntry(source_stack.TTP_KIND, fileName or "TTP.xml",
                                  payload, stationStart, stationEnd, rawText)
        self.refreshTtpSourceText()
        self.markProjectModified()

    # Replace the LandXML source viewer with a summary of the currently surviving segments
    def refreshLandXmlSourceText(self):
        entries = self.sourceStack.entriesForKind(source_stack.LANDXML_KIND)
        lines = [f"<!-- {entry.fileName}: {entry.stationStart:.3f} km - {entry.stationEnd:.3f} km -->"
                for entry in entries]
        self.textboxRawLandXML.setXmlText("\n".join(lines))

    # Replace the TTP source viewer with a summary of the currently surviving segments
    def refreshTtpSourceText(self):
        entries = self.sourceStack.entriesForKind(source_stack.TTP_KIND)
        lines = [f"<!-- {entry.fileName}: {entry.stationStart:.3f} km - {entry.stationEnd:.3f} km -->"
                for entry in entries]
        self.textboxRawTTP.setXmlText("\n".join(lines))

    # Merge two resolved TTP arrays, the gap detection mirrors a live TTP import
    def mergeTtpArrays(self, oldStations, oldSpeeds, newStations, newSpeeds, warnOnGap=True):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        oldStart = np.nanmin(oldStations)
        oldEnd = np.nanmax(oldStations)
        newStart = np.nanmin(newStations)
        newEnd = np.nanmax(newStations)

        if newStart >= oldEnd or (abs(newStart - oldEnd) <= abs(newEnd - oldStart)):
            isAppend = True
            cropStation = oldEnd
            if abs(newStart - oldEnd) > 0.1 and warnOnGap:
                messages.tell(self, lan, messages.KIND_WARNING, lan.get("merge_gap_warning_title", "Warning"),
                              lan.get("merge_gap_warning_desc", "Gap > 100m"))
        else:
            isAppend = False
            cropStation = oldStart
            if abs(oldStart - newEnd) > 0.1 and warnOnGap:
                messages.tell(self, lan, messages.KIND_WARNING, lan.get("merge_gap_warning_title", "Warning"),
                              lan.get("merge_gap_warning_desc", "Gap > 100m"))

        if isAppend:
            mask = newStations > cropStation
            mergedStations = np.concatenate((oldStations, newStations[mask]))
            mergedSpeeds = np.concatenate((oldSpeeds, newSpeeds[mask]))
        else:
            mask = newStations < cropStation
            mergedStations = np.concatenate((newStations[mask], oldStations))
            mergedSpeeds = np.concatenate((newSpeeds[mask], oldSpeeds))

        return mergedStations, mergedSpeeds

    # Imported alignment replayed from every surviving source stack entry, None without any entry
    def importedLandXmlFromSources(self):
        mergedData = None
        for entry in self.sourceStack.entriesForKind(source_stack.LANDXML_KIND):
            payload = copy.deepcopy(entry.payload)
            if mergedData is None:
                mergedData = payload
            elif len(payload.get("stationHorizontal", [])) > 0:
                mergedData = self.mergedLandXmlData(mergedData, payload)
        return mergedData

    # Imported TTP arrays replayed from every surviving source stack entry, None without any entry
    def importedTtpFromSources(self, warnOnGap=False):
        entries = self.sourceStack.entriesForKind(source_stack.TTP_KIND)
        if not entries:
            return None

        mergedStations, mergedSpeeds = entries[0].payload
        mergedStations = np.array(mergedStations, dtype=float)
        mergedSpeeds = np.array(mergedSpeeds, dtype=float)
        for entry in entries[1:]:
            newStations, newSpeeds = entry.payload
            mergedStations, mergedSpeeds = self.mergeTtpArrays(
                mergedStations, mergedSpeeds,
                np.array(newStations, dtype=float), np.array(newSpeeds, dtype=float), warnOnGap)
        return mergedStations, mergedSpeeds

    # Rebuild the merged LandXML dataset by replaying every surviving source stack entry
    def rebuildLandXMLFromStack(self):
        self.dataStorage["LandXML"] = self.importedLandXmlFromSources() or {}

        lxml = self.dataStorage.get("LandXML", {})
        self.updateTableLandXML(lxml)
        self.cleanCalculatedCants()
        self.cleanCalculatedSpeeds()
        self.plotCant()
        self.plotCurvature()
        self.plotProfile()
        self.mapWidget.drawAlignment(lxml.get("alignmentCoordinates", []), lxml)
        self.refreshLandXmlSourceText()

    # Rebuild the merged TTP dataset by replaying every surviving source stack entry
    def rebuildTtpFromStack(self):
        mergedStations, mergedSpeeds = (self.importedTtpFromSources(warnOnGap=True)
                                        or (np.array([]), np.array([])))

        self.dataStorage["stationSpeedLimits"] = mergedStations
        self.dataStorage["speedLimits"] = mergedSpeeds
        self.tableTTP.setData({"stationSpeedLimits": mergedStations, "speedLimits": mergedSpeeds})
        self.cleanCalculatedSpeeds()
        self.plotSpeedLimits()
        self.updateMapWithSpeeds()
        self.refreshTtpSourceText()

    def parseLandXML(self, fileContent, fileName=None):
        if self.raisePendingSeamReview():
            return
        if fileContent is not None:
            # Check for multiple alignments and prompt the user if needed
            alignments = readfile.ReadFile().GetAlignments(fileContent)
            selectedIdx = 0
            if len(alignments) > 1:
                lan = self.translationManager.getLanguage(self.currentLanguage)
                dialog = gui_overlay.AlignmentSelectDialog(alignments, lan, self)
                if dialog.exec():
                    selectedIdx = dialog.getSelectedIndex()
                else:
                    return  # User cancelled the dialog, do nothing

            # A file without a line must not replace the one that is loaded
            LandXMLData = self.readLineFile(fileContent, fileName, selectedIdx, self.openLandXML)
            if LandXMLData is None:
                return
            self.updateTableLandXML(LandXMLData)

            # Save data to central data storage
            self.dataStorage["LandXML"] = LandXMLData

            # A fresh import replaces the whole route stack, not just the merged arrays
            self.sourceStack.clearKind(source_stack.LANDXML_KIND)
            self.recordLandXMLSource(fileName, LandXMLData, fileContent)

            # Plot and draw data
            lxml = self.dataStorage.get("LandXML",{})
            self.plotCant()
            self.plotCurvature()
            self.plotProfile()
            self.mapWidget.drawAlignment(lxml.get("alignmentCoordinates",[]), lxml)
            self.mapWidget.fitToTrackExtent()

            self.setEngineStatus(self.translationManager.getLanguage(self.currentLanguage).get("dockLandXmlParsed", "LandXML"))

        else:
            return

    def parseXMLTTP(self, fileContent, fileName=None):
        if fileContent is not None:
            XMLTTPData = self.readSpeedFile(fileContent, fileName, self.openXMLTTP)
            if XMLTTPData is None:
                return

            lan = self.translationManager.getLanguage(self.currentLanguage)

            self.dataStorage["stationSpeedLimits"] = XMLTTPData["stationSpeedLimits"]
            self.dataStorage["speedLimits"] = XMLTTPData["speedLimits"]

            validStationSpeedLimits = (self.dataStorage["speedLimits"] != 0) & ~np.isnan(self.dataStorage["speedLimits"])
            
            self.dataStorage["stationSpeedLimits"] = self.dataStorage["stationSpeedLimits"][validStationSpeedLimits]
            self.dataStorage["speedLimits"] = self.dataStorage["speedLimits"][validStationSpeedLimits]

            sections = self.TTPSections(self.dataStorage["stationSpeedLimits"])

            if len(sections) > 0:
                sectionsInfo = []

                # Create a list of section descriptions for the dialog
                for i, section in enumerate(sections):
                    sectionsInfo.append(number_format.chainageRange(section["stationStart"], section["stationEnd"]))

                # LandXML data availability check for cropping option in TTP sections dialog
                HasLandXML = "stationHorizontal" in self.dataStorage.get("LandXML",{}) and len(self.dataStorage.get("LandXML",{}).get("stationHorizontal")) > 0

                # Show the section selection dialog
                dialog = gui_overlay.TTPSelectSectionDialog(sectionsInfo, HasLandXML, lan, self)
                if dialog.exec():
                    selectedSectionIDs, cropToLandXML, loadAll = dialog.getSelectedSection()
                else:
                    return  # User cancelled the dialog, do nothing
            
            else:
                selectedSectionIDs = []
                HasLandXML = False
                cropToLandXML = False
                loadAll = True

            # Extract data from central storage
            stationsRaw = np.array(self.dataStorage["stationSpeedLimits"])
            speedLimitsRaw = np.array(self.dataStorage["speedLimits"])

            # Crop to LandXML data range if option is selected and LandXML data is available
            if not loadAll:
                if not selectedSectionIDs:
                    return

                tempStations = []
                tempSpeedLimits = []

                for sectionID in sorted(selectedSectionIDs):
                    currentSection = sections[sectionID]
                    startID = currentSection["startID"]
                    endID = currentSection["endID"]+1

                    secSt = stationsRaw[startID:endID]
                    secSp = speedLimitsRaw[startID:endID]
                    # Correct reversed (descending km) sections so that
                    # getSpeedLimitAt() post-step semantics give the right limit.
                    secSt, secSp = self.correctReversedTTPSection(secSt, secSp)
                    tempStations.append(secSt)
                    tempSpeedLimits.append(secSp)

                stationsRaw = np.concatenate(tempStations)
                speedLimitsRaw = np.concatenate(tempSpeedLimits)

                # Sort by station so the step plot is always monotonically increasing.
                # This acts as a safety net for any edge case the section detector may miss
                # (e.g. non-standard TTP layouts or multiple selected sections).
                sortIdx = np.argsort(stationsRaw, kind='stable')
                stationsRaw    = stationsRaw[sortIdx]
                speedLimitsRaw = speedLimitsRaw[sortIdx]

            else:
                # loadAll=True — apply the same reversed-section correction to every
                # monotone section present in the raw data before storing.
                allSections = self.TTPSections(stationsRaw)
                tempStations = []
                tempSpeedLimits = []
                for section in allSections:
                    secSt = stationsRaw[section["startID"]:section["endID"] + 1]
                    secSp = speedLimitsRaw[section["startID"]:section["endID"] + 1]
                    secSt, secSp = self.correctReversedTTPSection(secSt, secSp)
                    tempStations.append(secSt)
                    tempSpeedLimits.append(secSp)
                stationsRaw = np.concatenate(tempStations)
                speedLimitsRaw = np.concatenate(tempSpeedLimits)
                sortIdx = np.argsort(stationsRaw, kind='stable')
                stationsRaw    = stationsRaw[sortIdx]
                speedLimitsRaw = speedLimitsRaw[sortIdx]

            if cropToLandXML and HasLandXML:
                LandXMLMin = np.nanmin(self.dataStorage.get("LandXML",{}).get("stationHorizontal"))
                LandXMLMax = np.nanmax(self.dataStorage.get("LandXML",{}).get("stationHorizontal"))

                if np.isnan(LandXMLMin) or np.isnan(LandXMLMax):
                    stations = stationsRaw
                    speedLimits = speedLimitsRaw
                else:

                    beforeMinMask = stationsRaw <= LandXMLMin
                    if np.any(beforeMinMask):
                        lastBefore = np.where(beforeMinMask)[0][-1]
                        speedLimitAtMin = speedLimitsRaw[lastBefore]
                    else:
                        speedLimitAtMin = speedLimitsRaw[0] if len(speedLimitsRaw) > 0 else 0
                    
                    validMask = (stationsRaw > LandXMLMin) & (stationsRaw < LandXMLMax)

                    stationsInside = stationsRaw[validMask]
                    speedLimitsInside = speedLimitsRaw[validMask]

                    stationsCropped = [LandXMLMin]
                    speedLimitsCropped = [speedLimitAtMin]
                    
                    stationsCropped.extend(stationsInside.tolist())
                    speedLimitsCropped.extend(speedLimitsInside.tolist())
                    
                    if stationsCropped[-1] < LandXMLMax:
                        stationsCropped.append(LandXMLMax)
                        speedLimitsCropped.append(speedLimitsCropped[-1])

                    stations = np.array(stationsCropped, dtype = float)
                    speedLimits = np.array(speedLimitsCropped, dtype = float)
            
            else:
                stations = stationsRaw
                speedLimits = speedLimitsRaw

            self.dataStorage["stationSpeedLimits"] = stations
            self.profileState.refreshAvailability(self.dataStorage)
            self.dataStorage["speedLimits"] = speedLimits

            # A fresh import replaces the whole TTP stack, not just the merged arrays
            self.sourceStack.clearKind(source_stack.TTP_KIND)
            self.recordTtpSource(fileName, stations, speedLimits, fileContent)

            TTPData = {
                "stationSpeedLimits": stations,
                "speedLimits": speedLimits
            }

            self.tableTTP.setData(TTPData)
            self.plotSpeedLimits()
            self.updateMapWithSpeeds()
        else:
            return
            
    # def importStopsTTP(self):
    #     file_content = self.getFileContent()
    #     if file_content is not None:
    #         XMLTTPData = readfile.ReadFile().ParseXMLTTP(file_content)
    #         stations = XMLTTPData.get("stationSpeedLimits", [])
    #         settings = self.dataStorage.setdefault("settingsData", {})
    #         trainStops = settings.setdefault("trainStops", [])
    #         defaultDwell = float(settings.get("defaultDwellTime", 30.0))
    #         for st in stations:
    #             trainStops.append([float(st), defaultDwell])
    #         lan = self.translationManager.getLanguage(self.currentLanguage)
    #         msg = QMessageBox()
    #         msg.setWindowTitle(lan.get("importStopsTTP", "Import Stops"))
    #         msg.setText(f"Imported {len(stations)} stops.")
    #         msg.setIcon(QMessageBox.Icon.Information)
    #         msg.exec()
    #     else:
    #         lan = self.translationManager.getLanguage(self.currentLanguage)
    #         err = QMessageBox()
    #         err.setWindowTitle(lan["error"])
    #         err.setText(lan["no_file"])
    #         err.setIcon(QMessageBox.Icon.Warning)
    #         err.exec()

    # Redraw every kinematics plot from the latest simulation results
    def renderKinematics(self):
        self.kinematicsWidget.updateKinematicsData(
            self.dataStorage,
            self.toggleUnitsAction.isChecked(),
            self.getVehicleName,
            self.seriesVisibility())

    # ------------------------------------------------------------------
    # Pop-up plot windows (right-click context menu on any canvas)
    # ------------------------------------------------------------------

    # Build and display the QMenu with a fixed list of all graphs
    def showGraphContextMenu(self, globalPos):
        lan = self.translationManager.getLanguage(self.currentLanguage)

        graphDefs = [
            ("speed",       lan.get("speed_lim",                   "Speed Limits")),
            ("cant_curv",   f'{lan.get("cant","Cant")} / {lan.get("curvature","Curvature")}'),
            ("profile",     lan.get("profile",                     "Profile")),
            ("tacho_track", lan.get("kinematicsSpeedLimitTrack",   "Speed–Distance")),
            ("tacho_time",  lan.get("kinematicsSpeedLimitTime",    "Speed–Time")),
            ("dist_time",   lan.get("kinematicsDistanceTime",      "Distance–Time")),
            ("forces",      lan.get("kinematicsForces",            "Forces")),
        ]

        menu = QMenu(self)
        menu.addSection(lan.get("openGraphMenu", "Open graph in new window"))
        for graphId, graphName in graphDefs:
            action = menu.addAction(graphName)
            # Default-argument binding prevents loop-variable capture issues
            action.triggered.connect(
                lambda checked=False, gid=graphId: self.openPopupPlot(gid)
            )
        menu.exec(globalPos)

    # Collect data from dataStorage and open a PopupPlotWindow for the given graph
    def openPopupPlot(self, graphId):
        lan  = self.translationManager.getLanguage(self.currentLanguage)
        lxml = self.dataStorage.get("LandXML", {})

        # Unit factors (shared with plotKinematics)
        useKmh   = self.toggleUnitsAction.isChecked()
        vFactor  = 3.6    if useKmh else 1.0
        dFactor  = 1000.0 if useKmh else 1.0
        tFactor  = 60.0   if useKmh else 1.0
        spdLbl   = lan.get("speedKmh",    "Speed [km/h]")  if useKmh else lan.get("speedM",    "Speed [m/s]")
        splimLbl = lan.get("speedLimKmh", "Speed Limit [km/h]") if useKmh else lan.get("speedLimM", "Speed Limit [m/s]")
        distLbl  = lan.get("distanceKm",  "Distance [km]") if useKmh else lan.get("distance",   "Distance [m]")
        timeLbl  = lan.get("timeMin",     "Time [min]")    if useKmh else lan.get("time",        "Time [s]")

        numVehicles    = self.dataStorage.get("num_vehicles", 1)

        # Line form of one quantity of one vehicle, the same one the docks use
        def vehicleForm(quantity, vIdx):
            return (f"vehicle{quantity}{vIdx % plot_widgets.VEHICLE_FORM_COUNT}", None, None)

        def vehicleLabel(vIdx):
            if numVehicles <= 1:
                return ""
            vname = self.getVehicleName(vIdx)
            return f" {vname}" if vname else f" V{vIdx+1}"

        # ---- helper: build stop-expanded time/speed/station arrays ----------
        # Insert arrival points with zero speed for dwell stops
        def expandStops(vIdx, baseTimes, baseValues):
            dwells = self.dataStorage.get(f"kinematicsDwellTimesS_{vIdx}")
            if dwells is None:
                return np.array(baseTimes), np.array(baseValues)
            tList = list(baseTimes)
            vList = list(baseValues)
            stopIdx = np.where(dwells > 0)[0]
            offset = 0
            for idx in stopIdx:
                ai = idx + offset
                arrival = tList[ai] - dwells[idx]
                tList.insert(ai, arrival)
                vList.insert(ai, 0.0)
                offset += 1
            return np.array(tList), np.array(vList)

        # Same as above but preserves the station value for the distance-time plot
        def expandStopsStation(vIdx, baseTimes, baseStations):
            dwells = self.dataStorage.get(f"kinematicsDwellTimesS_{vIdx}")
            if dwells is None:
                return np.array(baseTimes), np.array(baseStations)
            tList = list(baseTimes)
            sList = list(baseStations)
            stopIdx = np.where(dwells > 0)[0]
            offset = 0
            for idx in stopIdx:
                ai = idx + offset
                arrival = tList[ai] - dwells[idx]
                tList.insert(ai, arrival)
                sList.insert(ai, sList[ai])
                offset += 1
            return np.array(tList), np.array(sList)

        # ==================================================================
        if graphId == "speed":
            title   = lan.get("speed_lim", "Speed Limits")
            primary = []
            pairs = [
                ("stationSpeedLimits", "speedLimits",   lan.get("speed_lim")),
                ("stationSpeed100",    "speedLimits100", lan.get("speed_lim_100")),
                ("stationSpeed130",    "speedLimits130", lan.get("speed_lim_130")),
                ("stationSpeed150",    "speedLimits150", lan.get("speed_lim_150")),
                ("stationSpeedK",      "speedLimitsK",   lan.get("speed_lim_K")),
            ]
            for sk, vk, lbl in pairs:
                st = self.dataStorage.get(sk)
                sp = self.dataStorage.get(vk)
                if st is not None and sp is not None and len(st) > 0 and len(sp) > 0:
                    primary.append(dict(x=st, y=sp, label=lbl, form=(vk, None, None),
                                        step=True, marker='s'))
            win = gui_overlay.PopupPlotWindow(title, self, lan)
            win.drawData(primary,
                          xlabel=lan.get("station","Station [km]"),
                          ylabel=lan.get("speed_lim","Speed Limits"),
                          title=title)

        # ------------------------------------------------------------------
        elif graphId == "cant_curv":
            title   = f'{lan.get("cant","Cant")} / {lan.get("curvature","Curvature")}'
            primary = []
            secondary = []

            cantSeries = [
                ("stationCant",         "cant",       lan.get("cant")),
                ("stationCantPossible", "cantPossible",lan.get("cant_possible")),
                ("stationCantPossible", "cDef100",    lan.get("cdef_100")),
                ("stationCantPossible", "cDef130",    lan.get("cdef_130")),
                ("stationCantPossible", "cDef150",    lan.get("cdef_150")),
                ("stationCantPossible", "cDefK",      lan.get("cdef_K")),
                ("stationCantPossible", "cantDef100", lan.get("cant_def_100")),
                ("stationCantPossible", "cantDef130", lan.get("cant_def_130")),
                ("stationCantPossible", "cantDef150", lan.get("cant_def_150")),
                ("stationCantPossible", "cantDefK",   lan.get("cant_def_K")),
            ]
            for sk, dk, lbl in cantSeries:
                x = lxml.get(sk)
                y = lxml.get(dk)
                if x is not None and y is not None and len(x) > 0 and len(y) > 0:
                    primary.append(dict(x=x, y=y, label=lbl, form=(dk, None, None),
                                        marker='o'))

            for sk, ck, lbl in [
                ("stationHorizontal",    "curvature",    lan.get("curvature")),
                ("stationHorizontalBaseline", "curvatureBaseline", lan.get("curvature_baseline")),
            ]:
                x = lxml.get(sk)
                y = lxml.get(ck)
                if x is not None and y is not None and len(x) > 0 and len(y) > 0:
                    # The imported curve is drawn where it stands on the active chainage
                    if sk in BASELINE_STATION_KEYS:
                        x = geometry_engine.projectChainageKmArray(lxml, x)
                    secondary.append(dict(x=x, y=y, label=lbl, form=(ck, None, None),
                                          marker='o'))

            def fracFmt(x, pos=None):
                if np.isclose(x, 0, atol=1e-6):
                    return "0"
                sign = "-" if x < 0 else ""
                return f"{sign}1/{abs(int(round(1/x)))}"

            win = gui_overlay.PopupPlotWindow(title, self, lan)
            win.drawData(
                primary,
                xlabel=lan.get("station","Station [km]"),
                ylabel=lan.get("cant","Cant [mm]"),
                title=title,
                secondarySeries=secondary or None,
                secondaryYlabel=lan.get("curvature","Curvature [1/m]"),
                secondaryFormatter=fracFmt,
                symmetricYlim=True,
            )

        # ------------------------------------------------------------------
        elif graphId == "profile":
            title   = lan.get("profile", "Profile")
            primary = []
            annotations = []
            stV = lxml.get("stationVertical")
            elev = lxml.get("elevation")
            slp  = lxml.get("slope")
            if stV is not None and elev is not None and len(stV) > 0:
                primary.append(dict(x=stV, y=elev,
                                    label=lan.get("profile","Profile"),
                                    form=("profile", None, None), marker='o'))
                if slp is not None and len(slp) > 0:
                    midX = (stV[:-1] + stV[1:]) / 2
                    midZ = (elev[:-1] + elev[1:]) / 2
                    for i in range(len(midX)):
                        annotations.append(dict(x=midX[i], y=float(midZ[i]) + 0.1,
                                                 text=f"{number_format.number(slp[i], 2)} ‰", fontsize=6))
            win = gui_overlay.PopupPlotWindow(title, self, lan)
            win.drawData(primary,
                          xlabel=lan.get("station","Station [km]"),
                          ylabel=lan.get("elevation","Elevation [m]"),
                          title=title,
                          textAnnotations=annotations)

        # ------------------------------------------------------------------
        elif graphId == "tacho_track":
            title   = lan.get("kinematicsSpeedLimitTrack", "Speed–Distance")
            primary = []
            vehiclesSettTt = self.dataStorage.get("settingsData", {}).get("vehicles", [])
            for vIdx in range(numVehicles):
                stLim = self.dataStorage.get(f"stationSpeedLimitM_{vIdx}")
                spLim = self.dataStorage.get(f"speedLimitsM_{vIdx}")
                stKin = self.dataStorage.get(f"kinematicsStationM_{vIdx}")
                spKin = self.dataStorage.get(f"kinematicsSpeedM_{vIdx}")
                if stLim is not None and spLim is not None and len(stLim) > 0:
                    # Same ascending-sort fix as plotKinematics tacho_track
                    isRevTt = (vIdx < len(vehiclesSettTt) and
                                 vehiclesSettTt[vIdx].get("runReversed", False))
                    if isRevTt and len(stLim) > 1:
                        si = np.argsort(stLim)
                        stLimP = stLim[si]
                        spLimP = spLim[si]
                    else:
                        stLimP, spLimP = stLim, spLim
                    primary.append(dict(x=stLimP/dFactor, y=spLimP*vFactor,
                                        label=splimLbl+vehicleLabel(vIdx),
                                        form=vehicleForm("Limit", vIdx), step=True, marker='s'))
                if stKin is not None and spKin is not None and len(stKin) > 0:
                    primary.append(dict(x=stKin/dFactor, y=spKin*vFactor,
                                        label=spdLbl+vehicleLabel(vIdx),
                                        form=vehicleForm("Speed", vIdx)))
            # Stop markers – vertical line at each station position
            axlines = []
            # Raw stops would miss the projected chainages entirely after an optimization
            trainStops = batch_metrics.stopsList(self.dataStorage)
            for stop in trainStops:
                try:
                    sM  = float(stop[0]) * 1000.0
                    name = str(stop[2]) if len(stop) > 2 else ""
                except (IndexError, ValueError):
                    continue
                al = dict(axis="x", pos=sM/dFactor,
                          color=plot_widgets.STATION_MARKER_COLOR, linestyle="--", alpha=0.7)
                if name:
                    al.update(label_text=f" {name}", label_rotation=90,
                              label_va="bottom", label_color="ink",
                              label_fontsize=8, label_alpha=0.7, label_y=0)
                axlines.append(al)
            win = gui_overlay.PopupPlotWindow(title, self, lan)
            win.drawData(primary, xlabel=distLbl, ylabel=splimLbl,
                          title=title, axlines=axlines or None)

        # ------------------------------------------------------------------
        elif graphId == "tacho_time":
            title   = lan.get("kinematicsSpeedLimitTime", "Speed–Time")
            primary = []
            for vIdx in range(numVehicles):
                spLimT = self.dataStorage.get(f"speedLimitsT_{vIdx}")
                spLim   = self.dataStorage.get(f"speedLimitsM_{vIdx}")
                kinT    = self.dataStorage.get(f"kinematicsTimeS_{vIdx}")
                kinSp   = self.dataStorage.get(f"kinematicsSpeedM_{vIdx}")
                if spLimT is not None and spLim is not None and len(spLimT) > 0:
                    primary.append(dict(x=spLimT/tFactor, y=spLim*vFactor,
                                        label=splimLbl+vehicleLabel(vIdx),
                                        form=vehicleForm("Limit", vIdx), step=True, marker='s'))
                if kinT is not None and kinSp is not None and len(kinT) > 0:
                    pt, pv = expandStops(vIdx, kinT, kinSp)
                    primary.append(dict(x=pt/tFactor, y=pv*vFactor,
                                        label=spdLbl+vehicleLabel(vIdx),
                                        form=vehicleForm("Speed", vIdx)))
            # Stop markers – vertical line at interpolated arrival time per vehicle
            axlines = []
            trainStops    = self.dataStorage.get("settingsData", {}).get("trainStops", [])
            vehiclesSett = self.dataStorage.get("settingsData", {}).get("vehicles", [])
            for stop in trainStops:
                try:
                    sM  = float(stop[0]) * 1000.0
                    name = str(stop[2]) if len(stop) > 2 else ""
                except (IndexError, ValueError):
                    continue
                for vIdx in range(numVehicles):
                    kinSt = self.dataStorage.get(f"kinematicsStationM_{vIdx}")
                    kinT2 = self.dataStorage.get(f"kinematicsTimeS_{vIdx}")
                    isRev = (vehiclesSett[vIdx].get("runReversed", False)
                              if vIdx < len(vehiclesSett) else False)
                    if kinSt is None or kinT2 is None or len(kinSt) == 0:
                        continue
                    xp, fp = kinSt, kinT2
                    if isRev:
                        xp, fp = kinSt[::-1], kinT2[::-1]
                    stopTime = np.interp(sM, xp, fp)
                    al = dict(axis="x", pos=stopTime/tFactor,
                              color=plot_widgets.seriesColor(vehicleForm("Limit", vIdx)[0]), linestyle=":", alpha=0.5)
                    if name:
                        al.update(label_text=f" {name} (V{vIdx+1})",
                                  label_rotation=90, label_va="bottom",
                                  label_color=plot_widgets.seriesColor(vehicleForm("Limit", vIdx)[0]),
                                  label_fontsize=7, label_alpha=0.7, label_y=0)
                    axlines.append(al)
            win = gui_overlay.PopupPlotWindow(title, self, lan)
            win.drawData(primary, xlabel=timeLbl, ylabel=splimLbl,
                          title=title, axlines=axlines or None)

        # ------------------------------------------------------------------
        elif graphId == "dist_time":
            title   = lan.get("kinematicsDistanceTime", "Distance–Time")
            primary = []
            for vIdx in range(numVehicles):
                spLimT = self.dataStorage.get(f"speedLimitsT_{vIdx}")
                stLim   = self.dataStorage.get(f"stationSpeedLimitM_{vIdx}")
                kinT    = self.dataStorage.get(f"kinematicsTimeS_{vIdx}")
                kinSt   = self.dataStorage.get(f"kinematicsStationM_{vIdx}")
                if spLimT is not None and stLim is not None and len(spLimT) > 0:
                    primary.append(dict(x=spLimT/tFactor, y=stLim/dFactor,
                                        label=splimLbl+vehicleLabel(vIdx),
                                        form=vehicleForm("Limit", vIdx), marker='s'))
                if kinT is not None and kinSt is not None and len(kinT) > 0:
                    pt, ps = expandStopsStation(vIdx, kinT, kinSt)
                    primary.append(dict(x=pt/tFactor, y=ps/dFactor,
                                        label=distLbl+vehicleLabel(vIdx),
                                        form=vehicleForm("Speed", vIdx)))
            # Stop markers – horizontal line at each station position
            axlines = []
            # Raw stops would miss the projected chainages entirely after an optimization
            trainStops = batch_metrics.stopsList(self.dataStorage)
            for stop in trainStops:
                try:
                    sM  = float(stop[0]) * 1000.0
                    name = str(stop[2]) if len(stop) > 2 else ""
                except (IndexError, ValueError):
                    continue
                al = dict(axis="y", pos=sM/dFactor,
                          color=plot_widgets.STATION_MARKER_COLOR, linestyle="--", alpha=0.7)
                if name:
                    al.update(label_text=f" {name}", label_va="bottom",
                              label_color="ink", label_fontsize=8,
                              label_alpha=0.7, label_x=0)
                axlines.append(al)
            win = gui_overlay.PopupPlotWindow(title, self, lan)
            win.drawData(primary, xlabel=timeLbl, ylabel=distLbl,
                          title=title, axlines=axlines or None)

        # ------------------------------------------------------------------
        elif graphId == "forces":
            title   = lan.get("kinematicsForces", "Forces Profile")
            primary = []
            for vIdx in range(numVehicles):
                kinSt = self.dataStorage.get(f"kinematicsStationM_{vIdx}")
                fTrac = self.dataStorage.get(f"kinematicsForceTractionKN_{vIdx}")
                fBrk  = self.dataStorage.get(f"kinematicsForceBrakingKN_{vIdx}")
                fRes  = self.dataStorage.get(f"kinematicsForceResistanceKN_{vIdx}")
                if kinSt is None or len(kinSt) == 0:
                    continue
                x = kinSt / dFactor
                for arr, quantity, lblKey in [
                    (fTrac, "Traction", "forceTraction"),
                    (fBrk,  "Braking", "forceBraking"),
                    (fRes,  "Resistance", "forceResistance"),
                ]:
                    if arr is not None and len(arr) > 0:
                        primary.append(dict(x=x, y=arr,
                                            label=lan.get(lblKey, lblKey)+vehicleLabel(vIdx),
                                            form=vehicleForm(quantity, vIdx)))
            win = gui_overlay.PopupPlotWindow(title, self, lan)
            win.drawData(primary,
                          xlabel=distLbl,
                          ylabel=lan.get("forceKN", "Force [kN]"),
                          title=title)

        else:
            return  # unknown id — do nothing

        # Adopt the active theme so the popup does not open with default colours
        win.applyTheme(self.themeManager.isDarkActive, self.themeManager.currentTokens)

        # Show window and keep reference alive so Qt doesn't GC it
        win.show()
        self.popupWindows.append(win)

    def cleanData(self):
        if self.raisePendingSeamReview():
            return
        self.cleanLandXMLData()
        self.cleanTTPData()
        self.cleanCalculatedCants()
        self.cleanCalculatedSpeeds()

        keep = ["settingsData",]

        for key in list(self.dataStorage.keys()):
            if key not in keep:
                del self.dataStorage[key]

        self.baselineAlignmentCache = None
        self.optimizationImpactSignatureCache = None
        self.sheetWidget.canvas.clearSlewPlot()
        self.updateOptimizationActionState()

        self.sheetWidget.canvas.clearAll()
        self.sheetWidget.requestUpdate()
        self.kinematicsWidget.clearAll()
        # A full clean must not leave a stale alignment behind on the map
        self.mapWidget.resetMap()
        self.batchResults.clear()
        self.variantDashboardWidget.clearAll()
        # The matrix and the statistics belong to the deleted data, so their panels are emptied too
        self.refreshScenarioMatrixDock()
        self.dockScenarioMatrix.requestUpdate()
        self.refreshTrackStatsDock()
        self.refreshPatternCombo()
        self.setEngineStatus(self.translationManager.getLanguage(self.currentLanguage).get("statusNoData", "No data"))
        self.updateStatusChainage(None)
        self.markProjectModified()

    def cleanTTPData(self):
        self.textboxRawTTP.setXmlText("")
        self.tableTTP.setData({})
        self.dataStorage["stationSpeedLimits"] = []
        self.dataStorage["speedLimits"] = []
        self.sourceStack.clearKind(source_stack.TTP_KIND)
        self.plotSpeedLimits()
        self.plotKinematics()
        # The geometry stays, only the speed colouring it fed has to be refreshed
        self.updateMapWithSpeeds()
        self.markProjectModified()

    def cleanLandXMLData(self):
        if self.raisePendingSeamReview():
            return
        self.textboxRawLandXML.setXmlText("")
        self.tableLandXML.setData({})
        self.dataStorage["LandXML"] = {}
        self.sourceStack.clearKind(source_stack.LANDXML_KIND)
        self.plotCant()
        self.plotCurvature()
        self.plotProfile()
        # The alignment is gone, so the map must not keep showing it
        self.mapWidget.resetMap()
        self.markProjectModified()

    def cleanCalculatedCants(self):
        lxml = self.dataStorage.setdefault("LandXML", {})

        # Cant and cant-deficiency arrays
        for key in ["stationCantPossible", "cantPossible",
                    "cDef100", "cDef130", "cDef150", "cDefK",
                    "cantDef100", "cantDef130", "cantDef150", "cantDefK"]:
            lxml[key] = []

        # Rate-of-change arrays written by the geometry engine
        # (note: suffix is "100/130/150/K", no leading "I")
        for suffix in ["100", "130", "150", "K"]:
            lxml[f"dDdt{suffix}"] = []
            lxml[f"dIdt{suffix}"] = []

        # Utilisation and limit-reached flags (profile names: I100/I130/I150/K)
        for profile in ["I100", "I130", "I150", "K"]:
            lxml[f"util_D_{profile}"]        = []
            lxml[f"util_I_{profile}"]        = []
            lxml[f"limitReachedD_{profile}"] = []
            lxml[f"limitReachedI_{profile}"] = []

        self.clearOptimizationResults(refresh=False)
        self.reportGeometryWidget.setPlainText("")
        self.plotCant()
        self.plotSpeedLimits()

    def cleanCalculatedSpeeds(self):
        # Geometry-derived speed profiles (all four speed classes)
        for suffix in ["100", "130", "150", "K"]:
            self.dataStorage[f"stationSpeed{suffix}"] = []
            self.dataStorage[f"speedLimits{suffix}"]  = []

        # Per-vehicle kinematics and speed-limit arrays
        for vIdx in range(vehicle_catalog.MAX_VEHICLES):
            self.dataStorage[f"kinematicsStationM_{vIdx}"]        = []
            self.dataStorage[f"kinematicsSpeedM_{vIdx}"]          = []
            self.dataStorage[f"kinematicsTimeS_{vIdx}"]           = []
            self.dataStorage[f"kinematicsAcceleration_{vIdx}"]    = []
            self.dataStorage[f"kinematicsForceTractionKN_{vIdx}"] = []
            self.dataStorage[f"kinematicsForceBrakingKN_{vIdx}"]  = []
            self.dataStorage[f"kinematicsForceResistanceKN_{vIdx}"] = []
            self.dataStorage[f"kinematicsDwellTimesS_{vIdx}"]     = []
            self.dataStorage[f"stationSpeedLimitM_{vIdx}"]        = []
            self.dataStorage[f"speedLimitsM_{vIdx}"]              = []
            self.dataStorage[f"speedLimitsT_{vIdx}"]              = []
            # Warning flag — remove entirely so downstream code gets None / missing key
            self.dataStorage.pop(f"kinematicsWarning_{vIdx}", None)

        # A stale cache would be reprojected onto the flat keys the next time a tier is selected
        self.simulationResultsByProfile = {}
        self.dataStorage.pop("simulatedTrainStops", None)
        self.profileState.refreshAvailability(self.dataStorage)

        self.reportVehicleTable.setData({})
        self.showReportParts()
        self.plotSpeedLimits()
        self.plotKinematics()

    # Map settings
    def openMapSettings(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        dialog = gui_overlay.MapSettingsDialog(self.epsgInput, self.mapWidget.currentBaseMap,
                                               self.mapWidget.drawMode, self.mapWidget.speedProfile,
                                               lan, self, self.mapWidget.cartoApiKey)
        if dialog.exec():
            self.epsgInput, selectedMap, drawMode, speedProfile = dialog.getMapSettings()
            self.storeCartoApiKey(dialog.getBasemapApiKey(), lan)
            self.mapWidget.setBaseMap(selectedMap)
            self.mapWidget.setDrawOptions(drawMode, speedProfile)

    # Keep a changed CARTO key in the credential vault only, an empty field removes it
    def storeCartoApiKey(self, apiKey, lan):
        if apiKey == self.mapWidget.cartoApiKey:
            return
        isStored = basemap_key.saveKey(apiKey) if apiKey else basemap_key.deleteKey()
        if not isStored:
            self.setEngineStatus(lan.get(
                "mapApiKeyVaultFailed",
                "The CARTO key could not be saved securely and applies to this session only"))
        self.mapWidget.setCartoApiKey(apiKey)

    # Captions of the commands by the name of their action, without the mark of a window
    def commandCaptions(self):
        names = {command.get("action", "") for command in self.shortcutManager.commands}
        return {name: getattr(self, name).text().replace("&", "").rstrip("….")
                for name in names if getattr(self, name, None) is not None}

    # Custom shortcuts and command aliases
    def openShortcutSettings(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        dialog = ShortcutSettingsDialog(self.shortcutManager.commands,
                                        self.shortcutManager.floatingInputEnabled, lan, self,
                                        captions=self.commandCaptions())
        if dialog.exec():
            self.shortcutManager.saveCommands(dialog.getCommands(), dialog.isFloatingInputEnabled())
            self.shortcutManager.applyShortcuts(self)

    # Save every live preference (layout, shortcuts, theme, units, default vehicles) to a portable file
    def exportPresets(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        defaultPath = str(getWritableRoot() / "config" / "presets.json")
        filepath, _ = QFileDialog.getSaveFileName(
            self, lan.get("exportPresets", "Export Presets..."), defaultPath, "JSON Files (*.json)")
        if not filepath:
            return

        try:
            payload = self.presetManager.buildPresetPayload(self)
            with open(filepath, "w", encoding="utf-8") as fileHandle:
                json.dump(payload, fileHandle, indent=2, ensure_ascii=False)
            self.showStatusMessage(
                lan.get("statusPresetsExported", "Presets exported"))
        except OSError as exportError:
            if messages.tellUnwritableFile(self, lan, filepath, exportError):
                self.exportPresets()

    # Load a portable presets file and confirm before it overwrites the current setup
    def importPresets(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        defaultPath = str(getWritableRoot() / "config" / "presets.json")
        filepath, _ = QFileDialog.getOpenFileName(
            self, lan.get("importPresets", "Import Presets..."), defaultPath, "JSON Files (*.json)")
        if not filepath:
            return

        try:
            with open(filepath, encoding="utf-8") as fileHandle:
                payload = json.load(fileHandle)
        except (OSError, ValueError) as importError:
            if messages.tellUnreadableFile(self, lan, filepath, importError):
                self.importPresets()
            return

        answer = QMessageBox.question(
            self, lan.get("importPresets", "Import Presets..."),
            lan.get("importPresetsConfirm",
                    "This replaces your current layout, shortcuts, theme and units. Continue?"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if answer != QMessageBox.StandardButton.Yes:
            return

        # Rebuilding the dock layout inside the closing dialog crashes the embedded web view
        QTimer.singleShot(0, lambda: self.runPresetImport(payload))

    # Apply an imported presets payload once the confirm dialog has fully closed
    def runPresetImport(self, payload):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        try:
            self.presetManager.applyPresetPayload(self, payload)
            self.showStatusMessage(
                lan.get("statusPresetsImported", "Presets imported"))
        except Exception as importError:
            messages.tellFailure(self, lan, lan.get("presetsFailed", "The settings could not be applied"),
                                 lan.get("presetsFailedText", "Check the file, some settings may have changed already."),
                                 importError)

    # Geometry settings
    def openGeometrySettings(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)

        dialog = gui_overlay.GeometrySettingsDialog(self.dataStorage.get("settingsData", {}), lan, self)
        if dialog.exec():
            self.dataStorage["settingsData"].update(dialog.getSettings())
            self.markProjectModified()

    # Vehicle settings
    def openVehicleSettings(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)

        dialog = VehicleSettingsDialog(self.dataStorage.get("settingsData", {}), lan,
                                       catalog=self.vehicleCatalog,
                                       isDarkActive=self.themeManager.isDarkActive,
                                       tokens=self.themeManager.currentTokens, parent=self)
        if dialog.exec():
            self.dataStorage["settingsData"].update(dialog.getSettings())
            # A newly added vehicle carries no direction of its own, so the shared one is restamped
            self.applyRunDirectionToVehicles()
            self.profileState.refreshAvailability(self.dataStorage)
            self.rebuildVehicleReportMenus()
            self.dockScenarioMatrix.requestUpdate()
            self.markProjectModified()

    # Vehicle catalog browser, reachable standalone or from within Vehicle Settings
    def openVehicleCatalog(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        dialog = VehicleCatalogDialog(self.vehicleCatalog, lan,
                                      isDarkActive=self.themeManager.isDarkActive,
                                      tokens=self.themeManager.currentTokens, parent=self)
        dialog.exec()

    # Granular purge: segment manager plus optional calculation, stops and complete reset scopes
    def openPurgeDialog(self):
        if self.raisePendingSeamReview():
            return
        lan = self.translationManager.getLanguage(self.currentLanguage)
        dialog = PurgeDataDialog(self.sourceStack, lan, self)
        if dialog.exec():
            self.executePurgeRequest(dialog.getPurgeRequest())

    # Carry out the scopes and segment removals chosen in the purge dialog
    def executePurgeRequest(self, request):
        lan = self.translationManager.getLanguage(self.currentLanguage)

        if request["completeReset"]:
            # Deferred so the closing modal never overlaps a folium rebuild, mirrors resetLayout
            QTimer.singleShot(0, self.performCompleteReset)
            return

        if request["removedSourceIds"]:
            self.applySourceRemovals(request["removedSourceIds"])

        if request["purgeResults"]:
            self.cleanCalculatedCants()
            self.cleanCalculatedSpeeds()

        if request["purgeStops"]:
            self.cleanTTPData()
            purgedSettings = self.dataStorage.setdefault("settingsData", {})
            purgedSettings["trainStops"] = []
            purgedSettings["stopRecords"] = []
            stops_model.syncTrainStops(purgedSettings)

        self.refreshPatternCombo()
        self.refreshStations()
        self.plotKinematics()
        self.refreshTrackStatsDock()
        self.dockScenarioMatrix.requestUpdate()
        self.markProjectModified()
        self.showStatusMessage(lan.get("purgeDone", "Purge completed"))

    # Wipe the entire project, the deferred complete reset scope of the purge dialog
    def performCompleteReset(self):
        self.cleanData()
        self.failedSteps.clear()
        self.sourceStack.clearAll()
        self.mapWidget.clearViewState()
        self.dataStorage["settingsData"] = copy.deepcopy(default_values.defVal)
        self.mapWidget.resetMap()
        self.refreshPatternCombo()
        self.refreshScenarioMatrixDock()
        self.dockScenarioMatrix.requestUpdate()
        self.refreshTrackStatsDock()

        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.showStatusMessage(lan.get("purgeDone", "Purge completed"))

    # Launch the batch configuration dialog and, once accepted, start the run on the next event loop turn
    def openBatchProcessing(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        if self.batchController.isRunning():
            messages.tell(self, lan, messages.KIND_NEWS, lan.get("batchAlreadyRunning", "A batch is already running"),
                          lan.get("calculationBusy", "Wait for the running calculation to finish"))
            return

        dialog = BatchProcessingDialog(self.dataStorage.get("settingsData", {}), self.batchConfigStore, lan, self)
        if dialog.exec():
            batchConfigData = dialog.getBatchConfig()
            # Deferred so the closing modal never overlaps building the progress dialog and starting a thread
            QTimer.singleShot(0, lambda: self.startBatchRun(batchConfigData))

    # Parse and merge every LandXML source, then expand the full cross product of variant specs
    def prepareBatchVariants(self, batchConfigData):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        problems = self.batchConfigStore.validateConfig(batchConfigData)
        if problems:
            raise ValueError("; ".join(lan.get(code, code) for code in problems))

        epsgInput = batchConfigData.get("epsgInput", "EPSG:5514")
        parsedList = []
        for source in batchConfigData["trackSources"]:
            fileContent = readfile.ReadFile().Read(source["filePath"])
            if not fileContent or fileContent.startswith("Error"):
                raise ValueError(f"{source.get('fileName', source['filePath'])}: {fileContent}")
            parsed = readfile.ReadFile().ParseLandXML(fileContent, epsgInput, source.get("alignmentIndex", 0))
            if "error" in parsed:
                raise ValueError(f"{source.get('fileName', source['filePath'])}: {parsed['error']}")
            parsedList.append(parsed)

        rebaseChainage = batchConfigData.get("chainageMode", "sequential") != "asImported"
        mergedLandXml, junctions = landxml_merger.concatAlignments(
            parsedList, startChainageKm=batchConfigData.get("startChainageKm", 0.0), rebaseChainage=rebaseChainage)

        warnJunctions = [j for j in junctions if j["gapMeters"] > landxml_merger.JUNCTION_GAP_WARN_M]
        if warnJunctions:
            gapText = ", ".join(f"{number_format.number(j['gapMeters'])} m {lan.get('placeAt', 'at')} {number_format.chainage(j['stationKm'])}" for j in warnJunctions)
            messages.tell(self, lan, messages.KIND_WARNING, lan.get("merge_gap_warning_title", "Warning"),
                          f"{lan.get('batchJunctionGapWarn', 'Large gap detected')}: {gapText}")

        variantSpecs = batch_config.expandVariantSpecs(batchConfigData)
        return variantSpecs, mergedLandXml, junctions

    # Enable or disable every action that would otherwise race a running batch against dataStorage
    def setBatchActionsEnabled(self, isEnabled):
        for actionName in ("calculateGeometryAction", "calculateGeometryIAction", "calculateTrainSpeedAction",
                          "scenarioMatrixAction", "cleanDataAction", "openPurgeDialogAction",
                          "openBatchProcessingAction", "exportBatchArchiveAction"):
            getattr(self, actionName).setEnabled(isEnabled)
        self.ribbonPatternCombo.setEnabled(isEnabled)

    # Merge the configured LandXML files, expand the variant matrix, and hand it to the batch controller
    def startBatchRun(self, batchConfigData):
        lan = self.translationManager.getLanguage(self.currentLanguage)

        try:
            variantSpecs, mergedLandXml, junctions = self.prepareBatchVariants(batchConfigData)
        except ValueError as exc:
            if messages.tellFailure(self, lan, lan.get("batchFailed", "Batch failed"), str(exc),
                                    actions=((lan.get("batchBackToSettings", "Back to the variants…"), True),)):
                self.openBatchProcessing()
            return

        self.batchMergedLandXml = mergedLandXml
        self.batchJunctions = junctions
        self.batchResults.setBatchConfig(batchConfigData)

        self.setBatchActionsEnabled(False)
        self.startWork(len(variantSpecs), self.batchController.cancelBatch)
        self.showWork("statusBatchProgress", "Calculating variant {index} of {count}", 0, len(variantSpecs))

        baseStorage = {"settingsData": batchConfigData.get("baseSettings", {})}
        self.batchController.startBatch(baseStorage, variantSpecs, mergedLandXml=mergedLandXml)

    # One variant has started, the status bar says which
    def onBatchVariantStarted(self, index, label):
        self.showWork("statusBatchProgress", "Calculating variant {index} of {count}", index,
                      self.statusProgress.maximum(), label)

    # One variant has finished
    def onBatchVariantFinished(self, index, result):
        self.statusProgress.setValue(index + 1)

    # The whole batch has finished, successfully or partially (cancelled variants included)
    def onBatchFinished(self, results):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.batchResults.setResults(results)
        self.variantDashboardWidget.setResults(self.batchResults)
        self.refreshBatchVariantSelector()
        self.setBatchActionsEnabled(True)
        # The flat arrays must describe the direction that is shown, whatever was toggled meanwhile
        self.applyActiveProfileResults()

        failedCount = sum(1 for result in results if result["status"] == "failed")
        cancelledCount = sum(1 for result in results if result["status"] == "cancelled")
        summaryText = lan.get("batchCancelled" if cancelledCount else "batchDone", "Batch completed")
        self.endWork()
        self.setEngineStatus(summaryText)
        self.showDashboardView()

        if failedCount:
            failedLines = [f'{result.get("spec", {}).get("label", result["variantId"])}: {result.get("errorText", "")}'
                           for result in results if result["status"] == "failed"]
            messages.tellFailure(
                self, lan, lan.get("batchSomeFailed", "Variants that could not be calculated: {count}").format(
                    count=failedCount),
                lan.get("batchSomeFailedText", "The other variants are complete. The details say what stopped each one."),
                "\n".join(failedLines))

    # The worker thread raised an exception outside of a single variant's own try/except
    def onBatchFailed(self, message):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.setBatchActionsEnabled(True)
        self.applyActiveProfileResults()
        self.endWork()
        self.setEngineStatus(lan.get("batchFailed", "Batch failed"))
        messages.tellFailure(self, lan, lan.get("batchFailed", "Batch failed"),
                             lan.get("failureKeepsResults", "The results from before stay as they were."), message)

    # Package the last batch's reports, protocols and comparison data into one ZIP archive
    def exportBatchArchive(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        if self.batchResults.isEmpty():
            if messages.tell(self, lan, messages.KIND_NEWS, lan.get("dashboardNoResults", "No batch results yet"),
                             lan.get("dashboardEmptyText", "Choose lines, vehicles and stops, and compare their results here."),
                             actions=((lan.get("dashboardEmptyButton", "Calculate variants…"), True),)):
                self.openBatchProcessing()
            return

        batchConfigData = self.batchResults.batchConfig()
        configName = batchConfigData.get("configName") or "batch"
        defaultName = f"COYPU_batch_{configName}_{datetime.now().strftime('%Y%m%d-%H%M%S')}.zip"
        zipPath, _ = QFileDialog.getSaveFileName(
            self, lan.get("exportBatchArchive", "Export batch reports to ZIP..."), defaultName, "ZIP Archive (*.zip)")
        if not zipPath:
            return

        exportFormats = batchConfigData.get("exportFormats", {"txt": True, "csv": True})

        # A synchronous write cannot be safely interrupted in the middle, so there is nothing to stop
        self.startWork(len(self.batchResults.results()))
        self.setEngineStatus(lan.get("batchProgressZip", "Packaging archive..."))
        self.statusBarWidget.repaint()

        exporter = batch_export.BatchArchiveExporter(self.batchResults, batchConfigData,
                                                      self.translationManager.getFileLanguage(self.currentLanguage),
                                                      mergedLandXml=self.batchMergedLandXml, junctions=self.batchJunctions)

        def onArchiveProgress(index, total):
            self.statusProgress.setValue(index + 1)
            self.statusBarWidget.repaint()

        try:
            with tempfile.TemporaryDirectory() as tmpDir:
                plotFormats = {key for key in ("png", "svg") if exportFormats.get(key)}
                plotImagePaths = self.variantDashboardWidget.exportPlotImages(tmpDir, plotFormats) if plotFormats else []
                exporter.exportArchive(zipPath, exportFormats, plotImagePaths, progressCallback=onArchiveProgress)
            self.endWork()
            self.setEngineStatus(f"{lan.get('exportBatchArchive', 'Export batch reports to ZIP...')}: {zipPath}")
        except Exception as exc:
            self.endWork()
            self.setEngineStatus(lan.get("fileUnwritable", "The file was not saved"))
            if messages.tellUnwritableFile(self, lan, zipPath, exc):
                self.exportBatchArchive()

    # Drop the chosen source stack entries and rebuild the affected datasets from the survivors
    def applySourceRemovals(self, removedSourceIds):
        for sourceId in removedSourceIds:
            self.sourceStack.removeEntry(sourceId)
        self.rebuildLandXMLFromStack()
        self.rebuildTtpFromStack()

    # Stops settings
    def openStopsSettings(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        settingsData = self.dataStorage.setdefault("settingsData", {})
        previousStops = copy.deepcopy(settingsData.get("trainStops", []))
        stopKeys = ("stopRecords", "activeStopPattern", "spPopulationThreshold", "isSpThresholdAuto",
                    "defaultDwellTime")
        previousState = copy.deepcopy({key: settingsData.get(key) for key in stopKeys})
        dialog = gui_overlay.StopsSettingsDialog(settingsData, lan, self)
        if dialog.exec():
            settingsData.update(dialog.getSettings())
            stops_model.syncTrainStops(settingsData)
            # An OK without any edit changes nothing, so it neither marks the project nor re-runs anything
            if {key: settingsData.get(key) for key in stopKeys} == previousState:
                return
            self.onStopsChanged(previousStops)

    # Everything that follows new stops or another active pattern, whichever control changed them
    def onStopsChanged(self, previousStops):
        settingsData = self.dataStorage.setdefault("settingsData", {})
        # New stops must reach the map and both station aware plots
        self.refreshStations()
        self.plotKinematics()
        self.refreshPatternCombo()
        self.dockScenarioMatrix.requestUpdate()
        self.markProjectModified()
        # A changed pattern or stop list re-runs an existing simulation
        if (settingsData.get("trainStops", []) != previousStops and self.simulationResultsByProfile
                and not self.isCalculationRunning()):
            self.calculateTrainSpeed()

    # The ribbon selector picked another stopping pattern, same effect as the dialog's own combo
    def onRibbonPatternChanged(self, index):
        patternKey = self.ribbonPatternCombo.currentData()
        settingsData = self.dataStorage.setdefault("settingsData", {})
        if patternKey is None or patternKey == settingsData.get("activeStopPattern"):
            return
        previousStops = copy.deepcopy(settingsData.get("trainStops", []))
        settingsData["activeStopPattern"] = patternKey
        stops_model.syncTrainStops(settingsData)
        self.onStopsChanged(previousStops)

    # Rebuild the ribbon pattern selector from the stop records, with the stop count of every pattern
    def refreshPatternCombo(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        settingsData = self.dataStorage.get("settingsData", {}) or {}
        records = stops_model.normalizeStopRecords(settingsData.get("stopRecords"))
        counts = stops_model.patternStopCounts(records)
        activeKey = stops_model.normalizePatternKey(settingsData.get("activeStopPattern"))

        self.ribbonPatternLabel.setText(lan.get("ribbonPatternLabel", "Stopping pattern"))
        self.ribbonPatternCombo.setToolTip(lan.get(
            "activeStopPatternTip", "Pattern used by the simulation, the map and the statistics"))
        self.ribbonPatternCombo.blockSignals(True)
        self.ribbonPatternCombo.clear()
        for patternKey in stops_model.PATTERN_KEYS:
            self.ribbonPatternCombo.addItem(
                f'{patternKey}, {self.countText("stepStops", counts[patternKey])}', patternKey)
            self.ribbonPatternCombo.setItemData(
                self.ribbonPatternCombo.count() - 1, patternCaptionFor(lan, patternKey), Qt.ItemDataRole.ToolTipRole)
        self.ribbonPatternCombo.setCurrentIndex(max(0, self.ribbonPatternCombo.findData(activeKey)))
        self.ribbonPatternCombo.blockSignals(False)

    # Recovery margins and rounding of the scheduled travel time
    def openScheduleSettings(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        settingsData = self.dataStorage.setdefault("settingsData", {})
        dialog = gui_overlay.ScheduleSettingsDialog(settingsData, lan, self)
        if dialog.exec():
            settingsData.update(dialog.getSettings())
            # Scheduled values are computed from the cached raw ones, so nothing is re-simulated
            self.refreshTrackStatsDock()
            self.dockScenarioMatrix.requestUpdate()
            self.markProjectModified()

    # True while a simulation, a batch or a matrix run owns the data storage
    def isCalculationRunning(self):
        return (self.simulationController.isRunning() or self.batchController.isRunning()
                or self.scenarioMatrixController.isRunning()
                or self.optimizationController.isRunning())

    # Tell the user why a project level action waits, returns True when a calculation owns the data
    def warnIfCalculationRunning(self):
        if not self.isCalculationRunning():
            return False
        lan = self.translationManager.getLanguage(self.currentLanguage)
        messages.tell(self, lan, messages.KIND_NEWS, lan.get("calculationBusy", "Wait for the running calculation to finish"),
                      lan.get("calculationBusyText", "Its progress and the button that stops it are in the status bar."))
        return True

    # Reopen the matrix dialog with the selection of the stored matrix
    def rerunScenarioMatrix(self):
        matrix = self.dataStorage.get(scenario_matrix.MATRIX_STORAGE_KEY) or {}
        self.openScenarioMatrix(initialRequest={
            "profileKeys": matrix.get("profileKeys", []), "vehicleIndices": matrix.get("vehicleIndices", []),
            "patternKeys": matrix.get("patternKeys", [])})

    # Choose what a matrix run covers and start it on the worker thread
    def openScenarioMatrix(self, checked=False, initialRequest=None):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        if self.warnIfCalculationRunning():
            return

        vehicles = scenario_matrix.matrixVehicles(self.dataStorage.get("settingsData", {}))
        if not simulation_runner.evaluableProfileKeys(self.dataStorage, vehicles):
            self.tellNoProfile()
            return

        dialog = ScenarioMatrixDialog(self.dataStorage, lan, self, initialRequest)
        if dialog.exec():
            request = dialog.getRequest()
            # Deferred so the closing modal never overlaps starting the worker thread
            QTimer.singleShot(0, lambda: self.startScenarioMatrix(request))

    # Hand the request to the controller and show the progress in the status bar
    def startScenarioMatrix(self, request):
        if self.isCalculationRunning():
            return
        lan = self.translationManager.getLanguage(self.currentLanguage)
        passCount = scenario_matrix.countEnginePasses(len(request["patternKeys"]),
                                                      len(request["profileKeys"]))
        # The job is built before anything is locked, so a failure leaves every action usable
        try:
            self.scenarioMatrixController.startMatrix(
                self.dataStorage, request["profileKeys"], request["vehicleIndices"],
                request["patternKeys"], self.lastCalculationMode)
        except Exception as startError:
            messages.tellFailure(self, lan, lan.get("matrixFailed", "Scenario matrix failed"),
                                 lan.get("failureKeepsResults", "The results from before stay as they were."), startError)
            return
        self.setBatchActionsEnabled(False)
        self.startWork(passCount, self.scenarioMatrixController.cancelMatrix)

    # One engine pass finished, the status bar advances without blocking the event loop
    def onScenarioMatrixProgress(self, completedCount, totalCount):
        self.showWork("statusMatrixProgress", "Scenario matrix: pass {index} of {count}", completedCount, totalCount)

    # Store the finished matrix in the data storage, a cancelled run leaves the previous one untouched
    def onScenarioMatrixFinished(self, payload):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.setBatchActionsEnabled(True)
        self.endWork()
        # The flat arrays must describe the direction that is shown, whatever was toggled meanwhile
        self.applyActiveProfileResults()

        if payload.get("wasCancelled"):
            self.setEngineStatus(lan.get("statusMatrixCancelled", "Scenario matrix cancelled"))
            return

        self.dataStorage[scenario_matrix.MATRIX_STORAGE_KEY] = {
            keyName: value for keyName, value in payload.items() if keyName != "wasCancelled"}
        self.dockScenarioMatrix.requestUpdate()
        self.dockScenarioMatrix.show()
        self.dockScenarioMatrix.raise_()
        self.setEngineStatus(lan.get("statusMatrixDone", "Scenario matrix finished"))
        self.markProjectModified()

    def onScenarioMatrixFailed(self, message):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.setBatchActionsEnabled(True)
        self.endWork()
        self.applyActiveProfileResults()
        self.setEngineStatus(lan.get("matrixFailed", "Scenario matrix failed"))
        if messages.tellFailure(self, lan, lan.get("matrixFailed", "Scenario matrix failed"),
                                lan.get("failureKeepsResults", "The results from before stay as they were."), message,
                                ((lan.get("tryAgain", "Try again"), True),)):
            self.openScenarioMatrix()

    # Repaint the matrix panel from the current data storage
    def refreshScenarioMatrixDock(self):
        self.scenarioMatrixWidget.setData(self.dataStorage)

    # Speed settings
    def openSpeedSettings(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        dialog = gui_overlay.SpeedSettingsDialog(self.dataStorage.get("settingsData", {}), lan, self)
        if dialog.exec():
            self.dataStorage["settingsData"].update(dialog.getSettings())
            self.markProjectModified()

    # Design approach settings
    def openDesignApproach(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)

        dialog = gui_overlay.DesignApproachDialog(self.dataStorage.get("settingsData", {}), lan, self)
        if dialog.exec():
            self.dataStorage["settingsData"]["designApproach"] = dialog.getDesignApproach()
            self.dataStorage["settingsData"]["disableGeometryMaxD"] = dialog.isGeometryMaxDDisabled()
            self.dataStorage["settingsData"]["balanceInflectionCants"] = dialog.isInflectionBalancingEnabled()
            self.markProjectModified()

    # Alignment optimization settings, opens the dialog and triggers the optimizer on accept
    def openAlignmentOptimization(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)

        dialog = gui_overlay.AlignmentOptimizationDialog(self.dataStorage.get("settingsData", {}), lan, self)
        if not dialog.exec():
            return
        if dialog.isRevertRequested:
            self.revertToBaselineAlignment()
            return

        self.dataStorage["settingsData"]["alignmentOptimization"] = dialog.getOptimizationConfig()
        self.markProjectModified()
        self.runAlignmentOptimization()

    # Help, reveals the documentation dock instead of opening a modal dialog
    def openHelp(self):
        self.dockHelp.show()
        self.dockHelp.raise_()
        self.helpWidget.reloadDocument()

    def showAbout(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        QMessageBox.about(self, lan.get("aboutTitle", "About COYPU Speed"), lan.get(
            "aboutText", "COYPU Speed {version}").format(version=app_version.__version__))

    # Opens the Coypu Feeder companion project in the system default browser
    def openCoypuFeeder(self):
        QDesktopServices.openUrl(QUrl("https://github.com/surovskyjk/Coypu-Feeder"))

    # Reports
    def generateGeometryReport(self):
        lan = self.translationManager.getFileLanguage(self.currentLanguage)
        lxml = self.dataStorage.get("LandXML", {})
        if not lxml or "stationCantPossible" not in lxml or len(lxml.get("stationCantPossible", [])) < 2:
            screenLan = self.translationManager.getLanguage(self.currentLanguage)
            self.lastGeometryReportLines = [screenLan.get("no_data", "No data available. Calculate values first.")]
            self.reportGeometryWidget.setPlainText(self.lastGeometryReportLines[0])
            self.showReportView()
            return

        stations = lxml["stationCantPossible"]
        geomType = lxml.get("geometryType", [])

        # Localised element-type names used in report headers
        elemTypeNames = {
            "Curve":  lan.get("elemCurve",  "Curve"),
            "Spiral": lan.get("elemSpiral", "Spiral"),
            "Line":   lan.get("elemLine",   "Line"),
        }
        utilDLbl = lan.get("utilD", "Util D")
        utilILbl = lan.get("utilI", "Util I")
        
        if len(geomType) != len(stations):
            self.lastGeometryReportLines = [lan.get("error", "Error") + ": Data lengths do not match. Please recalculate."]
            self.reportGeometryWidget.setPlainText(self.lastGeometryReportLines[0])
            self.showReportView()
            return

        def safeGet(d, key, fallback):
            val = d.get(key)
            if val is None or len(val) != len(stations):
                return fallback
            return val

        cant = safeGet(lxml, "cantPossible", np.zeros_like(stations))
        cDef100 = safeGet(lxml, "cDef100", np.zeros_like(stations))
        cDef130 = safeGet(lxml, "cDef130", np.zeros_like(stations))
        cDef150 = safeGet(lxml, "cDef150", np.zeros_like(stations))
        cDefK = safeGet(lxml, "cDefK", np.zeros_like(stations))

        v100 = safeGet(self.dataStorage, "speedLimits100", np.zeros_like(stations))
        v130 = safeGet(self.dataStorage, "speedLimits130", np.zeros_like(stations))
        v150 = safeGet(self.dataStorage, "speedLimits150", np.zeros_like(stations))
        vK = safeGet(self.dataStorage, "speedLimitsK", np.zeros_like(stations))

        dDdt100 = safeGet(lxml, "dDdt100", np.zeros_like(stations))
        dIdt100 = safeGet(lxml, "dIdt100", np.zeros_like(stations))
        dDdt130 = safeGet(lxml, "dDdt130", np.zeros_like(stations))
        dIdt130 = safeGet(lxml, "dIdt130", np.zeros_like(stations))
        dDdt150 = safeGet(lxml, "dDdt150", np.zeros_like(stations))
        dIdt150 = safeGet(lxml, "dIdt150", np.zeros_like(stations))
        dDdtK = safeGet(lxml, "dDdtK", np.zeros_like(stations))
        dIdtK = safeGet(lxml, "dIdtK", np.zeros_like(stations))

        limD100 = safeGet(lxml, "limitReachedD_I100", np.zeros(len(stations), dtype=bool))
        limI100 = safeGet(lxml, "limitReachedI_I100", np.zeros(len(stations), dtype=bool))
        limD130 = safeGet(lxml, "limitReachedD_I130", np.zeros(len(stations), dtype=bool))
        limI130 = safeGet(lxml, "limitReachedI_I130", np.zeros(len(stations), dtype=bool))
        limD150 = safeGet(lxml, "limitReachedD_I150", np.zeros(len(stations), dtype=bool))
        limI150 = safeGet(lxml, "limitReachedI_I150", np.zeros(len(stations), dtype=bool))
        limDK = safeGet(lxml, "limitReachedD_K", np.zeros(len(stations), dtype=bool))
        limIK = safeGet(lxml, "limitReachedI_K", np.zeros(len(stations), dtype=bool))
        
        radius = safeGet(lxml, "radius", np.full(len(stations), np.inf))
        curvature = safeGet(lxml, "curvature", np.zeros_like(stations))

        utilD100 = safeGet(lxml, "util_D_I100", np.zeros_like(stations))
        utilI100 = safeGet(lxml, "util_I_I100", np.zeros_like(stations))
        utilD130 = safeGet(lxml, "util_D_I130", np.zeros_like(stations))
        utilI130 = safeGet(lxml, "util_I_I130", np.zeros_like(stations))
        utilD150 = safeGet(lxml, "util_D_I150", np.zeros_like(stations))
        utilI150 = safeGet(lxml, "util_I_I150", np.zeros_like(stations))
        utilDK = safeGet(lxml, "util_D_K", np.zeros_like(stations))
        utilIK = safeGet(lxml, "util_I_K", np.zeros_like(stations))

        reportLines = [lan.get("reportGeometryTitle", "=== Geometry Report ==="), ""]

        def calcN(LM, dVal, v):
            if abs(dVal) < 1e-3 or v < 1e-3: return "INF"
            return f"{LM * 1000 / (abs(dVal) * v):.2f}"
            
        def formatR(rVal):
            if np.isinf(rVal) or np.isnan(rVal): return "INF"
            return f"{rVal:.0f}"

        stats = {
            "V100": {"limit_D": 0, "limit_I": 0},
            "V130": {"limit_D": 0, "limit_I": 0},
            "V150": {"limit_D": 0, "limit_I": 0},
            "VK":   {"limit_D": 0, "limit_I": 0}
        }
        profileStats = {
            "V100": {"min_n": float('inf'), "min_nI": float('inf'), "min_nI_all": float('inf'), "min_nI_all_dI": 0.0, "max_dd_dt": 0.0, "max_di_dt": 0.0, "max_D": 0.0, "max_I": 0.0, "max_deltaI": 0.0, "weighted_util_sum_D": 0.0, "weighted_util_sum_I": 0.0, "total_length": 0.0},
            "V130": {"min_n": float('inf'), "min_nI": float('inf'), "min_nI_all": float('inf'), "min_nI_all_dI": 0.0, "max_dd_dt": 0.0, "max_di_dt": 0.0, "max_D": 0.0, "max_I": 0.0, "max_deltaI": 0.0, "weighted_util_sum_D": 0.0, "weighted_util_sum_I": 0.0, "total_length": 0.0},
            "V150": {"min_n": float('inf'), "min_nI": float('inf'), "min_nI_all": float('inf'), "min_nI_all_dI": 0.0, "max_dd_dt": 0.0, "max_di_dt": 0.0, "max_D": 0.0, "max_I": 0.0, "max_deltaI": 0.0, "weighted_util_sum_D": 0.0, "weighted_util_sum_I": 0.0, "total_length": 0.0},
            "VK":   {"min_n": float('inf'), "min_nI": float('inf'), "min_nI_all": float('inf'), "min_nI_all_dI": 0.0, "max_dd_dt": 0.0, "max_di_dt": 0.0, "max_D": 0.0, "max_I": 0.0, "max_deltaI": 0.0, "weighted_util_sum_D": 0.0, "weighted_util_sum_I": 0.0, "total_length": 0.0}
        }
        totalElements = 0
        
        limitsDI = self.dataStorage.get("settingsData", {}).get("dI", [])
        approach = self.dataStorage.get("settingsData", {}).get("designApproach", "standard")
        currAppDI = approach.get("dI", "standard") if isinstance(approach, dict) else approach
        colDI = {"standard": 2, "limit": 3, "minmax": 4}.get(currAppDI, 3)

        def getDeficiencyLimit(v):
            for row in limitsDI:
                if row[0] < v <= row[1]: return row[colDI]
            return limitsDI[-1][colDI] if limitsDI else 0

        for i in range(len(stations) - 1):
            L = (stations[i+1] - stations[i]) * 1000

            profiles = [
                ("V100", v100, cDef100, dDdt100, dIdt100, limD100, limI100, utilD100, utilI100),
                ("V130", v130, cDef130, dDdt130, dIdt130, limD130, limI130, utilD130, utilI130),
                ("V150", v150, cDef150, dDdt150, dIdt150, limD150, limI150, utilD150, utilI150),
                ("VK", vK, cDefK, dDdtK, dIdtK, limDK, limIK, utilDK, utilIK),
            ]

            if L <= 0:
                transitionData = []
                anyDeltaI = False
                dKappa = abs(curvature[i+1] - curvature[i])
                for pName, vArr, iArr, dDArr, dIArr, lDArr, lIArr, utilDArr, utilIArr in profiles:
                    vMin = min(vArr[i], vArr[i+1])
                    # Physical deltaI: D is continuous at L=0 boundary (Stage 3), so D cancels
                    deltaI = 11.8 * vMin**2 * dKappa if vMin > 1e-3 else 0.0
                    dILim = getDeficiencyLimit(vMin)
                    exceeded = deltaI > dILim + 1e-3
                    profileStats[pName]["max_deltaI"] = max(profileStats[pName]["max_deltaI"], deltaI)
                    transitionData.append((pName, deltaI, vMin, dILim, exceeded))
                    if deltaI > 1e-3:
                        anyDeltaI = True
                
                gTypeFrom = geomType[i] if i < len(geomType) else "-"
                gTypeTo = geomType[i+1] if i+1 < len(geomType) else "-"
                if anyDeltaI and gTypeFrom != "Spiral" and gTypeTo != "Spiral":
                    lblFrom = elemTypeNames.get(gTypeFrom, gTypeFrom)
                    lblTo   = elemTypeNames.get(gTypeTo,   gTypeTo)
                    reportLines.append(f"--- {lan.get('reportTransition', 'Transition')} | {lan['station']}: {stations[i]:.3f} | {lblFrom} -> {lblTo} ---")
                    for pName, dIVal, vVal, dILimVal, exceeded in transitionData:
                        flag = " (!)" if exceeded else ""
                        lineStr = f"  [{pName}] V: {vVal:.0f} km/h | deltaI: {dIVal:.0f} mm (limit {dILimVal:.0f} mm){flag}"
                        reportLines.append(lineStr)
                    reportLines.append("")
                continue
            
            gType = geomType[i]
            if gType in ["Curve", "Spiral"]:
                totalElements += 1

            rStart = radius[i] if i < len(radius) else float('inf')
            rEnd = radius[i+1] if i+1 < len(radius) else float('inf')
            
            maxVElem = max(v100[i], v100[i+1], v130[i], v130[i+1], v150[i], v150[i+1], vK[i], vK[i+1])
            xVal = L / maxVElem if maxVElem > 0 else float('inf')
            strX = f"{xVal:.2f}" if maxVElem > 0 else "INF"
            
            gTypeLbl  = elemTypeNames.get(gType, gType)
            headerLine = f"--- {gTypeLbl} | {lan['station']}: {stations[i]:.3f} - {stations[i+1]:.3f} | L = {L:.2f} m ({strX}*V)"
            if gType == "Curve":
                headerLine += f" | R: {formatR(rStart)} m"
            elif gType == "Spiral":
                headerLine += f" | R: {formatR(rStart)} -> {formatR(rEnd)} m"
            headerLine += " ---"
            reportLines.append(headerLine)

            for pName, vArr, iArr, dDArr, dIArr, lDArr, lIArr, utilDArr, utilIArr in profiles:
                vStart, vEnd = vArr[i], vArr[i+1]
                signDStart = np.sign(cant[i]) if cant[i] != 0 else 1.0
                signDEnd = np.sign(cant[i+1]) if cant[i+1] != 0 else 1.0
                dStart = signDStart * np.floor(np.abs(cant[i]))
                dEnd = signDEnd * np.floor(np.abs(cant[i+1]))
                signIStart = np.sign(iArr[i]) if iArr[i] != 0 else 1.0
                signIEnd = np.sign(iArr[i+1]) if iArr[i+1] != 0 else 1.0
                iStart = signIStart * np.ceil(np.abs(iArr[i]))
                iEnd = signIEnd * np.ceil(np.abs(iArr[i+1]))
                ddDt = dDArr[i]
                diDt = dIArr[i]

                profileStats[pName]["max_D"] = max(profileStats[pName]["max_D"], abs(dStart), abs(dEnd))
                profileStats[pName]["max_I"] = max(profileStats[pName]["max_I"], abs(iStart), abs(iEnd))
                profileStats[pName]["max_dd_dt"] = max(profileStats[pName]["max_dd_dt"], abs(ddDt))
                profileStats[pName]["max_di_dt"] = max(profileStats[pName]["max_di_dt"], abs(diDt))

                lineStr = f"  [{pName}] V: {vStart:.0f} -> {vEnd:.0f} km/h"
                if gType == "Curve":
                    lineStr += f" | D: {dStart:.0f} mm | I: {iStart:.0f} mm"
                elif gType == "Spiral":
                    dD = abs(dEnd - dStart)
                    dI = abs(iEnd - iStart)
                    
                    if dD > 1e-3 and vStart > 1e-3:
                        nValF = L * 1000 / (dD * vStart)
                        profileStats[pName]["min_n"] = min(profileStats[pName]["min_n"], nValF)
                    if dI > 1e-3 and vStart > 1e-3:
                        nIValF = L * 1000 / (dI * vStart)
                        if dI > getDeficiencyLimit(vStart):
                            profileStats[pName]["min_nI"] = min(profileStats[pName]["min_nI"], nIValF)
                        if nIValF < profileStats[pName]["min_nI_all"]:
                            profileStats[pName]["min_nI_all"] = nIValF
                            profileStats[pName]["min_nI_all_dI"] = dI
                        
                    nVal = calcN(L, dD, vStart)
                    nIVal = calcN(L, dI, vStart)
                    lineStr += f" | D: {dStart:.0f} -> {dEnd:.0f} mm | I: {iStart:.0f} -> {iEnd:.0f} mm | n: {nVal} | nI: {nIVal} | deltaI: {dI:.0f} mm | dD/dt: {ddDt:.2f} mm/s | dI/dt: {diDt:.2f} mm/s"

                utilDVal = max(utilDArr[i], utilDArr[i+1])
                utilIVal = max(utilIArr[i], utilIArr[i+1])
                lineStr += f" | {utilDLbl}: {utilDVal*100:.1f}% | {utilILbl}: {utilIVal*100:.1f}%"

                if gType in ["Curve", "Spiral"]:
                    profileStats[pName]["weighted_util_sum_D"] += utilDVal * L
                    profileStats[pName]["weighted_util_sum_I"] += utilIVal * L
                    profileStats[pName]["total_length"] += L

                if gType in ["Curve", "Spiral"]:
                    if lDArr[i] or lDArr[i+1]: stats[pName]["limit_D"] += 1
                    if lIArr[i] or lIArr[i+1]: stats[pName]["limit_I"] += 1

                reportLines.append(lineStr)
            reportLines.append("")

        reportLines.append(lan.get("reportStatisticsTitle", "=== Limiting Factors Statistics ==="))
        reportLines.append(f"{lan.get('totalElements', 'Total evaluated elements (Curve/Spiral)')}: {totalElements}")
        reportLines.append("")

        for pName in ["V100", "V130", "V150", "VK"]:
            reportLines.append(f"--- {pName} ---")
            reportLines.append(f"  {lan.get('lim_D', 'D (Cant)')} limit: {stats[pName]['limit_D']}x")
            reportLines.append(f"  {lan.get('lim_I', 'I (Cant Deficiency)')} limit: {stats[pName]['limit_I']}x")
            reportLines.append("")

        reportLines.append(lan.get("reportExtremesTitle", "=== Extremes of Geometric Parameters ==="))
        reportLines.append("")

        for pName in ["V100", "V130", "V150", "VK"]:
            reportLines.append(f"--- {pName} ---")
            pStats = profileStats[pName]
            
            strN = f"{pStats['min_n']:.2f}" if pStats['min_n'] != float('inf') else "-"
            strNI = f"{pStats['min_nI']:.2f}" if pStats['min_nI'] != float('inf') else "-"
            strNIAll = f"{pStats['min_nI_all']:.2f} (deltaI = {pStats['min_nI_all_dI']:.0f} mm)" if pStats['min_nI_all'] != float('inf') else "-"
            
            weightedAvgUtilD = pStats["weighted_util_sum_D"] / pStats["total_length"] if pStats["total_length"] > 0 else 0.0
            weightedAvgUtilI = pStats["weighted_util_sum_I"] / pStats["total_length"] if pStats["total_length"] > 0 else 0.0
            reportLines.append(f"  {lan.get('stat_weighted_avg_util_D', 'Weighted Avg Util D [-]')}: {weightedAvgUtilD*100:.2f}%")
            reportLines.append(f"  {lan.get('stat_weighted_avg_util_I', 'Weighted Avg Util I [-]')}: {weightedAvgUtilI*100:.2f}%")

            reportLines.append(f"  {lan.get('stat_min_n', 'Min n [-]')}: {strN}")
            reportLines.append(f"  {lan.get('stat_min_nI', 'Min nI [-]')}: {strNI}")
            reportLines.append(f"  {lan.get('stat_min_nI_all', 'Min nI (all) [-]')}: {strNIAll}")
            reportLines.append(f"  {lan.get('stat_max_dDdt', 'Max dD/dt [mm/s]')}: {pStats['max_dd_dt']:.2f}")
            reportLines.append(f"  {lan.get('stat_max_dIdt', 'Max dI/dt [mm/s]')}: {pStats['max_di_dt']:.2f}")
            reportLines.append(f"  {lan.get('stat_max_D', 'Max D [mm]')}: {pStats['max_D']:.0f}")
            reportLines.append(f"  {lan.get('stat_max_I', 'Max I [mm]')}: {pStats['max_I']:.0f}")
            reportLines.append(f"  {lan.get('stat_max_deltaI', 'Max deltaI [mm]')}: {pStats['max_deltaI']:.0f}")
            reportLines.append("")

        if self.includeSlewSectionAction.isChecked() and lxml.get("optimizationSummary"):
            reportLines.append("")
            reportLines.extend(slew_report.buildSlewReportLines(self.dataStorage, lan))

        self.lastGeometryReportLines = reportLines
        self.reportGeometryWidget.setPlainText("\n".join(reportLines))
        self.showReportView()

    # Every computed value both the on-screen table and every export format need, gathered once
    def computeVehicleRunMetrics(self, vIdx=0):
        stations = self.dataStorage.get(f"kinematicsStationM_{vIdx}", [])
        metrics = {"hasData": len(stations) > 0}
        if not metrics["hasData"]:
            return metrics

        speeds = self.dataStorage.get(f"kinematicsSpeedM_{vIdx}", np.zeros_like(stations))
        accels = self.dataStorage.get(f"kinematicsAcceleration_{vIdx}", np.zeros_like(stations))
        fTrac = self.dataStorage.get(f"kinematicsForceTractionKN_{vIdx}", np.zeros_like(stations))
        fBrake = self.dataStorage.get(f"kinematicsForceBrakingKN_{vIdx}", np.zeros_like(stations))
        fRes = self.dataStorage.get(f"kinematicsForceResistanceKN_{vIdx}", np.zeros_like(stations))
        times = self.dataStorage.get(f"kinematicsTimeS_{vIdx}", [])
        hasTimes = len(times) == len(stations)

        metrics.update({
            "vehicleName": self.getVehicleName(vIdx),
            "stations": stations, "speeds": speeds, "accels": accels,
            "fTrac": fTrac, "fBrake": fBrake, "fRes": fRes, "times": times, "hasTimes": hasTimes,
        })

        # Every 10th point + always include first and last (V=0 endpoints)
        stepIndices = list(range(0, len(stations), 10))
        if len(stations) - 1 not in stepIndices:
            stepIndices.append(len(stations) - 1)
        metrics["stepIndices"] = stepIndices

        # Travel time, average speed, and maximum speed
        metrics["summary"] = None
        if len(stations) > 1 and len(times) > 1:
            totalDistanceM = abs(stations[-1] - stations[0])
            totalTimeS = times[-1]
            avgSpeedMs = totalDistanceM / totalTimeS if totalTimeS > 0 else 0
            metrics["summary"] = {
                "totalTimeS": totalTimeS,
                "avgSpeedKmh": avgSpeedMs * 3.6,
                "maxSpeedKmh": float(np.max(speeds)) * 3.6 if len(speeds) > 0 else 0.0,
            }

        # Energy calculation (use abs(dx) so reversed vehicles give positive values)
        dx = np.abs(np.diff(stations))
        dx = np.append(dx, 0)
        metrics["energyKwh"] = float(np.sum(fTrac * dx) / 3600.0)
        metrics["brakeEnergyKwh"] = float(np.sum(fBrake * dx) / 3600.0)

        # Train stops matched against the sampled stations
        metrics["stopsRows"] = []
        # Raw stops would miss the projected chainages entirely after an optimization
        trainStops = batch_metrics.orderStopsForRun(batch_metrics.stopsList(self.dataStorage),
                                                    stations)
        if trainStops:
            for stop in trainStops:
                try:
                    sKm = float(stop[0])
                    dwell = float(stop[1])
                    name = str(stop[2]) if len(stop) > 2 else ""
                    sM = sKm * 1000.0
                    idx = np.argmin(np.abs(stations - sM))
                    if np.abs(stations[idx] - sM) < 2.0:
                        depTime = times[idx] if hasTimes else 0.0
                        arrTime = max(0.0, depTime - dwell)
                        metrics["stopsRows"].append({
                            "stationKm": sKm, "name": name,
                            "arrivalS": arrTime, "departureS": depTime, "dwellS": dwell,
                        })
                except Exception:
                    continue

        return metrics

    # Table-dict rows for the shared pg.TableWidget report view
    def buildVehicleReportTableRows(self, metrics, lan):
        kSta   = lan.get("station", "Station [km]")
        kTime  = lan.get("time", "Time [s]")
        kSpd   = lan.get("speed", "Speed [km/h]")
        kAcc   = lan.get("accel", "Accel [m/s²]")
        kTrac  = lan.get("forceTraction", "Tractive Force [kN]")
        kBrake = lan.get("forceBraking", "Braking Force [kN]")
        kRes   = lan.get("forceResistance", "Resistance [kN]")

        tableData = []

        summaryTitle = lan.get('run_summary_title', 'RUN SUMMARY')
        if metrics["vehicleName"]:
            summaryTitle = f"{summaryTitle} — {metrics['vehicleName']}"

        if metrics["summary"]:
            tableData.append({
                kSta:   f"=== {summaryTitle} ===",
                kTime:  "",
                kSpd:   lan.get('total_travel_time', 'Total travel time:'),
                kAcc:   number_format.runningTimeWithUnit(lan, metrics['summary']['totalTimeS']),
                kTrac:  lan.get('average_speed', 'Average speed:'),
                kBrake: f"{number_format.number(metrics['summary']['avgSpeedKmh'], 1)} km/h",
                kRes:   f"{lan.get('maxSpeedAchieved', 'Maximum speed:')} {number_format.number(metrics['summary']['maxSpeedKmh'])} km/h"
            })
            tableData.append({k: "---" for k in tableData[0].keys()})

        tableData.append({
            kSta:   f"=== {lan.get('energy_title', 'ENERGY')} ===",
            kTime:  "",
            kSpd:   f"{lan.get('energyTraction', 'Traction [kWh]')}:",
            kAcc:   number_format.number(metrics['energyKwh'], 2),
            kTrac:  f"{lan.get('energyBraking', 'Braking [kWh]')}:",
            kBrake: number_format.number(metrics['brakeEnergyKwh'], 2),
            kRes:   ""
        })
        tableData.append({k: "---" for k in tableData[0].keys()})

        if metrics["stopsRows"]:
            tableData.append({
                kSta: f"=== {lan.get('stopsHeader', 'STOPS')} ===", kTime: "", kSpd: "",
                kAcc: "", kTrac: "", kBrake: "", kRes: ""
            })
            for stop in metrics["stopsRows"]:
                tableData.append({
                    kSta:   f"{number_format.number(stop['stationKm'], 3)} {stop['name']}",
                    kTime:  "",
                    kSpd:   f"{lan.get('vehicleArrival', 'Arrival')}: {number_format.number(stop['arrivalS'], 1)} s",
                    kAcc:   f"{lan.get('vehicleDeparture', 'Departure')}: {number_format.number(stop['departureS'], 1)} s",
                    kTrac:  f"{lan.get('vehicleDwell', 'Dwell')}: {number_format.number(stop['dwellS'])} s",
                    kBrake: "",
                    kRes:   ""
                })
            tableData.append({k: "---" for k in tableData[0].keys()})

        for i in metrics["stepIndices"]:
            sKm = metrics["stations"][i] / 1000.0
            tableData.append({
                kSta:   number_format.number(sKm, 3),
                kTime:  number_format.number(metrics['times'][i], 1) if metrics["hasTimes"] else "",
                kSpd:   number_format.number(metrics['speeds'][i] * 3.6, 1),
                kAcc:   number_format.number(metrics['accels'][i], 3),
                kTrac:  number_format.number(metrics['fTrac'][i], 1),
                kBrake: number_format.number(metrics['fBrake'][i], 1),
                kRes:   number_format.number(metrics['fRes'][i], 1)
            })

        return tableData

    # Flat text lines for txt/pdf/md/tex export, using the "=== TITLE ===" section convention
    def buildVehicleReportLines(self, metrics, lan):
        reportLines = []

        summaryTitle = lan.get('run_summary_title', 'RUN SUMMARY')
        if metrics["vehicleName"]:
            summaryTitle = f"{summaryTitle} — {metrics['vehicleName']}"
        reportLines.append(f"=== {summaryTitle} ===")
        if metrics["summary"]:
            minutes, seconds = divmod(metrics["summary"]["totalTimeS"], 60)
            reportLines.append(f"{lan.get('total_travel_time', 'Total travel time:')} {int(minutes):02d} min {int(seconds):02d} s")
            reportLines.append(f"{lan.get('average_speed', 'Average speed:')} {metrics['summary']['avgSpeedKmh']:.2f} km/h")
            reportLines.append(f"{lan.get('maxSpeed_achieved', 'Max speed:')} {metrics['summary']['maxSpeedKmh']:.0f} km/h")
        reportLines.append("")

        reportLines.append(f"=== {lan.get('energy_title', 'ENERGY')} ===")
        reportLines.append(f"{lan.get('energyTraction', 'Traction [kWh]')}: {metrics['energyKwh']:.2f}")
        reportLines.append(f"{lan.get('energyBraking', 'Braking [kWh]')}: {metrics['brakeEnergyKwh']:.2f}")
        reportLines.append("")

        if metrics["stopsRows"]:
            reportLines.append(f"=== {lan.get('stopsHeader', 'STOPS')} ===")
            for stop in metrics["stopsRows"]:
                reportLines.append(
                    f"{stop['stationKm']:.3f} km  {stop['name']}  "
                    f"Arr: {stop['arrivalS']:.1f}s  Dep: {stop['departureS']:.1f}s  Dwell: {stop['dwellS']:.0f}s")
            reportLines.append("")

        reportLines.append(f"=== {lan.get('dataSectionTitle', 'DATA')} ===")
        reportLines.append(
            f"{lan.get('station', 'Station [km]'):>12} {lan.get('time', 'Time [s]'):>10} "
            f"{lan.get('speed', 'Speed [km/h]'):>10} {lan.get('accel', 'Accel [m/s²]'):>10} "
            f"{lan.get('forceTraction', 'Tractive Force [kN]'):>14} "
            f"{lan.get('forceBraking', 'Braking Force [kN]'):>14} "
            f"{lan.get('forceResistance', 'Resistance [kN]'):>14}")
        for i in metrics["stepIndices"]:
            sKm = metrics["stations"][i] / 1000.0
            timeStr = f"{metrics['times'][i]:.1f}" if metrics["hasTimes"] else ""
            reportLines.append(
                f"{sKm:12.3f} {timeStr:>10} {metrics['speeds'][i]*3.6:10.1f} {metrics['accels'][i]:10.3f} "
                f"{metrics['fTrac'][i]:14.1f} {metrics['fBrake'][i]:14.1f} {metrics['fRes'][i]:14.1f}")

        return reportLines

    def generateVehicleReport(self, vIdx=0):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.lastVehicleReportIndex = vIdx
        metrics = self.computeVehicleRunMetrics(vIdx)
        if not metrics["hasData"]:
            self.reportVehicleTable.setData([{"Info": lan.get("no_data", "No data available. Calculate values first.")}])
            self.showReportView()
            return

        self.reportVehicleTable.setData(self.buildVehicleReportTableRows(metrics, lan))
        self.showReportView()

    def exportGeometryReport(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        content = self.reportGeometryWidget.toPlainText()
        if not content:
            self.tellNoResults(workflow_dock.STEP_CANT)
            return
        if not self.confirmCurrentResults(workflow_dock.STEP_CANT):
            return

        reportFilter = "Text (*.txt);;PDF (*.pdf);;Markdown (*.md);;LaTeX (*.tex);;CSV (*.csv)"
        filepath, _ = QFileDialog.getSaveFileName(
            self, lan.get("exportGeometryReport", "Export Geometry Report"), "", reportFilter)
        if not filepath:
            return

        try:
            titleText = self.translationManager.getFileLanguage(self.currentLanguage).get("reportGeometryTitle", "Geometry Report")
            reportLines = self.lastGeometryReportLines or content.splitlines()
            if filepath.lower().endswith(".csv"):
                report_formats.rowsToCsv(filepath, [titleText], [[line] for line in reportLines])
            else:
                report_formats.writeReportFile(reportLines, filepath, titleText)
        except Exception as e:
            if messages.tellUnwritableFile(self, lan, filepath, e):
                self.exportGeometryReport()

    def exportVehicleReport(self, vIdx=0):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        metrics = self.computeVehicleRunMetrics(vIdx)
        if not metrics["hasData"]:
            self.tellNoResults(workflow_dock.STEP_RUN)
            return
        if not self.confirmCurrentResults(workflow_dock.STEP_RUN):
            return

        reportFilter = "Text (*.txt);;PDF (*.pdf);;Markdown (*.md);;LaTeX (*.tex);;CSV (*.csv)"
        filepath, _ = QFileDialog.getSaveFileName(
            self, lan.get("exportVehicleReport", "Export Vehicle Report"), "", reportFilter)
        if not filepath:
            return

        try:
            lan = self.translationManager.getFileLanguage(self.currentLanguage)
            titleText = lan.get("reportVehicleTitle", "Vehicle Report")
            if metrics["vehicleName"]:
                titleText = f"{titleText} — {metrics['vehicleName']}"

            if filepath.lower().endswith(".csv"):
                headerRow = [lan.get("station", "Station [km]"), lan.get("time", "Time [s]"),
                            lan.get("speed", "Speed [km/h]"), "Accel [m/s2]",
                            lan.get("forceTraction", "Tractive Force [kN]"),
                            lan.get("forceBraking", "Braking Force [kN]"),
                            lan.get("forceResistance", "Resistance [kN]")]
                dataRows = [[f"{metrics['stations'][i]/1000.0:.3f}",
                            f"{metrics['times'][i]:.1f}" if metrics["hasTimes"] else "",
                            f"{metrics['speeds'][i]*3.6:.1f}", f"{metrics['accels'][i]:.3f}",
                            f"{metrics['fTrac'][i]:.1f}", f"{metrics['fBrake'][i]:.1f}",
                            f"{metrics['fRes'][i]:.1f}"] for i in range(len(metrics["stations"]))]
                report_formats.rowsToCsv(filepath, headerRow, dataRows)
            else:
                reportLines = self.buildVehicleReportLines(metrics, lan)
                report_formats.writeReportFile(reportLines, filepath, titleText)
        except Exception as e:
            if messages.tellUnwritableFile(self, self.translationManager.getLanguage(self.currentLanguage), filepath, e):
                self.exportVehicleReport(vIdx)

    # Store the parsed data and defer the table build until the dock is visible
    def updateTableLandXML(self, data):
        self.pendingLandXmlTableData = data
        self.dockLandXmlParsed.requestUpdate()

    # Build the LandXML overview table from the last parsed dataset
    def renderTableLandXML(self):
        data = getattr(self, "pendingLandXmlTableData", None)
        if not data:
            return

        stations = np.concatenate((data["stationCant"], data["stationHorizontal"], data["stationVertical"]))
        uniqueStations = np.unique(stations)
        tableData = []
        lan = self.translationManager.getLanguage(self.currentLanguage)
        for station in uniqueStations:
            cant = data["cant"][np.where(data["stationCant"] == station)]
            horizontalRadius = data["radius"][np.where(data["stationHorizontal"] == station)]
            horizonralCurvature = data["curvature"][np.where(data["stationHorizontal"] == station)]
            vertical = data["elevation"][np.where(data["stationVertical"] == station)]
            tableData.append({
                lan["station"]: station,
                lan["cant"]: cant[0] if len(cant) > 0 else "",
                lan["radius"]: horizontalRadius[0] if len(horizontalRadius) > 0 else "",
                lan["curvature"]: horizonralCurvature[0] if len(horizonralCurvature) > 0 else "",
                lan["elevation"]: vertical[0] if len(vertical) > 0 else "",
            })
        # Plot data in table    
        self.tableLandXML.setData(tableData)

    # Split station array into monotone sections on direction reversal or gap over 20 km
    # Tracks the last non-zero diff so duplicate stations do not mask a later reversal
    def TTPSections(self, stations):
        if len(stations) == 0:
            return []

        sections = []
        startID = 0
        prevNonzeroDiff = 0   # direction of the most recent non-zero step

        for i in range(1, len(stations)):
            diff = stations[i] - stations[i-1]

            isBoundary = abs(diff) > 20

            if not isBoundary and diff != 0:
                if prevNonzeroDiff != 0 and np.sign(diff) != np.sign(prevNonzeroDiff):
                    isBoundary = True
                prevNonzeroDiff = diff   # update only on non-zero steps

            if isBoundary:
                sections.append({
                    "startID": startID,
                    "endID": i - 1,
                    "stationStart": stations[startID],
                    "stationEnd": stations[i - 1]
                })
                startID = i
                # Reset: direction of the new section is unknown until we see its
                # first non-zero step; setting to 0 avoids a false split at i+1.
                prevNonzeroDiff = 0

        # Add the last section
        sections.append({
            "startID": startID,
            "endID": len(stations) - 1,
            "stationStart": stations[startID],
            "stationEnd": stations[len(stations) - 1]
        })

        return sections

    @staticmethod
    # Fix post-step semantics for a descending-order TTP section
    # After ascending sort, getSpeedLimitAt assigns each sign limit one segment too early
    # The fix inserts a synthetic station at stations[0]-1e-6 and appends the last limit
    # so every limit applies to the interval below its sign, and is a no-op when ascending
    def correctReversedTTPSection(secStations, secLimits):
        if len(secStations) <= 1:
            return secStations, secLimits

        # Only transform sections that were originally in descending order
        if secStations[0] <= secStations[-1]:
            return secStations, secLimits

        sortIdx = np.argsort(secStations, kind='stable')
        stAsc = secStations[sortIdx]
        spAsc = secLimits[sortIdx]

        # Prepend a synthetic point 1 µm below the lowest real sign.
        # It carries the lowest sign's own limit so that getSpeedLimitAt(x)
        # for x < st_asc[0] still returns the correct value (sp_asc[0]).
        stationsOut = np.concatenate(([stAsc[0] - 1e-6], stAsc))
        # Each sign's limit now applies from just-below its own km up to the
        # next sign's km (the shift gives post-step semantics in ascending order).
        limitsOut = np.append(spAsc, spAsc[-1])
        return stationsOut, limitsOut

    # Profiles whose descent ran out of its iteration or time budget, so their D, I and
    # speeds were designed for a trial speed the solver never actually reached
    def unconvergedProfiles(self):
        lxml = self.dataStorage.get("LandXML", {})
        return [profile for profile in ("I100", "I130", "I150", "K")
                if lxml.get(f"converged_{profile}") is False]

    # A provisional design is no reason to stop the work, the panel on the right says where to look
    def showDesignDone(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        unconverged = self.unconvergedProfiles()
        doneText = lan.get("statusGeometryDone", "Geometry calculated")
        if unconverged:
            doneText += ". " + lan.get("checkNotConverged", "The design is provisional for {profiles}.").format(
                profiles=", ".join(unconverged))
        self.setEngineStatus(doneText)

    # One guarded entry point for both cant design modes. setLoopsData zeroes every result
    # array before it computes anything, so an engine error escaping here used to leave a
    # corridor of zeroes on the plots looking exactly like a finished calculation.
    def runCantDesign(self, isAsBuilt):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        calculate = geometry_engine.GeometryCalculator(self.dataStorage)
        try:
            if isAsBuilt:
                calculate.runCalculationLoopI()
            else:
                calculate.runCalculationLoop()
        except Exception as exc:
            self.cleanCalculatedCants()
            self.cleanCalculatedSpeeds()
            self.setStepFailed(workflow_dock.STEP_CANT, True)
            self.setEngineStatus(lan.get("geometryFailed", "Cant design failed"))
            if messages.tellFailure(
                    self, lan, lan.get("geometryFailed", "Cant design failed"),
                    lan.get("geometryFailedText", "No result of the design is left. Check the limits and the elements of the line."),
                    exc, ((lan.get("openLimits", "Open the limits…"), True),)):
                self.openGeometrySettings()
            return False
        self.setStepFailed(workflow_dock.STEP_CANT, False)
        self.designCalculatedWith = result_state.designInputs(self.dataStorage, isAsBuilt)
        return True

    def calculateGeometry(self):

        if "alignmentCoordinates" not in self.dataStorage.get("LandXML",{}):
            self.requireLine()
            return
        if self.warnIfCalculationRunning():
            return
        
        self.lastCalculationMode = "design"
        if not self.runCantDesign(isAsBuilt=False):
            return

        self.updateMapWithSpeeds()
        self.plotCant()
        self.plotSpeedLimits()
        self.geometryCalculationFinished.emit()

        self.showDesignDone()
        self.markProjectModified()

    def calculateGeometryI(self):

        if "alignmentCoordinates" not in self.dataStorage.get("LandXML",{}):
            self.requireLine()
            return
        if self.warnIfCalculationRunning():
            return
        
        self.lastCalculationMode = "asBuilt"
        if not self.runCantDesign(isAsBuilt=True):
            return

        self.updateMapWithSpeeds()
        self.plotCant()
        self.plotSpeedLimits()
        self.geometryCalculationFinished.emit()

        self.showDesignDone()
        self.markProjectModified()

    # Launches the parametric slew/spiral optimizer on a worker thread, additive to the baseline
    def runAlignmentOptimization(self):
        if self.raisePendingSeamReview():
            return
        lxml = self.dataStorage.get("LandXML", {})
        if "alignmentCoordinates" not in lxml:
            self.requireLine()
            return
        if self.warnIfCalculationRunning():
            return

        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.captureBaselineAlignment()
        # Every run is measured against the imported alignment, never against a previous optimization
        self.restoreBaselineAlignmentData()
        self.clearOptimizationResults(refresh=False)
        self.publishBaselineComparison()

        config = self.dataStorage.get("settingsData", {}).get("alignmentOptimization", {})
        self.alignmentOptimizationAction.setEnabled(False)
        self.setEngineStatus(lan.get("statusOptimizationRunning", "Optimizing alignment..."))
        self.startWork(0, self.optimizationController.cancelOptimization,
                       lan.get("optStopTip", "The calculation stops after the current curve"))
        # Phase 2 reshapes geometry only, the cant and speed design stays an explicit separate step
        self.optimizationController.startOptimization(self.dataStorage, config,
                                                      self.lastCalculationMode, self.epsgInput,
                                                      isGeometryOnly=True)

    # One immutable copy of the imported baseline, rebuilt whenever the imported sources change
    def captureBaselineAlignment(self):
        cache = self.baselineAlignmentCache
        if cache is not None and cache.get("sourceRevision") == self.sourceStack.revision:
            return

        # The live arrays are only the import while no optimizer run has replaced them. A reopened
        # project carries the optimized axis in its active keys, and taking that as the baseline
        # stacked every rerun on the previous one, re-chained stations and projected cant included.
        lxml = self.dataStorage.get("LandXML", {})
        isLiveImported = not any(lxml.get(key) is not None for key in OPTIMIZATION_STATE_KEYS)
        importedLandXml = None if isLiveImported else self.importedLandXmlFromSources()
        cache = {
            # The live copy also keeps a cant design already run on the import
            "LandXML": importedLandXml if importedLandXml is not None else copy.deepcopy(lxml),
            "sourceRevision": self.sourceStack.revision,
            # Results computed on an optimized axis are no baseline, restoring must drop them instead
            "hasBaselineResults": isLiveImported,
        }

        # Imported TTP chainages are projected onto the optimized axis, so the baseline copy has
        # to come back before another run, otherwise the projection would be applied twice
        importedTtp = self.importedTtpFromSources()
        if importedTtp is not None:
            cache["stationSpeedLimits"], cache["speedLimits"] = importedTtp
        else:
            for storageKey in ("stationSpeedLimits", "speedLimits"):
                if self.dataStorage.get(storageKey) is not None:
                    cache[storageKey] = copy.deepcopy(self.dataStorage[storageKey])

        if not isLiveImported:
            self.baselineAlignmentCache = cache
            return

        for profileSuffix in OPTIMIZED_PROFILE_SUFFIXES:
            for storageKey in (f"speedLimits{profileSuffix}", f"stationSpeed{profileSuffix}"):
                if self.dataStorage.get(storageKey) is not None:
                    cache[storageKey] = copy.deepcopy(self.dataStorage[storageKey])

        # The travel time delta needs the run the baseline geometry produced, not just its limits
        for resultKey in optimization_runner.KINEMATICS_RESULT_KEYS:
            baselineValues = self.dataStorage.get(f"{resultKey}_0")
            if baselineValues is not None:
                cache[f"{resultKey}_0"] = copy.deepcopy(baselineValues)

        # The cached baseline run belongs to one set of vehicles and one timetable. Comparing a
        # new run against it after either changed would report a delta between two journeys.
        cache["runSignature"] = self.baselineRunSignature()
        self.baselineAlignmentCache = cache

    # Everything the cached baseline kinematics depended on, so a vehicle or timetable edit
    # invalidates it instead of being compared against a journey that no longer exists
    def baselineRunSignature(self):
        settingsData = self.dataStorage.get("settingsData", {})
        return json.dumps({"vehicles": settingsData.get("vehicles"),
                           "trainStops": settingsData.get("trainStops"),
                           "runReversed": settingsData.get("runReversed")},
                          sort_keys=True, default=str)

    # Puts the imported geometry back into the active keys, leaving every view refresh to the caller
    def restoreBaselineAlignmentData(self):
        if self.baselineAlignmentCache is None:
            return
        # Speeds and kinematics of the optimized axis would otherwise outlive it on the import
        if not self.baselineAlignmentCache.get("hasBaselineResults", True):
            self.clearCalculatedResults()
        self.dataStorage["LandXML"] = copy.deepcopy(self.baselineAlignmentCache["LandXML"])
        for storageKey, values in self.baselineAlignmentCache.items():
            if storageKey not in BASELINE_CACHE_META_KEYS:
                self.dataStorage[storageKey] = copy.deepcopy(values)

    # The curvature plot and the map keep a muted baseline to compare the active geometry against
    def publishBaselineComparison(self):
        baselineLxml = (self.baselineAlignmentCache or {}).get("LandXML", {})
        lxml = self.dataStorage.setdefault("LandXML", {})
        for baseKey in BASELINE_COMPARISON_KEYS:
            values = baselineLxml.get(baseKey)
            if values is not None:
                lxml[baseKey + BASELINE_KEY_SUFFIX] = copy.deepcopy(values)

    # A geometry change invalidates every cant, speed and kinematics result computed before it
    def clearCalculatedResults(self):
        lxml = self.dataStorage.setdefault("LandXML", {})
        # The optimizer's own output describes the geometry, so a cant rerun must not erase it
        for storageKey in [key for key in lxml
                           if project_file.isCalculatedLandXmlKey(key)
                           and not key.endswith(BASELINE_KEY_SUFFIX)
                           and key not in OPTIMIZATION_STATE_KEYS]:
            lxml.pop(storageKey, None)

        for profileSuffix in OPTIMIZED_PROFILE_SUFFIXES:
            self.dataStorage.pop(f"speedLimits{profileSuffix}", None)
            self.dataStorage.pop(f"stationSpeed{profileSuffix}", None)

        for storageKey in [key for key in self.dataStorage if key.startswith("kinematics")]:
            self.dataStorage.pop(storageKey, None)

        self.lastGeometryReportLines = []

    # Worker finished: promote the optimized geometry and refresh the views, no speeds are touched
    def onOptimizationFinished(self, payload):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.alignmentOptimizationAction.setEnabled(True)
        self.endWork()
        if payload.get("wasCancelled"):
            self.showImportedAlignment()
            self.setEngineStatus(lan.get("optStopped", "Optimisation stopped, the line is as it was loaded"))
            return

        summary = payload.get("summary") or {}
        lxml = self.dataStorage.setdefault("LandXML", {})
        lxml["optimizationSummary"] = summary
        lxml["slewProfileStationKm"] = summary.get("slewProfileStationKm", [])
        lxml["slewProfileOffsetMm"] = summary.get("slewProfileOffsetMm", [])

        if not payload.get("hasOptimizedGeometry"):
            self.updateMapWithSpeeds()
            self.plotCant()
            self.updateOptimizationActionState()
            self.markProjectModified()
            self.setEngineStatus(lan.get("optNoGroups", "No optimizable element groups found"))
            self.showOptimizationOutcome(summary, lan)
            return

        self.harvestOptimizedResults(payload)

        self.toggleSlewPlotAction.setChecked(True)
        self.updateMapWithSpeeds()
        self.plotCant()
        self.plotSpeedLimits()
        self.plotKinematics()
        self.refreshStations()
        self.updateOptimizationActionState()
        self.refreshSlewReportWindow()
        self.markProjectModified()

        # The cant design is a separate phase, so the run ends by naming the next step rather than
        # silently recomputing speeds on geometry the user has not accepted yet
        timingText = self.buildOptimizationTimingText(summary, lan)
        nextStepText = lan.get("statusOptimizationNeedsCantRun",
                               "Alignment optimized - run the cant design to update speeds")
        self.setEngineStatus(f"{self.buildOptimizationSummaryText(summary, lan)} {nextStepText}. {timingText}.")
        self.showOptimizationOutcome(summary, lan)

    # Worker reports one finished curve group at a time, keeping the status bar alive on long corridors
    def onOptimizationProgress(self, completedGroups, totalGroups):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.statusProgress.setMaximum(max(totalGroups, 1))
        self.statusProgress.setValue(completedGroups)
        template = lan.get("statusOptimizationProgress", "Optimizing alignment... {done}/{total} curve groups")
        self.setEngineStatus(template.format(done=completedGroups, total=totalGroups))

    # The optimizer works on the line as it was loaded, and that line stays when it does not finish
    def showImportedAlignment(self):
        self.updateMapWithSpeeds()
        self.plotCant()
        self.updateOptimizationActionState()
        self.requestWorkflowRefresh()

    # Micro benchmark line naming where the run actually spent its time
    def buildOptimizationTimingText(self, summary, lan):
        timing = summary.get("timingMs") or {}
        template = lan.get("optTimingSummary",
                           "Alignment optimised in {totalSeconds} s")
        return template.format(
            totalSeconds=number_format.number(timing.get("totalMs", 0.0) / 1000.0, 1))

    def onOptimizationFailed(self, message):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.alignmentOptimizationAction.setEnabled(True)
        self.endWork()
        self.showImportedAlignment()
        self.setEngineStatus(lan.get("optFailed", "Alignment optimization failed"))
        if messages.tellFailure(self, lan, lan.get("optFailed", "Alignment optimization failed"),
                                lan.get("optFailedText", "The line is as it was loaded."), message,
                                ((lan.get("tryAgain", "Try again"), True),)):
            self.runAlignmentOptimization()

    # Promote the worker's geometry onto the active keys, the baseline survives in its own copies
    def harvestOptimizedResults(self, payload):
        lxml = self.dataStorage.setdefault("LandXML", {})
        for activeKey, payloadKey in (("stationHorizontal", "stationHorizontalNew"),
                                      ("geometryType", "geometryTypeNew"),
                                      ("curvature", "curvatureNew"),
                                      ("curvatureSign", "curvatureSignNew"),
                                      ("radius", "radiusNew"),
                                      ("alignmentCoordinates", "alignmentCoordinatesNew"),
                                      ("denseAlignment", "denseAlignmentNew")):
            if payload.get(payloadKey) is not None:
                lxml[activeKey] = payload[payloadKey]

        for chainageKey in optimization_runner.CHAINAGE_MAP_KEYS:
            if payload.get(chainageKey) is not None:
                lxml[chainageKey] = payload[chainageKey]

        # Element coordinates follow the geometry, otherwise a LandXML export would carry the
        # imported points under the optimized stationing and lengths
        geometry_engine.promoteOptimizedElements(lxml, payload.get("elementArraysNew"))

        # Measured cant, the gradient profile and the imported TTP signs were all recorded
        # against the imported chainage, so they follow the alignment onto its new stationing
        geometry_engine.projectChainageArrays(lxml)
        ttpStations = self.dataStorage.get("stationSpeedLimits")
        if ttpStations is not None and len(ttpStations) > 0:
            self.dataStorage["stationSpeedLimits"] = np.array(
                [geometry_engine.projectChainageKm(lxml, float(station)) for station in ttpStations],
                dtype=float)

        # Cant was designed for the old geometry, so it cannot describe the new one
        self.clearCalculatedResults()

    # Speeds only exist once phase 3 has run, so the slew report gains its impact columns then
    def refreshOptimizationImpact(self):
        summary = self.dataStorage.get("LandXML", {}).get("optimizationSummary")
        if not summary:
            return
        self.annotateGroupSpeedImpact(summary)
        summary["travelTimeDeltaS"] = self.computeTravelTimeDelta()
        self.refreshSlewReportWindow()

    # Two native D+I passes are expensive, so an unchanged summary is annotated only once
    def optimizationImpactSignature(self, summary):
        settingsData = self.dataStorage.get("settingsData", {})
        # The two impact passes run the cant design, so every input that design reads belongs in
        # the signature. Without the norm tables and the speed inputs an edited limit left the
        # cached speed deltas on screen describing a design that no longer existed.
        designInputs = json.dumps({key: settingsData.get(key)
                                   for key in ("I", "dI", "nLin", "nILin", "vInit", "maxD",
                                               "designApproach", "disableGeometryMaxD",
                                               "balanceInflectionCants")},
                                  sort_keys=True, default=str)
        return (id(summary), summary.get("optimizedGroupCount"),
                self.dataStorage.get("defaultProfile"), designInputs,
                len(self.dataStorage.get("LandXML", {}).get("stationHorizontal", [])))

    # Per curve group speed impact, evaluated on the fly against the imported alignment
    def annotateGroupSpeedImpact(self, summary):
        signature = self.optimizationImpactSignature(summary)
        if signature == self.optimizationImpactSignatureCache:
            return

        baselineLandXml = self.baselineLandXmlForImpact()
        optimization_runner.evaluateGroupSpeeds(self.dataStorage, baselineLandXml, summary)
        self.optimizationImpactSignatureCache = signature

    # Imported geometry the baseline pass runs on, from the live cache or the published comparison
    def baselineLandXmlForImpact(self):
        cachedLandXml = (self.baselineAlignmentCache or {}).get("LandXML")
        if cachedLandXml:
            return cachedLandXml

        # A reloaded project has no cache, so the pass is rebuilt from the persisted baseline arrays
        lxml = self.dataStorage.get("LandXML", {})
        if lxml.get("stationHorizontalBaseline") is None:
            return None
        rebuilt = dict(lxml)
        for comparisonKey in BASELINE_COMPARISON_KEYS:
            baselineValues = lxml.get(comparisonKey + BASELINE_KEY_SUFFIX)
            if baselineValues is not None:
                rebuilt[comparisonKey] = baselineValues
        return rebuilt

    # Active minus baseline total run time of the first vehicle, in seconds
    def computeTravelTimeDelta(self):
        cache = self.baselineAlignmentCache or {}
        # A delta is only meaningful between two runs of the same train over the same timetable
        if cache.get("runSignature") != self.baselineRunSignature():
            return None

        baselineView = {"settingsData": self.dataStorage.get("settingsData", {})}
        for resultKey in optimization_runner.KINEMATICS_RESULT_KEYS:
            baselineValues = (self.baselineAlignmentCache or {}).get(f"{resultKey}_0")
            if baselineValues is not None:
                baselineView[f"{resultKey}_0"] = baselineValues

        baselineTime, _, _ = batch_metrics.computeTravelTimeSections(baselineView, 0)
        activeTime, _, _ = batch_metrics.computeTravelTimeSections(self.dataStorage, 0)
        if baselineTime is None or activeTime is None:
            return None
        return float(activeTime - baselineTime)

    # Status bar caption naming what the optimizer actually changed
    def buildOptimizationSummaryText(self, summary, lan):
        template = lan.get("optSummaryApplied",
                           "Alignment optimised. Changed elements: {count}. "
                           "Maximum shift: {maxSlew} mm at km {station}. Average shift: {meanSlew} mm.")
        return template.format(
            count=summary.get("optimizedGroupCount", 0),
            maxSlew=number_format.number((summary.get("maxSlewM") or 0.0) * 1000.0, 1),
            station=number_format.number(summary.get("maxSlewStationKm") or 0.0, 3),
            meanSlew=number_format.number((summary.get("meanSlewCurvedM") or 0.0) * 1000.0, 1))

    # Changed elements are reported by the status bar. Nothing changed needs the reasons, so it gets a message
    def showOptimizationOutcome(self, summary, lan):
        if summary.get("optimizedGroupCount", 0) > 0:
            return

        reasonCounts = {}
        for group in summary.get("groups", []):
            reasonCounts[group.get("status", "")] = reasonCounts.get(group.get("status", ""), 0) + 1

        messageLines = []
        for reasonCode, count in sorted(reasonCounts.items(), key=lambda item: -item[1]):
            messageLines.append(f"  {count}x  {lan.get(reasonCode, reasonCode)}")
        messages.tell(self, lan, messages.KIND_NEWS, lan.get("optSummaryNoChange", "No element was modified."),
                      "\n".join(messageLines))

    # Restores the cached baseline and drops every optimizer output, wired to the Clear action
    def revertToBaselineAlignment(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)

        # A reopened project has no cache yet, its import is rebuilt from the stored sources
        self.captureBaselineAlignment()
        self.restoreBaselineAlignmentData()
        self.clearOptimizationResults(refresh=False)
        self.sheetWidget.canvas.clearSlewPlot()
        self.toggleSlewPlotAction.setChecked(False)
        if self.slewReportWindow is not None:
            self.slewReportWindow.close()
            self.slewReportWindow = None

        self.updateMapWithSpeeds()
        self.plotCant()
        self.plotSpeedLimits()
        self.plotKinematics()
        self.refreshStations()
        self.updateOptimizationActionState()
        self.markProjectModified()
        self.setEngineStatus(lan.get("statusOptimizationCleared",
                                     "Alignment optimization cleared - baseline restored"))

    # Drops every optimizer output, reverting the map/plots to the baseline-only view
    def clearOptimizationResults(self, refresh=True):
        lxml = self.dataStorage.setdefault("LandXML", {})
        self.optimizationImpactSignatureCache = None
        for key in OPTIMIZATION_STATE_KEYS:
            lxml.pop(key, None)

        for baseKey in BASELINE_COMPARISON_KEYS:
            lxml.pop(baseKey + BASELINE_KEY_SUFFIX, None)

        if refresh:
            self.updateMapWithSpeeds()
            self.plotCant()
            self.updateOptimizationActionState()
            self.markProjectModified()

    # Rebuild the variant list from the most recent batch, disabling it while there is nothing to show
    def refreshBatchVariantSelector(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        successfulResults = self.batchResults.successfulResults() if self.batchResults else []

        self.batchVariantCombo.blockSignals(True)
        self.batchVariantCombo.clear()
        if not successfulResults:
            self.batchVariantCombo.addItem(lan.get("batchNoVariantLoaded", "No batch variant loaded"), None)
        for result in successfulResults:
            self.batchVariantCombo.addItem(result["spec"].get("label", result["variantId"]),
                                           result["variantId"])
        self.batchVariantCombo.blockSignals(False)

        self.batchVariantCombo.setEnabled(bool(successfulResults))
        self.loadBatchVariantAction.setEnabled(bool(successfulResults))

    def loadSelectedBatchVariant(self):
        variantId = self.batchVariantCombo.currentData()
        if variantId:
            self.loadBatchVariantIntoViewport(variantId)

    # Copy one batch variant into the live data storage so every standard view can inspect it
    def loadBatchVariantIntoViewport(self, variantId):
        if self.raisePendingSeamReview():
            return
        lan = self.translationManager.getLanguage(self.currentLanguage)
        result = self.batchResults.resultById(variantId)
        if result is None or result.get("status") != "ok":
            return

        # The live project is the baseline the user returns to, reusing the optimizer's own cache
        self.captureBaselineAlignment()

        variantStorage = copy.deepcopy(result["dataStorage"])
        variantLxml = variantStorage.get("LandXML", {})

        # Batch variants are stored lean, so the map polylines are derived here rather than per run
        if "alignmentCoordinates" not in variantLxml:
            try:
                readfile.ReadFile().alignmentCoordinates(variantLxml, self.epsgInput, "EPSG:4326")
            except (KeyError, IndexError, ValueError):
                variantLxml["alignmentCoordinates"] = []
                variantLxml["denseAlignment"] = []

        self.dataStorage["LandXML"] = variantLxml
        for storageKey, values in variantStorage.items():
            if storageKey not in ("LandXML", "settingsData"):
                self.dataStorage[storageKey] = values

        self.loadedBatchVariantId = variantId
        self.updateMapWithSpeeds()
        self.plotCant()
        self.plotSpeedLimits()
        self.plotKinematics()
        self.refreshStations()
        self.updateOptimizationActionState()
        self.geometryCalculationFinished.emit()
        self.showMapView()

        label = result["spec"].get("label", variantId)
        template = lan.get("statusBatchVariantLoaded", "Batch variant loaded: {label}")
        self.setEngineStatus(template.format(label=label))

    # Optimization dependent commands stay disabled until a summary actually exists
    def updateOptimizationActionState(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        hasOptimization = bool(self.dataStorage.get("LandXML", {}).get("optimizationSummary"))
        self.clearOptimizationAction.setEnabled(hasOptimization)
        self.slewReportAction.setEnabled(hasOptimization)
        self.toggleSlewPlotAction.setEnabled(hasOptimization)
        if not hasOptimization:
            self.toggleSlewPlotAction.setChecked(False)
        self.onSheetRowsChanged()

        # Measured cant belongs to the imported geometry, so as-built has no meaning on a moved axis
        self.calculateGeometryIAction.setEnabled(not hasOptimization)
        self.calculateGeometryIAction.setToolTip(
            lan.get("asBuiltUnavailableOnOptimized",
                    "As-built mode is unavailable on modified alignment geometry because installed "
                    "cant is physically invalidated.")
            if hasOptimization else lan.get("calculate_geometry_I", "Calculate I and respective speeds"))

    # Opens the non-modal lateral slew analysis table, reusing the window if it already exists
    def openSlewReport(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        if self.slewReportWindow is None:
            self.slewReportWindow = slew_report.SlewReportWindow(self.dataStorage, lan, self)
        else:
            self.slewReportWindow.updateData(self.dataStorage)
        self.slewReportWindow.show()
        self.slewReportWindow.raise_()

    def refreshSlewReportWindow(self):
        if self.slewReportWindow is not None:
            self.slewReportWindow.updateData(self.dataStorage)

    def onSlewPlotToggled(self, isChecked):
        self.sheetWidget.setRowVisible(track_sheet.ROW_SLEW, isChecked)
        self.sheetWidget.requestUpdate()
        if isChecked:
            self.showMapView()

    # Push the shared direction down onto every vehicle, which is where the engine still reads it
    def applyRunDirectionToVehicles(self):
        settingsData = self.dataStorage.setdefault("settingsData", {})
        simulation_runner.applyRunDirection(settingsData,
                                            self.reverseDirectionAction.isChecked())

    # Direction key of the direction the plots and the statistics currently show
    def viewedDirectionKey(self):
        return simulation_runner.directionKeyFor(simulation_runner.isRunReversed(self.dataStorage))

    # True when the active tier holds the viewed direction in the cache
    def isViewedDirectionCached(self):
        tierResults = self.simulationResultsByProfile.get(self.profileState.activeProfileKey) or {}
        return bool(tierResults.get(self.viewedDirectionKey()))

    # The ribbon toggle only picks the shown direction, both are cached so nothing is re-simulated
    def onRunDirectionToggled(self, isChecked):
        previousReversed = simulation_runner.isRunReversed(self.dataStorage)
        self.applyRunDirectionToVehicles()
        if not self.simulationResultsByProfile:
            self.markProjectModified()
            return

        if self.isViewedDirectionCached():
            self.markProjectModified()
            self.applyActiveProfileResults()
            # The same follow-up refresh the old re-run triggered: impact, reports and statistics
            self.vehicleCalculationFinished.emit()
        elif self.isCalculationRunning():
            # A missing direction needs an engine run that cannot start now, so the toggle goes back
            lan = self.translationManager.getLanguage(self.currentLanguage)
            self.reverseDirectionAction.blockSignals(True)
            self.reverseDirectionAction.setChecked(previousReversed)
            self.reverseDirectionAction.blockSignals(False)
            self.applyRunDirectionToVehicles()
            self.setEngineStatus(lan.get(
                "statusDirectionBusy",
                "That direction is not calculated yet, wait for the running calculation to finish"))
        else:
            # A direction missing from the cache, as after reopening a project, needs one fresh run
            self.markProjectModified()
            self.calculateTrainSpeed()

    # Mirror the stored direction into the ribbon toggle without echoing a project modification back
    def applyStoredRunDirection(self):
        isReversed = simulation_runner.isRunReversed(self.dataStorage)
        self.reverseDirectionAction.blockSignals(True)
        self.reverseDirectionAction.setChecked(isReversed)
        self.reverseDirectionAction.blockSignals(False)
        self.applyRunDirectionToVehicles()

    # Evaluate every drivable speed profile tier in one click, on a worker thread
    def calculateTrainSpeed(self):
        if self.warnIfCalculationRunning():
            return

        vehicles = profile_state.vehicleSettingsList(self.dataStorage)
        profileKeys = simulation_runner.evaluableProfileKeys(self.dataStorage, vehicles)
        if not profileKeys:
            self.tellNoProfile()
            return

        self.setBatchActionsEnabled(False)
        # Every tier runs once per direction, so the bar counts two passes per tier
        self.startWork(len(profileKeys) * len(simulation_runner.DIRECTION_KEYS),
                       self.simulationController.cancelSimulation)
        self.setStepFailed(workflow_dock.STEP_RUN, False)
        # Stops are projected here on the GUI thread, only the worker's own copy ever carries them
        projectedStops = self.projectedTrainStops()
        self.runStartedWith = result_state.runInputs(self.dataStorage, projectedStops)
        self.onSimulationProgress(0, self.statusProgress.maximum())
        self.simulationController.startSimulation(self.dataStorage, profileKeys, projectedStops)
        self.requestWorkflowRefresh()

    # No permitted speed to drive by. Says why for every one of them, and offers the step that gives them
    def tellNoProfile(self):
        if not self.requireLine():
            return
        lan = self.translationManager.getLanguage(self.currentLanguage)
        headline = lan.get("statusSimulationNoProfile", "No speed profile is available to simulate")
        self.setEngineStatus(headline)
        reasonTexts = self.buildProfileBlockedTexts()
        blockedLines = [f"{profile_state.profileShortName(profileKey)}: {reasonTexts[profileKey]}"
                        for profileKey in profile_state.PROFILE_KEYS if reasonTexts.get(profileKey)]
        hasDesign = track_elements.hasValues(self.dataStorage["LandXML"].get("cantPossible"))
        # With a design the reason is the vehicle, without one there is nothing to drive by yet
        action = ((lan.get("openVehicles", "Open the vehicles…"), self.openVehicleSettings) if hasDesign
                  else (self.calculateGeometryAction.text(), self.calculateGeometry))
        nextStep = messages.tell(self, lan, messages.KIND_NEWS, headline, "\n".join(blockedLines), actions=(action,))
        if nextStep:
            nextStep()

    # One tier finished, the status bar advances without ever blocking the event loop
    def onSimulationProgress(self, completedCount, totalCount):
        self.showWork("statusSimulationProfiles", "Simulating profile {index} of {count}", completedCount, totalCount)
        self.requestWorkflowRefresh()

    # Harvest the worker's cache, project the active tier onto the flat keys and refresh everything
    def onSimulationFinished(self, payload):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.setBatchActionsEnabled(True)
        self.endWork()
        if payload.get("wasCancelled"):
            self.setEngineStatus(lan.get("statusSimulationStopped", "Run stopped, the results from before stay"))
            self.requestWorkflowRefresh()
            return

        self.runCalculatedWith = self.runStartedWith
        self.simulationResultsByProfile = payload.get("resultsByProfile", {})
        # Travel times must be read on exactly the stationing the engine ran against
        self.dataStorage["simulatedTrainStops"] = payload.get("projectedTrainStops", [])
        self.profileState.refreshAvailability(self.dataStorage)
        self.applyActiveProfileResults()
        self.rebuildVehicleReportMenus()
        self.vehicleCalculationFinished.emit()

        evaluatedKeys = payload.get("evaluatedProfileKeys", [])
        if not evaluatedKeys:
            self.setEngineStatus(lan.get("statusSimulationNoResults",
                                         "Simulation produced no results"))
        else:
            doneText = lan.get("statusSimulationDone", "Simulation finished")
            self.setEngineStatus(f"{doneText} ({', '.join(evaluatedKeys)})")
        self.markProjectModified()

    def onSimulationFailed(self, message):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        self.setBatchActionsEnabled(True)
        self.endWork()
        self.setStepFailed(workflow_dock.STEP_RUN, True)
        self.setEngineStatus(lan.get("simulationFailed", "Simulation failed"))
        if messages.tellFailure(self, lan, lan.get("simulationFailed", "Simulation failed"),
                                lan.get("failureKeepsResults", "The results from before stay as they were."), message,
                                ((lan.get("tryAgain", "Try again"), True),)):
            self.calculateTrainSpeed()

    # Every vehicle the active tier could not fully simulate, paired with its warning key
    def collectSimulationWarnings(self):
        warnings = []
        for vehicleIndex in range(vehicle_catalog.MAX_VEHICLES):
            warningKey = self.dataStorage.get(f"kinematicsWarning_{vehicleIndex}")
            if warningKey:
                warnings.append((vehicleIndex, warningKey))
        return warnings

    # Wording of every reason a vehicle could not be simulated
    def simulationWarningTexts(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        return {
            "train_too_long": lan.get("train_too_long", "Train is longer than the section"),
            "noTrackData": lan.get("simulationNoTrackData",
                                   "No alignment or speed profile data to simulate against"),
            vehicle_engine.WARNING_ZERO_SPEED_SECTION: lan.get(
                "zeroSpeedSection",
                "The selected design profile permits no speed on part of the line, so no run "
                "could be simulated. Check the cant design for elements limited to 0 km/h."),
            simulation_runner.WARNING_NOT_CERTIFIED: lan.get(
                "profileNotCertified", "Vehicle is not certified for the active speed profile"),
        }

    # Copy the active tier's cached arrays onto the flat kinematics keys every consumer already reads
    def applyActiveProfileResults(self):
        # With nothing cached there is nothing to project, so a loaded project keeps its own arrays
        if not self.simulationResultsByProfile:
            return

        tierResults = self.simulationResultsByProfile.get(self.profileState.activeProfileKey) or {}
        directionResults = tierResults.get(self.viewedDirectionKey()) or {}

        for vehicleIndex in range(vehicle_catalog.MAX_VEHICLES):
            vehicleResults = directionResults.get(str(vehicleIndex)) or {}
            for resultKey in simulation_runner.PROFILE_RESULT_KEYS:
                # A missing entry writes an empty array, so the previous tier can never linger
                values = vehicleResults.get(resultKey)
                self.dataStorage[f"{resultKey}_{vehicleIndex}"] = [] if values is None else values
            warningKey = vehicleResults.get("kinematicsWarning")
            if warningKey:
                self.dataStorage[f"kinematicsWarning_{vehicleIndex}"] = warningKey
            else:
                self.dataStorage.pop(f"kinematicsWarning_{vehicleIndex}", None)

        self.dataStorage["num_vehicles"] = len(profile_state.vehicleSettingsList(self.dataStorage))
        self.plotKinematics()

    # Rebuild a single tier cache entry from the flat arrays a loaded project restored
    def seedProfileCacheFromStorage(self):
        self.profileState.refreshAvailability(self.dataStorage)
        activeProfileKey = self.dataStorage.get("activeProfileKey",
                                                self.profileState.activeProfileKey)

        resultsByVehicle = {}
        hasAnyResult = False
        for vehicleIndex in range(vehicle_catalog.MAX_VEHICLES):
            vehicleResults = {}
            for resultKey in simulation_runner.PROFILE_RESULT_KEYS:
                values = self.dataStorage.get(f"{resultKey}_{vehicleIndex}")
                vehicleResults[resultKey] = values
                hasAnyResult = hasAnyResult or (values is not None and len(values) > 0)
            vehicleResults["kinematicsWarning"] = self.dataStorage.get(
                f"kinematicsWarning_{vehicleIndex}")
            resultsByVehicle[str(vehicleIndex)] = vehicleResults

        # Only the saved tier and direction can be restored, the others need a fresh Simulate
        savedDirectionKey = self.viewedDirectionKey()
        self.simulationResultsByProfile = ({activeProfileKey: {savedDirectionKey: resultsByVehicle}}
                                           if hasAnyResult else {})
        self.profileState.setActiveProfile(activeProfileKey)

    # Every synchronised profile selector, so one loop keeps the ribbon and the statistics in step
    def profileSelectors(self):
        return (self.ribbonProfileSelector, self.trackStatsWidget.profileSelector)

    # Connect every profile selector to the shared state and seed the initial availability
    def connectProfileSignals(self):
        for selector in self.profileSelectors():
            selector.profileSelectionRequested.connect(self.onProfileSelectionRequested)
        self.profileState.refreshAvailability(self.dataStorage)

    # A selector asked for a tier, the shared state decides whether it is actually allowed
    def onProfileSelectionRequested(self, profileKey):
        self.profileState.setActiveProfile(profileKey)

    # Shared active tier changed, mirror it into every selector and reproject the cached results
    def onActiveProfileChanged(self, profileKey):
        self.dataStorage["activeProfileKey"] = profileKey
        for selector in self.profileSelectors():
            selector.applyActiveProfile(profileKey)
        self.applyActiveProfileResults()
        self.refreshTrackStatsDock()
        self.sheetWidget.requestUpdate()
        self.requestWorkflowRefresh()

    # Permitted tier set changed, repaint every selector's enabled rows and blocked tooltips
    def onAvailableProfilesChanged(self):
        reasonTexts = self.buildProfileBlockedTexts()
        for selector in self.profileSelectors():
            selector.applyAvailability(self.profileState.permittedProfileKeys, reasonTexts)

    # Explain, per tier, why it cannot currently be selected
    def buildProfileBlockedTexts(self):
        lan = self.translationManager.getLanguage(self.currentLanguage)
        vehicles = profile_state.vehicleSettingsList(self.dataStorage)
        reasonTexts = {}

        for profileKey in profile_state.PROFILE_KEYS:
            if not profile_state.hasProfileData(self.dataStorage, profileKey):
                reasonTexts[profileKey] = lan.get(
                    "profileBlockedNoData", "This profile has no calculated speed limits yet")
                continue
            blockingNumbers = profile_state.blockingVehicleNumbers(profileKey, vehicles)
            if not blockingNumbers:
                continue
            template = lan.get(
                "profileBlockedCantDeficiency",
                "Profile {profile} unavailable: active vehicle certified up to I = {limit} mm")
            blockedVehicle = vehicles[blockingNumbers[0] - 1]
            reasonTexts[profileKey] = template.format(
                profile=profile_state.profileShortName(profileKey),
                limit=number_format.inputText(f"{profile_state.vehicleMaxCantDeficiency(blockedVehicle):g}"))
        return reasonTexts

    def updateMapWithSpeeds(self):
        lxml = self.dataStorage.get("LandXML", {})
        if not lxml:
            # Nothing left to draw, so the previous alignment must not survive on the map
            self.mapWidget.resetMap()
            return

        # Geometry profiles (V100 / V130 / V150 / VK)
        for profile in ["100", "130", "150", "K"]:
            lxml[f"speedLimits{profile}"] = self.dataStorage.get(f"speedLimits{profile}")
            lxml[f"stationSpeed{profile}"] = self.dataStorage.get(f"stationSpeed{profile}")

        # TTP raw speed limits – nearest-station extrapolation is handled in map_viewer
        lxml["speedLimitsTTP"]  = np.asarray(self.dataStorage.get("speedLimits",      []))
        lxml["stationSpeedTTP"] = np.asarray(self.dataStorage.get("stationSpeedLimits", []))

        self.mapWidget.drawAlignment(lxml.get("alignmentCoordinates", []), lxml)
        