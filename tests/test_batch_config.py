import copy
import pytest
from batch_config import (BatchConfigStore, expandVariantSpecs, sweepValues, applySweepValue,
                            normTableColumn, buildVariantLabel, enabledOptimizationScenarios)


def testSweepValuesInclusiveAtMaxBound():
    values = sweepValues({"isEnabled": True, "minValue": 100.0, "maxValue": 180.0, "stepValue": 20.0})
    assert values == [100.0, 120.0, 140.0, 160.0, 180.0]


def testSweepValuesDisabledReturnsEmpty():
    assert sweepValues({"isEnabled": False, "minValue": 0.0, "maxValue": 10.0, "stepValue": 1.0}) == []
    assert sweepValues({}) == []


def testSweepValuesRejectsNonPositiveStep():
    with pytest.raises(ValueError):
        sweepValues({"isEnabled": True, "minValue": 0.0, "maxValue": 10.0, "stepValue": 0.0})


def buildSampleConfig():
    return {
        "stopsProfiles": [
            {"stopsProfileId": "regional", "label": "Regional", "trainStops": [[0.0, 30.0, "A"]]},
            {"stopsProfileId": "express", "label": "Express", "trainStops": [[0.0, 20.0, "A"]]},
        ],
        "designApproaches": [
            {"approachId": "a1", "label": "CSN standard", "approach": {"I": "standard", "dI": "standard", "nLin": "standard", "nILin": "standard"}},
            {"approachId": "a2", "label": "CSN limit", "approach": {"I": "limit", "dI": "limit", "nLin": "limit", "nILin": "limit"}},
            {"approachId": "a3", "label": "Marginal", "approach": {"I": "minmax", "dI": "limit", "nLin": "limit", "nILin": "limit"}},
        ],
        "sweep": {"isEnabled": True, "paramKey": "maxD", "minValue": 100.0, "maxValue": 180.0, "stepValue": 20.0},
    }


def testExpandVariantSpecsCardinality():
    specs = expandVariantSpecs(buildSampleConfig())
    assert len(specs) == 2 * 3 * 5


def testExpandVariantSpecsOrderStopsProfileOuterSweepInner():
    specs = expandVariantSpecs(buildSampleConfig())
    assert specs[0]["stopsProfileId"] == "regional"
    assert specs[0]["approachId"] == "a1"
    assert specs[0]["sweepValue"] == 100.0
    assert specs[1]["stopsProfileId"] == "regional"
    assert specs[1]["approachId"] == "a1"
    assert specs[1]["sweepValue"] == 120.0
    assert specs[5]["approachId"] == "a2"
    assert specs[15]["stopsProfileId"] == "express"


def testExpandVariantSpecsWithoutSweepYieldsOneValuePerCombination():
    config = buildSampleConfig()
    config["sweep"] = {"isEnabled": False}
    specs = expandVariantSpecs(config)
    assert len(specs) == 2 * 3
    assert all(spec["sweepValue"] is None for spec in specs)
    assert all(spec["sweepParamKey"] is None for spec in specs)


def testVariantLabelIncludesSweepValueOnlyWhenSwept():
    specs = expandVariantSpecs(buildSampleConfig())
    assert "maxD=100.0" in specs[0]["label"]
    config = buildSampleConfig()
    config["sweep"] = {"isEnabled": False}
    specsNoSweep = expandVariantSpecs(config)
    assert "=" not in specsNoSweep[0]["label"]


def testApplySweepValuePerVehicleWritesEveryVehicleAndFallback():
    settingsData = {"vehicles": [{"trainBrakeDecel": 1.0}, {"trainBrakeDecel": 1.0}]}
    applySweepValue(settingsData, "trainBrakeDecel", 2.5)
    assert all(v["trainBrakeDecel"] == 2.5 for v in settingsData["vehicles"])
    assert settingsData["trainBrakeDecel"] == 2.5


def testApplySweepValueScalarList():
    settingsData = {"maxD": [150]}
    applySweepValue(settingsData, "maxD", 160.0)
    assert settingsData["maxD"] == [160.0]


