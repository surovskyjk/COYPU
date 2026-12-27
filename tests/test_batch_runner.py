import copy
import numpy as np
import pytest
import default_values
from batch_runner import buildLeanBaseStorage, runSingleVariant, resolveProfileSuffix, LEAN_LANDXML_KEYS


def buildSyntheticDataStorage():
    settingsData = copy.deepcopy(default_values.defVal)
    settingsData["trainStops"] = []
    landXml = {
        "stationHorizontal": np.array([0.0, 2.0]),
        "geometryType": np.array(["Curve", "Curve"]),
        "curvature": np.array([1 / 500, 1 / 500]),
        "curvatureSign": np.array([1.0, 1.0]),
        "cant": np.array([0.0, 0.0]),
        "stationCant": np.array([0.0, 2.0]),
        "stationVertical": np.array([0.0, 2.0]),
        "slope": np.array([0.0]),
        "denseAlignment": [(0.0, 49.0, 14.0), (2.0, 49.1, 14.1)],
        "alignmentCoordinates": [([[49.0, 14.0], [49.1, 14.1]], "Curve")],
        "keyX": np.array([0.0, 100.0]),
        "keyY": np.array([0.0, 100.0]),
    }
    return {"settingsData": settingsData, "LandXML": landXml}


def buildOptimizableDataStorage():
    # A simple symmetric Line-Curve-Line, R=300m, deflection 30deg, enough tangent to slew into
    settingsData = copy.deepcopy(default_values.defVal)
    settingsData["trainStops"] = []
    R0 = 300.0
    deflection = np.radians(30.0)
    s = np.sin(deflection / 2.0)
    u1 = np.array([1.0, 0.0])
    n1 = np.array([-u1[1], u1[0]])
    u2 = np.array([np.cos(deflection), np.sin(deflection)])
    n2 = np.array([-u2[1], u2[0]])
    bisector = (n1 + n2) / np.linalg.norm(n1 + n2)
    center = bisector * (R0 / s)
    footEntry = center - n1 * R0
    footExit = center - n2 * R0
    lineStart1 = footEntry - u1 * 200.0
    lineStart2 = footExit + u2 * 200.0
    arcLenKm = R0 * deflection / 1000.0

    landXml = {
        "stationHorizontal": np.array([0.0, 0.2, 0.2, 0.2 + arcLenKm, 0.2 + arcLenKm, 0.4 + arcLenKm]),
        "geometryType": np.array(["Line", "Line", "Curve", "Curve", "Line", "Line"]),
        "curvature": np.array([0, 0, 1 / R0, 1 / R0, 0, 0]),
        "curvatureSign": np.array([1, 1, 1, 1, 1, 1], dtype=float),
        "radius": np.array([np.inf, np.inf, R0, R0, np.inf, np.inf]),
        "cant": np.array([0.0, 0.0]),
        "stationCant": np.array([0.0, 0.4 + arcLenKm]),
        "lineStartX": np.array([lineStart1[0], footExit[0]]), "lineStartY": np.array([lineStart1[1], footExit[1]]),
        "lineEndX": np.array([footEntry[0], lineStart2[0]]), "lineEndY": np.array([footEntry[1], lineStart2[1]]),
        "curveStartX": np.array([footEntry[0]]), "curveStartY": np.array([footEntry[1]]),
        "curveEndX": np.array([footExit[0]]), "curveEndY": np.array([footExit[1]]),
        "curveCenterX": np.array([center[0]]), "curveCenterY": np.array([center[1]]),
        "curveRadius": np.array([R0]), "curveRot": np.array(["cw"]),
        "denseAlignment": [(0.0, 49.0, 14.0), (0.5, 49.1, 14.1)],
        "alignmentCoordinates": [([[49.0, 14.0], [49.1, 14.1]], "Line")],
        "keyX": np.array([0.0]), "keyY": np.array([0.0]),
    }
    return {"settingsData": settingsData, "LandXML": landXml}


