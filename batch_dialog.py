# Modal dialog for configuring and launching a batch of track variants
import copy
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QFormLayout,
                                QLabel, QLineEdit, QComboBox, QCheckBox, QPushButton, QListWidget,
                                QTableWidget, QTableWidgetItem, QHeaderView, QFileDialog, QMessageBox,
                                QSplitter, QWidget)

import batch_config
import geometry_engine
import number_format
import readfile
import stops_model
from ui_kit import PageList, WindowButton, WindowFooter, buttonRow, fitHeadings, stopsCountText

# Default export formats offered on the Output tab, key -> initially checked
DEFAULT_EXPORT_FORMATS = (("txt", True), ("csv", True), ("md", False),
                           ("pdf", True), ("tex", False), ("png", True), ("svg", False))


# Height of a table row that holds a list or a field
CONTROL_ROW_HEIGHT = 40

# Lowest width of a column with a list of levels
APPROACH_COLUMN_MIN_WIDTH_PX = 130

# Rows of the table of variants, a fine sensitivity step can make thousands of them
MAX_LISTED_VARIANTS = 100

# Lowest height of the table of variants
VARIANT_TABLE_MIN_HEIGHT_PX = 90

# Lowest height of the chosen part above it
PAGE_MIN_HEIGHT_PX = 130

# First heights of the chosen part and of the variants under it
SPLIT_HEIGHTS_PX = (340, 260)

# Problems that only say what is not filled in yet, which is not a mistake of the user
MISSING_PROBLEMS = ("batchProblemNoTrackSources", "batchProblemNoStopsProfiles", "batchProblemNoDesignApproaches")


