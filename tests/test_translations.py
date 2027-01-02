import json
import re
from pathlib import Path

TRANSLATIONS_DIR = Path(__file__).resolve().parent.parent / "translations"
LOCALE_FILES = ("en.json", "cz.json", "de.json")


def loadLocale(fileName):
    with open(TRANSLATIONS_DIR / fileName, encoding="utf-8") as fileHandle:
        return json.load(fileHandle)


def testAllLocalesHaveIdenticalKeySets():
    keySets = {fileName: set(loadLocale(fileName).keys()) for fileName in LOCALE_FILES}
    referenceKeys = keySets[LOCALE_FILES[0]]
    for fileName, keys in keySets.items():
        missing = referenceKeys - keys
        extra = keys - referenceKeys
        assert not missing, f"{fileName} is missing keys: {sorted(missing)}"
        assert not extra, f"{fileName} has extra keys not present in {LOCALE_FILES[0]}: {sorted(extra)}"


def testNoLocaleHasEmptyValues():
    for fileName in LOCALE_FILES:
        data = loadLocale(fileName)
        emptyKeys = [key for key, value in data.items() if isinstance(value, str) and value.strip() == ""]
        assert not emptyKeys, f"{fileName} has empty translations for: {emptyKeys}"


def testBatchFeatureKeysArePresent():
    referenceLocale = loadLocale(LOCALE_FILES[0])
    expectedKeys = ("batchTitle", "batchTabTrackSources", "batchTabStopsProfiles", "batchTabApproaches",
                    "batchTabSensitivity", "batchTabOutput", "batchRun", "batchSavePreset", "batchLoadPreset",
                    "viewDashboard", "dashboardSummary", "dashboardInterstation", "dashboardSpeedPlot",
                    "dashboardCantDefPlot", "exportBatchArchive", "exportFormats", "ribbonBatch")
    for key in expectedKeys:
        assert key in referenceLocale, f"expected batch feature key missing: {key}"


def testAlignmentOptimizationKeysArePresent():
    referenceLocale = loadLocale(LOCALE_FILES[0])
    expectedKeys = ("alignmentOptimization", "shortOptimize", "clearOptimization", "shortClearOptimize",
                    "optRun", "optDMaxLabel", "optLMinLabel", "optPatternsLabel",
                    "optPatternLcl", "optPatternLscsl", "optModeNone", "optModeShiftAndExtend",
                    "optModeExtendSpirals", "optModeShiftArc", "optModeInvertedShift",
                    "optErrorDMaxRange", "optErrorLMinRange", "optErrorNoPatterns",
                    "optNoGroups", "statusOptimizationDone",
                    "optSkipPatternDisabled", "optSkipCompound", "optSkipNoTangent", "optSkipParallelTangents",
                    "optSkipShortTangent", "optSkipLMinViolated", "optSkipEnvelopeExhausted",
                    "optSkipNoSpirals", "optSkipNotClothoid", "optSkipReverseCurve", "optWarnEnvelopeExceeded",
                    "mapNewAlignment", "mapBaselineAlignment",
                    "curvature_baseline",
                    "optLkMaxLabel", "optErrorLkMaxRange", "optPatternLclTip",
                    "batchScenarioLkMax", "batchProblemInvalidOptimizationLkMax",
                    "designApproachDisableRadiusCant", "designApproachBalanceInflections",
                    "batchTabOptimization", "batchIncludeBaseline", "batchAddScenario", "batchRemoveScenario",
                    "batchScenarioLabel", "batchScenarioDMax", "batchScenarioLMin",
                    "batchProblemInvalidOptimizationDMax", "batchProblemInvalidOptimizationLMin",
                    "batchProblemInvalidOptimizationMode", "batchProblemNoOptimizationPatterns",
                    "optRMaxEnable", "optErrorRMaxRange", "optModeRatioAllocation",
                    "optRatioLabel", "optRatioC", "optRatioS", "optRatioTip",
                    "batchScenarioRMaxOn", "batchScenarioRMax", "batchScenarioRatioC",
                    "batchProblemInvalidOptimizationRMax", "batchProblemInvalidOptimizationRatio")
    for key in expectedKeys:
        assert key in referenceLocale, f"expected alignment optimization key missing: {key}"