def buildOptimizationScenario():
    return {"scenarioId": "opt1", "label": "d_max=0.5", "isEnabled": True,
            "dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "shiftArc", "modeLscsl": "none"}


def buildSpec(variantId="v001", variantIndex=0, sweepParamKey=None, sweepValue=None, optimizationScenario=None):
    approach = {"I": "standard", "dI": "standard", "nLin": "standard", "nILin": "standard"}
    return {
        "variantId": variantId, "variantIndex": variantIndex,
        "stopsProfileId": "default", "stopsProfileLabel": "", "trainStops": [],
        "approachId": "a1", "approachLabel": "", "designApproach": approach,
        "sweepParamKey": sweepParamKey, "sweepValue": sweepValue,
        "optimizationScenario": optimizationScenario,
        "calculationMode": "design", "designProfile": "I150", "runVehicles": True,
        "label": "test variant",
    }


def testResolveProfileSuffix():
    assert resolveProfileSuffix("I150") == "150"
    assert resolveProfileSuffix("I100") == "100"
    assert resolveProfileSuffix("K") == "K"
    assert resolveProfileSuffix(None) == "150"


def testBuildLeanBaseStorageKeepsOnlyEngineInputKeys():
    dataStorage = buildSyntheticDataStorage()
    lean = buildLeanBaseStorage(dataStorage)
    assert set(lean["LandXML"].keys()) <= set(LEAN_LANDXML_KEYS)
    assert "denseAlignment" not in lean["LandXML"]
    assert "alignmentCoordinates" not in lean["LandXML"]
    assert "keyX" not in lean["LandXML"]
    assert "stationHorizontal" in lean["LandXML"]


def testBuildLeanBaseStorageDeepcopiesSettings():
    dataStorage = buildSyntheticDataStorage()
    lean = buildLeanBaseStorage(dataStorage)
    lean["settingsData"]["maxD"] = [999]
    assert dataStorage["settingsData"]["maxD"] != [999]


def testRunSingleVariantPopulatesEngineOutputs():
    dataStorage = buildSyntheticDataStorage()
    lean = buildLeanBaseStorage(dataStorage)
    result = runSingleVariant(lean, buildSpec())
    assert result["status"] == "ok"
    assert result["errorText"] == ""
    assert "speedLimits150" in result["dataStorage"]
    assert batchMetricsHasSpeed(result)
    assert "kinematicsTimeS_0" in result["dataStorage"]
    assert result["metrics"]["trackLengthKm"] == pytest.approx(2.0)


def batchMetricsHasSpeed(result):
    speeds = result["dataStorage"].get("speedLimits150")
    return speeds is not None and len(speeds) > 0


def testRunSingleVariantDoesNotMutateCallerBaseStorage():
    dataStorage = buildSyntheticDataStorage()
    lean = buildLeanBaseStorage(dataStorage)
    originalMaxD = list(lean["settingsData"]["maxD"])
    originalKeys = set(lean["LandXML"].keys())
    runSingleVariant(lean, buildSpec())
    assert lean["settingsData"]["maxD"] == originalMaxD
    assert set(lean["LandXML"].keys()) == originalKeys
    assert "cantPossible" not in lean["LandXML"]


def testDifferentMaxDProducesDifferentSpeedProfile():
    dataStorage = buildSyntheticDataStorage()
    lean = buildLeanBaseStorage(dataStorage)

    specLow = buildSpec(variantId="v001", sweepParamKey="maxD", sweepValue=80.0)
    specHigh = buildSpec(variantId="v002", variantIndex=1, sweepParamKey="maxD", sweepValue=200.0)

    resultLow = runSingleVariant(lean, specLow)
    resultHigh = runSingleVariant(lean, specHigh)

    assert resultLow["status"] == "ok"
    assert resultHigh["status"] == "ok"
    speedsLow = np.asarray(resultLow["dataStorage"]["speedLimits150"])
    speedsHigh = np.asarray(resultHigh["dataStorage"]["speedLimits150"])
    assert not np.allclose(speedsLow, speedsHigh)


def testFailedVariantReportsErrorInsteadOfRaising():
    dataStorage = buildSyntheticDataStorage()
    lean = buildLeanBaseStorage(dataStorage)
    spec = buildSpec(sweepParamKey="notARealParam", sweepValue=1.0)
    result = runSingleVariant(lean, spec)
    assert result["status"] == "failed"
    assert result["errorText"]
    assert result["dataStorage"] is None


# ---------------------------------------------------------------------------
# Optimization scenario integration
# ---------------------------------------------------------------------------

def testLeanStorageKeepsOptimizerInputs():
    dataStorage = buildOptimizableDataStorage()
    lean = buildLeanBaseStorage(dataStorage)
    for key in ("lineStartX", "lineEndX", "curveStartX", "curveCenterX", "curveRadius"):
        assert key in lean["LandXML"]


def testRunSingleVariantAppliesOptimizationScenario():
    dataStorage = buildOptimizableDataStorage()
    lean = buildLeanBaseStorage(dataStorage)
    spec = buildSpec(optimizationScenario=buildOptimizationScenario())
    result = runSingleVariant(lean, spec)
    assert result["status"] == "ok"
    lxml = result["dataStorage"]["LandXML"]
    assert "optimizationSummary" in lxml
    assert lxml["optimizationSummary"]["optimizedGroupCount"] == 1
    # The primary stationHorizontal/curvature arrays were swapped to the optimized geometry
    assert lxml["curvature"][2] != pytest.approx(1 / 300.0)
    assert result["metrics"]["maxSlewM"] is not None


def testBaselineScenarioLeavesGeometryUntouched():
    dataStorage = buildOptimizableDataStorage()
    lean = buildLeanBaseStorage(dataStorage)
    spec = buildSpec(optimizationScenario=None)
    result = runSingleVariant(lean, spec)
    assert result["status"] == "ok"
    lxml = result["dataStorage"]["LandXML"]
    assert "optimizationSummary" not in lxml
    assert lxml["curvature"][2] == pytest.approx(1 / 300.0)
    assert result["metrics"]["maxSlewM"] is None
