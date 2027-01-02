# Vehicle catalog browser and the dynamic 1..N vehicle settings dialog
import csv
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (QComboBox, QDialog, QFileDialog,
                               QGridLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                               QListWidget, QListWidgetItem, QMessageBox, QPushButton,
                               QSizePolicy, QStackedWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from input_check import InputCheck
import messages
import default_values
import number_format
import readfile
import stops_model
from plot_widgets import CoypuPlotWidget
from ui_kit import CollapsibleSection, MetricCard, NoteList, WindowFooter, buttonRow, scrolledPage
from vehicle_catalog import (CatalogVehicle, DEFAULT_MAX_CANT_DEFICIENCY_MM,
                             DEFAULT_ROT_MASS_FACTOR, MAX_VEHICLES, VehicleCatalog, toFloat)


# A train that cannot brake never stops, and the engine divides by this value [m/s2]
MINIMUM_BRAKE_DECEL = 0.01


# Small pyqtgraph canvas rendering the tractive effort against speed curve
class TractiveCurveWidget(CoypuPlotWidget):
    def __init__(self, lan, parent=None):
        super().__init__(lan, parent)

        self.plotTraction = self.addPlotRow("traction", 0, legendCorner="topRight")

        self.updateLabels(lan)
        self.applyTheme(False)

    # Refresh axis labels after a language change
    def updateLabels(self, lan):
        self.lan = lan
        self.plotTitles["traction"] = lan.get("tractiveEffortPlot", "Tractive effort curve")
        self.plotTraction.setLabel("bottom", lan.get("speedAxisKmh", "Speed [km/h]"))
        self.plotTraction.setLabel("left", lan.get("tractiveEffortAxis", "Tractive effort [kN]"))
        self.retranslateMenus(lan)

    # Sample the given traction bands and redraw the curve
    def showBands(self, tracBands, vehicleName=""):
        self.clearPlot("traction")

        sampler = CatalogVehicle()
        sampler.tracBands = tracBands or []
        speeds, forces = sampler.sampleTractiveCurve()

        if not speeds:
            self.plotTraction.vb.setYRange(0, 1, padding=0)
            return

        self.setSeriesData("traction", "tractiveEffort", speeds, forces,
                           name=vehicleName or self.lan.get("tractiveEffortPlot", "Tractive effort"),
                           styleKey="vehicleTraction0")

        peak = max(forces)
        self.plotTraction.vb.setYRange(0, max(peak * 1.05, 1.0), padding=0)


# Read-only browser over the vehicles/ folder with KPI cards and the F(v) diagram
# Caption of a figure without the unit, which already stands behind the value
def cardCaption(text):
    return text.split(" [")[0]


class VehicleCatalogDialog(QDialog):
    def __init__(self, catalog, lan, isDarkActive=False, tokens=None, parent=None):
        super().__init__(parent)
        self.lan = lan
        self.catalog = catalog

        self.setWindowTitle(lan.get("vehicleCatalog", "Vehicle Catalog"))
        self.setMinimumSize(760, 480)

        outerLayout = QVBoxLayout(self)
        outerLayout.setContentsMargins(8, 8, 8, 8)
        outerLayout.setSpacing(6)

        bodyLayout = QHBoxLayout()
        outerLayout.addLayout(bodyLayout, 1)

        self.vehicleList = QListWidget()
        self.vehicleList.setMaximumWidth(220)
        self.vehicleList.currentRowChanged.connect(self.onVehicleSelected)
        bodyLayout.addWidget(self.vehicleList)

        rightLayout = QVBoxLayout()
        bodyLayout.addLayout(rightLayout, 1)

        cardsLayout = QGridLayout()
        cardsLayout.setSpacing(6)
        self.maxSpeedCard = MetricCard(cardCaption(lan.get("max_train_speed", "Max Train Speed [km/h]:")))
        self.massCard = MetricCard(cardCaption(lan.get("vehicleMass", "Mass [t]")))
        self.lengthCard = MetricCard(cardCaption(lan.get("vehicleLengthM", "Length [m]")))
        self.brakeCard = MetricCard(cardCaption(lan.get("vehicleBrakeDecel", "Braking Deceleration [m/s2]:")))
        self.peakForceCard = MetricCard(cardCaption(lan.get("maxTractiveForce", "Peak tractive force [kN]")))
        for column, card in enumerate((self.maxSpeedCard, self.massCard, self.lengthCard,
                                       self.brakeCard, self.peakForceCard)):
            cardsLayout.addWidget(card, 0, column)
        rightLayout.addLayout(cardsLayout)

        self.curveWidget = TractiveCurveWidget(lan)
        self.curveWidget.setMinimumHeight(260)
        rightLayout.addWidget(self.curveWidget, 1)

        self.btnRescan = QPushButton(lan.get("catalogRescan", "Rescan"))
        self.btnRescan.clicked.connect(self.rescanCatalog)
        # The window only shows the catalog, so there is nothing to decide
        self.footer = WindowFooter(self, lan, others=(self.btnRescan,), cancelText=lan.get("close", "Close"))
        outerLayout.addWidget(self.footer)

        self.populateList()
        self.applyTheme(isDarkActive, tokens)

    # Rebuild the vehicle list widget from the catalog's current contents
    def populateList(self):
        self.vehicleList.blockSignals(True)
        self.vehicleList.clear()
        for catalogVehicle in self.catalog.vehicles:
            item = QListWidgetItem(catalogVehicle.vehicleName)
            item.setToolTip(catalogVehicle.fileName)
            self.vehicleList.addItem(item)
        self.vehicleList.blockSignals(False)

        if self.catalog.vehicles:
            self.vehicleList.setCurrentRow(0)
        else:
            self.showEmptyState()

    # Blank every KPI card and the curve when the catalog is empty
    def showEmptyState(self):
        for card in (self.maxSpeedCard, self.massCard, self.lengthCard,
                    self.brakeCard, self.peakForceCard):
            card.setValue(self.lan.get("catalogEmpty", "No vehicles found"))
        self.curveWidget.clearPlot("traction")

    # Refresh the KPI cards and the F(v) diagram for the highlighted vehicle
    def onVehicleSelected(self, row):
        if row < 0 or row >= len(self.catalog.vehicles):
            self.showEmptyState()
            return

        catalogVehicle = self.catalog.vehicles[row]

        self.maxSpeedCard.setValue(f"{number_format.number(catalogVehicle.maxSpeedKmh)} km/h")
        self.massCard.setValue(f"{number_format.number(catalogVehicle.massTonnes, 1)} t")
        self.lengthCard.setValue(f"{number_format.number(catalogVehicle.lengthM, 1)} m")
        self.brakeCard.setValue(f"{number_format.number(catalogVehicle.brakeDecelMs2, 2)} m/s²")
        self.peakForceCard.setValue(f"{number_format.number(catalogVehicle.peakTractiveForceKN(), 1)} kN")
        self.curveWidget.showBands(catalogVehicle.tracBands, catalogVehicle.vehicleName)

    # Reread the vehicles/ folders and rebuild the list
    def rescanCatalog(self):
        self.catalog.scanCatalog()
        self.populateList()

    # Recolour the plot with the active theme's tokens, the style sheet takes care of the rest
    def applyTheme(self, isDark, tokens=None):
        self.curveWidget.applyTheme(isDark, tokens)


# Width of the left column with the vehicles of the project and the catalog
VEHICLE_COLUMN_WIDTH_PX = 310

# Keeps a unit such as km/h on one line
WORD_JOINER = "\u2060"

# Lowest height of the two lists in the left column
VEHICLE_LIST_MIN_HEIGHT_PX = 110


# Speed, mass and length in one line, the note under the name of a vehicle
def vehicleNote(maxSpeedText, massText, lengthText):
    return f"{maxSpeedText} km/h, {massText} t, {lengthText} m"


# Editor for a single vehicle's kinematic and physical parameters
class VehicleTab(QWidget):
    # Name, speed, mass or length changed, the list of vehicles shows them too
    summaryChanged = Signal()

    def __init__(self, vData, lan, catalog=None, isDarkActive=False, tokens=None, parent=None):
        super().__init__(parent)
        self.lan = lan
        self.vehicleData = vData
        self.catalog = catalog
        self.isDarkActive = isDarkActive
        self.tokens = tokens

        tabLayout = QVBoxLayout(self)
        tabLayout.setContentsMargins(0, 0, 0, 0)
        outerLayout = scrolledPage(tabLayout)
        outerLayout.setSpacing(6)

        paramRows = self.vehicleData.get("trainParam") or default_values.defVal.get("trainParam", [])
        initialName = str(paramRows[0][0]) if paramRows else ""
        initialMass = paramRows[0][2] if paramRows and len(paramRows[0]) > 2 else 0.0
        initialLength = paramRows[0][3] if paramRows and len(paramRows[0]) > 3 else 0.0

        self.inputVehicleName = QLineEdit(initialName)

        self.inputMaxSpeed = QLineEdit(number_format.inputText(self.vehicleData.get("trainMaxSpeed", 120.0)))
        self.inputMass = QLineEdit(number_format.inputText(initialMass))
        self.inputLength = QLineEdit(number_format.inputText(initialLength))
        self.inputBrakeDecel = QLineEdit(number_format.inputText(self.vehicleData.get(
            "trainBrakeDecel", default_values.defVal.get("trainBrakeDecel", 0.45))))
        self.inputInitialSpeed = QLineEdit(number_format.inputText(self.vehicleData.get("trainInitialSpeed", 0.0)))
        self.inputFinalSpeed = QLineEdit(number_format.inputText(self.vehicleData.get("trainFinalSpeed", 0.0)))

        # The shared profile switcher owns the tier now, only the two per vehicle overrides remain here
        self.comboProfile = QComboBox()
        self.profiles = [
            (lan.get("speedProfileShared", "Follow active speed profile"), None),
            (lan.get("speed_lim_manual", "Manual Speed Limits"), ["manualSpeedLimits", "manualSpeedLimits"]),
            (lan.get("unlimited", "Unlimited"), ["unlimited", "unlimited"])
        ]
        for text, data in self.profiles:
            self.comboProfile.addItem(text, data)
        currentProfile = self.vehicleData.get("speedLimitPlot")
        for index, (text, data) in enumerate(self.profiles):
            if data is not None and data == currentProfile:
                self.comboProfile.setCurrentIndex(index)
                break

        self.inputMaxCantDeficiency = QLineEdit(
            number_format.inputText(self.vehicleData.get("maxCantDeficiencyMm", DEFAULT_MAX_CANT_DEFICIENCY_MM)))
        self.inputMaxCantDeficiency.setToolTip(lan.get(
            "vehicleMaxCantDeficiencyTip",
            "Highest cant deficiency this vehicle is certified for, gating the design speed profiles"))

        # Names stand above the fields, four fields in a row
        gridLayout = QGridLayout()
        gridLayout.setHorizontalSpacing(14)
        gridLayout.setVerticalSpacing(4)
        fields = (
            (lan.get("vehicleNameField", "Vehicle name:"), self.inputVehicleName),
            (lan.get("max_train_speed", "Max Train Speed [km/h]:"), self.inputMaxSpeed),
            (lan.get("vehicleMass", "Mass [t]:"), self.inputMass),
            (lan.get("vehicleLengthM", "Length [m]:"), self.inputLength),
            (lan.get("vehicleBrakeDecel", "Braking Deceleration [m/s2]:"), self.inputBrakeDecel),
            (lan.get("vehicleMaxCantDeficiency", "Max cant deficiency I [mm]:"), self.inputMaxCantDeficiency),
            (lan.get("trainInitialSpeed", "Initial Speed [km/h]:"), self.inputInitialSpeed),
            (lan.get("trainFinalSpeed", "Final Speed [km/h]:"), self.inputFinalSpeed),
        )
        for index, (caption, field) in enumerate(fields):
            row, column = divmod(index, 4)
            label = QLabel(caption.replace("/", "/" + WORD_JOINER))
            label.setWordWrap(True)
            label.setAlignment(Qt.AlignmentFlag.AlignBottom)
            label.setBuddy(field)
            if field is not self.inputVehicleName:
                field.setAlignment(Qt.AlignmentFlag.AlignRight)
            gridLayout.addWidget(label, 2 * row, column)
            gridLayout.addWidget(field, 2 * row + 1, column)
        self.fieldNames = {field: caption for caption, field in fields}
        gridLayout.setColumnStretch(0, 3)
        for column in (1, 2, 3):
            gridLayout.setColumnStretch(column, 2)
        for field in (self.inputVehicleName, self.inputMaxSpeed, self.inputMass, self.inputLength):
            field.textChanged.connect(lambda _text: self.summaryChanged.emit())

        # Empty labels resolve automatically to origin and destination of that direction
        storedLabels = stops_model.normalizeDirectionLabels(self.vehicleData.get("directionLabels"))
        labelPlaceholder = lan.get("directionLabelPlaceholder", "Automatic: origin → destination")
        self.inputDirectionLabelForward = QLineEdit(storedLabels["forward"])
        self.inputDirectionLabelForward.setPlaceholderText(labelPlaceholder)
        self.inputDirectionLabelReverse = QLineEdit(storedLabels["reverse"])
        self.inputDirectionLabelReverse.setPlaceholderText(labelPlaceholder)
        runContainer = QWidget()
        runLayout = QGridLayout(runContainer)
        runLayout.setContentsMargins(0, 0, 0, 0)
        for row, (caption, field) in enumerate((
                (lan.get("speed_profile", "Speed Profile:"), self.comboProfile),
                (lan.get("directionLabelForward", "Forward label (rising chainage):"), self.inputDirectionLabelForward),
                (lan.get("directionLabelReverse", "Reverse label (falling chainage):"),
                 self.inputDirectionLabelReverse))):
            runLayout.addWidget(QLabel(caption), 2 * row, 0)
            runLayout.addWidget(field, 2 * row + 1, 0)

        outerLayout.addLayout(gridLayout)

        self.buildAdvancedTables(lan)
        outerLayout.addWidget(self.buildCurveWidget(), 1)

        self.runSection = CollapsibleSection(lan.get("vehicleRunSection", "Permitted speeds and names of runs"))
        self.runSection.setContentWidget(runContainer)
        outerLayout.addWidget(self.runSection)
        self.advancedSection = CollapsibleSection(lan.get("advancedCoefficients", "Advanced (coefficients)"))
        self.advancedSection.setContentWidget(self.advancedContainer)
        outerLayout.addWidget(self.advancedSection)

        self.btnImportVehicle = QPushButton(lan.get("importVehicleCSV", "Import vehicle from CSV"))
        self.btnImportVehicle.clicked.connect(self.importVehicleCSV)
        self.btnExportVehicle = QPushButton(lan.get("exportVehicleCSV", "Export vehicle to CSV"))
        self.btnExportVehicle.clicked.connect(self.exportVehicleCSV)
        outerLayout.addLayout(buttonRow(self.btnImportVehicle, self.btnExportVehicle))

    # Fields that hold a number, as (field, name, smallest possible value)
    def numberFields(self):
        return [(field, name, MINIMUM_BRAKE_DECEL if field is self.inputBrakeDecel else 0)
                for field, name in self.fieldNames.items() if field is not self.inputVehicleName]

    def numberTables(self):
        return [(self.tableRes, self.lan["vehicleResistance"]), (self.tableTrac, self.lan["vehicleTraction"]),
                (self.tableParam, self.lan["vehicleParam"])]

    # Name and note of this vehicle for the list on the left
    def summary(self):
        return (self.inputVehicleName.text().strip(),
                vehicleNote(self.inputMaxSpeed.text(), self.inputMass.text(), self.inputLength.text()))

    # Build the collapsed by default Res / Trac / Param tables, always present so getSettings can read them
    def buildAdvancedTables(self, lan):
        self.advancedContainer = QWidget()
        containerLayout = QVBoxLayout(self.advancedContainer)
        containerLayout.setContentsMargins(0, 0, 0, 0)
        containerLayout.setSpacing(4)

        containerLayout.addWidget(QLabel(lan["vehicleResistance"]))
        self.tableRes = QTableWidget(0, 4)
        self.tableRes.setHorizontalHeaderLabels([lan["vehicle"], lan["coefA"], lan["coefB"], lan["coefC"]])
        self.tableRes.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        containerLayout.addWidget(self.tableRes)
        defaultRes = self.vehicleData.get("trainRes", default_values.defVal.get("trainRes", []))
        self.populateTable(self.tableRes, defaultRes)

        containerLayout.addWidget(QLabel(lan["vehicleTraction"]))
        self.tableTrac = QTableWidget(0, 6)
        self.tableTrac.setHorizontalHeaderLabels([lan["vehicle"], lan["Vbottom"], lan["Vtop"],
                                                  lan["coef_b0"], lan["coef_b1"], lan["coef_b2"]])
        self.tableTrac.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tableTrac.itemChanged.connect(self.onTracTableChanged)
        containerLayout.addWidget(self.tableTrac)
        defaultTrac = self.vehicleData.get("trainTrac", default_values.defVal.get("trainTrac", []))
        self.populateTable(self.tableTrac, defaultTrac)

        containerLayout.addWidget(QLabel(lan["vehicleParam"]))
        self.tableParam = QTableWidget(0, 4)
        self.tableParam.setHorizontalHeaderLabels([lan["vehicle"], lan["rotMass"], lan["weight"],
                                                   lan.get("trainLength", "Train Length [m]")])
        self.tableParam.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        containerLayout.addWidget(self.tableParam)
        defaultParam = self.vehicleData.get("trainParam", default_values.defVal.get("trainParam", []))
        # Ensure older saves have the 4th column, train length, initialized
        for rowData in defaultParam:
            if isinstance(rowData, list) and len(rowData) == 3:
                rowData.append(0.0)
        self.populateTable(self.tableParam, defaultParam)

    def populateTable(self, tableWidget, data):
        tableWidget.setRowCount(len(data))
        for row, rowData in enumerate(data):
            for col, value in enumerate(rowData):
                # The first column holds the vehicle name, everything after it is a number
                text = str(value) if col == 0 else number_format.inputText(value)
                tableWidget.setItem(row, col, QTableWidgetItem(text))

    # Build the F(v) plot
    def buildCurveWidget(self):
        self.curveWidget = TractiveCurveWidget(self.lan)
        self.curveWidget.setMinimumHeight(220)
        # The chart takes the free height instead of asking for its own, so its axis stays in view
        self.curveWidget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Ignored)
        self.curveWidget.applyTheme(self.isDarkActive, self.tokens)
        self.refreshCurve()
        return self.curveWidget

    # Redraw the F(v) curve from the current traction table contents
    def refreshCurve(self):
        self.curveWidget.showBands(self.collectTracBands(), self.inputVehicleName.text().strip())

    # Read the traction bands currently held in the Advanced table
    def collectTracBands(self):
        bands = []
        for row in range(self.tableTrac.rowCount()):
            try:
                bands.append([
                    number_format.parseInput(self.tableTrac.item(row, 1).text()),
                    number_format.parseInput(self.tableTrac.item(row, 2).text()),
                    number_format.parseInput(self.tableTrac.item(row, 3).text()),
                    number_format.parseInput(self.tableTrac.item(row, 4).text()),
                    number_format.parseInput(self.tableTrac.item(row, 5).text()),
                ])
            except (ValueError, AttributeError):
                continue
        return bands

    # Coalesce rapid successive table edits into a single curve redraw
    def onTracTableChanged(self, item=None):
        QTimer.singleShot(0, self.refreshCurve)

    # Populate every field and table from a catalog vehicle
    def applyCatalogVehicle(self, catalogVehicle):
        settings = catalogVehicle.toVehicleSettings()

        self.inputVehicleName.setText(catalogVehicle.vehicleName)
        self.inputMaxSpeed.setText(number_format.inputText(f"{catalogVehicle.maxSpeedKmh:g}"))
        self.inputBrakeDecel.setText(number_format.inputText(f"{catalogVehicle.brakeDecelMs2:g}"))
        self.inputMass.setText(number_format.inputText(f"{catalogVehicle.massTonnes:g}"))
        self.inputLength.setText(number_format.inputText(f"{catalogVehicle.lengthM:g}"))
        self.inputMaxCantDeficiency.setText(number_format.inputText(f"{catalogVehicle.maxCantDeficiencyMm:g}"))

        self.populateTable(self.tableRes, settings["trainRes"])
        self.populateTable(self.tableTrac, settings["trainTrac"])
        self.populateTable(self.tableParam, settings["trainParam"])

        self.refreshCurve()

    # Empty both direction labels, used when another vehicle replaces the one they described
    def clearDirectionLabels(self):
        self.inputDirectionLabelForward.clear()
        self.inputDirectionLabelReverse.clear()

    # Import an extended or legacy vehicle CSV and apply it to this vehicle
    def importVehicleCSV(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, self.lan.get("importVehicleCSV", "Import vehicle from CSV"), "", self.lan.get("csvFileFilter", "CSV files (*.csv)"))
        if not filepath:
            return

        fileContent = readfile.ReadFile().Read(filepath)
        if not isinstance(fileContent, str) or fileContent.startswith("Error"):
            if messages.tellUnreadableFile(self, self.lan, filepath, fileContent or ""):
                self.importVehicleCSV()
            return

        try:
            catalogVehicle = VehicleCatalog().parseCsvText(fileContent, Path(filepath).name)
        except (csv.Error, ValueError) as importError:
            if messages.tellUnreadableFile(self, self.lan, filepath, importError, self.lan.get(
                    "fileNoVehicle", "The file holds no vehicle. Choose a CSV file saved by this program.")):
                self.importVehicleCSV()
            return

        self.applyCatalogVehicle(catalogVehicle)

    # Export this tab's current settings as an extended vehicle CSV
    def exportVehicleCSV(self):
        filepath, _ = QFileDialog.getSaveFileName(
            self, self.lan.get("exportVehicleCSV", "Export vehicle to CSV"), "", self.lan.get("csvFileFilter", "CSV files (*.csv)"))
        if not filepath:
            return

        try:
            csvText = VehicleCatalog().serialiseVehicle(
                self.getSettings(), self.inputVehicleName.text().strip())
            with open(filepath, "w", encoding="utf-8", newline="") as fileHandle:
                fileHandle.write(csvText)
        except OSError as exportError:
            if messages.tellUnwritableFile(self, self.lan, filepath, exportError):
                self.exportVehicleCSV()

    # Collect every field into the settings dictionary the simulation engine expects
    def getSettings(self):
        vehicleName = self.inputVehicleName.text().strip() or "Vehicle"

        settingsData = {
            "trainRes": [],
            "trainTrac": [],
            "trainParam": [],
            # The travel direction belongs to the run, so the ribbon toggle owns it and this preserves it
            "runReversed": bool(self.vehicleData.get("runReversed", False)),
            "directionLabels": {
                "forward": self.inputDirectionLabelForward.text().strip(),
                "reverse": self.inputDirectionLabelReverse.text().strip(),
            },
        }

        # A None entry means this vehicle follows the shared tier, so it carries no pinned profile
        overrideProfile = self.comboProfile.currentData()
        if overrideProfile is not None:
            settingsData["speedLimitPlot"] = list(overrideProfile)

        try:
            settingsData["maxCantDeficiencyMm"] = number_format.parseInput(self.inputMaxCantDeficiency.text())
        except ValueError:
            settingsData["maxCantDeficiencyMm"] = DEFAULT_MAX_CANT_DEFICIENCY_MM

        try:
            settingsData["trainMaxSpeed"] = number_format.parseInput(self.inputMaxSpeed.text())
        except ValueError:
            pass
        try:
            settingsData["trainInitialSpeed"] = number_format.parseInput(self.inputInitialSpeed.text())
        except ValueError:
            pass
        try:
            settingsData["trainFinalSpeed"] = number_format.parseInput(self.inputFinalSpeed.text())
        except ValueError:
            pass
        try:
            settingsData["trainBrakeDecel"] = number_format.parseInput(self.inputBrakeDecel.text())
        except ValueError:
            pass

        rotMassItem = self.tableParam.item(0, 1) if self.tableParam.rowCount() > 0 else None
        rotMassFactor = toFloat(number_format.fileText(rotMassItem.text()) if rotMassItem else None, DEFAULT_ROT_MASS_FACTOR)
        massTonnes = toFloat(number_format.fileText(self.inputMass.text()), 0.0)
        lengthM = toFloat(number_format.fileText(self.inputLength.text()), 0.0)
        settingsData["trainParam"] = [[vehicleName, rotMassFactor, massTonnes, lengthM]]

        for row in range(self.tableRes.rowCount()):
            try:
                settingsData["trainRes"].append([
                    vehicleName,
                    number_format.parseInput(self.tableRes.item(row, 1).text()),
                    number_format.parseInput(self.tableRes.item(row, 2).text()),
                    number_format.parseInput(self.tableRes.item(row, 3).text())
                ])
            except (ValueError, AttributeError):
                continue

        for row in range(self.tableTrac.rowCount()):
            try:
                settingsData["trainTrac"].append([
                    vehicleName,
                    number_format.parseInput(self.tableTrac.item(row, 1).text()),
                    number_format.parseInput(self.tableTrac.item(row, 2).text()),
                    number_format.parseInput(self.tableTrac.item(row, 3).text()),
                    number_format.parseInput(self.tableTrac.item(row, 4).text()),
                    number_format.parseInput(self.tableTrac.item(row, 5).text())
                ])
            except (ValueError, AttributeError):
                continue

        return settingsData

    # Propagate a theme change to the F(v) plot, when it has been built
    def applyTheme(self, isDark, tokens=None):
        self.isDarkActive = isDark
        self.tokens = tokens
        self.curveWidget.applyTheme(isDark, tokens)