def testProjectFileFeatureKeysArePresent():
    referenceLocale = loadLocale(LOCALE_FILES[0])
    expectedKeys = ("newProject", "openProject", "saveProject", "saveProjectAs", "projectProperties",
                    "exportLandXml", "recentProjects", "recentProjectsEmpty", "untitledProject",
                    "projectFileFilter", "landXmlFileFilter",
                    "projectPropertiesTitle", "metadataProjectTitle", "metadataAuthorName",
                    "metadataContractNumber", "metadataTargetStandard", "metadataTrackSection",
                    "metadataDefinitionSection", "metadataTrackUnitCode", "metadataCoordinateSystem",
                    "unsavedChangesTitle", "unsavedChangesPrompt", "recoveryTitle", "recoveryPrompt",
                    "landXmlExportDone", "statusProjectSaved", "statusProjectLoaded", "statusAutoSaved")
    for key in expectedKeys:
        assert key in referenceLocale, f"expected project file key missing: {key}"


def testLateralSlewKeysArePresent():
    referenceLocale = loadLocale(LOCALE_FILES[0])
    expectedKeys = ("slewReport", "shortSlewReport", "toggleSlewPlot",
                    "includeSlewSection",
                    "statusOptimizationRunning", "statusOptimizationCleared", "optFailed",
                    "optOk", "optSummaryApplied", "optSummaryNoChange",
                    "slewThresholdLabel",
                    "slewInward", "slewOutward", "slewShort",
                    "statusOptimizationNeedsCantRun", "asBuiltUnavailableOnOptimized",
                    "optRevertToBaseline",
                    "mapSlewTooltip", "mapSlewLegend", "mapSlewSection",
                    "slewReportTitle", "slewNoOptimization", "slewExportCsv", "slewExportTxt", "close",
                    "slewSummaryEvaluated", "slewSummaryShifted", "slewSummaryMaxSlew",
                    "slewSummaryMeanSlew", "slewSummaryGroups", "slewSummaryEnvelope",
                    "slewSummaryTravelTime",
                    "slewColId", "slewColStartKm", "slewColEndKm", "slewColPattern",
                    "slewColRadiusOld", "slewColRadiusNew", "slewColRadiusDelta",
                    "slewColSpiral1", "slewColSpiral2", "slewColSlewMax", "slewColSlewAt",
                    "slewColSlewEntry", "slewColSlewArc", "slewColSlewExit", "slewNonParallelNote",
                    "slewColSpeedOld", "slewColSpeedNew", "slewColSpeedDelta", "slewColStatus")
    for key in expectedKeys:
        assert key in referenceLocale, f"expected lateral slew key missing: {key}"


# The redesigned ribbon and sheet have no place for these any more
def testKeysOfTheOldRibbonAndDocksAreGone():
    retiredKeys = ("groupOptimize", "shortSeriesCurvatureBaseline", "groupProject", "shortToggleSlewPlot",
                   "shortIncludeSlew", "slewPlotTitle", "slewAxisLabel", "groupProfile",
                   "readoutProfileShort", "readoutSpeedShort", "shortPanelScenarioMatrix")
    for fileName in LOCALE_FILES:
        assert not set(retiredKeys) & loadLocale(fileName).keys(), fileName


# A misspelt or removed key would show the English fallback, or stop the program where it has none
def testEveryKeyTheProgramAsksForExists():
    referenceLocale = loadLocale(LOCALE_FILES[0])
    missing = []
    for path in sorted(TRANSLATIONS_DIR.parent.glob("*.py")):
        source = path.read_text(encoding="utf-8")
        for key in re.findall(r'\blan(?:\.get\(\s*|\[)"(\w+)"', source):
            if key not in referenceLocale:
                missing.append(f"{path.name}: {key}")
    assert missing == []


