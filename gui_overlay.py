from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout,
                               QCheckBox, QLabel,
                               QListWidget, QListWidgetItem, QFormLayout,
                               QLineEdit, QTableWidget, QTableWidgetItem,
                               QHeaderView, QFileDialog, QMessageBox,
                               QPushButton, QComboBox,
                               QGridLayout, QSizePolicy, QSlider, QSpinBox)
from PySide6.QtCore import Qt, Signal

import numpy as np
import pyqtgraph as pg

import basemap_key
import landxml_seam
import number_format
import plot_widgets

import csv
from input_check import InputCheck
import messages
import readfile
import io
import default_values
import geometry_engine
import schedule_rules
import stops_model
from ui_kit import (PageList, WindowButton, WindowFooter, buttonRow, fitHeadings, numberItem, showAllRows)

# Extra headroom around a symmetric popup axis, replaces the old setYRange padding argument
POPUP_RANGE_HEADROOM = 1.05

# The radius ceiling bounds belong to the engine, the dialog and the batch table share them
R_MAX_MINIMUM_M = geometry_engine.R_MAX_MINIMUM_M
R_MAX_MAXIMUM_M = geometry_engine.R_MAX_MAXIMUM_M

class TTPSelectSectionDialog(QDialog):
    def __init__(self, sections, HasLandXML, lan, parent=None):
        super().__init__(parent)

        # Set up the dialog layout
        self.setWindowTitle(lan["select_sections_for_ttp_title"])
        self.setMinimumWidth(400)
        self.setMinimumHeight(300)
        layout = QVBoxLayout()

        # Load all checkbox
        self.loadAllCheckBox = QCheckBox(lan["load_all"])
        self.loadAllCheckBox.setChecked(False)
        self.loadAllCheckBox.toggled.connect(self.toggleListWidget)
        layout.addWidget(self.loadAllCheckBox)

        # Sections selector - list widget
        layout.addWidget(QLabel(lan["select_sections_for_ttp_description"]))
        self.listWidget = QListWidget()
        self.listWidget.setSelectionMode(QListWidget.SelectionMode.MultiSelection)

        # Populate the list widget with sections
        for id, section in enumerate(sections):
            item = QListWidgetItem(section)
            item.setData(Qt.ItemDataRole.UserRole, id)
            self.listWidget.addItem(item)
        layout.addWidget(self.listWidget)
        
        # Crop the sections if LandXML data is available and successfully loaded
        self.LandXMLCheckBox = QCheckBox(lan["crop_to_landxml"])
        if not HasLandXML:
            self.LandXMLCheckBox.setEnabled(False)
            self.LandXMLCheckBox.setChecked(False)
        layout.addWidget(self.LandXMLCheckBox)

        self.footer = WindowFooter(self, lan, lan.get("mainLoadSections", "Load sections"), self.accept, isEnterMain=True)
        layout.addWidget(self.footer)
        self.setLayout(layout)

    def toggleListWidget(self, checked):
        self.listWidget.setEnabled(not checked)

    def getSelectedSection(self):
        selected = self.listWidget.selectedItems()
        selectedIds = [item.data(Qt.ItemDataRole.UserRole) for item in selected]
        
        return selectedIds, self.LandXMLCheckBox.isChecked(), self.loadAllCheckBox.isChecked()

class AlignmentSelectDialog(QDialog):
    def __init__(self, alignments, lan, parent=None):
        super().__init__(parent)
        self.setWindowTitle(lan.get("select_alignment_title", "Select Alignment"))
        self.setMinimumWidth(300)
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel(lan.get("select_alignment_description", "Select the alignment to load:")))
        
        self.listWidget = QListWidget()
        self.listWidget.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        
        for id, aligName in enumerate(alignments):
            item = QListWidgetItem(f"{aligName}")
            item.setData(Qt.ItemDataRole.UserRole, id)
            self.listWidget.addItem(item)
            
        if self.listWidget.count() > 0:
            self.listWidget.setCurrentRow(0)
            
        layout.addWidget(self.listWidget)
        
        self.footer = WindowFooter(self, lan, lan.get("mainLoadAlignment", "Load alignment"), self.accept, isEnterMain=True)
        layout.addWidget(self.footer)
        self.setLayout(layout)
        
    def getSelectedIndex(self):
        selected = self.listWidget.selectedItems()
        if selected:
            return selected[0].data(Qt.ItemDataRole.UserRole)
        return 0

# Review of the seam an appended LandXML file makes with the alignment. It stays modeless so the
# map behind it can be panned and zoomed while the user decides whether to append.
class SeamResolutionDialog(QDialog):
    showOnMapRequested = Signal()

    def __init__(self, report, lan, parent=None):
        super().__init__(parent)
        self.setWindowTitle(lan.get("seamDialogTitle", "Check the seam"))
        self.setModal(False)
        self.setMinimumWidth(460)
        layout = QVBoxLayout()

        overlapM = report.get("overlapM", 0.0)
        jumpM = report.get("jumpM", 0.0)
        station = number_format.number(report.get("seamStationKm", 0.0), 3)
        isInside = report.get("addsNothing", False)
        hasOverlap = overlapM > landxml_seam.OVERLAP_NOTICE_M

        if isInside:
            heading = lan.get("seamHeadingInside", "The new file lies entirely within the existing alignment.")
        elif hasOverlap:
            heading = lan.get("seamHeadingOverlap", "The new file overlaps the existing alignment by {overlap} m of chainage.").format(overlap=number_format.number(overlapM, 3))
        elif overlapM < -landxml_seam.OVERLAP_NOTICE_M:
            heading = lan.get("seamHeadingGap", "There is a chainage gap of {gap} m.").format(gap=number_format.number(-overlapM, 3))
        else:
            heading = lan.get("seamHeadingJump", "The new file is {jump} m away at the seam.").format(jump=number_format.number(jumpM, 3))
        self.headingLabel = QLabel(heading)
        self.headingLabel.setWordWrap(True)
        layout.addWidget(self.headingLabel)

        form = QFormLayout()
        joinKey, joinFallback = (("seamJoinAfter", "after the existing alignment, at km {station}")
                                 if report.get("isAppend", True)
                                 else ("seamJoinBefore", "before the existing alignment, at km {station}"))
        form.addRow(lan.get("seamRowJoin", "Joins"), QLabel(lan.get(joinKey, joinFallback).format(station=station)))
        if overlapM >= 0:
            form.addRow(lan.get("seamRowOverlap", "Chainage overlap"), QLabel(f"{number_format.number(overlapM, 3)} m"))
        else:
            form.addRow(lan.get("seamRowGap", "Chainage gap"), QLabel(f"{number_format.number(-overlapM, 3)} m"))
        form.addRow(lan.get("seamRowJump", "Offset at the seam"), QLabel(f"{number_format.number(jumpM, 3)} m"))
        form.addRow(lan.get("seamRowDeviation", "Change of direction"),
                    QLabel(f"{number_format.number(report.get('tangentDeviationDeg', 0.0), 3)}°"))
        for rowKey, rowFallback, elementKey in (("seamRowExisting", "Existing element at the seam", "existingElement"),
                                                ("seamRowIncoming", "New element at the seam", "incomingElement")):
            if report.get(elementKey):
                form.addRow(lan.get(rowKey, rowFallback), QLabel(self.describeElement(report[elementKey], lan)))
        layout.addLayout(form)

        if isInside:
            action = lan.get("seamActionInside", "Appending it would add nothing to the alignment.")
        elif hasOverlap:
            actionKey = "seamActionTrimAfter" if report.get("isAppend", True) else "seamActionTrimBefore"
            action = lan.get(actionKey, "The existing alignment is kept, the new file is cut at km {station}.").format(station=station)
        else:
            action = lan.get("seamActionGap", "The new file is added unchanged and the gap remains.")
        self.actionLabel = QLabel(action)
        self.actionLabel.setWordWrap(True)
        layout.addWidget(self.actionLabel)

        # The offset at the seam survives any trim, so it is the one the user has to judge. The
        # distance to the new file's first point is no measure: inside an overlap it is the overlap.
        warnings = []
        if jumpM > landxml_seam.GAP_WARN_M:
            warnings.append(lan.get("seamWarnLargeGap", "The files are more than 100 m apart."))
        elif jumpM > landxml_seam.JUMP_NOTICE_M:
            warnings.append(lan.get("seamWarnJump", "The two files are {jump} m apart at the seam.").format(jump=number_format.number(jumpM, 3)))
        self.warningLabel = QLabel("\n".join(warnings))
        self.warningLabel.setWordWrap(True)
        self.warningLabel.setStyleSheet("font-weight: 600;")
        self.warningLabel.setVisible(bool(warnings))
        layout.addWidget(self.warningLabel)

        self.showOnMapButton = WindowButton(lan.get("seamShowOnMap", "Show on map"))
        self.showOnMapButton.clicked.connect(self.showOnMapRequested.emit)
        applyText = (lan.get("seamApplyTrim", "Trim and append") if hasOverlap
                     else lan.get("seamApplyAppend", "Append"))
        self.footer = WindowFooter(self, lan, applyText, self.accept, others=(self.showOnMapButton,))
        self.applyButton = self.footer.mainButton
        self.applyButton.setEnabled(not isInside)
        layout.addWidget(self.footer)
        self.setLayout(layout)

    def describeElement(self, element, lan):
        typeKeys = {"Line": ("elemLine", "Line"), "Spiral": ("elemSpiral", "Spiral"), "Curve": ("elemCurve", "Curve")}
        typeKey, typeFallback = typeKeys.get(element.get("type"), ("", element.get("type", "")))
        typeCaption = lan.get(typeKey, typeFallback)
        length = number_format.number(element.get("lengthM", 0.0), 3)
        radius = element.get("radiusM", np.inf)
        if radius is not None and np.isfinite(radius):
            return lan.get("seamElementWithRadius", "{type}, R = {radius} m, {length} m long").format(
                type=typeCaption, radius=number_format.number(radius, 1), length=length)
        return lan.get("seamElementStraight", "{type}, {length} m long").format(type=typeCaption, length=length)