def testNormTableColumnMatchesGeometryEngineMapping():
    assert normTableColumn("nLin", {"nLin": "standard"}) == 2
    assert normTableColumn("nLin", {"nLin": "limit"}) == 4
    assert normTableColumn("nLin", {"nLin": "minmax"}) == 6
    assert normTableColumn("I", {"I": "standard"}) == 2
    assert normTableColumn("I", {"I": "limit"}) == 3
    assert normTableColumn("I", {"I": "minmax"}) == 4


def testApplySweepValueNormTableColumnWritesCorrectColumnForNLin():
    settingsData = {"nLin": [[0, 80, 10, 500, 6, 500, 6, 400], [80, 120, 10, 800, 7, 560, 6, 480]]}
    applySweepValue(settingsData, "nLinGradient", 999.0, approachDict={"nLin": "limit"})
    assert [row[4] for row in settingsData["nLin"]] == [999.0, 999.0]
    assert [row[2] for row in settingsData["nLin"]] == [10, 10]


def testApplySweepValueNormTableColumnWritesCorrectColumnForI():
    settingsData = {"I": [[0, 80, 80, 100, 130], [80, 230, 80, 100, 150]]}
    applySweepValue(settingsData, "iLimit", 77.0, approachDict={"I": "minmax"})
    assert [row[4] for row in settingsData["I"]] == [77.0, 77.0]


def testSaveLoadConfigRoundTrip(tmp_path):
    store = BatchConfigStore()
    configData = store.defaultConfig()
    configData["configName"] = "Round trip"
    filePath = tmp_path / "preset.json"
    store.saveConfig(str(filePath), configData)
    loaded = store.loadConfig(str(filePath))
    assert loaded == configData


def testValidateConfigFlagsMissingSections():
    store = BatchConfigStore()
    problems = store.validateConfig(store.defaultConfig())
    assert "batchProblemNoTrackSources" in problems
    assert "batchProblemNoStopsProfiles" in problems
    assert "batchProblemNoDesignApproaches" in problems


def testValidateConfigFlagsInvalidSweep():
    store = BatchConfigStore()
    configData = store.defaultConfig()
    configData["trackSources"] = [{"filePath": "x"}]
    configData["stopsProfiles"] = [{"stopsProfileId": "a"}]
    configData["designApproaches"] = [{"approachId": "a"}]
    configData["sweep"] = {"isEnabled": True, "paramKey": "notAParam", "minValue": 10, "maxValue": 0, "stepValue": 0}
    problems = store.validateConfig(configData)
    assert "batchProblemInvalidSweepParam" in problems
    assert "batchProblemInvalidSweepStep" in problems
    assert "batchProblemInvalidSweepRange" in problems


def testValidateConfigPassesValidConfig():
    store = BatchConfigStore()
    configData = store.defaultConfig()
    configData["trackSources"] = [{"filePath": "x"}]
    configData["stopsProfiles"] = [{"stopsProfileId": "a"}]
    configData["designApproaches"] = [{"approachId": "a"}]
    assert store.validateConfig(configData) == []


# ---------------------------------------------------------------------------
# Optimization scenarios (4th expansion axis)
# ---------------------------------------------------------------------------

def buildScenario(scenarioId="opt1", label="dMax=0.10", dMaxM=0.10, lMinM=25.0,
                   modeLcl="shiftArc", modeLscsl="shiftAndExtend", isEnabled=True):
    return {"scenarioId": scenarioId, "label": label, "isEnabled": isEnabled,
            "dMaxM": dMaxM, "lMinM": lMinM, "modeLcl": modeLcl, "modeLscsl": modeLscsl}


def testEnabledOptimizationScenariosIncludesBaselineByDefault():
    configData = {"optimizationScenarios": [buildScenario()], "includeBaselineScenario": True}
    scenarios = enabledOptimizationScenarios(configData)
    assert scenarios[0] is None
    assert len(scenarios) == 2