def testMultiProfileKeysArePresent():
    referenceLocale = loadLocale(LOCALE_FILES[0])
    expectedKeys = ("profileSelectorLabel", "profileSelectorTip",
                    "profileBlockedNoData", "profileBlockedCantDeficiency", "profileNotCertified",
                    "speedProfileShared", "vehicleMaxCantDeficiency", "vehicleMaxCantDeficiencyTip",
                    "simulationFailed", "simulationNoTrackData", "statusSimulationNoProfile",
                    "statusSimulationNoResults", "statusSimulationProfiles",
                    )
    for key in expectedKeys:
        assert key in referenceLocale, f"expected multi profile key missing: {key}"


def testProfileTemplatesHaveEveryPlaceholder():
    for fileName in LOCALE_FILES:
        locale = loadLocale(fileName)
        for placeholder in ("{profile}", "{limit}"):
            assert placeholder in locale["profileBlockedCantDeficiency"],                 f"{fileName} profileBlockedCantDeficiency is missing {placeholder}"
        for placeholder in ("{index}", "{count}"):
            assert placeholder in locale["statusSimulationProfiles"],                 f"{fileName} statusSimulationProfiles is missing {placeholder}"


def testRetiredDualSeriesKeysAreGone():
    # One active alignment is shown, so the old "old versus new" series keys must not linger
    referenceLocale = loadLocale(LOCALE_FILES[0])
    retiredKeys = ("curvature_new", "cant_possible_new",
                   "cdef_100_new", "cdef_130_new", "cdef_150_new", "cdef_K_new",
                   "speed_lim_100_new", "speed_lim_130_new", "speed_lim_150_new", "speed_lim_K_new",
                   "shortSeriesCurvatureNew", "shortSeriesCantPossibleNew",
                   "shortSeriesCDef100New", "shortSeriesCDef130New",
                   "shortSeriesCDef150New", "shortSeriesCDefKNew")
    for key in retiredKeys:
        assert key not in referenceLocale, f"retired series key still present: {key}"


def testOptimizationSummaryTemplateHasEveryPlaceholder():
    for fileName in LOCALE_FILES:
        template = loadLocale(fileName)["optSummaryApplied"]
        for placeholder in ("{count}", "{maxSlew}", "{station}", "{meanSlew}"):
            assert placeholder in template, f"{fileName} optSummaryApplied is missing {placeholder}"


def testStopPatternAndScheduleKeysArePresent():
    referenceLocale = loadLocale(LOCALE_FILES[0])
    expectedKeys = ("activeStopPattern", "stopPatternOs", "stopPatternSp", "stopPatternEx",
                    "stopColumnOs", "stopColumnSp", "stopColumnEx", "stopMunicipality", "stopPopulation",
                    "spPopulationThreshold", "spThresholdAuto", "spResetOverrides", "stopsPatternTooFew",
                    "scheduleSettings", "scheduleSettingsTitle", "schedulePercent", "scheduleRoundingStep",
                    "scheduleRoundNearest", "scheduleRoundUp", "scheduleRoundDown", "shortSchedule",
                    "metadataGroupLine", "metadataLineNumber", "metadataLineName", "metadataLineCategory",
                    "lineCategoryNone", "lineCategoryRegional", "lineCategoryNational",
                    "directionLabelForward", "directionLabelReverse", "directionLabelPlaceholder",
                    "loadBaselineTrio", "baselineTrioMissing", "batchAddProjectPatterns",
                    "viewReverseDirection", "viewReverseDirectionTip", "statsCardScheduled")
    for key in expectedKeys:
        assert key in referenceLocale, f"expected stop pattern key missing: {key}"