class MapSettingsDialog(QDialog):
    def __init__(self, currentEPSG, currentMap, currentDrawMode, currentSpeedProfile, lan,
                 parent=None, basemapApiKey=""):
        super().__init__(parent)
        self.lan = lan
        self.setWindowTitle(lan["mapSettings"])

        layout = QVBoxLayout(self)
        formLayout = QFormLayout()

        displayValue = currentEPSG
        self.inputEPSG = QLineEdit(displayValue)
        formLayout.addRow(QLabel(lan["currentEPSG"]), self.inputEPSG)
        
        self.comboMap = QComboBox()
        self.comboMap.addItem(lan.get("mapPositron", "CartoDB Positron"), "positron")
        self.comboMap.addItem(lan.get("mapOSM", "OpenStreetMap"), "osm")
        self.comboMap.addItem(lan.get("mapORM", "OpenRailwayMap"), "orm")
        self.comboMap.addItem(lan.get("mapCUZK", "ČÚZK Ortofoto"), "cuzk")
        self.comboMap.addItem(lan.get("mapCartoDark", "CartoDB Dark"), "cartodbDark")
        index = self.comboMap.findData(currentMap)
        if index >= 0: self.comboMap.setCurrentIndex(index)
        formLayout.addRow(QLabel(lan.get("mapBase", "Map Base:")), self.comboMap)

        self.comboDrawMode = QComboBox()
        self.comboDrawMode.addItem(lan.get("mapDrawSingleColor", "Single Color"), "single")
        self.comboDrawMode.addItem(lan.get("mapDrawByType", "By Element Type"), "type")
        self.comboDrawMode.addItem(lan.get("mapDrawBySpeed", "By Speed Limit"), "speed")
        index = self.comboDrawMode.findData(currentDrawMode)
        if index >= 0: self.comboDrawMode.setCurrentIndex(index)
        formLayout.addRow(QLabel(lan.get("mapDrawMode", "Draw Mode:")), self.comboDrawMode)

        self.labelSpeedProfile = QLabel(lan.get("mapSpeedProfile", "Speed Profile for Map:"))
        self.comboSpeedProfile = QComboBox()
        self.profiles = [
            ("TTP", "TTP"),
            ("V100", "100"), ("V130", "130"), ("V150", "150"), ("VK", "K"),
        ]
        for text, data in self.profiles:
            self.comboSpeedProfile.addItem(text, data)
        index = self.comboSpeedProfile.findData(currentSpeedProfile)
        if index >= 0: self.comboSpeedProfile.setCurrentIndex(index)
        formLayout.addRow(self.labelSpeedProfile, self.comboSpeedProfile)
        
        # Masked, kept in the credential vault by the caller, never in a project or in the source
        self.apiKeyInput = QLineEdit(str(basemapApiKey or ""))
        self.apiKeyInput.setEchoMode(QLineEdit.EchoMode.Password)
        self.apiKeyInput.setToolTip(lan.get(
            "mapApiKeyTip",
            "Needed for the CARTO basemaps, leave empty to use OpenStreetMap"))
        formLayout.addRow(QLabel(lan.get("mapApiKeyLabel", "CARTO API key:")),
                          self.apiKeyInput)

        # Where a key comes from, either the author on request or a free one of the user's own
        self.apiKeyHelp = QLabel(lan.get(
            "mapApiKeyHelp",
            "CARTO basemaps need an API key. You can ask the author of COYPU for one via GitHub "
            "({authorLink}), or get your own free key at {cartoLink}. The key is stored encrypted "
            "for your Windows account and is never saved in project files. Leave the field empty "
            "to use OpenStreetMap.").format(
                authorLink=self.linkHtml(basemap_key.AUTHOR_CONTACT_URL),
                cartoLink=self.linkHtml(basemap_key.CARTO_KEY_SIGNUP_URL)))
        self.apiKeyHelp.setWordWrap(True)
        self.apiKeyHelp.setTextFormat(Qt.TextFormat.RichText)
        self.apiKeyHelp.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        self.apiKeyHelp.setOpenExternalLinks(True)
        formLayout.addRow(self.apiKeyHelp)

        self.comboDrawMode.currentTextChanged.connect(self.updateSpeedProfileVisibility)
        self.updateSpeedProfileVisibility()

        layout.addLayout(formLayout)
        label = QLabel(lan["EPSGinfo"])
        layout.addWidget(label)

        self.footer = WindowFooter(self, lan, lan.get("mainMapSettings", "Apply map settings"), self.accept)
        layout.addWidget(self.footer)
        
    def updateSpeedProfileVisibility(self):
        isSpeedMode = self.comboDrawMode.currentData() == "speed"
        self.labelSpeedProfile.setVisible(isSpeedMode)
        self.comboSpeedProfile.setVisible(isSpeedMode)

    # Clickable link showing the address without its scheme
    def linkHtml(self, url):
        caption = url.split("://", 1)[-1].rstrip("/")
        return f'<a href="{url}">{caption}</a>'

    # Whatever the user typed into the optional key field, stripped
    def getBasemapApiKey(self):
        return self.apiKeyInput.text().strip()

    def getMapSettings(self):
        epsg = self.inputEPSG.text().strip().upper()

        if not epsg.startswith("EPSG:"):
            epsg = f"EPSG:{epsg}"
            
        return epsg, self.comboMap.currentData(), self.comboDrawMode.currentData(), self.comboSpeedProfile.currentData()


# Width of a field for one number in the limits window
LIMIT_FIELD_WIDTH_PX = 160

NO_BREAK_SPACE = "\u00a0"