class BatchProcessingDialog(QDialog):
    def __init__(self, settingsData, batchConfigStore, lan, parent=None):
        super().__init__(parent)
        self.settingsData = settingsData
        self.batchConfigStore = batchConfigStore
        self.lan = lan or {}
        self.trackSources = []
        self.stopsProfiles = []
        self.finalConfigData = None
        self.isFullyBuilt = False

        self.setWindowTitle(self.lan.get("batchTitle", "Batch Processing"))
        self.setMinimumSize(720, 400)
        self.resize(1240, 760)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        nameLayout = QFormLayout()
        self.configNameInput = QLineEdit()
        nameLayout.addRow(QLabel(self.lan.get("batchConfigName", "Configuration name")), self.configNameInput)
        layout.addLayout(nameLayout)

        self.pageList = PageList()
        self.pageItems = {}
        layout.addWidget(self.pageList, 1)
        self.buildTrackSourcesTab()
        self.buildStopsProfilesTab()
        self.buildDesignApproachesTab()
        self.buildSensitivityTab()
        self.buildOptimizationTab()
        self.buildOutputTab()

        self.variantPreviewLabel = QLabel()
        self.variantPreviewLabel.setWordWrap(True)
        variantHost = QWidget()
        variantLayout = QVBoxLayout(variantHost)
        variantLayout.setContentsMargins(0, 8, 0, 0)
        variantLayout.addWidget(self.variantPreviewLabel)
        self.variantProductLabel = QLabel()
        self.variantProductLabel.setProperty("role", "note")
        self.variantProductLabel.setWordWrap(True)
        variantLayout.addWidget(self.variantProductLabel)
        self.variantTable = QTableWidget(0, 5)
        self.variantTable.setHorizontalHeaderLabels([
            self.lan.get("batchVariantColumn", "Variant"),
            self.lan.get("batchVariantStops", "Stopping pattern"),
            self.lan.get("batchVariantApproach", "Design approach"), "",
            self.lan.get("batchTabOptimization", "Optimization")])
        self.variantTable.verticalHeader().setVisible(False)
        self.variantTable.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.variantTable.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.variantTable.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.variantTable.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        fitHeadings(self.variantTable)
        self.variantTable.setMinimumHeight(VARIANT_TABLE_MIN_HEIGHT_PX)
        variantLayout.addWidget(self.variantTable, 1)
        # Without a table the message stays at the top
        variantLayout.addStretch(0)
        # The chosen part and the table share the height, the line between them can be dragged
        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.setChildrenCollapsible(False)
        splitter.addWidget(self.pageList.pages)
        splitter.addWidget(variantHost)
        splitter.setSizes(SPLIT_HEIGHTS_PX)
        self.pageList.rightLayout.addWidget(splitter)
        self.pageList.pages.setMinimumHeight(PAGE_MIN_HEIGHT_PX)

        self.savePresetButton = WindowButton(self.lan.get("batchSavePreset", "Save preset..."))
        self.savePresetButton.clicked.connect(self.savePresetFile)
        self.loadPresetButton = WindowButton(self.lan.get("batchLoadPreset", "Load preset..."))
        self.loadPresetButton.clicked.connect(self.loadPresetFile)
        self.footer = WindowFooter(self, self.lan, self.lan.get("batchRun", "Run"), self.onAccept,
                                   others=(self.savePresetButton, self.loadPresetButton))
        layout.addWidget(self.footer)

        self.isFullyBuilt = True
        self.refreshVariantPreview()

    # One part of the settings, its item in the list on the left gets a note later
    def addPage(self, nameKey, fallback):
        layout, self.pageItems[nameKey] = self.pageList.addPage(self.lan.get(nameKey, fallback))
        return layout

    # --- Track sources page ------------------------------------------------

    def buildTrackSourcesTab(self):
        layout = self.addPage("batchTabTrackSources", "Track sources")

        self.trackSourceList = QListWidget()
        layout.addWidget(self.trackSourceList, 1)

        self.addTrackFilesButton = QPushButton(self.lan.get("batchAddFiles", "Add files..."))
        self.addTrackFilesButton.clicked.connect(self.addTrackFiles)
        self.removeTrackFileButton = QPushButton(self.lan.get("batchRemoveFile", "Remove"))
        self.removeTrackFileButton.clicked.connect(self.removeTrackFile)
        self.moveTrackFileUpButton = QPushButton(self.lan.get("batchMoveUp", "Move up"))
        self.moveTrackFileUpButton.clicked.connect(self.moveTrackFileUp)
        self.moveTrackFileDownButton = QPushButton(self.lan.get("batchMoveDown", "Move down"))
        self.moveTrackFileDownButton.clicked.connect(self.moveTrackFileDown)
        layout.addLayout(buttonRow(self.addTrackFilesButton, self.removeTrackFileButton, self.moveTrackFileUpButton, self.moveTrackFileDownButton))

        formLayout = QFormLayout()
        self.epsgInput = QLineEdit("EPSG:5514")
        formLayout.addRow(QLabel(self.lan.get("batchEpsg", "Coordinate system")), self.epsgInput)
        self.chainageModeCombo = QComboBox()
        self.chainageModeCombo.addItem(self.lan.get("batchChainageSequential", "Sequential (rebased)"), "sequential")
        self.chainageModeCombo.addItem(self.lan.get("batchChainageAsImported", "As imported"), "asImported")
        formLayout.addRow(QLabel(self.lan.get("batchChainageMode", "Chainage mode")), self.chainageModeCombo)
        layout.addLayout(formLayout)


    def addTrackFiles(self):
        filePaths, _ = QFileDialog.getOpenFileNames(
            self, self.lan.get("batchAddFiles", "Add files..."), "", "LandXML (*.xml)")
        for filePath in filePaths:
            self.trackSources.append({"filePath": filePath, "fileName": Path(filePath).name, "alignmentIndex": 0})
        self.refreshTrackSourceList()
        self.refreshVariantPreview()

    def removeTrackFile(self):
        row = self.trackSourceList.currentRow()
        if row >= 0:
            del self.trackSources[row]
            self.refreshTrackSourceList()
        self.refreshVariantPreview()

    def moveTrackFileUp(self):
        row = self.trackSourceList.currentRow()
        if row > 0:
            self.trackSources[row - 1], self.trackSources[row] = self.trackSources[row], self.trackSources[row - 1]
            self.refreshTrackSourceList()
            self.trackSourceList.setCurrentRow(row - 1)

    def moveTrackFileDown(self):
        row = self.trackSourceList.currentRow()
        if 0 <= row < len(self.trackSources) - 1:
            self.trackSources[row + 1], self.trackSources[row] = self.trackSources[row], self.trackSources[row + 1]
            self.refreshTrackSourceList()
            self.trackSourceList.setCurrentRow(row + 1)

    def refreshTrackSourceList(self):
        self.trackSourceList.clear()
        for source in self.trackSources:
            self.trackSourceList.addItem(source["fileName"])

    # --- Stopping patterns page ---------------------------------------------

    def buildStopsProfilesTab(self):
        layout = self.addPage("batchTabStopsProfiles", "Stopping patterns")

        self.stopsProfileList = QListWidget()
        layout.addWidget(self.stopsProfileList, 1)

        self.addStopsProfileButton = QPushButton(self.lan.get("batchAddStopsProfile", "Add stopping pattern..."))
        self.addStopsProfileButton.clicked.connect(self.addStopsProfile)
        self.addProjectPatternsButton = QPushButton(self.lan.get("batchAddProjectPatterns",
                                                                 "Add project patterns (Os/Sp/Ex)"))
        self.addProjectPatternsButton.clicked.connect(self.addProjectPatterns)
        self.removeStopsProfileButton = QPushButton(self.lan.get("batchRemoveStopsProfile", "Remove"))
        self.removeStopsProfileButton.clicked.connect(self.removeStopsProfile)
        layout.addLayout(buttonRow(self.addStopsProfileButton, self.addProjectPatternsButton, self.removeStopsProfileButton))


    # Several patterns are usually compared in one batch, so the picker takes them all at once
    def addStopsProfile(self):
        filePaths, _ = QFileDialog.getOpenFileNames(
            self, self.lan.get("batchAddStopsProfile", "Add stopping pattern..."), "",
            self.lan.get("csvFileFilter", "CSV Files (*.csv)"))
        if not filePaths:
            return

        problems = []
        for filePath in filePaths:
            fileContent = readfile.ReadFile().Read(filePath)
            if not fileContent or fileContent.startswith("Error"):
                problems.append(f"{Path(filePath).name}: {fileContent or ''}".strip())
                continue

            parsed = stops_model.parseStopsCsv(fileContent, self.projectDwellTime(), self.projectSpThreshold())
            if not parsed["records"]:
                problems.append(f"{Path(filePath).name}: "
                                f"{self.lan.get('batchStopsFileEmpty', 'no usable stop rows')}")
                continue

            # A file with a named header carries three stopping patterns, a legacy file just one
            if not parsed["isLegacyFormat"]:
                addedCount = 0
                for patternKey in stops_model.PATTERN_KEYS:
                    patternStops = stops_model.patternTrainStops(parsed["records"], patternKey)
                    if len(patternStops) >= 2:
                        self.appendStopsProfile(f"{Path(filePath).stem} · {patternKey}",
                                                Path(filePath).name, patternStops)
                        addedCount += 1
                if not addedCount:
                    problems.append(f"{Path(filePath).name}: "
                                    f"{self.lan.get('batchStopsFileEmpty', 'no usable stop rows')}")
            else:
                self.appendStopsProfile(Path(filePath).stem, Path(filePath).name,
                                        stops_model.patternTrainStops(parsed["records"], "Os"))

        self.refreshStopsProfileList()
        self.refreshVariantPreview()

        # One dialog for the whole selection, a single bad file never hides the ones that worked
        if problems:
            QMessageBox.warning(self, self.lan.get("error", "Error"),
                                self.lan.get("batchStopsImportProblems",
                                             "Some stopping patterns could not be imported:")
                                + "\n" + "\n".join(problems))

    # Stops of the Os pattern from CSV text, the shared parser reads both the new and the legacy header
    def parseStopsCsv(self, fileContent):
        parsed = stops_model.parseStopsCsv(fileContent)
        return stops_model.patternTrainStops(parsed["records"], "Os")

    # Default dwell time and Sp population threshold of the open project, for the shared CSV parser
    def projectDwellTime(self):
        dwellS = stops_model.parseNumber(self.settingsData.get("defaultDwellTime"))
        return stops_model.DEFAULT_DWELL_TIME_S if dwellS is None else dwellS

    def projectSpThreshold(self):
        return self.settingsData.get("spPopulationThreshold", stops_model.DEFAULT_SP_POPULATION_THRESHOLD)

    # Register one stopping pattern profile under the next free identifier
    def appendStopsProfile(self, label, fileName, trainStops, isProjectPattern=False):
        usedNumbers = [int(str(profile.get("stopsProfileId", ""))[len("profile"):])
                       for profile in self.stopsProfiles
                       if str(profile.get("stopsProfileId", ""))[len("profile"):].isdigit()]
        profileId = f"profile{max(usedNumbers, default=0) + 1}"
        profile = {"stopsProfileId": profileId, "label": label, "fileName": fileName,
                   "trainStops": trainStops}
        if isProjectPattern:
            profile["isProjectPattern"] = True
        self.stopsProfiles.append(profile)

    # Add the three stopping patterns of the open project as separate profiles
    def addProjectPatterns(self):
        records = stops_model.normalizeStopRecords(self.settingsData.get("stopRecords"))
        projectLabel = self.lan.get("batchProjectPatternsLabel", "Project")
        projectPatterns = [(patternKey, stops_model.patternTrainStops(records, patternKey))
                           for patternKey in stops_model.PATTERN_KEYS]
        projectPatterns = [(patternKey, patternStops) for patternKey, patternStops in projectPatterns
                           if len(patternStops) >= 2]

        if not projectPatterns:
            QMessageBox.warning(self, self.lan.get("error", "Error"),
                                self.lan.get("batchProjectPatternsEmpty",
                                             "The project has no stopping pattern with at least 2 stops"))
            return

        # A second click replaces the earlier project patterns instead of listing them twice
        self.stopsProfiles = [profile for profile in self.stopsProfiles if not profile.get("isProjectPattern")]
        for patternKey, patternStops in projectPatterns:
            self.appendStopsProfile(f"{projectLabel} · {patternKey}", "", patternStops, True)
        self.refreshStopsProfileList()
        self.refreshVariantPreview()

    def removeStopsProfile(self):
        row = self.stopsProfileList.currentRow()
        if row >= 0:
            del self.stopsProfiles[row]
            self.refreshStopsProfileList()
        self.refreshVariantPreview()

    def refreshStopsProfileList(self):
        self.stopsProfileList.clear()
        for profile in self.stopsProfiles:
            stopCount = len(profile.get("trainStops", []))
            self.stopsProfileList.addItem(f"{profile.get('label', '')} ({stopsCountText(self.lan, stopCount)})")

    # --- Design approaches page ---------------------------------------------

    def buildDesignApproachesTab(self):
        layout = self.addPage("batchTabApproaches", "Design approaches")

        self.approachTable = QTableWidget(0, 5)
        self.approachTable.setHorizontalHeaderLabels([
            self.lan.get("batchApproachLabel", "Label"),
            self.lan.get("batchColumnI", "I"), self.lan.get("batchColumnDI", "ΔI"),
            self.lan.get("batchColumnN", "n"), self.lan.get("batchColumnNI", "nI"),
        ])
        # The symbol fits the column, its tooltip says the full name
        for column, nameKey in enumerate(("cant_def", "abrupt_cant_def", "nLin", "nILin"), start=1):
            self.approachTable.horizontalHeaderItem(column).setToolTip(self.lan.get(nameKey, nameKey))
        self.approachTable.verticalHeader().setDefaultSectionSize(CONTROL_ROW_HEIGHT)
        self.approachTable.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.approachTable.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.approachTable.horizontalHeader().setMinimumSectionSize(APPROACH_COLUMN_MIN_WIDTH_PX)
        layout.addWidget(self.approachTable, 1)

        self.addApproachButton = QPushButton(self.lan.get("addRow", "Add Row"))
        self.addApproachButton.clicked.connect(lambda: self.addApproachRow())
        self.removeApproachButton = QPushButton(self.lan.get("removeRow", "Remove Row"))
        self.removeApproachButton.clicked.connect(self.removeApproachRow)
        layout.addLayout(buttonRow(self.addApproachButton, self.removeApproachButton))


        # Seeded with three representative combinations, all editable and removable
        self.addApproachRow(self.lan.get("batchApproachStandard", "Standard values"), "standard", "standard", "standard", "standard")
        self.addApproachRow(self.lan.get("batchApproachLimit", "Limit values"), "limit", "limit", "limit", "limit")
        self.addApproachRow(self.lan.get("batchApproachMarginal", "Maximum I"), "minmax", "limit", "limit", "limit")

    def buildApproachLevelCombo(self, currentLevel, paramKey):
        combo = QComboBox()
        for levelKey in batch_config.APPROACH_LEVELS:
            levelText = self.lan.get(levelKey, levelKey)
            # The outermost limit is a maximum for a deficiency and a minimum for a gradient
            if levelKey == "minmax":
                levelText = (self.lan.get("batchLevelMaximum", "Maximum") if paramKey in ("I", "dI")
                             else self.lan.get("batchLevelMinimum", "Minimum"))
            combo.addItem(levelText, levelKey)
        index = combo.findData(currentLevel)
        combo.setCurrentIndex(max(0, index))
        combo.currentIndexChanged.connect(self.refreshVariantPreview)
        return combo

    def addApproachRow(self, label="", iLevel="standard", dILevel="standard", nLinLevel="standard", nILinLevel="standard"):
        row = self.approachTable.rowCount()
        self.approachTable.insertRow(row)
        self.approachTable.setItem(row, 0, QTableWidgetItem(label or f"Approach {row + 1}"))
        for col, level, paramKey in zip((1, 2, 3, 4), (iLevel, dILevel, nLinLevel, nILinLevel),
                                        batch_config.APPROACH_PARAMETERS):
            self.approachTable.setCellWidget(row, col, self.buildApproachLevelCombo(level, paramKey))
        self.refreshVariantPreview()

    def removeApproachRow(self):
        row = self.approachTable.currentRow()
        if row >= 0:
            self.approachTable.removeRow(row)
        self.refreshVariantPreview()

    def collectDesignApproaches(self):
        approaches = []
        for row in range(self.approachTable.rowCount()):
            labelItem = self.approachTable.item(row, 0)
            label = labelItem.text() if labelItem else f"Approach {row + 1}"
            approach = {}
            for col, paramKey in zip((1, 2, 3, 4), batch_config.APPROACH_PARAMETERS):
                combo = self.approachTable.cellWidget(row, col)
                approach[paramKey] = combo.currentData() if combo else "standard"
            approaches.append({"approachId": f"a{row + 1}", "label": label, "approach": approach})
        return approaches

    # --- Optimization page ----------------------------------------------------

    def buildOptimizationTab(self):
        layout = self.addPage("batchTabOptimization", "Optimization")

        self.includeBaselineCheck = QCheckBox(self.lan.get("batchIncludeBaseline", "Include baseline scenario (no optimization)"))
        self.includeBaselineCheck.setChecked(True)
        self.includeBaselineCheck.stateChanged.connect(self.refreshVariantPreview)
        layout.addWidget(self.includeBaselineCheck)

        self.scenarioTable = QTableWidget(0, 9)
        self.scenarioTable.setHorizontalHeaderLabels([
            self.lan.get("batchScenarioLabel", "Label"),
            self.lan.get("optPatternLcl", "Line-Curve-Line"),
            self.lan.get("optPatternLscsl", "Line-Spiral-Curve-Spiral-Line"),
            self.lan.get("batchScenarioDMax", "d_max [m]"), self.lan.get("batchScenarioLMin", "L_min [m]"),
            self.lan.get("batchScenarioLkMax", "L_k,max [m]"),
            self.lan.get("batchScenarioRMaxOn", "R_max on"),
            self.lan.get("batchScenarioRMax", "R_max [m]"),
            self.lan.get("batchScenarioRatioC", "Ratio C [%]"),
        ])
        self.scenarioTable.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.scenarioTable.verticalHeader().setDefaultSectionSize(CONTROL_ROW_HEIGHT)
        layout.addWidget(self.scenarioTable, 1)

        self.addScenarioButton = QPushButton(self.lan.get("batchAddScenario", "Add scenario"))
        self.addScenarioButton.clicked.connect(lambda: self.addOptimizationScenarioRow())
        self.removeScenarioButton = QPushButton(self.lan.get("batchRemoveScenario", "Remove"))
        self.removeScenarioButton.clicked.connect(self.removeOptimizationScenarioRow)
        layout.addLayout(buttonRow(self.addScenarioButton, self.removeScenarioButton))


    def buildOptModeCombo(self, allowedModes, currentMode):
        combo = QComboBox()
        combo.addItem(self.lan.get("optModeNone", "Do not optimize"), geometry_engine.OPTIMIZATION_MODE_NONE)
        modeLabelKeys = {
            geometry_engine.OPTIMIZATION_MODE_SHIFT_AND_EXTEND: "optModeShiftAndExtend",
            geometry_engine.OPTIMIZATION_MODE_EXTEND_SPIRALS: "optModeExtendSpirals",
            geometry_engine.OPTIMIZATION_MODE_SHIFT_ARC: "optModeShiftArc",
            geometry_engine.OPTIMIZATION_MODE_INVERTED_SHIFT: "optModeInvertedShift",
            geometry_engine.OPTIMIZATION_MODE_RATIO_ALLOCATION: "optModeRatioAllocation",
        }
        for mode in allowedModes:
            combo.addItem(self.lan.get(modeLabelKeys[mode], mode), mode)
        index = combo.findData(currentMode)
        combo.setCurrentIndex(max(0, index))
        combo.currentIndexChanged.connect(self.refreshVariantPreview)
        return combo

    def addOptimizationScenarioRow(self, label="", modeLcl=geometry_engine.OPTIMIZATION_MODE_NONE,
                                   modeLscsl=geometry_engine.OPTIMIZATION_MODE_SHIFT_AND_EXTEND,
                                   dMaxM=0.5, lMinM=25.0, lkMaxM=geometry_engine.DEFAULT_LK_MAX_M,
                                   isRMaxEnabled=False, rMaxM=geometry_engine.DEFAULT_R_MAX_M,
                                   ratioCPercent=geometry_engine.DEFAULT_RATIO_C_PERCENT):
        row = self.scenarioTable.rowCount()
        self.scenarioTable.insertRow(row)
        self.scenarioTable.setItem(row, 0, QTableWidgetItem(label or f"d_max={dMaxM}"))
        self.scenarioTable.setCellWidget(row, 1, self.buildOptModeCombo(geometry_engine.LCL_OPTIMIZATION_MODES, modeLcl))
        self.scenarioTable.setCellWidget(row, 2, self.buildOptModeCombo(geometry_engine.OPTIMIZATION_MODES, modeLscsl))
        for column, value in ((3, dMaxM), (4, lMinM), (5, lkMaxM), (7, rMaxM), (8, ratioCPercent)):
            valueInput = QLineEdit(number_format.inputText(value))
            valueInput.textChanged.connect(self.refreshVariantPreview)
            self.scenarioTable.setCellWidget(row, column, valueInput)

        # The ceiling is opt in per scenario, exactly as it is in the interactive dialog
        rMaxCheck = QCheckBox()
        rMaxCheck.setChecked(bool(isRMaxEnabled))
        rMaxCheck.stateChanged.connect(self.refreshVariantPreview)
        self.scenarioTable.setCellWidget(row, 6, rMaxCheck)
        self.refreshVariantPreview()

    def removeOptimizationScenarioRow(self):
        row = self.scenarioTable.currentRow()
        if row >= 0:
            self.scenarioTable.removeRow(row)
        self.refreshVariantPreview()

    def collectOptimizationScenarios(self):
        scenarios = []
        for row in range(self.scenarioTable.rowCount()):
            labelItem = self.scenarioTable.item(row, 0)
            label = labelItem.text() if labelItem else f"Scenario {row + 1}"
            modeLclCombo = self.scenarioTable.cellWidget(row, 1)
            modeLscslCombo = self.scenarioTable.cellWidget(row, 2)
            dMaxInput = self.scenarioTable.cellWidget(row, 3)
            lMinInput = self.scenarioTable.cellWidget(row, 4)
            lkMaxInput = self.scenarioTable.cellWidget(row, 5)
            rMaxCheck = self.scenarioTable.cellWidget(row, 6)
            rMaxInput = self.scenarioTable.cellWidget(row, 7)
            ratioCInput = self.scenarioTable.cellWidget(row, 8)
            try:
                dMaxM = number_format.parseInput(dMaxInput.text())
                lMinM = number_format.parseInput(lMinInput.text())
                lkMaxM = number_format.parseInput(lkMaxInput.text())
            except ValueError:
                dMaxM, lMinM, lkMaxM = 0.0, 0.0, 0.0
            try:
                rMaxM = number_format.parseInput(rMaxInput.text())
                ratioCPercent = int(number_format.parseInput(ratioCInput.text()))
            except ValueError:
                # A malformed ceiling or ratio is reported by validateConfig, not silently defaulted
                rMaxM, ratioCPercent = 0.0, -1
            scenarios.append({
                "scenarioId": f"opt{row + 1}", "label": label, "isEnabled": True,
                "dMaxM": dMaxM, "lMinM": lMinM, "lkMaxM": lkMaxM,
                "isRMaxEnabled": bool(rMaxCheck.isChecked()) if rMaxCheck else False,
                "rMaxM": rMaxM, "ratioCPercent": ratioCPercent,
                "modeLcl": modeLclCombo.currentData() if modeLclCombo else geometry_engine.OPTIMIZATION_MODE_NONE,
                "modeLscsl": modeLscslCombo.currentData() if modeLscslCombo else geometry_engine.OPTIMIZATION_MODE_NONE,
            })
        return scenarios

    # --- Sensitivity page -----------------------------------------------------

    def buildSensitivityTab(self):
        layout = self.addPage("batchTabSensitivity", "Sensitivity")

        self.sweepEnabledCheck = QCheckBox(self.lan.get("batchSweepEnabled", "Enable sensitivity sweep"))
        self.sweepEnabledCheck.stateChanged.connect(self.onSweepToggled)
        layout.addWidget(self.sweepEnabledCheck)

        formLayout = QFormLayout()
        self.sweepParamCombo = QComboBox()
        for paramKey, config in batch_config.SWEEP_PARAMETERS.items():
            self.sweepParamCombo.addItem(self.lan.get(config["labelKey"], paramKey), paramKey)
        self.sweepParamCombo.currentIndexChanged.connect(self.refreshVariantPreview)
        formLayout.addRow(QLabel(self.lan.get("batchSweepParam", "Parameter")), self.sweepParamCombo)

        self.sweepMinInput = QLineEdit("0")
        self.sweepMaxInput = QLineEdit("0")
        self.sweepStepInput = QLineEdit("1")
        for inputField, rowKey, fallback in ((self.sweepMinInput, "batchSweepMin", "Min"),
                                              (self.sweepMaxInput, "batchSweepMax", "Max"),
                                              (self.sweepStepInput, "batchSweepStep", "Step")):
            inputField.textChanged.connect(self.refreshVariantPreview)
            formLayout.addRow(QLabel(self.lan.get(rowKey, fallback)), inputField)
        layout.addLayout(formLayout)
        layout.addStretch(1)

        self.onSweepToggled(0)

    def onSweepToggled(self, state):
        isEnabled = self.sweepEnabledCheck.isChecked()
        self.sweepParamCombo.setEnabled(isEnabled)
        self.sweepMinInput.setEnabled(isEnabled)
        self.sweepMaxInput.setEnabled(isEnabled)
        self.sweepStepInput.setEnabled(isEnabled)
        self.refreshVariantPreview()

    def collectSweepConfig(self):
        isEnabled = self.sweepEnabledCheck.isChecked()
        try:
            minValue = number_format.parseInput(self.sweepMinInput.text())
            maxValue = number_format.parseInput(self.sweepMaxInput.text())
            stepValue = number_format.parseInput(self.sweepStepInput.text())
        except ValueError:
            minValue = maxValue = stepValue = 0.0
            isEnabled = False
        return {"isEnabled": isEnabled, "paramKey": self.sweepParamCombo.currentData(),
                "minValue": minValue, "maxValue": maxValue, "stepValue": stepValue}

    # --- Output page ------------------------------------------------------------

    def buildOutputTab(self):
        layout = self.addPage("batchTabOutput", "Output")

        formLayout = QFormLayout()
        self.calculationModeCombo = QComboBox()
        self.calculationModeCombo.addItem(self.lan.get("batchModeDesign", "Design"), "design")
        self.calculationModeCombo.addItem(self.lan.get("batchModeAsBuilt", "As built"), "asBuilt")
        formLayout.addRow(QLabel(self.lan.get("batchCalculationMode", "Calculation mode")), self.calculationModeCombo)

        self.designProfileCombo = QComboBox()
        for profileKey in ("I100", "I130", "I150", "K"):
            self.designProfileCombo.addItem(profileKey, profileKey)
        self.designProfileCombo.setCurrentIndex(self.designProfileCombo.findData("I150"))
        formLayout.addRow(QLabel(self.lan.get("batchDesignProfile", "Design profile")), self.designProfileCombo)
        layout.addLayout(formLayout)

        self.runVehiclesCheck = QCheckBox(self.lan.get("batchRunVehicles", "Run vehicle simulation for every variant"))
        self.runVehiclesCheck.setChecked(True)
        layout.addWidget(self.runVehiclesCheck)

        layout.addWidget(QLabel(self.lan.get("exportFormats", "Export formats")))
        self.formatChecks = {}
        for formatKey, defaultChecked in DEFAULT_EXPORT_FORMATS:
            check = QCheckBox(self.lan.get(f"format{formatKey.capitalize()}", formatKey.upper()))
            check.setChecked(defaultChecked)
            check.toggled.connect(self.refreshVariantPreview)
            self.formatChecks[formatKey] = check
            layout.addWidget(check)
        layout.addStretch(1)


    # --- Cross-tab config assembly ------------------------------------------

    def collectConfigData(self):
        configData = self.batchConfigStore.defaultConfig()
        configData["configName"] = self.configNameInput.text()
        configData["epsgInput"] = self.epsgInput.text().strip() or "EPSG:5514"
        configData["trackSources"] = list(self.trackSources)
        configData["chainageMode"] = self.chainageModeCombo.currentData()
        configData["startChainageKm"] = 0.0
        configData["stopsProfiles"] = list(self.stopsProfiles)
        configData["designApproaches"] = self.collectDesignApproaches()
        configData["sweep"] = self.collectSweepConfig()
        configData["optimizationScenarios"] = self.collectOptimizationScenarios()
        configData["includeBaselineScenario"] = self.includeBaselineCheck.isChecked()
        configData["calculationMode"] = self.calculationModeCombo.currentData()
        configData["designProfile"] = self.designProfileCombo.currentData()
        configData["runVehicles"] = self.runVehiclesCheck.isChecked()
        configData["baseSettings"] = copy.deepcopy(self.settingsData)
        configData["exportFormats"] = {key: check.isChecked() for key, check in self.formatChecks.items()}
        return configData

    # Toggle the themed error styling on the variant preview label
    def setPreviewError(self, isError):
        self.variantPreviewLabel.setProperty("errorState", isError)
        self.variantPreviewLabel.style().unpolish(self.variantPreviewLabel)
        self.variantPreviewLabel.style().polish(self.variantPreviewLabel)

    def refreshVariantPreview(self, *args):
        if not self.isFullyBuilt:
            return
        configData = self.collectConfigData()
        self.refreshNotes(configData)
        problems = self.batchConfigStore.validateConfig(configData)
        specs = []
        if not problems:
            try:
                specs = batch_config.expandVariantSpecs(configData)
            except ValueError as exc:
                problems = [str(exc)]

        self.variantProductLabel.setVisible(bool(specs))
        self.variantTable.setVisible(bool(specs))
        if problems:
            self.variantPreviewLabel.setProperty("role", "")
            self.variantPreviewLabel.setText("; ".join(self.lan.get(code, code) for code in problems))
            self.setPreviewError(any(code not in MISSING_PROBLEMS for code in problems))
            return
        self.variantPreviewLabel.setProperty("role", "title")
        previewText = self.lan.get("batchVariantPreview", "{count} variants will be executed")
        self.variantPreviewLabel.setText(previewText.format(count=len(specs)))
        self.setPreviewError(False)
        self.refreshVariantTable(configData, specs)

    # What is set in each part, shown in the list on the left
    def refreshNotes(self, configData):
        sweep = configData["sweep"]
        try:
            sweepCount = len(batch_config.sweepValues(sweep)) if sweep["isEnabled"] else 0
        except ValueError:
            sweepCount = 0
        scenarioCount = len(configData["optimizationScenarios"])
        unused = self.lan.get("batchNoteUnused", "not used")
        notes = {
            "batchTabTrackSources": self.countNote("batchNoteFiles", "files: {count}", len(self.trackSources)),
            "batchTabStopsProfiles": self.countNote("batchNotePatterns", "patterns: {count}", len(self.stopsProfiles)),
            "batchTabApproaches": self.countNote("batchNoteApproaches", "approaches: {count}",
                                                 len(configData["designApproaches"])),
            "batchTabSensitivity": (self.countNote("batchNoteValues", "values: {count}", sweepCount)
                                    if sweep["isEnabled"] else unused),
            "batchTabOptimization": (self.countNote("batchNoteSettings", "settings: {count}", scenarioCount)
                                     if scenarioCount else unused),
            "batchTabOutput": self.countNote("batchNoteFormats", "formats: {count}",
                                             sum(configData["exportFormats"].values())),
        }
        for nameKey, note in notes.items():
            self.pageList.names.setNote(self.pageItems[nameKey], note)

    def countNote(self, textKey, fallback, count):
        return self.lan.get(textKey, fallback).format(count=count)

    # The variants in the order of the calculation, and the counts they come from
    def refreshVariantTable(self, configData, specs):
        counts = (
            ("batchTabStopsProfiles", len({spec["stopsProfileId"] for spec in specs})),
            ("batchTabApproaches", len({spec["approachId"] for spec in specs})),
            ("batchTabSensitivity", len({spec["sweepValue"] for spec in specs})),
            ("batchTabOptimization", len({spec["scenarioId"] for spec in specs})),
        )
        self.variantProductLabel.setText(" × ".join(
            f"{self.lan.get(nameKey, nameKey)} {count}" for nameKey, count in counts
            if count > 1 or nameKey in ("batchTabStopsProfiles", "batchTabApproaches")))

        isSweep = bool(specs[0]["sweepParamKey"])
        self.variantTable.setColumnHidden(3, not isSweep)
        if isSweep:
            self.variantTable.horizontalHeaderItem(3).setText(self.sweepParamCombo.currentText())
        listed = specs[:MAX_LISTED_VARIANTS]
        hiddenCount = len(specs) - len(listed)
        self.variantTable.setRowCount(len(listed) + (1 if hiddenCount else 0))
        for row, spec in enumerate(listed):
            sweepText = number_format.inputText(spec["sweepValue"]) if isSweep else ""
            for column, text in enumerate((
                    str(row + 1), spec["stopsProfileLabel"], spec["approachLabel"], sweepText,
                    spec["scenarioLabel"] or self.lan.get("batchNoOptimization", "without optimization"))):
                self.variantTable.setItem(row, column, QTableWidgetItem(text))
        if hiddenCount:
            moreText = self.countNote("batchMoreVariants", "more variants: {count}", hiddenCount)
            for column, text in enumerate(("…", moreText, "", "", "")):
                self.variantTable.setItem(len(listed), column, QTableWidgetItem(text))

    def onAccept(self):
        configData = self.collectConfigData()
        problems = self.batchConfigStore.validateConfig(configData)
        if problems:
            QMessageBox.warning(self, self.lan.get("error", "Error"),
                                "\n".join(self.lan.get(code, code) for code in problems))
            return
        self.finalConfigData = configData
        self.accept()

    def getBatchConfig(self):
        return self.finalConfigData

    # --- Preset persistence --------------------------------------------------

    def savePresetFile(self):
        filePath, _ = QFileDialog.getSaveFileName(
            self, self.lan.get("batchSavePreset", "Save preset..."), "", "JSON Files (*.json)")
        if not filePath:
            return
        try:
            self.batchConfigStore.saveConfig(filePath, self.collectConfigData())
        except OSError as exc:
            QMessageBox.critical(self, self.lan.get("error", "Error"), str(exc))

    def loadPresetFile(self):
        filePath, _ = QFileDialog.getOpenFileName(
            self, self.lan.get("batchLoadPreset", "Load preset..."), "", "JSON Files (*.json)")
        if not filePath:
            return
        try:
            configData = self.batchConfigStore.loadConfig(filePath)
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, self.lan.get("error", "Error"), str(exc))
            return
        self.applyConfigData(configData)

    def applyConfigData(self, configData):
        self.configNameInput.setText(configData.get("configName", ""))

        self.trackSources = list(configData.get("trackSources", []))
        self.refreshTrackSourceList()
        self.epsgInput.setText(configData.get("epsgInput", "EPSG:5514"))
        chainageIndex = self.chainageModeCombo.findData(configData.get("chainageMode", "sequential"))
        self.chainageModeCombo.setCurrentIndex(max(0, chainageIndex))

        self.stopsProfiles = list(configData.get("stopsProfiles", []))
        self.refreshStopsProfileList()

        self.approachTable.setRowCount(0)
        for approach in configData.get("designApproaches", []):
            levels = approach.get("approach", {})
            self.addApproachRow(approach.get("label", ""), levels.get("I", "standard"), levels.get("dI", "standard"),
                                levels.get("nLin", "standard"), levels.get("nILin", "standard"))

        self.scenarioTable.setRowCount(0)
        for scenario in configData.get("optimizationScenarios", []):
            self.addOptimizationScenarioRow(scenario.get("label", ""),
                                            scenario.get("modeLcl", geometry_engine.OPTIMIZATION_MODE_NONE),
                                            scenario.get("modeLscsl", geometry_engine.OPTIMIZATION_MODE_SHIFT_AND_EXTEND),
                                            scenario.get("dMaxM", 0.5), scenario.get("lMinM", 25.0),
                                            scenario.get("lkMaxM", geometry_engine.DEFAULT_LK_MAX_M),
                                            scenario.get("isRMaxEnabled", False),
                                            scenario.get("rMaxM", geometry_engine.DEFAULT_R_MAX_M),
                                            scenario.get("ratioCPercent", geometry_engine.DEFAULT_RATIO_C_PERCENT))
        self.includeBaselineCheck.setChecked(bool(configData.get("includeBaselineScenario", True)))

        sweep = configData.get("sweep", {})
        self.sweepEnabledCheck.setChecked(bool(sweep.get("isEnabled", False)))
        paramIndex = self.sweepParamCombo.findData(sweep.get("paramKey", ""))
        if paramIndex >= 0:
            self.sweepParamCombo.setCurrentIndex(paramIndex)
        self.sweepMinInput.setText(number_format.inputText(sweep.get("minValue", 0.0)))
        self.sweepMaxInput.setText(number_format.inputText(sweep.get("maxValue", 0.0)))
        self.sweepStepInput.setText(number_format.inputText(sweep.get("stepValue", 1.0)))

        self.calculationModeCombo.setCurrentIndex(max(0, self.calculationModeCombo.findData(
            configData.get("calculationMode", "design"))))
        self.designProfileCombo.setCurrentIndex(max(0, self.designProfileCombo.findData(
            configData.get("designProfile", "I150"))))
        self.runVehiclesCheck.setChecked(bool(configData.get("runVehicles", True)))

        exportFormats = configData.get("exportFormats", {})
        for key, check in self.formatChecks.items():
            check.setChecked(bool(exportFormats.get(key, check.isChecked())))

        self.refreshVariantPreview()