def testEnabledOptimizationScenariosCanExcludeBaseline():
    configData = {"optimizationScenarios": [buildScenario()], "includeBaselineScenario": False}
    scenarios = enabledOptimizationScenarios(configData)
    assert None not in scenarios
    assert len(scenarios) == 1


def testEnabledOptimizationScenariosSkipsDisabledRows():
    configData = {"optimizationScenarios": [buildScenario(isEnabled=False)], "includeBaselineScenario": True}
    scenarios = enabledOptimizationScenarios(configData)
    assert scenarios == [None]


def testLegacyConfigWithoutScenarioKeysStillExpands():
    config = buildSampleConfig()
    config["sweep"] = {"isEnabled": False}
    specs = expandVariantSpecs(config)
    assert len(specs) == 2 * 3
    assert all(spec["optimizationScenario"] is None for spec in specs)


def testExpandVariantSpecsMultipliesByScenarioCount():
    config = buildSampleConfig()
    config["sweep"] = {"isEnabled": False}
    config["optimizationScenarios"] = [buildScenario("opt1", "s1", 0.10), buildScenario("opt2", "s2", 0.50)]
    config["includeBaselineScenario"] = True
    specs = expandVariantSpecs(config)
    assert len(specs) == 2 * 3 * 3
    scenarioIds = {spec["scenarioId"] for spec in specs}
    assert scenarioIds == {None, "opt1", "opt2"}


def testScenarioLabelAppearsInVariantLabel():
    config = buildSampleConfig()
    config["sweep"] = {"isEnabled": False}
    config["optimizationScenarios"] = [buildScenario("opt1", "Wide slew", 0.50)]
    config["includeBaselineScenario"] = False
    specs = expandVariantSpecs(config)
    assert "Wide slew" in specs[0]["label"]


def testValidateConfigFlagsBadScenarios():
    store = BatchConfigStore()
    configData = store.defaultConfig()
    configData["trackSources"] = [{"filePath": "x"}]
    configData["stopsProfiles"] = [{"stopsProfileId": "a"}]
    configData["designApproaches"] = [{"approachId": "a"}]
    configData["optimizationScenarios"] = [buildScenario(dMaxM=5.0, lMinM=-1.0, modeLcl="none", modeLscsl="none")]
    problems = store.validateConfig(configData)
    assert "batchProblemInvalidOptimizationDMax" in problems
    assert "batchProblemInvalidOptimizationLMin" in problems
    assert "batchProblemNoOptimizationPatterns" in problems


def testValidateConfigFlagsInvalidLclMode():
    store = BatchConfigStore()
    configData = store.defaultConfig()
    configData["trackSources"] = [{"filePath": "x"}]
    configData["stopsProfiles"] = [{"stopsProfileId": "a"}]
    configData["designApproaches"] = [{"approachId": "a"}]
    # extendSpirals/invertedShift are not valid for L-C-L
    configData["optimizationScenarios"] = [buildScenario(modeLcl="extendSpirals")]
    problems = store.validateConfig(configData)
    assert "batchProblemInvalidOptimizationMode" in problems


def testValidateConfigIgnoresDisabledScenarios():
    store = BatchConfigStore()
    configData = store.defaultConfig()
    configData["trackSources"] = [{"filePath": "x"}]
    configData["stopsProfiles"] = [{"stopsProfileId": "a"}]
    configData["designApproaches"] = [{"approachId": "a"}]
    configData["optimizationScenarios"] = [buildScenario(dMaxM=5.0, isEnabled=False)]
    assert store.validateConfig(configData) == []


def testALegacyBasemapKeyInAPresetIsDroppedOnLoad(tmp_path):
    store = BatchConfigStore()
    configData = store.defaultConfig()
    configData["baseSettings"] = {"maxD": 150, "mapBasemapApiKey": "authorsKey"}
    filePath = tmp_path / "legacy.json"
    store.saveConfig(str(filePath), configData)

    loaded = store.loadConfig(str(filePath))

    assert loaded["baseSettings"] == {"maxD": 150}