def testScenarioMatrixKeysArePresent():
    referenceLocale = loadLocale(LOCALE_FILES[0])
    expectedKeys = ("scenarioMatrix", "shortScenarioMatrix", "dockScenarioMatrix",
                    "matrixDialogTitle", "matrixTiers", "matrixVehicles", "matrixPatterns", "matrixPassCount",
                    "calculationBusy", "matrixCancel", "matrixFailed", "statusMatrixProgress",
                    "statusMatrixCancelled", "statusMatrixDone", "matrixValueMode", "matrixModeRaw",
                    "matrixModeScheduled", "matrixDirection", "matrixExportCsv", "matrixStale",
                    "matrixEmpty", "matrixColLength", "matrixColRaw", "matrixColScheduled", "matrixColDwell",
                    "matrixStatusNotCertified", "matrixStatusZeroSpeed", "matrixStatusNoTrackData",
                    "matrixStatusTooFewStops")
    for key in expectedKeys:
        assert key in referenceLocale, f"expected scenario matrix key missing: {key}"


def testMatrixTemplatesHaveEveryPlaceholder():
    for fileName in LOCALE_FILES:
        locale = loadLocale(fileName)
        assert "{count}" in locale["matrixPassCount"], f"{fileName} matrixPassCount is missing {{count}}"
        for placeholder in ("{index}", "{count}"):
            assert placeholder in locale["statusMatrixProgress"], \
                f"{fileName} statusMatrixProgress is missing {placeholder}"


def testRetiredDirectionKeysAreGone():
    # The ribbon toggle only switches the shown direction now, the old wording must not linger
    for fileName in LOCALE_FILES:
        locale = loadLocale(fileName)
        assert "runAgainstStationing" not in locale
        assert "runAgainstStationingTip" not in locale


def testReviewFixKeysArePresentWithTheirPlaceholders():
    referenceLocale = loadLocale(LOCALE_FILES[0])
    expectedKeys = ("calculationBusy", "statusDirectionBusy", "statusKartoFailed", "csvFileFilter",
                    "stopsCountLabel", "directionForwardShort", "directionReverseShort", "stopStationingColumn",
                    "stopsPerPattern", "stopManualOverride", "spThresholdTip", "ribbonPatternLabel",
                    "loadBaselineTrioConfirm", "statsScheduledTip", "matrixModeTip", "matrixDirectionTip",
                    "matrixExportTip", "matrixCancelTip", "matrixTierDisabledTip", "matrixMargins",
                    "matrixRerun", "matrixRunButton", "matrixLegRoundingRelaxed", "matrixRowTotal",
                    "matrixStatusTrainTooLong")
    for key in expectedKeys:
        assert key in referenceLocale, f"expected review fix key missing: {key}"
    for fileName in LOCALE_FILES:
        assert "{count}" in loadLocale(fileName)["stopsCountLabel"]


def testCzechUsesVzorForAStoppingPattern():
    czech = loadLocale("cz.json")
    for key in ("activeStopPattern", "stopsPatternTooFew", "batchAddProjectPatterns", "matrixPatterns"):
        assert "vzorec" not in czech[key].lower() and "vzorce" not in czech[key].lower(), key
        assert "vzor" in czech[key].lower(), key


# Cant and its deficiency have one pair of symbols in the whole German interface
def testGermanUsesOneSetOfSymbols():
    german = loadLocale("de.json")
    wrong = [key for key, value in german.items()
             if isinstance(value, str) and re.search(r"\bu_f|u<sub>f</sub>|^u$|\bu \+", value)]
    assert not wrong
    assert (german["symbolCant"], german["symbolDeficiency"]) == ("D", "I")


# One thing has one name
def testGermanNamesTheDesignApproachInOneWay():
    german = loadLocale("de.json")
    assert not [key for key, value in german.items() if isinstance(value, str) and "Bemessungsans" in value]