class GeometrySettingsDialog(QDialog):
    def __init__(self, settingsData, lan, parent=None):
        super().__init__(parent)
        self.settingsData = settingsData
        self.lan = lan

        self.setWindowTitle(lan["geometrySettings"])
        self.setMinimumSize(600, 400)
        self.resize(1180, 560)

        # One limit at a time, chosen in the list on the left
        outerLayout = QVBoxLayout(self)
        self.pageList = PageList()
        outerLayout.addWidget(self.pageList, 1)

        layout, self.fieldsItem = self.pageList.addPage(lan.get("limitsCalculation", "Calculation"),
                                          lan.get("limitsCalculationNote", "cant, trial speed, steps"))
        formLayout = QFormLayout()
        formLayout.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapAllRows)
        currentMaxD = self.settingsData.get("maxD", 150.0)
        if isinstance(currentMaxD, list):
            currentMaxD = currentMaxD[0]
            
        self.inputMaxD = QLineEdit(number_format.inputText(currentMaxD))
        formLayout.addRow(QLabel(lan.get("max_cant", "Maximum cant D max [mm]:")), self.inputMaxD)
        
        currentVInit = self.settingsData.get("vInit", [120.0])
        if isinstance(currentVInit, list): currentVInit = currentVInit[0]
        self.inputVInit = QLineEdit(number_format.inputText(currentVInit))
        formLayout.addRow(QLabel(lan.get("vInitLabel", "Initial Speed v_init [km/h]:")), self.inputVInit)

        currentIterStep = self.settingsData.get("iterationStep", 5.0)
        self.inputIterStep = QLineEdit(number_format.inputText(currentIterStep))
        formLayout.addRow(QLabel(lan.get("iterationStepLabel", "Iteration speed reduction step [km/h]:")), self.inputIterStep)

        currentMaxIter = self.settingsData.get("maxIterations", 50)
        self.inputMaxIter = QLineEdit(number_format.inputText(currentMaxIter))
        formLayout.addRow(QLabel(lan.get("maxIterationsLabel", "Maximum number of iterations [-]:")), self.inputMaxIter)

        for field in (self.inputMaxD, self.inputVInit, self.inputIterStep, self.inputMaxIter):
            field.setMaximumWidth(LIMIT_FIELD_WIDTH_PX)
            field.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addLayout(formLayout)
        layout.addStretch(1)

        self.pageList.names.addGroup(lan.get("limitsBySpeed", "Limits by speed"))
        self.limitItems = {}
        
        # Table for editing settings and thresholds for cant deficiency
        self.tableI = QTableWidget(0, 5)
        self.tableI.setHorizontalHeaderLabels([
            lan["Vbottom"],
            lan["Vtop"],
            lan["I_std"],
            lan["I_lim"],
            lan["I_max"]
        ])

        headerI = self.tableI.horizontalHeader()
        headerI.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.addLimitPage(self.tableI, lan["cant_def"])

        # Default values for I according to the Czech standard
        defaultCZI = self.settingsData.get("I", default_values.defVal["I"])

        self.populateTable(self.tableI, defaultCZI)

        # Table for editing settings and thresholds for abrupt change of cant deficiency
        self.tableDI = QTableWidget(0, 5)
        self.tableDI.setHorizontalHeaderLabels([
            lan["Vbottom"],
            lan["Vtop"],
            lan["dI_std"],
            lan["dI_lim"],
            lan["dI_max"]
        ])

        headerDI = self.tableDI.horizontalHeader()
        headerDI.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.addLimitPage(self.tableDI, lan["abrupt_cant_def"])

        # Default values for dI according to the Czech standard
        defaultCZDI = self.settingsData.get("dI", default_values.defVal["dI"])

        self.populateTable(self.tableDI, defaultCZDI)

        # Table for editing settings and thresholds for cant ramp gradient
        self.tableNlin = QTableWidget(0, 8)
        self.tableNlin.setHorizontalHeaderLabels([
            lan["Vbottom"],
            lan["Vtop"],
            lan["n_n"],
            lan["n_n_abs"],
            lan["n_lim"],
            lan["n_lim_abs"],
            lan["n_min"],
            lan["n_min_abs"]
        ])

        headerNlin = self.tableNlin.horizontalHeader()
        headerNlin.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.addLimitPage(self.tableNlin, lan["nLin"])

        # Default values for nLin according to the Czech standard
        defaultCZnLin = self.settingsData.get("nLin", default_values.defVal["nLin"])

        self.populateTable(self.tableNlin, defaultCZnLin)

        # Table for editing settings and thresholds for cant deficiency gradient
        self.tableNIlin = QTableWidget(0, 5)
        self.tableNIlin.setHorizontalHeaderLabels([
            lan["Vbottom"],
            lan["Vtop"],
            lan["nI_n"],
            lan["nI_lim"],
            lan["nI_min"],
        ])

        headerNIlin = self.tableNIlin.horizontalHeader()
        headerNIlin.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.addLimitPage(self.tableNIlin, lan["nILin"])

        # Default values for nILin according to the Czech standard
        defaultCZnILin = self.settingsData.get("nILin", default_values.defVal["nILin"])

        self.populateTable(self.tableNIlin, defaultCZnILin)

        self.pageList.names.setCurrentItem(self.limitItems[self.tableI])

        self.btnImportGeometry = QPushButton(lan["importCSV"])
        self.btnImportGeometry.clicked.connect(self.importGeometryCSV)
        self.btnExportGeometry = QPushButton(lan["exportCSV"])
        self.btnExportGeometry.clicked.connect(self.exportGeometryCSV)
        self.footer = WindowFooter(self, lan, lan.get("mainLimits", "Apply limits"), self.onAccept,
                                   others=(self.btnImportGeometry, self.btnExportGeometry))
        outerLayout.addWidget(self.footer)

        self.inputCheck = InputCheck(self, lan, outerLayout, self.footer)
        showFields = lambda: self.pageList.names.setCurrentItem(self.fieldsItem)
        for field, languageKey, minimum in ((self.inputMaxD, "max_cant", 0), (self.inputVInit, "vInitLabel", 0),
                                            (self.inputIterStep, "iterationStepLabel", 0.1),
                                            (self.inputMaxIter, "maxIterationsLabel", 1)):
            self.inputCheck.addField(field, lan.get(languageKey, languageKey), minimum,
                                     isWhole=field is self.inputMaxIter, show=showFields)
        for table, item in self.limitItems.items():
            self.inputCheck.addTable(table, item.text().replace("\n", " "), range(table.columnCount()),
                                     show=lambda item=item: self.pageList.names.setCurrentItem(item))

    # A value that is not a number keeps the window open, before it was replaced without a word
    def onAccept(self):
        if self.inputCheck.confirm():
            self.accept()

    # One table of limits on its own page, the unit stays in the headings of its columns
    def addLimitPage(self, tableWidget, caption):
        # The symbol at the end stays on one line with the word before it
        name = NO_BREAK_SPACE.join(caption.split(" [")[0].rsplit(" ", 1))
        layout, self.limitItems[tableWidget] = self.pageList.addPage(
            name, explanation=self.lan.get(
                "limitsColumnHint", "The design uses the column of the chosen design approach."))
        layout.addWidget(tableWidget)
        layout.addStretch(1)

    def populateTable(self, tableWidget, data):
        tableWidget.setRowCount(len(data))
        for row, rowData in enumerate(data):
            for col, value in enumerate(rowData):
                tableWidget.setItem(row, col, numberItem(number_format.inputText(value)))
        fitHeadings(tableWidget, range(tableWidget.columnCount()))
        showAllRows(tableWidget)
        self.pageList.names.setNote(
            self.limitItems[tableWidget],
            self.lan.get("limitsBands", "speed bands: {count}").format(count=len(data)))

    def importGeometryCSV(self):
        filepath, _ = QFileDialog.getOpenFileName(self, self.lan.get("openFileTitle", "Open file"), "",
                                                  self.lan.get("csvFileFilter", "CSV files (*.csv)"))
        
        # If cancelled, do nothing
        if not filepath:
            return
        
        # Read file content 
        fileContent = readfile.ReadFile().Read(filepath)
        
        if not fileContent or fileContent.startswith("Error"):
            if messages.tellUnreadableFile(self, self.lan, filepath, fileContent or ""):
                self.importGeometryCSV()
            return
        
        try:
            # Reads CSV file content
            reader = csv.reader(io.StringIO(fileContent), delimiter=',')
            # Skips header
            next(reader, None)

            iData = []
            diData = []
            nlinData = []
            nilinData = []

            for row in reader:
                if not row:
                    continue
                section = row[0]
                if section == "I" and len(row) >= 6:
                    iData.append(row[1:6])
                elif section == "DI" and len(row) >= 6:
                    diData.append(row[1:6])
                elif section == "nLin" and len(row) >= 9:
                    nlinData.append(row[1:9])
                elif section == "nILin" and len(row) >= 6:
                    nilinData.append(row[1:6])

            if iData: self.populateTable(self.tableI, iData)
            if diData: self.populateTable(self.tableDI, diData)
            if nlinData: self.populateTable(self.tableNlin, nlinData)
            if nilinData: self.populateTable(self.tableNIlin, nilinData)

            if not (iData or diData or nlinData or nilinData):
                raise ValueError("no row starts with I, DI, nLin or nILin")
        except Exception as e:
            if messages.tellUnreadableFile(self, self.lan, filepath, e):
                self.importGeometryCSV()
            return
        
    def exportGeometryCSV(self):
        filepath, _ = QFileDialog.getSaveFileName(self, self.lan.get("saveFileTitle", "Save file"), "",
                                                  self.lan.get("csvFileFilter", "CSV files (*.csv)"))
        
        # If cancelled, do nothing
        if not filepath:
            return
        
        try:
            with open(filepath, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                headers = ["Section", "Col1", "Col2", "Col3", "Col4", "Col5", "Col6", "Col7", "Col8"]
                writer.writerow(headers)

                for row in range(self.tableI.rowCount()):
                    rowData = ["I"] + [number_format.fileText(self.tableI.item(row, col).text()) if self.tableI.item(row, col) else "" for col in range(self.tableI.columnCount())]
                    writer.writerow(rowData)

                for row in range(self.tableDI.rowCount()):
                    rowData = ["DI"] + [number_format.fileText(self.tableDI.item(row, col).text()) if self.tableDI.item(row, col) else "" for col in range(self.tableDI.columnCount())]
                    writer.writerow(rowData)

                for row in range(self.tableNlin.rowCount()):
                    rowData = ["nLin"] + [number_format.fileText(self.tableNlin.item(row, col).text()) if self.tableNlin.item(row, col) else "" for col in range(self.tableNlin.columnCount())]
                    writer.writerow(rowData)

                for row in range(self.tableNIlin.rowCount()):
                    rowData = ["nILin"] + [number_format.fileText(self.tableNIlin.item(row, col).text()) if self.tableNIlin.item(row, col) else "" for col in range(self.tableNIlin.columnCount())]
                    writer.writerow(rowData)

        except Exception as e:
            if messages.tellUnwritableFile(self, self.lan, filepath, e):
                self.exportGeometryCSV()
        
    def getSettings(self):
        settingsData = {
            "I": [],
            "dI": [],
            "nLin": [],
            "nILin": [],
        }

        try:
            settingsData["maxD"] = number_format.parseInput(self.inputMaxD.text())
        except ValueError:
            settingsData["maxD"] = 150.0
            
        try:
            settingsData["vInit"] = [number_format.parseInput(self.inputVInit.text())]
        except ValueError:
            settingsData["vInit"] = [120.0]

        try:
            settingsData["iterationStep"] = max(0.1, number_format.parseInput(self.inputIterStep.text()))
        except ValueError:
            settingsData["iterationStep"] = 5.0

        try:
            settingsData["maxIterations"] = max(1, int(self.inputMaxIter.text()))
        except ValueError:
            settingsData["maxIterations"] = 50

        # Table I
        for row in range(self.tableI.rowCount()):
            try:
                settingsData["I"].append([
                    number_format.parseInput(self.tableI.item(row, 0).text()),
                    number_format.parseInput(self.tableI.item(row, 1).text()),
                    number_format.parseInput(self.tableI.item(row, 2).text()),
                    number_format.parseInput(self.tableI.item(row, 3).text()),
                    number_format.parseInput(self.tableI.item(row, 4).text())
                ])

            except(ValueError, AttributeError):
                continue
        
        # Table dI
        for row in range(self.tableDI.rowCount()):
            try:
                settingsData["dI"].append([
                    number_format.parseInput(self.tableDI.item(row, 0).text()),
                    number_format.parseInput(self.tableDI.item(row, 1).text()),
                    number_format.parseInput(self.tableDI.item(row, 2).text()),
                    number_format.parseInput(self.tableDI.item(row, 3).text()),
                    number_format.parseInput(self.tableDI.item(row, 4).text())
                ])

            except(ValueError, AttributeError):
                continue

        # Table nLin
        for row in range(self.tableNlin.rowCount()):
            try:
                settingsData["nLin"].append([
                    number_format.parseInput(self.tableNlin.item(row, 0).text()),
                    number_format.parseInput(self.tableNlin.item(row, 1).text()),
                    number_format.parseInput(self.tableNlin.item(row, 2).text()),
                    number_format.parseInput(self.tableNlin.item(row, 3).text()),
                    number_format.parseInput(self.tableNlin.item(row, 4).text()),
                    number_format.parseInput(self.tableNlin.item(row, 5).text()),
                    number_format.parseInput(self.tableNlin.item(row, 6).text()),
                    number_format.parseInput(self.tableNlin.item(row, 7).text())
                ])

            except(ValueError, AttributeError):
                continue
        
        # Table nILin
        for row in range(self.tableNIlin.rowCount()):
            try:
                settingsData["nILin"].append([
                    number_format.parseInput(self.tableNIlin.item(row, 0).text()),
                    number_format.parseInput(self.tableNIlin.item(row, 1).text()),
                    number_format.parseInput(self.tableNIlin.item(row, 2).text()),
                    number_format.parseInput(self.tableNIlin.item(row, 3).text()),
                    number_format.parseInput(self.tableNIlin.item(row, 4).text()),
                ])

            except(ValueError, AttributeError):
                continue

        return settingsData
    
class DesignApproachDialog(QDialog):
    def __init__(self, settingsData, lan, parent=None):
        super().__init__(parent)
        self.lan = lan
        self.settingsData = settingsData
        
        self.setWindowTitle(lan["designApproach"])

        layout = QVBoxLayout(self)
        labelLimit = QLabel(lan["designApproachLimitDescription"])
        layout.addWidget(labelLimit)

        formLayout = QFormLayout()

        self.designApproach = self.settingsData.get("designApproach", {})
        if isinstance(self.designApproach, str):
            self.designApproach = {
                "I": self.designApproach,
                "dI": self.designApproach,
                "nLin": self.designApproach,
                "nILin": self.designApproach
            }

        self.comboboxes = {}
        parameters = [
            ("I", lan.get("cant_def", "cant deficiency I [mm]")),
            ("dI", lan.get("abrupt_cant_def", "abrupt change of cant deficiency deltaI [mm]")),
            ("nLin", lan.get("nLin", "cant ramp gradient n [-]")),
            ("nILin", lan.get("nILin", "Coefficient of cant deficiency change nI [-]"))
        ]

        for paramKey, paramLabel in parameters:
            cb = QComboBox(self)
            cb.addItems([lan["standard"], lan["limit"], lan["minmax"]])
            
            currentVal = self.designApproach.get(paramKey, "standard")
            if currentVal == "standard":
                cb.setCurrentText(lan["standard"])
            elif currentVal == "limit":
                cb.setCurrentText(lan["limit"])
            elif currentVal == "minmax":
                cb.setCurrentText(lan["minmax"])
                
            self.comboboxes[paramKey] = cb
            formLayout.addRow(QLabel(paramLabel), cb)
            
        layout.addLayout(formLayout)

        # Extra empirical/geometric options layered on top of the standard approach columns
        self.checkDisableGeometryMaxD = QCheckBox(lan.get("designApproachDisableRadiusCant", "Disable empirical cant radius limit D <= (R-50)/1.5"))
        self.checkDisableGeometryMaxD.setChecked(bool(self.settingsData.get("disableGeometryMaxD", False)))
        layout.addWidget(self.checkDisableGeometryMaxD)

        self.checkBalanceInflectionCants = QCheckBox(lan.get("designApproachBalanceInflections", "Balance cant at inflection points (L1/L2 = D1/D2)"))
        self.checkBalanceInflectionCants.setChecked(bool(self.settingsData.get("balanceInflectionCants", False)))
        layout.addWidget(self.checkBalanceInflectionCants)

        self.footer = WindowFooter(self, lan, lan.get("mainApproach", "Apply values"), self.accept, isEnterMain=True)
        layout.addWidget(self.footer)

    def getDesignApproach(self):
        result = {}
        for paramKey, cb in self.comboboxes.items():
            selected = cb.currentText()
            if selected == self.lan["standard"]:
                result[paramKey] = "standard"
            elif selected == self.lan["limit"]:
                result[paramKey] = "limit"
            elif selected == self.lan["minmax"]:
                result[paramKey] = "minmax"
            else:
                result[paramKey] = "standard"
        return result

    def isGeometryMaxDDisabled(self):
        return self.checkDisableGeometryMaxD.isChecked()

    def isInflectionBalancingEnabled(self):
        return self.checkBalanceInflectionCants.isChecked()

class AlignmentOptimizationDialog(QDialog):
    def __init__(self, settingsData, lan, parent=None):
        super().__init__(parent)
        self.lan = lan or {}
        self.settingsData = settingsData
        config = settingsData.get("alignmentOptimization", {}) if isinstance(settingsData, dict) else {}

        self.setWindowTitle(self.lan.get("alignmentOptimization", "Alignment Optimization"))
        self.resize(880, 340)

        layout = QVBoxLayout(self)
        formLayout = QFormLayout()

        self.dMaxInput = QLineEdit(number_format.inputText(config.get("dMaxM", 0.5)))
        formLayout.addRow(QLabel(self.lan.get("optDMaxLabel", "Maximum lateral shift d_max [m]:")), self.dMaxInput)

        self.lMinInput = QLineEdit(number_format.inputText(config.get("lMinM", 25.0)))
        formLayout.addRow(QLabel(self.lan.get("optLMinLabel", "Minimum element length L_min [m]:")), self.lMinInput)

        self.lkMaxInput = QLineEdit(number_format.inputText(config.get("lkMaxM", geometry_engine.DEFAULT_LK_MAX_M)))
        formLayout.addRow(QLabel(self.lan.get("optLkMaxLabel", "Maximum transition length L_k,max [m]:")), self.lkMaxInput)

        # The radius ceiling is optional, so the value only becomes editable once it is switched on
        self.rMaxEnableCheck = QCheckBox(self.lan.get("optRMaxEnable", "Limit the maximum curve radius"))
        self.rMaxEnableCheck.setChecked(bool(config.get("isRMaxEnabled", False)))
        self.rMaxInput = number_format.DecimalSpinBox()
        self.rMaxInput.setRange(R_MAX_MINIMUM_M, R_MAX_MAXIMUM_M)
        self.rMaxInput.setDecimals(0)
        self.rMaxInput.setSingleStep(100.0)
        self.rMaxInput.setSuffix(" " + self.lan.get("unitM", "m"))
        self.rMaxInput.setValue(float(config.get("rMaxM", geometry_engine.DEFAULT_R_MAX_M)))
        self.rMaxInput.setEnabled(self.rMaxEnableCheck.isChecked())
        self.rMaxEnableCheck.toggled.connect(self.rMaxInput.setEnabled)
        formLayout.addRow(self.rMaxEnableCheck, self.rMaxInput)

        layout.addLayout(formLayout)
        layout.addWidget(QLabel(self.lan.get("optPatternsLabel", "Pattern optimization modes")))

        patternFormLayout = QFormLayout()
        # An L-C-L group carries no transitions, so only the arc shift is offered for it
        self.comboModeLcl = QComboBox(self)
        self.comboModeLcl.addItem(self.lan.get("optModeNone", "Do not optimize"), geometry_engine.OPTIMIZATION_MODE_NONE)
        self.comboModeLcl.addItem(self.lan.get("optModeShiftArc", "3 - Enlarge radius only (C)"), geometry_engine.OPTIMIZATION_MODE_SHIFT_ARC)
        self.comboModeLcl.setToolTip(self.lan.get("optPatternLclTip",
                                                  "Line-Curve-Line has no transition curves, so only the radius can be enlarged"))
        self.setComboCurrentData(self.comboModeLcl, config.get("modeLcl", geometry_engine.OPTIMIZATION_MODE_NONE))
        patternFormLayout.addRow(QLabel(self.lan.get("optPatternLcl", "Line-Curve-Line")), self.comboModeLcl)

        self.comboModeLscsl = QComboBox(self)
        self.comboModeLscsl.addItem(self.lan.get("optModeNone", "Do not optimize"), geometry_engine.OPTIMIZATION_MODE_NONE)
        self.comboModeLscsl.addItem(self.lan.get("optModeShiftAndExtend", "1 - Shift arc and extend transitions (C+S)"), geometry_engine.OPTIMIZATION_MODE_SHIFT_AND_EXTEND)
        self.comboModeLscsl.addItem(self.lan.get("optModeExtendSpirals", "2 - Extend transitions only (S)"), geometry_engine.OPTIMIZATION_MODE_EXTEND_SPIRALS)
        self.comboModeLscsl.addItem(self.lan.get("optModeShiftArc", "3 - Enlarge radius only (C)"), geometry_engine.OPTIMIZATION_MODE_SHIFT_ARC)
        self.comboModeLscsl.addItem(self.lan.get("optModeInvertedShift", "4 - Inverted shift (C+S)"), geometry_engine.OPTIMIZATION_MODE_INVERTED_SHIFT)
        self.comboModeLscsl.addItem(self.lan.get("optModeRatioAllocation", "5 - Configured slew allocation ratio (C / S)"), geometry_engine.OPTIMIZATION_MODE_RATIO_ALLOCATION)
        self.setComboCurrentData(self.comboModeLscsl, config.get("modeLscsl", geometry_engine.OPTIMIZATION_MODE_NONE))
        patternFormLayout.addRow(QLabel(self.lan.get("optPatternLscsl", "Line-Spiral-Curve-Spiral-Line")), self.comboModeLscsl)

        # The names of the modes are long, a narrow window shortens the closed list only
        for combo in (self.comboModeLcl, self.comboModeLscsl):
            combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            combo.setMinimumContentsLength(18)
            combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        layout.addLayout(patternFormLayout)
        self.buildRatioControls(layout, config)
        self.comboModeLscsl.currentIndexChanged.connect(self.updateRatioVisibility)
        self.updateRatioVisibility()

        # Leaving phase 2 without an optimization is an explicit choice, not just a cancel
        self.isRevertRequested = False
        self.revertButton = WindowButton(self.lan.get("optRevertToBaseline", "Revert to Baseline"))
        self.revertButton.clicked.connect(self.onRevertRequested)
        self.footer = WindowFooter(self, self.lan, self.lan.get("optRun", "Optimize"), self.onAccept,
                                   others=(self.revertButton,))
        layout.addWidget(self.footer)

    # Slider and the two paired spin boxes splitting the envelope, only meaningful for mode 5
    def buildRatioControls(self, layout, config):
        ratioC = int(config.get("ratioCPercent", geometry_engine.DEFAULT_RATIO_C_PERCENT))
        ratioC = min(100, max(0, ratioC))

        self.ratioHeading = QLabel(self.lan.get("optRatioLabel", "Slew allocation ratio"))
        self.ratioHeading.setToolTip(self.lan.get(
            "optRatioTip",
            "Share of the lateral slew envelope offered to the arc radius and to the transition curves"))
        layout.addWidget(self.ratioHeading)

        self.ratioSlider = QSlider(Qt.Orientation.Horizontal)
        self.ratioSlider.setRange(0, 100)
        self.ratioSlider.setValue(ratioC)
        layout.addWidget(self.ratioSlider)

        self.ratioFormLayout = QFormLayout()
        self.ratioCLabel = QLabel(self.lan.get("optRatioC", "Radius allocation C [%]:"))
        self.ratioCInput = QSpinBox()
        self.ratioCInput.setRange(0, 100)
        self.ratioCInput.setValue(ratioC)
        self.ratioFormLayout.addRow(self.ratioCLabel, self.ratioCInput)

        self.ratioSLabel = QLabel(self.lan.get("optRatioS", "Transition allocation S [%]:"))
        self.ratioSInput = QSpinBox()
        self.ratioSInput.setRange(0, 100)
        self.ratioSInput.setValue(100 - ratioC)
        self.ratioFormLayout.addRow(self.ratioSLabel, self.ratioSInput)
        layout.addLayout(self.ratioFormLayout)

        self.ratioSlider.valueChanged.connect(self.onRatioCChanged)
        self.ratioCInput.valueChanged.connect(self.onRatioCChanged)
        self.ratioSInput.valueChanged.connect(self.onRatioSChanged)

    # Every ratio control shows one number, so each edit rewrites the other two without echoing back
    def applyRatioC(self, ratioC):
        ratioC = min(100, max(0, int(ratioC)))
        for widget, value in ((self.ratioSlider, ratioC), (self.ratioCInput, ratioC),
                              (self.ratioSInput, 100 - ratioC)):
            widget.blockSignals(True)
            widget.setValue(value)
            widget.blockSignals(False)

    def onRatioCChanged(self, ratioC):
        self.applyRatioC(ratioC)

    def onRatioSChanged(self, ratioS):
        self.applyRatioC(100 - int(ratioS))

    # The ratio only means something while mode 5 is chosen, so it is hidden the rest of the time
    def updateRatioVisibility(self):
        isRatioMode = self.comboModeLscsl.currentData() == geometry_engine.OPTIMIZATION_MODE_RATIO_ALLOCATION
        for widget in (self.ratioHeading, self.ratioSlider, self.ratioCLabel, self.ratioCInput,
                       self.ratioSLabel, self.ratioSInput):
            widget.setVisible(isRatioMode)

    # currentData()-based selection helper, mirrors the addItem(text,dataKey) convention used elsewhere
    def setComboCurrentData(self, combo, dataValue):
        index = combo.findData(dataValue)
        combo.setCurrentIndex(index if index >= 0 else 0)

    def validate(self):
        problems = []
        try:
            dMax = number_format.parseInput(self.dMaxInput.text())
            if not (0.05 <= dMax <= 1.50):
                problems.append("optErrorDMaxRange")
        except ValueError:
            problems.append("optErrorDMaxRange")
        lMin = None
        try:
            lMin = number_format.parseInput(self.lMinInput.text())
            if lMin <= 0:
                problems.append("optErrorLMinRange")
        except ValueError:
            problems.append("optErrorLMinRange")
        try:
            lkMax = number_format.parseInput(self.lkMaxInput.text())
            if lkMax <= 0 or (lMin is not None and lkMax < lMin):
                problems.append("optErrorLkMaxRange")
        except ValueError:
            problems.append("optErrorLkMaxRange")
        # A ceiling below the radius that is already there would make every group infeasible
        if self.rMaxEnableCheck.isChecked() and not (R_MAX_MINIMUM_M <= self.rMaxInput.value() <= R_MAX_MAXIMUM_M):
            problems.append("optErrorRMaxRange")
        if self.comboModeLcl.currentData() == geometry_engine.OPTIMIZATION_MODE_NONE and \
           self.comboModeLscsl.currentData() == geometry_engine.OPTIMIZATION_MODE_NONE:
            problems.append("optErrorNoPatterns")
        return problems

    # Closes the dialog asking the caller to drop the optimization instead of running a new one
    def onRevertRequested(self):
        self.isRevertRequested = True
        self.accept()

    def onAccept(self):
        problems = self.validate()
        if problems:
            messages.tellFailure(self, self.lan, self.lan.get("valuesNotUsable", "These values cannot be used"),
                                 "\n".join(self.lan.get(code, code) for code in problems))
            return
        self.accept()

    def getOptimizationConfig(self):
        return {
            "dMaxM": number_format.parseInput(self.dMaxInput.text()),
            "lMinM": number_format.parseInput(self.lMinInput.text()),
            "lkMaxM": number_format.parseInput(self.lkMaxInput.text()),
            "isRMaxEnabled": self.rMaxEnableCheck.isChecked(),
            "rMaxM": float(self.rMaxInput.value()),
            "ratioCPercent": int(self.ratioCInput.value()),
            "modeLcl": self.comboModeLcl.currentData(),
            "modeLscsl": self.comboModeLscsl.currentData(),
        }


# Table columns of the stops dialog
STOPS_COL_NAME = 0
STOPS_COL_KM = 1
STOPS_COL_DWELL = 2
STOPS_COL_MUNICIPALITY = 3
STOPS_COL_POPULATION = 4
STOPS_COL_FIRST_PATTERN = 5

# Item data role carrying the stable stop id and the manual override flag of an Sp or Ex cell
STOP_ID_ROLE = Qt.ItemDataRole.UserRole
MANUAL_FLAG_ROLE = Qt.ItemDataRole.UserRole + 1


# Number as the shortest text that reads back as exactly the same float, so an untouched cell never drifts
def exactNumberText(value):
    return number_format.inputText(stops_model.formatCsvNumber(value))


class StopsSettingsDialog(QDialog):
    def __init__(self, settingsData, lan, parent=None):
        super().__init__(parent)
        self.settingsData = settingsData
        self.lan = lan
        self.isPopulating = False

        self.setWindowTitle(lan.get("stopsSettings", "Stops Settings"))
        self.setMinimumSize(900, 520)

        layout = QVBoxLayout(self)

        formLayout = QFormLayout()
        self.inputDwellTime = QLineEdit(number_format.inputText(self.settingsData.get("defaultDwellTime", 30.0)))
        formLayout.addRow(QLabel(lan.get("defaultDwellTime", "Default Dwell Time [s]:")), self.inputDwellTime)

        self.comboActivePattern = QComboBox()
        for patternKey in stops_model.PATTERN_KEYS:
            self.comboActivePattern.addItem(self.patternCaption(patternKey), patternKey)
        self.comboActivePattern.setCurrentIndex(max(0, self.comboActivePattern.findData(
            stops_model.normalizePatternKey(self.settingsData.get("activeStopPattern")))))
        self.comboActivePattern.setToolTip(lan.get(
            "activeStopPatternTip", "Pattern used by the simulation, the map and the statistics"))
        formLayout.addRow(QLabel(lan.get("activeStopPattern", "Active stopping pattern:")),
                          self.comboActivePattern)

        thresholdLayout = QHBoxLayout()
        self.spinSpThreshold = QSpinBox()
        self.spinSpThreshold.setRange(0, 10000000)
        self.spinSpThreshold.setSingleStep(100)
        self.spinSpThreshold.setValue(int(self.settingsData.get(
            "spPopulationThreshold", stops_model.DEFAULT_SP_POPULATION_THRESHOLD)))
        self.spinSpThreshold.setToolTip(lan.get(
            "spThresholdTip", "Population from which a stop joins the Sp pattern, applied live to every row without a manual Sp tick"))
        self.checkSpThresholdAuto = QCheckBox(lan.get("spThresholdAuto", "Automatic"))
        self.checkSpThresholdAuto.setToolTip(lan.get(
            "spThresholdAutoTip",
            "Stops in the Sp pattern are the line endpoints and every stop at or above the population threshold"))
        self.checkSpThresholdAuto.setChecked(bool(self.settingsData.get("isSpThresholdAuto", True)))
        self.spinSpThreshold.setEnabled(self.checkSpThresholdAuto.isChecked())
        thresholdLayout.addWidget(self.spinSpThreshold)
        thresholdLayout.addWidget(self.checkSpThresholdAuto)
        self.btnResetOverrides = QPushButton(lan.get("spResetOverrides", "Reset overrides"))
        self.btnResetOverrides.setToolTip(lan.get(
            "spResetOverridesTip", "Clear every manual Sp and Ex tick and apply the automatic rules again"))
        self.btnResetOverrides.setEnabled(self.checkSpThresholdAuto.isChecked())
        thresholdLayout.addWidget(self.btnResetOverrides)
        thresholdLayout.addStretch(1)
        formLayout.addRow(QLabel(lan.get("spPopulationThreshold", "Sp population threshold:")),
                          thresholdLayout)

        self.labelCounters = QLabel()
        formLayout.addRow(QLabel(lan.get("stopsPerPattern", "Stops per pattern:")), self.labelCounters)
        layout.addLayout(formLayout)

        self.tableStops = QTableWidget(0, STOPS_COL_FIRST_PATTERN + len(stops_model.PATTERN_KEYS))
        headerLabels = [
            lan.get("stopName", "Stop Name"),
            lan.get("stopStationingColumn", "Stationing [km]"),
            lan.get("dwellTimeTable", "Dwell Time [s]"),
            lan.get("stopMunicipality", "Municipality"),
            lan.get("stopPopulation", "Population"),
        ]
        headerLabels += [lan.get(f"stopColumn{patternKey}", patternKey)
                         for patternKey in stops_model.PATTERN_KEYS]
        self.tableStops.setHorizontalHeaderLabels(headerLabels)
        headerStops = self.tableStops.horizontalHeader()
        headerStops.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        headerStops.setSectionResizeMode(STOPS_COL_NAME, QHeaderView.ResizeMode.ResizeToContents)
        headerStops.setSectionResizeMode(STOPS_COL_MUNICIPALITY, QHeaderView.ResizeMode.Stretch)
        for column in (STOPS_COL_KM, STOPS_COL_DWELL, STOPS_COL_POPULATION):
            headerStops.setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        for column in range(STOPS_COL_FIRST_PATTERN, self.tableStops.columnCount()):
            headerStops.setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        for column in (STOPS_COL_KM, STOPS_COL_DWELL, STOPS_COL_POPULATION):
            self.tableStops.horizontalHeaderItem(column).setTextAlignment(
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(self.tableStops)
        self.refreshPatternHeaders()

        self.populateRecords(self.initialRecords())

        self.btnAddStop = QPushButton(lan.get("addRow", "Add Row"))
        self.btnAddStop.clicked.connect(self.addStopRow)

        self.btnRemoveStop = QPushButton(lan.get("removeRow", "Remove Row"))
        self.btnRemoveStop.clicked.connect(self.removeStopRow)

        self.btnImportStops = QPushButton(lan["importCSV"])
        self.btnImportStops.clicked.connect(self.importCSV)

        self.btnExportStops = QPushButton(lan["exportCSV"])
        self.btnExportStops.clicked.connect(self.exportCSV)

        layout.addLayout(buttonRow(self.btnAddStop, self.btnRemoveStop, self.btnImportStops, self.btnExportStops))

        self.footer = WindowFooter(self, lan, lan.get("mainStops", "Apply stops"), self.onAccept)
        layout.addWidget(self.footer)
        self.inputCheck = InputCheck(self, lan, layout, self.footer)
        self.inputCheck.addField(self.inputDwellTime, lan.get("defaultDwellTime", "Default Dwell Time [s]:"), 0,
                                 parse=stops_model.parseNumber)
        # A row without a name and a chainage is an empty one
        self.inputCheck.addTable(self.tableStops, lan.get("stepStops", "Stops"),
                                 (STOPS_COL_KM, STOPS_COL_DWELL), (STOPS_COL_NAME, STOPS_COL_KM), (STOPS_COL_DWELL,),
                                 parse=stops_model.parseNumber)

        self.tableStops.itemChanged.connect(self.onItemChanged)
        self.spinSpThreshold.valueChanged.connect(self.onSpRuleChanged)
        self.checkSpThresholdAuto.toggled.connect(self.onSpAutoToggled)
        self.btnResetOverrides.clicked.connect(self.onResetOverrides)
        self.comboActivePattern.currentIndexChanged.connect(self.refreshPatternHeaders)
        self.updateCounters()

    # Caption of one pattern in the active pattern combo
    def patternCaption(self, patternKey):
        defaultCaptions = {"Os": "Os (local)", "Sp": "Sp (semi-fast)", "Ex": "Ex (express)"}
        return self.lan.get(f"stopPattern{patternKey}", defaultCaptions[patternKey])

    # Full pattern names as header tooltips, and the header of the active pattern in bold
    def refreshPatternHeaders(self, index=None):
        activeKey = self.comboActivePattern.currentData()
        for offset, patternKey in enumerate(stops_model.PATTERN_KEYS):
            headerItem = self.tableStops.horizontalHeaderItem(STOPS_COL_FIRST_PATTERN + offset)
            if headerItem is None:
                continue
            isActive = patternKey == activeKey
            tipText = self.patternCaption(patternKey)
            if isActive:
                tipText += " – " + self.lan.get("stopPatternActiveMark", "active pattern")
            headerItem.setToolTip(tipText)
            headerFont = headerItem.font()
            headerFont.setBold(isActive)
            headerFont.setUnderline(isActive)
            headerItem.setFont(headerFont)

    # Stored stop records, a project that only holds the legacy list is migrated on the fly
    def initialRecords(self):
        records = stops_model.normalizeStopRecords(self.settingsData.get("stopRecords"))
        if not records and self.settingsData.get("trainStops"):
            records = stops_model.recordsFromLegacyStops(
                self.settingsData["trainStops"], self.spinSpThreshold.value())
        return records

    # Fill the table from a record list without triggering the edit handlers
    def populateRecords(self, records):
        self.isPopulating = True
        self.tableStops.setRowCount(len(records))
        for row, record in enumerate(records):
            self.writeRow(row, record)
        self.isPopulating = False

    # Italic text and a tooltip mark a pattern cell the user decided by hand
    def styleManualCell(self, item, isManual):
        cellFont = item.font()
        cellFont.setItalic(bool(isManual))
        item.setFont(cellFont)
        item.setToolTip(self.lan.get("stopManualOverride", "Manual override") if isManual else "")

    # Write one record into one table row
    def writeRow(self, row, record):
        nameItem = QTableWidgetItem(record["stopName"])
        nameItem.setData(STOP_ID_ROLE, record["stopId"])
        self.tableStops.setItem(row, STOPS_COL_NAME, nameItem)
        self.tableStops.setItem(row, STOPS_COL_KM, numberItem(exactNumberText(record["stationingKm"])))
        self.tableStops.setItem(row, STOPS_COL_DWELL, numberItem(exactNumberText(record["dwellTimeS"])))
        self.tableStops.setItem(row, STOPS_COL_MUNICIPALITY, QTableWidgetItem(record["municipalityName"]))
        population = record["population"]
        self.tableStops.setItem(row, STOPS_COL_POPULATION,
                                numberItem("" if population is None else str(population)))
        for offset, patternKey in enumerate(stops_model.PATTERN_KEYS):
            flagItem = QTableWidgetItem()
            flagItem.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled)
            flagItem.setCheckState(Qt.CheckState.Checked if record[stops_model.patternFlagKey(patternKey)]
                                   else Qt.CheckState.Unchecked)
            if patternKey in ("Sp", "Ex"):
                isManual = bool(record[f"{stops_model.patternFlagKey(patternKey)}IsManual"])
                flagItem.setData(MANUAL_FLAG_ROLE, isManual)
                self.styleManualCell(flagItem, isManual)
            self.tableStops.setItem(row, STOPS_COL_FIRST_PATTERN + offset, flagItem)

    # Pattern cell of one row
    def patternItem(self, row, patternKey):
        return self.tableStops.item(row, STOPS_COL_FIRST_PATTERN + stops_model.PATTERN_KEYS.index(patternKey))

    # Text of one cell, empty when the item is missing
    def cellText(self, row, column):
        item = self.tableStops.item(row, column)
        return item.text().strip() if item is not None else ""

    # Checked state of one pattern cell
    def cellFlag(self, row, patternKey):
        item = self.patternItem(row, patternKey)
        return item is not None and item.checkState() == Qt.CheckState.Checked

    # Manual override flag of an Sp or Ex cell
    def cellIsManual(self, row, patternKey):
        item = self.patternItem(row, patternKey)
        return bool(item.data(MANUAL_FLAG_ROLE)) if item is not None else False

    # Current default dwell time, falling back to the engine default when the field is unreadable
    def defaultDwell(self):
        dwellS = stops_model.parseNumber(self.inputDwellTime.text())
        return stops_model.DEFAULT_DWELL_TIME_S if dwellS is None else dwellS

    # Every complete row of the table as a stop record, unreadable rows are skipped
    def readRecords(self):
        records = []
        for row in range(self.tableStops.rowCount()):
            stationingKm = stops_model.parseNumber(self.cellText(row, STOPS_COL_KM))
            if stationingKm is None:
                continue
            dwellS = stops_model.parseNumber(self.cellText(row, STOPS_COL_DWELL))
            nameItem = self.tableStops.item(row, STOPS_COL_NAME)
            records.append(stops_model.buildStopRecord(
                stopName=self.cellText(row, STOPS_COL_NAME),
                stationingKm=stationingKm,
                dwellTimeS=self.defaultDwell() if dwellS is None else dwellS,
                municipalityName=self.cellText(row, STOPS_COL_MUNICIPALITY),
                population=stops_model.parseInteger(self.cellText(row, STOPS_COL_POPULATION)),
                stopInOs=self.cellFlag(row, "Os"),
                stopInSp=self.cellFlag(row, "Sp"),
                stopInEx=self.cellFlag(row, "Ex"),
                stopInSpIsManual=self.cellIsManual(row, "Sp"),
                stopInExIsManual=self.cellIsManual(row, "Ex"),
                stopId=nameItem.data(STOP_ID_ROLE) if nameItem is not None else ""))
        return stops_model.assignStopIds(records)

    # Rewrite the automatic columns: Ex always follows the endpoints, Sp follows the population rule
    def applyAutomaticPatterns(self):
        records = self.readRecords()
        endpoints = stops_model.endpointIndices(records)
        isSpAuto = self.checkSpThresholdAuto.isChecked()
        threshold = self.spinSpThreshold.value()
        recordIndex = 0
        self.isPopulating = True
        for row in range(self.tableStops.rowCount()):
            if stops_model.parseNumber(self.cellText(row, STOPS_COL_KM)) is None:
                continue
            record = records[recordIndex]
            isEndpoint = recordIndex in endpoints
            if not record["stopInExIsManual"]:
                self.patternItem(row, "Ex").setCheckState(
                    Qt.CheckState.Checked if isEndpoint else Qt.CheckState.Unchecked)
            if isSpAuto and not record["stopInSpIsManual"]:
                flag = stops_model.automaticSpFlag(record, isEndpoint, threshold)
                self.patternItem(row, "Sp").setCheckState(
                    Qt.CheckState.Checked if flag else Qt.CheckState.Unchecked)
            recordIndex += 1
        self.isPopulating = False

    # Counters of the three patterns next to the table
    def updateCounters(self):
        counts = stops_model.patternStopCounts(self.readRecords())
        self.labelCounters.setText(" · ".join(f"{patternKey} {counts[patternKey]}"
                                                  for patternKey in stops_model.PATTERN_KEYS))

    # A cell changed: a manual Sp or Ex tick sets the override, a population or km edit re-evaluates the rules
    def onItemChanged(self, item):
        if self.isPopulating:
            return
        manualColumns = (STOPS_COL_FIRST_PATTERN + stops_model.PATTERN_KEYS.index("Sp"),
                         STOPS_COL_FIRST_PATTERN + stops_model.PATTERN_KEYS.index("Ex"))
        if item.column() in manualColumns:
            # Setting the data re-emits itemChanged, so the guard keeps one click to one pass
            self.isPopulating = True
            item.setData(MANUAL_FLAG_ROLE, True)
            self.styleManualCell(item, True)
            self.isPopulating = False
        elif item.column() in (STOPS_COL_KM, STOPS_COL_POPULATION):
            self.applyAutomaticPatterns()
        self.updateCounters()

    # The threshold changed, rows without a manual override follow it live
    def onSpRuleChanged(self, value=None):
        self.applyAutomaticPatterns()
        self.updateCounters()

    # The automatic rule was switched on or off
    def onSpAutoToggled(self, isChecked):
        self.spinSpThreshold.setEnabled(isChecked)
        self.btnResetOverrides.setEnabled(isChecked)
        self.onSpRuleChanged()

    # Clear every manual Sp and Ex tick and apply the automatic rules again
    def onResetOverrides(self):
        records = stops_model.resetSpOverrides(self.readRecords(), self.spinSpThreshold.value())
        self.populateRecords(records)
        self.updateCounters()

    def addStopRow(self):
        row = self.tableStops.rowCount()
        newRecord = stops_model.buildStopRecord(dwellTimeS=self.defaultDwell())
        newRecord["stopId"] = stops_model.nextStopId(self.readRecords())
        self.isPopulating = True
        self.tableStops.insertRow(row)
        self.writeRow(row, newRecord)
        self.tableStops.item(row, STOPS_COL_KM).setText("")
        self.isPopulating = False
        self.updateCounters()

    def removeStopRow(self):
        currentRow = self.tableStops.currentRow()
        if currentRow >= 0:
            self.tableStops.removeRow(currentRow)
            self.applyAutomaticPatterns()
            self.updateCounters()

    def importCSV(self):
        filepath, _ = QFileDialog.getOpenFileName(self, self.lan["importCSV"], "",
                                                  self.lan.get("csvFileFilter", "CSV Files (*.csv)"))
        if not filepath: return
        fileContent = readfile.ReadFile().Read(filepath)
        if not isinstance(fileContent, str) or fileContent.startswith("Error"):
            if messages.tellUnreadableFile(self, self.lan, filepath, fileContent or ""):
                self.importCSV()
            return
        try:
            parsed = stops_model.parseStopsCsv(fileContent, self.defaultDwell(), self.spinSpThreshold.value())
        except Exception as e:
            if messages.tellUnreadableFile(self, self.lan, filepath, e):
                self.importCSV()
            return
        if not parsed["records"]:
            if messages.tellUnreadableFile(self, self.lan, filepath, messageText=self.lan.get(
                    "fileNoStops", "The file holds no usable stop. Each row needs a name and a chainage.")):
                self.importCSV()
            return
        # Rows that match a stop already in the table keep its identifier
        stops_model.carryOverStopIds(parsed["records"], self.readRecords())
        self.populateRecords(parsed["records"])
        self.applyAutomaticPatterns()
        self.updateCounters()

    def exportCSV(self):
        filepath, _ = QFileDialog.getSaveFileName(self, self.lan["exportCSV"], "",
                                                  self.lan.get("csvFileFilter", "CSV Files (*.csv)"))
        if not filepath: return
        try:
            with open(filepath, "w", newline="", encoding="utf-8") as file:
                file.write(stops_model.serializeStopsCsv(self.readRecords()))
        except Exception as e:
            if messages.tellUnwritableFile(self, self.lan, filepath, e):
                self.exportCSV()

    # Names of the patterns that hold fewer than two stops, which cannot form a journey
    def underfilledPatterns(self):
        records = self.readRecords()
        if not records:
            return []
        counts = stops_model.patternStopCounts(records)
        return [patternKey for patternKey in stops_model.PATTERN_KEYS if counts[patternKey] < 2]

    # Confirm before accepting a pattern that has fewer than two stops
    def onAccept(self):
        if not self.inputCheck.confirm():
            return
        underfilled = self.underfilledPatterns()
        if underfilled:
            answer = QMessageBox.question(
                self, self.lan.get("stopsSettings", "Stops Settings"),
                self.lan.get("stopsPatternTooFew", "These patterns have fewer than 2 stops:")
                + " " + ", ".join(underfilled) + ". "
                + self.lan.get("stopsPatternTooFewContinue", "Save anyway?"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No)
            if answer != QMessageBox.StandardButton.Yes:
                return
        self.accept()

    def getSettings(self):
        settingsData = {
            "stopRecords": self.readRecords(),
            "activeStopPattern": self.comboActivePattern.currentData(),
            "spPopulationThreshold": self.spinSpThreshold.value(),
            "isSpThresholdAuto": self.checkSpThresholdAuto.isChecked(),
        }
        dwellS = stops_model.parseNumber(self.inputDwellTime.text())
        if dwellS is not None:
            settingsData["defaultDwellTime"] = dwellS
        stops_model.syncTrainStops(settingsData)
        return settingsData


# Dialog for the recovery margins of the three stopping patterns and the rounding of the scheduled time
class ScheduleSettingsDialog(QDialog):
    def __init__(self, settingsData, lan, parent=None):
        super().__init__(parent)
        self.lan = lan
        self.setWindowTitle(lan.get("scheduleSettingsTitle", "Timetable margins"))
        self.setMinimumWidth(520)

        scheduleSettings = schedule_rules.normalizeScheduleSettings(
            (settingsData or {}).get("scheduleSettings"))

        layout = QVBoxLayout(self)
        hintLabel = QLabel(lan.get(
            "scheduleSettingsHint",
            "The percentage applies to the running time, the other margins to the whole journey. "
            "The result is rounded once and split over the legs."))
        hintLabel.setWordWrap(True)
        layout.addWidget(hintLabel)

        gridLayout = QGridLayout()
        gridLayout.addWidget(QLabel(lan.get("schedulePattern", "Pattern")), 0, 0)
        gridLayout.addWidget(QLabel(lan.get("schedulePercent", "Margin [%]")), 0, 1)
        gridLayout.addWidget(QLabel(lan.get("scheduleMinutesPer100Km", "Margin [min/100 km]")), 0, 2)
        gridLayout.addWidget(QLabel(lan.get("scheduleFixedMinutes", "Fixed margin [min]")), 0, 3)

        self.marginSpins = {}
        for row, patternKey in enumerate(stops_model.PATTERN_KEYS, start=1):
            gridLayout.addWidget(QLabel(self.lan.get(f"stopPattern{patternKey}", patternKey)), row, 0)
            margin = scheduleSettings["recoveryMargins"][patternKey]
            for column, fieldKey in enumerate(("percent", "minutesPer100Km", "fixedMinutes"), start=1):
                spin = number_format.DecimalSpinBox()
                spin.setRange(0.0, 1000.0)
                spin.setDecimals(2)
                spin.setSingleStep(0.5)
                spin.setValue(margin[fieldKey])
                gridLayout.addWidget(spin, row, column)
                self.marginSpins[(patternKey, fieldKey)] = spin
        layout.addLayout(gridLayout)

        formLayout = QFormLayout()
        self.spinRoundingStep = number_format.DecimalSpinBox()
        self.spinRoundingStep.setRange(0.05, 60.0)
        self.spinRoundingStep.setDecimals(2)
        self.spinRoundingStep.setSingleStep(0.5)
        self.spinRoundingStep.setValue(scheduleSettings["roundingStepMin"])
        formLayout.addRow(QLabel(lan.get("scheduleRoundingStep", "Rounding step [min]:")), self.spinRoundingStep)

        self.comboRoundingMode = QComboBox()
        modeCaptions = {
            "nearest": self.lan.get("scheduleRoundNearest", "To the nearest step"),
            "up": self.lan.get("scheduleRoundUp", "Up"),
            "down": self.lan.get("scheduleRoundDown", "Down"),
        }
        for modeKey in schedule_rules.ROUNDING_MODES:
            self.comboRoundingMode.addItem(modeCaptions[modeKey], modeKey)
        self.comboRoundingMode.setCurrentIndex(
            max(0, self.comboRoundingMode.findData(scheduleSettings["roundingMode"])))
        formLayout.addRow(QLabel(lan.get("scheduleRoundingMode", "Rounding:")), self.comboRoundingMode)
        layout.addLayout(formLayout)

        self.footer = WindowFooter(self, lan, lan.get("mainSchedule", "Apply margins"), self.accept)
        layout.addWidget(self.footer)

    def getSettings(self):
        return {"scheduleSettings": schedule_rules.normalizeScheduleSettings({
            "recoveryMargins": {
                patternKey: {fieldKey: self.marginSpins[(patternKey, fieldKey)].value()
                             for fieldKey in ("percent", "minutesPer100Km", "fixedMinutes")}
                for patternKey in stops_model.PATTERN_KEYS},
            "roundingStepMin": self.spinRoundingStep.value(),
            "roundingMode": self.comboRoundingMode.currentData(),
        })}


class SpeedSettingsDialog(QDialog):
    def __init__(self, settingsData, lan, parent=None):
        super().__init__(parent)
        self.settingsData = settingsData
        self.lan = lan
        
        self.setWindowTitle(lan.get("speedSettings", "Speed Limits Settings"))
        self.setMinimumSize(400, 400)

        layout = QVBoxLayout(self)
        
        labelSpeeds = QLabel(lan.get("manualSpeedLimits", "Manual Speed Limits"))
        layout.addWidget(labelSpeeds)

        self.tableSpeeds = QTableWidget(0, 2)
        self.tableSpeeds.setHorizontalHeaderLabels([
            lan["station"],
            lan.get("speed_lim", "Speed Limit [km/h]")
        ])
        headerSpeeds = self.tableSpeeds.horizontalHeader()
        headerSpeeds.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        fitHeadings(self.tableSpeeds, (0, 1))
        layout.addWidget(self.tableSpeeds)

        defaultSpeeds = self.settingsData.get("manualSpeedLimits", [])
        self.populateTable(self.tableSpeeds, defaultSpeeds)

        
        self.btnAddSpeed = QPushButton(lan.get("addRow", "Add Row"))
        self.btnAddSpeed.clicked.connect(self.addSpeedRow)

        self.btnRemoveSpeed = QPushButton(lan.get("removeRow", "Remove Row"))
        self.btnRemoveSpeed.clicked.connect(self.removeSpeedRow)

        self.btnImportSpeeds = QPushButton(lan["importCSV"])
        self.btnImportSpeeds.clicked.connect(self.importSpeedsCSV)

        self.btnExportSpeeds = QPushButton(lan["exportCSV"])
        self.btnExportSpeeds.clicked.connect(self.exportSpeedsCSV)

        layout.addLayout(buttonRow(self.btnAddSpeed, self.btnRemoveSpeed, self.btnImportSpeeds, self.btnExportSpeeds))

        self.footer = WindowFooter(self, lan, lan.get("mainSpeeds", "Apply speeds"), self.onAccept)
        layout.addWidget(self.footer)
        self.inputCheck = InputCheck(self, lan, layout, self.footer)
        self.inputCheck.addTable(self.tableSpeeds, lan.get("inputTable", "Table"), (0, 1))

    def onAccept(self):
        if self.inputCheck.confirm():
            self.accept()

    def addSpeedRow(self):
        row = self.tableSpeeds.rowCount()
        self.tableSpeeds.insertRow(row)
        itemStation = numberItem("")
        itemSpeed = numberItem("")
        self.tableSpeeds.setItem(row, 0, itemStation)
        self.tableSpeeds.setItem(row, 1, itemSpeed)

    def removeSpeedRow(self):
        currentRow = self.tableSpeeds.currentRow()
        if currentRow >= 0:
            self.tableSpeeds.removeRow(currentRow)

    def populateTable(self, tableWidget, data):
        tableWidget.setRowCount(len(data))
        for row, rowData in enumerate(data):
            for col, value in enumerate(rowData):
                item = numberItem(number_format.inputText(value))
                tableWidget.setItem(row, col, item)

    def importSpeedsCSV(self):
        filepath, _ = QFileDialog.getOpenFileName(self, self.lan.get("openFileTitle", "Open file"), "",
                                                  self.lan.get("csvFileFilter", "CSV files (*.csv)"))
        if not filepath: return
        fileContent = readfile.ReadFile().Read(filepath)
        if not fileContent or fileContent.startswith("Error"):
            if messages.tellUnreadableFile(self, self.lan, filepath, fileContent or ""):
                self.importSpeedsCSV()
            return
        try:
            reader = csv.reader(io.StringIO(fileContent), delimiter=',')
            next(reader, None) # Skip header
            dataList = [row[:2] for row in reader] # Take only first two columns
            self.populateTable(self.tableSpeeds, dataList)
        except Exception as e:
            if messages.tellUnreadableFile(self, self.lan, filepath, e):
                self.importSpeedsCSV()
            
    def exportSpeedsCSV(self):
        filepath, _ = QFileDialog.getSaveFileName(self, self.lan.get("saveFileTitle", "Save file"), "",
                                                  self.lan.get("csvFileFilter", "CSV files (*.csv)"))
        if not filepath: return
        try:
            with open(filepath, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["Station", "Speed"])
                for row in range(self.tableSpeeds.rowCount()):
                    writer.writerow([number_format.fileText(self.tableSpeeds.item(row, col).text()) for col in range(self.tableSpeeds.columnCount())])
        except Exception as e:
            if messages.tellUnwritableFile(self, self.lan, filepath, e):
                self.exportSpeedsCSV()
            
    def getSettings(self):
        settingsData = {"manualSpeedLimits": []}
        for row in range(self.tableSpeeds.rowCount()):
            try: 
                station = number_format.parseInput(self.tableSpeeds.item(row, 0).text())
                speed = number_format.parseInput(self.tableSpeeds.item(row, 1).text())
                settingsData["manualSpeedLimits"].append([station, speed])
            except (ValueError, AttributeError): 
                continue
        # Sort by station
        settingsData["manualSpeedLimits"].sort(key=lambda x: x[0])
        return settingsData


# ---------------------------------------------------------------------------
# Pop-up plot window
# ---------------------------------------------------------------------------

# Standalone pop-up window with its own pyqtgraph canvas and navigation toolbar
class PopupPlotWindow(QDialog):

    def __init__(self, title, parent=None, lan=None):
        super().__init__(parent)
        self.setWindowTitle(title)

        # Make this a proper independent top-level window, not a modal dialog
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.WindowMinimizeButtonHint
            | Qt.WindowType.WindowMaximizeButtonHint
            | Qt.WindowType.WindowCloseButtonHint
        )
        self.resize(1100, 680)

        self.lan = lan if lan is not None else {}
        self.annotationItems = []
        self.markerLines = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.plotWidget = plot_widgets.CoypuPlotWidget(self.lan)
        self.plotWidget.plotTitles["main"] = title
        self.mainPlot = self.plotWidget.addPlotRow("main", 0, withCrosshair=False)

        self.toolbar = plot_widgets.PlotNavigationToolbar(self.plotWidget, self.lan, self)

        layout.addWidget(self.toolbar)
        layout.addWidget(self.plotWidget)

        self.secondaryView = None

    # Adopt the theme of the main window so the popup does not flash white
    def applyTheme(self, isDark, tokens=None):
        self.plotWidget.applyTheme(isDark, tokens)

    # ------------------------------------------------------------------
    def drawData(
        self,
        primarySeries,
        *,
        xlabel: str = "",
        ylabel: str = "",
        title: str = "",
        grid: bool = True,
        secondarySeries=None,
        secondaryYlabel: str = "",
        secondaryFormatter=None,
        symmetricYlim: bool = False,
        textAnnotations=None,
        axlines=None,
    ):
        # Series descriptors carry x, y, label, color, linestyle, alpha, marker and step
        self.resetCanvas()

        if secondarySeries:
            self.secondaryView = self.plotWidget.addRightAxis("main", secondaryYlabel)
            if secondaryFormatter is not None:
                self.applyAxisFormatter(secondaryFormatter)

        self.drawSeries(primarySeries, onRight=False)
        if secondarySeries:
            self.drawSeries(secondarySeries, onRight=True)

        self.drawAnnotations(textAnnotations)
        self.drawMarkerLines(axlines)

        self.mainPlot.setLabel("bottom", xlabel)
        self.mainPlot.setLabel("left", ylabel)
        self.mainPlot.setTitle(title)
        self.plotWidget.setGridVisible("main", grid)
        self.plotWidget.plotTitles["main"] = title or self.windowTitle()

        self.mainPlot.enableAutoRange(axis="x")
        self.applyVerticalRange(symmetricYlim, bool(secondarySeries))
        # Reset from the context menu has to reach the same policy this draw applied
        self.plotWidget.setYRangeHandler(
            "main", lambda: self.applyVerticalRange(symmetricYlim, bool(secondarySeries)))

    # Vertical extents of the detached plot, symmetric about zero or simply fitted to the data
    def applyVerticalRange(self, symmetricYlim, hasSecondary):
        if symmetricYlim:
            self.applySymmetricRange()
            if hasSecondary:
                self.plotWidget.enableZeroLock("main")
            return

        # The axis is mouse locked by default, so the data extent is fitted once here instead
        self.mainPlot.enableAutoRange(axis="y")
        self.mainPlot.disableAutoRange(axis="y")

    # Drop every item so a repeated drawData call starts from a clean plot
    def resetCanvas(self):
        for item in self.annotationItems + self.markerLines:
            self.mainPlot.removeItem(item)
        self.annotationItems = []
        self.markerLines = []

        self.plotWidget.clearPlot("main")
        self.plotWidget.removeRightAxis("main")
        self.secondaryView = None

    # Convert descriptor dictionaries into curves on the requested axis
    def drawSeries(self, seriesList, onRight):
        for seriesIndex, series in enumerate(seriesList or []):
            xValues, yValues = series.get("x"), series.get("y")
            if xValues is None or yValues is None or len(xValues) == 0 or len(yValues) == 0:
                continue

            axisPrefix = "right" if onRight else "left"
            # Style key, width and alpha, the last two only when they differ from the style
            form = series.get("form", ("cant", None, None))
            self.plotWidget.setSeriesData(
                "main", f"{axisPrefix}{seriesIndex}", xValues, yValues,
                name=series.get("label", ""),
                styleKey=form[0],
                width=form[1],
                step=bool(series.get("step", False)),
                symbol=plot_widgets.symbolFromMarker(series.get("marker")),
                onRight=onRight,
                alpha=form[2],
            )

    # Place free text labels such as the profile gradient annotations
    def drawAnnotations(self, textAnnotations):
        for annotation in textAnnotations or []:
            textItem = pg.TextItem(annotation.get("text", ""), anchor=(0.5, 1.0))
            textItem.setPos(annotation.get("x", 0), annotation.get("y", 0))
            self.mainPlot.addItem(textItem, ignoreBounds=True)
            self.annotationItems.append(textItem)

    # Draw the stop marker lines with their optional rotated captions
    def drawMarkerLines(self, axlines):
        for axline in axlines or []:
            axisDirection = axline.get("axis", "x")
            lineColor = plot_widgets.resolveColor(axline.get("color"))
            penStyle = plot_widgets.penStyleFromLineStyle(axline.get("linestyle", "--"))

            markerPen = pg.mkPen(lineColor, width=1, style=penStyle)
            markerPen.setColor(self.withAlpha(markerPen.color(), axline.get("alpha", 0.7)))

            labelText = axline.get("label_text", "")
            labelOpts = None
            if labelText:
                labelOpts = {
                    "position": 0.9,
                    "color": plot_widgets.resolveColor(axline.get("label_color", lineColor)),
                    "anchor": (0, 1) if axisDirection == "x" else (0, 0),
                    "rotateAxis": (1, 0) if axline.get("label_rotation", 0) else None,
                    "fill": None,
                }

            markerLine = pg.InfiniteLine(
                pos=axline.get("pos", 0),
                angle=90 if axisDirection == "x" else 0,
                movable=False, pen=markerPen,
                label=labelText or None, labelOpts=labelOpts)

            self.mainPlot.addItem(markerLine, ignoreBounds=True)
            self.markerLines.append(markerLine)

    # Apply an alpha fraction to a colour without mutating the original
    def withAlpha(self, color, alpha):
        faded = pg.mkColor(color)
        faded.setAlphaF(float(alpha))
        return faded

    # Swap in a tick formatter callable for the secondary axis
    def applyAxisFormatter(self, formatter):
        rightAxis = self.mainPlot.getAxis("right")

        # The callable receives one tick value and returns the string to display
        def tickStrings(values, scale, spacing):
            return [formatter(value) for value in values]

        rightAxis.tickStrings = tickStrings

    # Centre both y-axes on zero so the cant and curvature overlay lines up
    def applySymmetricRange(self):
        # The range is taken from the data because auto ranging happens later
        for viewBox, onRight in ((self.mainPlot.vb, False), (self.secondaryView, True)):
            if viewBox is None:
                continue
            limit = self.peakMagnitude(onRight) * POPUP_RANGE_HEADROOM
            viewBox.setYRange(-limit, limit, padding=0)

    # Largest absolute y value across the curves drawn on one of the two axes
    def peakMagnitude(self, onRight):
        peak = 1e-9
        for entry in self.plotWidget.plotSeries.get("main", {}).values():
            if entry["onRight"] != onRight or entry["y"].size == 0:
                continue
            finiteValues = entry["y"][np.isfinite(entry["y"])]
            if finiteValues.size:
                peak = max(peak, float(np.max(np.abs(finiteValues))))
        return peak