# Window with the vehicles of the project and the catalog on the left, the chosen vehicle on the right
class VehicleSettingsDialog(QDialog):
    def __init__(self, settingsData, lan, catalog=None, isDarkActive=False, tokens=None, parent=None):
        super().__init__(parent)
        self.lan = lan
        self.settingsData = settingsData
        self.catalog = catalog
        self.isDarkActive = isDarkActive
        self.tokens = tokens

        self.setWindowTitle(lan.get("vehicleSettings", "Vehicle Settings"))
        self.setMinimumSize(680, 400)
        self.resize(1060, 660)

        layout = QVBoxLayout(self)

        bodyLayout = QHBoxLayout()
        bodyLayout.setSpacing(16)
        layout.addLayout(bodyLayout, 1)

        columnHost = QWidget()
        columnHost.setFixedWidth(VEHICLE_COLUMN_WIDTH_PX)
        columnHostLayout = QVBoxLayout(columnHost)
        columnHostLayout.setContentsMargins(0, 0, 0, 0)
        columnLayout = scrolledPage(columnHostLayout)
        bodyLayout.addWidget(columnHost)

        columnLayout.addWidget(QLabel(lan.get("vehiclesInProject", "In the project")))
        self.vehicleList = NoteList()
        self.vehicleList.setMinimumHeight(VEHICLE_LIST_MIN_HEIGHT_PX)
        columnLayout.addWidget(self.vehicleList, 1)
        self.btnCopyVehicle = QPushButton(lan.get("vehicleCopy", "Copy"))
        self.btnCopyVehicle.clicked.connect(lambda: self.copyVehicle())
        self.btnRemoveVehicle = QPushButton(lan.get("vehicleRemove", "Remove"))
        self.btnRemoveVehicle.clicked.connect(lambda: self.removeVehicle())
        columnLayout.addLayout(buttonRow(self.btnCopyVehicle, self.btnRemoveVehicle))

        columnLayout.addSpacing(8)
        columnLayout.addWidget(QLabel(lan.get("catalogVehicleLabel", "Catalog:")))
        self.catalogSearch = QLineEdit()
        self.catalogSearch.setPlaceholderText(lan.get("vehicleSearch", "Find a vehicle"))
        self.catalogSearch.setClearButtonEnabled(True)
        self.catalogSearch.textChanged.connect(self.filterCatalog)
        columnLayout.addWidget(self.catalogSearch)
        self.catalogList = NoteList()
        self.catalogList.setMinimumHeight(VEHICLE_LIST_MIN_HEIGHT_PX)
        for catalogVehicle in (self.catalog.vehicles if self.catalog else []):
            item = self.catalogList.addEntry(
                catalogVehicle.vehicleName,
                vehicleNote(number_format.number(catalogVehicle.maxSpeedKmh),
                            number_format.number(catalogVehicle.massTonnes, 1),
                            number_format.number(catalogVehicle.lengthM, 1)),
                catalogVehicle.vehicleName)
            item.setToolTip(catalogVehicle.fileName)
        self.catalogList.currentRowChanged.connect(lambda _row: self.refreshButtons())
        self.catalogList.itemDoubleClicked.connect(lambda _item: self.addFromCatalog())
        columnLayout.addWidget(self.catalogList, 1)
        self.btnAddFromCatalog = QPushButton(lan.get("catalogAdd", "Add"))
        self.btnAddFromCatalog.clicked.connect(lambda: self.addFromCatalog())
        self.btnReplaceFromCatalog = QPushButton(lan.get("catalogReplace", "Replace shown"))
        self.btnReplaceFromCatalog.setToolTip(lan.get(
            "catalogReplaceTip", "The shown vehicle gets the values of the vehicle chosen in the catalog"))
        self.btnReplaceFromCatalog.clicked.connect(lambda: self.replaceFromCatalog())
        columnLayout.addLayout(buttonRow(self.btnAddFromCatalog, self.btnReplaceFromCatalog))
        self.btnLoadBaselineTrio = QPushButton(lan.get("loadBaselineTrio", "Load baseline trio"))
        self.btnLoadBaselineTrio.setToolTip(lan.get(
            "loadBaselineTrioTip",
            "Set three vehicles from the catalog: regional DMU, battery unit and 230 km/h express"))
        self.btnLoadBaselineTrio.clicked.connect(self.loadBaselineTrio)
        columnLayout.addLayout(buttonRow(self.btnLoadBaselineTrio))

        self.pages = QStackedWidget()
        bodyLayout.addWidget(self.pages, 1)
        self.vehicleList.currentRowChanged.connect(self.onVehicleChosen)

        vehicles = self.settingsData.get("vehicles", [])
        if not vehicles:
            # Migrate a pre vehicle list save into a single vehicle tab
            oldV = {
                "trainInitialSpeed": self.settingsData.get("trainInitialSpeed", 0.0),
                "trainFinalSpeed": self.settingsData.get("trainFinalSpeed", 0.0),
                "trainMaxSpeed": self.settingsData.get("trainMaxSpeed", self.settingsData.get("vInit", [120])[0]),
                "trainBrakeDecel": self.settingsData.get("trainBrakeDecel",
                                                          default_values.defVal.get("trainBrakeDecel", 0.45)),
                "trainRes": self.settingsData.get("trainRes", default_values.defVal.get("trainRes", [])),
                "trainTrac": self.settingsData.get("trainTrac", default_values.defVal.get("trainTrac", [])),
                "trainParam": self.settingsData.get("trainParam", default_values.defVal.get("trainParam", [])),
                "maxCantDeficiencyMm": self.settingsData.get("maxCantDeficiencyMm",
                                                              DEFAULT_MAX_CANT_DEFICIENCY_MM),
                "runReversed": self.settingsData.get("runReversed", False)
            }
            vehicles.append(oldV)

        for vData in vehicles:
            self.addVehicle(vData)
        self.vehicleList.setCurrentRow(0)

        self.footer = WindowFooter(self, lan, lan.get("mainVehicles", "Apply vehicles"), self.onAccept)
        layout.addWidget(self.footer)
        self.inputCheck = InputCheck(self, lan, layout, self.footer)
        for index in range(self.pages.count()):
            self.checkInputs(self.pages.widget(index))
        self.refreshButtons()

    # Every number of one vehicle has to be usable before the window closes
    def checkInputs(self, tab):
        def show(section=None):
            self.vehicleList.setCurrentRow(self.pages.indexOf(tab))
            if section is not None:
                section.setExpanded(True)

        for field, name, minimum in tab.numberFields():
            self.inputCheck.addField(field, name, minimum, show=show)
        for table, name in tab.numberTables():
            self.inputCheck.addTable(table, name, range(1, table.columnCount()),
                                     show=lambda: show(tab.advancedSection))

    def onAccept(self):
        if self.inputCheck.confirm():
            self.accept()

    # Append one vehicle built from the given settings dictionary
    def addVehicle(self, vData):
        tab = VehicleTab(vData, self.lan, catalog=self.catalog,
                         isDarkActive=self.isDarkActive, tokens=self.tokens)
        self.pages.addWidget(tab)
        self.vehicleList.addEntry("")
        tab.summaryChanged.connect(self.refreshNames)
        self.refreshNames()
        if hasattr(self, "inputCheck"):
            self.checkInputs(tab)
        return tab

    # Number, name and main values of every vehicle in the list
    def refreshNames(self):
        for index in range(self.pages.count()):
            name, note = self.pages.widget(index).summary()
            item = self.vehicleList.item(index)
            item.setText(f'{index + 1} · {name or self.lan.get("vehicle", "Vehicle")}')
            self.vehicleList.setNote(item, note)

    # A button that cannot be used says why
    def refreshButtons(self):
        isFull = self.pages.count() >= MAX_VEHICLES
        fullTip = self.lan.get("vehiclesFull", "A project has at most {count} vehicles").format(count=MAX_VEHICLES)
        hasChoice = self.chosenCatalogVehicle() is not None
        self.btnCopyVehicle.setEnabled(not isFull)
        self.btnCopyVehicle.setToolTip(fullTip if isFull else "")
        self.btnAddFromCatalog.setEnabled(hasChoice and not isFull)
        self.btnAddFromCatalog.setToolTip(fullTip if isFull else "")
        self.btnReplaceFromCatalog.setEnabled(hasChoice)
        self.btnRemoveVehicle.setEnabled(self.pages.count() > 1)
        self.btnRemoveVehicle.setToolTip(
            "" if self.pages.count() > 1 else self.lan.get("vehiclesOne", "A project has at least one vehicle"))

    def onVehicleChosen(self, row):
        if 0 <= row < self.pages.count():
            self.pages.setCurrentIndex(row)

    # Hide the catalog entries without the searched text, a hidden entry is not chosen
    def filterCatalog(self, text):
        for row in range(self.catalogList.count()):
            item = self.catalogList.item(row)
            item.setHidden(text.strip().lower() not in item.text().lower())
        current = self.catalogList.currentItem()
        if current is not None and current.isHidden():
            self.catalogList.setCurrentRow(-1)
        self.refreshButtons()

    # Catalog vehicle highlighted in the list, or None
    def chosenCatalogVehicle(self):
        item = self.catalogList.currentItem()
        if item is None or self.catalog is None:
            return None
        return self.catalog.vehicleByName(item.data(Qt.ItemDataRole.UserRole))

    # New vehicle with the values of the given one and without the names of its runs
    def copyVehicle(self, sourceTab=None):
        if self.pages.count() >= MAX_VEHICLES:
            return None
        newSettings = (sourceTab or self.pages.currentWidget()).getSettings()
        newSettings["directionLabels"] = stops_model.normalizeDirectionLabels(None)
        tab = self.addVehicle(newSettings)
        self.vehicleList.setCurrentRow(self.pages.count() - 1)
        self.refreshButtons()
        return tab

    def removeVehicle(self, index=None):
        if self.pages.count() <= 1:
            return
        index = self.vehicleList.currentRow() if index is None else index
        self.inputCheck.forget(self.pages.widget(index))
        self.pages.removeWidget(self.pages.widget(index))
        self.vehicleList.takeItem(index)
        self.pages.setCurrentIndex(self.vehicleList.currentRow())
        self.refreshNames()
        self.refreshButtons()

    # The new vehicle keeps the run settings of the last one, as a raised vehicle count always did
    def addFromCatalog(self):
        catalogVehicle = self.chosenCatalogVehicle()
        if catalogVehicle is None:
            return
        tab = self.copyVehicle(self.pages.widget(self.pages.count() - 1))
        if tab is not None:
            tab.applyCatalogVehicle(catalogVehicle)

    def replaceFromCatalog(self):
        catalogVehicle = self.chosenCatalogVehicle()
        if catalogVehicle is not None:
            self.pages.currentWidget().applyCatalogVehicle(catalogVehicle)

    # Add copies of the last vehicle or drop the last ones until the count fits
    def setVehicleCount(self, count):
        while self.pages.count() < count:
            self.copyVehicle(self.pages.widget(self.pages.count() - 1))
        while self.pages.count() > count:
            self.removeVehicle(self.pages.count() - 1)

    # Names the trio button applies, from the project settings with the bundled default as fallback
    def baselineVehicleNames(self):
        names = self.settingsData.get("baselineVehicleNames")
        if not names:
            names = default_values.defVal["baselineVehicleNames"]
        return [str(name) for name in names][:MAX_VEHICLES]

    # Set one vehicle per baseline name from the catalog and warn about every name it does not hold
    def loadBaselineTrio(self):
        if self.catalog is None:
            return

        names = self.baselineVehicleNames()
        # The trio replaces the first vehicles and trims the rest, so the user confirms first
        answer = QMessageBox.question(
            self, self.lan.get("loadBaselineTrio", "Load baseline trio"),
            self.lan.get("loadBaselineTrioConfirm",
                         "This sets exactly three vehicles from the catalog and overwrites vehicles 1 to 3. Continue?"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if answer != QMessageBox.StandardButton.Yes:
            return
        self.setVehicleCount(len(names))

        missingNames = []
        for index, vehicleName in enumerate(names):
            catalogVehicle = self.catalog.vehicleByName(vehicleName)
            if catalogVehicle is None:
                missingNames.append(vehicleName)
                continue
            self.pages.widget(index).applyCatalogVehicle(catalogVehicle)
            self.pages.widget(index).clearDirectionLabels()
        self.vehicleList.setCurrentRow(0)

        if missingNames:
            messages.tell(self, self.lan, messages.KIND_WARNING,
                          self.lan.get("baselineTrioMissing", "These vehicles are missing from the catalog:"),
                          "\n".join(missingNames))

    # Collect the settings of every vehicle
    def getSettings(self):
        vehicles = [self.pages.widget(index).getSettings() for index in range(self.pages.count())]
        return {"vehicles": vehicles}

    # Propagate a theme change to every built F(v) plot
    def applyTheme(self, isDark, tokens=None):
        self.isDarkActive = isDark
        self.tokens = tokens
        for index in range(self.pages.count()):
            self.pages.widget(index).applyTheme(isDark, tokens)
