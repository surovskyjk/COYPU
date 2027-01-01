"""Regression guards for the engine stress audit.

One test per finding, each asserting the fixed behaviour against the case that exposed it.
The corridor builders live in helpers_corridors because these findings need more than the
single curve group the other optimizer tests work with.

Run with:
    .venv/Scripts/pytest tests/ -v
"""
import copy
import math
import os

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import batch_metrics
import default_values
import geometry_engine
import readfile
import vehicle_engine
from geometry_engine import AlignmentOptimizer, GeometryCalculator
from helpers_corridors import buildLclChain, buildReverseCurve, elementLengthsM
from test_alignment_optimizer import buildLclDict, buildLscslDict

SPIRAL_MODES = ("shiftArc", "shiftAndExtend", "extendSpirals", "invertedShift", "ratioAllocation")


def designStorage(lxml, vInit=120.0, iterationStep=5.0, maxIterations=50, cantOnCurve=None):
    lxml = copy.deepcopy(lxml)
    lxml["stationCant"] = np.asarray(lxml["stationHorizontal"], dtype=float).copy()
    cant = np.zeros(len(lxml["stationHorizontal"]))
    if cantOnCurve is not None:
        cant[3:7] = cantOnCurve
    lxml["cant"] = cant
    settings = copy.deepcopy(default_values.defVal)
    settings["vInit"] = [vInit]
    settings["iterationStep"] = iterationStep
    settings["maxIterations"] = maxIterations
    return {"LandXML": lxml, "settingsData": settings, "defaultProfile": "I150"}


# ---------------------------------------------------------------------------
# C1 / M12 — a reverse (S) curve is never optimized
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("mode", SPIRAL_MODES)
def testReverseCurveIsNeverOptimized(mode):
    lxml = buildReverseCurve()
    baseline = copy.deepcopy(lxml)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 25.0,
                                          "modeLcl": "none", "modeLscsl": mode})
    summary, optimizedElements = optimizer.run()

    # One row for the whole run, named as what it is rather than split into two halves
    assert len(summary["groups"]) == 1
    group = summary["groups"][0]
    assert group["status"] == "optSkipReverseCurve"
    assert group["elementPattern"] == "S-C-S-S-C-S"

    # Nothing was emitted and nothing was touched
    assert optimizedElements is None
    assert optimizer.newElementData == {}
    assert "stationHorizontalNew" not in lxml
    for key in ("curveRadius", "curveCenterX", "curveCenterY", "spiralLength",
                "spiralStartX", "spiralEndX", "curveStartX", "stationHorizontal"):
        assert np.array_equal(np.asarray(lxml[key]), np.asarray(baseline[key])), key


def testReverseCurveClassificationIsStillReported():
    lxml = buildReverseCurve()
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 25.0,
                                          "modeLcl": "none", "modeLscsl": "shiftArc"})
    optimizer.buildElementList()
    optimizer.findGroups()
    startIdx, endIdx = optimizer.groups[0]
    assert optimizer.classifyPattern(optimizer.elements[startIdx:endIdx]) == "reverseCompound"


def testSkippedPatternsAreNotLabelledAsClothoidCurves():
    # Every non L-C-L group used to be reported as "L-S-C-S-L" in the slew table and its exports
    optimizer = AlignmentOptimizer(buildReverseCurve(), {"dMaxM": 0.5, "lMinM": 25.0})
    assert optimizer.describeElementPattern("reverseCompound") == "S-C-S-S-C-S"
    assert optimizer.describeElementPattern("compound") == "compound"
    assert optimizer.describeElementPattern("lcl") == "L-C-L"
    assert optimizer.describeElementPattern("lscsl") == "L-S-C-S-L"
    assert optimizer.describeElementPattern(None) == "unknown"


def testSkippedGroupKeepsItsShapeButFollowsTheCorridorChainage():
    # The second curve cannot grow because the shared straight is spent, so it is skipped.
    # Its geometry must be untouched while its stations still follow the re-chained corridor.
    lxml = buildLclChain([300.0, 30.0, 300.0], [(1500.0, 10.0), (1500.0, -10.0)])
    baseline = copy.deepcopy(lxml)
    summary, optimizedElements = AlignmentOptimizer(
        lxml, {"dMaxM": 0.5, "lMinM": 25.0, "modeLcl": "shiftArc", "modeLscsl": "none"}).run()

    statuses = [group["status"] for group in summary["groups"]]
    assert statuses[0] == "optOk" and statuses[1] != "optOk"

    # Shape of the skipped curve is bit identical
    assert optimizedElements["curveRadius"][1] == baseline["curveRadius"][1]
    assert optimizedElements["curveCenterX"][1] == baseline["curveCenterX"][1]
    assert optimizedElements["curveCenterY"][1] == baseline["curveCenterY"][1]

    # Its chainage span is unchanged, but its absolute stations moved with the corridor
    stationsNew = lxml["stationHorizontalNew"]
    baselineSpan = (baseline["stationHorizontal"][7] - baseline["stationHorizontal"][6]) * 1000.0
    activeSpan = (stationsNew[7] - stationsNew[6]) * 1000.0
    assert activeSpan == pytest.approx(baselineSpan, abs=1e-6)
    assert stationsNew[6] != baseline["stationHorizontal"][6]
    assert np.all(np.diff(stationsNew) >= -1e-12)


# ---------------------------------------------------------------------------
# C2 — the straight a growing radius eats is charged and gated
# ---------------------------------------------------------------------------

def testSharedStraightIsNeverConsumedBelowLMin():
    lxml = buildLclChain([300.0, 30.0, 300.0], [(1500.0, 10.0), (1500.0, -10.0)])
    summary, _ = AlignmentOptimizer(
        lxml, {"dMaxM": 0.5, "lMinM": 25.0, "modeLcl": "shiftArc", "modeLscsl": "none"}).run()

    middleStraightM = elementLengthsM(lxml)[2]
    assert middleStraightM >= 25.0 - 1e-6
    assert summary["hasClampedChainage"] is False


def testAlreadyShortStraightIsNotMadeWorse():
    # A 12 m straight under an L_min of 25 used to be folded to -10.9 m, overlapping the curves
    lxml = buildLclChain([300.0, 12.0, 300.0], [(1500.0, 10.0), (1500.0, -10.0)])
    baseline = copy.deepcopy(lxml)
    summary, optimizedElements = AlignmentOptimizer(
        lxml, {"dMaxM": 0.5, "lMinM": 25.0, "modeLcl": "shiftArc", "modeLscsl": "none"}).run()

    assert all(group["status"] != "optOk" for group in summary["groups"])
    assert optimizedElements is None
    assert summary["hasClampedChainage"] is False
    assert np.array_equal(lxml["curveRadius"], baseline["curveRadius"])


def testRoomyStraightStillLetsBothCurvesGrow():
    lxml = buildLclChain([300.0, 300.0, 300.0], [(1500.0, 10.0), (1500.0, -10.0)])
    summary, _ = AlignmentOptimizer(
        lxml, {"dMaxM": 0.5, "lMinM": 25.0, "modeLcl": "shiftArc", "modeLscsl": "none"}).run()
    assert [group["status"] for group in summary["groups"]] == ["optOk", "optOk"]
    assert all(group["radiusNewM"] > 1500.0 for group in summary["groups"])


def testStraightLengthIsSignedSoAFoldIsVisible():
    # An unsigned distance reported a folded straight as a healthy positive length
    lxml = buildLclDict(300.0, 30.0, 200.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "shiftArc"})
    optimizer.buildElementList()
    lineBefore = optimizer.elements[0]
    beyondTheEnd = (lineBefore["startX"] - 10.0, lineBefore["startY"])
    assert optimizer.straightLengthAfter(lineBefore, beyondTheEnd, True) < 0.0


# ---------------------------------------------------------------------------
# C3 — cant excess keeps its sign
# ---------------------------------------------------------------------------

def testCantExcessIsReportedAsNegativeDeficiency():
    storage = designStorage(buildLscslDict(600.0, 60.0, 60.0, 25.0, 300.0),
                            vInit=80.0, cantOnCurve=150.0)
    GeometryCalculator(storage).runCalculationLoopI()
    lxml = storage["LandXML"]

    speed = storage["speedLimits150"][4]
    cant = lxml["cantPossible"][4]
    physicalI = 11.8 * speed * speed * lxml["curvature"][4] - cant
    assert physicalI < 0.0

    # Magnitude still rounds away from zero, only the sign survives now
    assert lxml["cDef150"][4] == pytest.approx(-25.0)
    assert lxml["cantDef150"][4] == pytest.approx(125.0)
    # An excess is not a deficiency, so it must not load the deficiency limit
    assert lxml["util_I_I150"][4] == 0.0


def testOrdinaryDeficiencyKeepsItsPositiveSign():
    storage = designStorage(buildLscslDict(600.0, 60.0, 60.0, 25.0, 300.0))
    GeometryCalculator(storage).runCalculationLoop()
    lxml = storage["LandXML"]
    assert lxml["cDef150"][4] > 0.0
    assert lxml["util_I_I150"][4] > 0.0


# ---------------------------------------------------------------------------
# C4 / H1 — the answer no longer depends on the iteration budget or step
# ---------------------------------------------------------------------------

def solvedSpeed(**kwargs):
    storage = designStorage(buildLscslDict(300.0, 60.0, 60.0, 25.0, 300.0), **kwargs)
    GeometryCalculator(storage).runCalculationLoop()
    return storage["speedLimits150"][4], storage["LandXML"]


def testResultIsIndependentOfTheStartingSpeed():
    reference, lxml = solvedSpeed(vInit=120.0, iterationStep=5.0)
    assert lxml["converged_I150"] is True
    for startSpeed in (150.0, 200.0, 300.0):
        speed, lxml = solvedSpeed(vInit=startSpeed, iterationStep=5.0)
        assert lxml["converged_I150"] is True
        assert speed == pytest.approx(reference)


def testFinerStepsRefineRatherThanTruncate():
    coarse, _ = solvedSpeed(iterationStep=5.0)
    fine, lxml = solvedSpeed(iterationStep=0.1)
    assert lxml["converged_I150"] is True
    # A finer grid can only find a speed at least as high, never a lower one
    assert fine >= coarse
    assert fine - coarse < 5.0


def testConfiguredIterationBudgetIsAFloorNotACap():
    # A budget far below the distance from vInit down to the answer used to publish the trial
    # speed as though it were a converged design
    speed, lxml = solvedSpeed(vInit=200.0, iterationStep=1.0, maxIterations=5)
    reference, _ = solvedSpeed(vInit=120.0, iterationStep=1.0)
    assert lxml["converged_I150"] is True
    assert speed == pytest.approx(reference)


def testNonPositiveIterationStepIsRefused():
    with pytest.raises(ValueError):
        GeometryCalculator(designStorage(buildLscslDict(300.0, 60.0, 60.0, 25.0, 300.0),
                                         iterationStep=0.0)).runCalculationLoop()


def testCalculateSpeedHonoursAFractionalStep():
    calculator = GeometryCalculator({"settingsData": {}, "LandXML": {}})
    exact = math.sqrt((150 + 80) * 300 / 11.8)
    assert calculator.calculateSpeed(150, 80, 1 / 300, 0.1, 120) == pytest.approx(76.4, abs=0.05)
    assert calculator.calculateSpeed(150, 80, 1 / 300, 0, 120) == pytest.approx(exact)
    assert calculator.calculateSpeed(150, 80, 1 / 300, 5.0, 120) == 75.0


def testTrialSpeedArraysAreFloat():
    # An int dtype quantised every fractional step back up to a whole km/h
    storage = designStorage(buildLscslDict(300.0, 60.0, 60.0, 25.0, 300.0))
    calculator = GeometryCalculator(storage)
    calculator.setLoopsData()
    assert calculator.vInit.dtype.kind == "f"
    assert calculator.vMax.dtype.kind == "f"


# ---------------------------------------------------------------------------
# H2 — norm table lookups outside the tabulated speed range
# ---------------------------------------------------------------------------

def testNLinFallbackKeepsBothColumns():
    storage = designStorage(buildLscslDict(300.0, 60.0, 60.0, 25.0, 300.0))
    calculator = GeometryCalculator(storage)
    calculator.setLoopsData()

    aboveTable = calculator.getNormLimit("nLin", 400, "standard")
    assert len(aboveTable) == 2
    assert calculator.calculateCantN(400, aboveTable, 100) > 0
    # Below the first band the gentlest row applies, not the strictest one
    assert list(calculator.getNormLimit("nLin", 0, "standard")) == [10, 500]
    assert calculator.getNormLimit("I", 0, "standard")[0] == 80


def testSpeedAboveTheNormTableDoesNotRaise():
    storage = designStorage(buildLscslDict(300.0, 60.0, 60.0, 25.0, 300.0), vInit=400.0)
    GeometryCalculator(storage).runCalculationLoop()
    assert storage["speedLimits150"][4] > 0


# ---------------------------------------------------------------------------
# C5 — a zero design speed is an impassable section, not a station
# ---------------------------------------------------------------------------

def kinematicsStorage(limits, speedLimitPlot):
    landXml = {"stationHorizontal": np.array([0.0, 1.0, 1.0, 1.2, 1.2, 2.2]),
               "curvature": np.zeros(6),
               "stationVertical": np.array([0.0, 2.2]), "slope": np.array([0.0])}
    vehicle = {"speedLimitPlot": speedLimitPlot, "trainMaxSpeed": 120,
               "trainParam": default_values.defVal["trainParam"],
               "trainRes": default_values.defVal["trainRes"],
               "trainTrac": default_values.defVal["trainTrac"]}
    settings = dict(copy.deepcopy(default_values.defVal), trainStops=[], vehicles=[vehicle])
    return {"LandXML": landXml, "settingsData": settings,
            "stationSpeed150": landXml["stationHorizontal"],
            "speedLimits150": np.array(limits, dtype=float),
            "stationSpeedLimits": landXml["stationHorizontal"],
            "speedLimits": np.array(limits, dtype=float)}


def testZeroDesignSpeedRefusesTheRunInsteadOfCrawling():
    storage = kinematicsStorage([120, 120, 0, 0, 120, 120],
                                ["stationSpeed150", "speedLimits150"])
    vehicle_engine.VehicleCalculator(storage).calculateKinematics()
    assert storage["kinematicsWarning_0"] == vehicle_engine.WARNING_ZERO_SPEED_SECTION
    assert "kinematicsTimeS_0" not in storage


def testATimetabledStopIsStillHonoured():
    storage = kinematicsStorage([120, 120, 0, 0, 120, 120],
                                ["stationSpeedLimits", "speedLimits"])
    vehicle_engine.VehicleCalculator(storage).calculateKinematics()
    assert storage.get("kinematicsWarning_0") is None
    assert storage["kinematicsTimeS_0"][-1] > 0


def testAHealthyDesignProfileStillRuns():
    storage = kinematicsStorage([120] * 6, ["stationSpeed150", "speedLimits150"])
    vehicle_engine.VehicleCalculator(storage).calculateKinematics()
    assert storage.get("kinematicsWarning_0") is None
    assert storage["kinematicsTimeS_0"][-1] == pytest.approx(124, abs=5)


def testUnsatisfiableVirtualCriterionDoesNotForceZeroSpeed():
    calculator = GeometryCalculator({"settingsData": {}, "LandXML": {}})
    # A cant credit that cancels the whole allowance makes this criterion inapplicable, and the
    # caller takes the more lenient of the two, so returning zero used to force a 0 km/h design
    assert np.isinf(calculator.calculateCantDefSpeedDeltaI(-80.0, 50.0, abs(1 / 270 - 1 / 470)))


# ---------------------------------------------------------------------------
# C6 — an arc's dense points span the arc
# ---------------------------------------------------------------------------

def testArcDensePointsSpanTheWholeArc():
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 300.0)
    _, optimizedElements = AlignmentOptimizer(
        lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftArc"}).run()
    readfile.ReadFile().alignmentCoordinates(optimizedElements, "EPSG:5514", "EPSG:4326")

    stations = optimizedElements["stationHorizontal"]
    arcStartKm, arcEndKm = float(stations[4]), float(stations[5])
    assert arcEndKm > arcStartKm

    inside = [station for station, _, _ in optimizedElements["denseAlignment"]
              if arcStartKm - 1e-9 <= station <= arcEndKm + 1e-9]
    # Every sampled point of the arc used to carry the single chainage of its start
    assert len(set(inside)) > 40
    assert min(inside) == pytest.approx(arcStartKm)
    assert max(inside) == pytest.approx(arcEndKm)


def testBaselineArcDensePointsAlsoSpanTheArc():
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 300.0)
    lxml["lineStationStart"] = np.array([lxml["stationHorizontal"][0], lxml["stationHorizontal"][8]])
    lxml["spiralStationStart"] = np.array([lxml["stationHorizontal"][2], lxml["stationHorizontal"][6]])
    lxml["curveStationStart"] = np.array([lxml["stationHorizontal"][4]])
    lxml["curveRot"] = np.array(["cw"])
    readfile.ReadFile().alignmentCoordinates(lxml, "EPSG:5514", "EPSG:4326")
    inside = [station for station, _, _ in lxml["denseAlignment"]
              if lxml["stationHorizontal"][4] - 1e-9 <= station <= lxml["stationHorizontal"][5] + 1e-9]
    assert len(set(inside)) > 40


# ---------------------------------------------------------------------------
# H3 — the element coordinate arrays follow the geometry
# ---------------------------------------------------------------------------

def testPromotionCarriesTheElementCoordinates():
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 300.0)
    baseline = copy.deepcopy(lxml)
    _, optimizedElements = AlignmentOptimizer(
        lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftArc"}).run()
    for baseKey in ("stationHorizontal", "geometryType", "curvature", "curvatureSign"):
        lxml[baseKey] = lxml[baseKey + "New"]
    geometry_engine.promoteOptimizedElements(lxml, optimizedElements)

    assert lxml["curveRadius"][0] > baseline["curveRadius"][0]
    assert lxml["curveRadius"][0] == pytest.approx(lxml["radiusNew"][4])
    assert not np.allclose(lxml["curveCenterX"], baseline["curveCenterX"])


# ---------------------------------------------------------------------------
# H5 — measured chainages follow the re-chained axis
# ---------------------------------------------------------------------------

def testMeasuredChainagesAreProjectedOntoTheNewStationing():
    import optimization_runner

    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 300.0)
    lxml["stationCant"] = np.asarray(lxml["stationHorizontal"], dtype=float).copy()
    lxml["cant"] = np.zeros(len(lxml["stationHorizontal"]))
    lxml["stationVertical"] = np.array([0.0, float(lxml["stationHorizontal"][-1])])
    lxml["slope"] = np.array([0.0])

    AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0,
                              "modeLcl": "none", "modeLscsl": "shiftArc"}).run()
    optimization_runner.promoteOptimizedGeometry(lxml)

    assert lxml["stationCant"][-1] == pytest.approx(lxml["stationHorizontal"][-1])
    assert lxml["stationVertical"][-1] == pytest.approx(lxml["stationHorizontal"][-1])


# ---------------------------------------------------------------------------
# H6 / M1 / M2 — solver gates and precision
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("noiseKm", [0.0, 0.000002, 0.00002])
def testShortArcGateToleratesStationRounding(noiseKm):
    lxml = buildLclDict(500.0, math.degrees(15.0 / 500.0), 500.0)
    lxml["stationHorizontal"] = lxml["stationHorizontal"].copy()
    lxml["stationHorizontal"][3:] += noiseKm
    summary, _ = AlignmentOptimizer(lxml, {"dMaxM": 0.0375, "lMinM": 30.0,
                                           "modeLcl": "shiftArc", "modeLscsl": "none"}).run()
    assert summary["groups"][0]["status"] == "optOk"


def testNearStraightKinkIsBoundedBySanityCeiling():
    lxml = buildLclDict(5000.0, 0.3, 400.0)
    summary, _ = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 25.0,
                                           "modeLcl": "shiftArc", "modeLscsl": "none"}).run()
    group = summary["groups"][0]
    assert group["radiusNewM"] <= geometry_engine.R_MAX_MAXIMUM_M + 1e-6
    assert group["isRadiusCeilingBound"] is True
    assert summary["radiusCeilingBoundCount"] == 1


@pytest.mark.parametrize("radius,spiral", [(150.0, 150.0), (300.0, 250.0), (600.0, 250.0)])
def testSpiralEndLiesOnTheArcItMeets(radius, spiral):
    lxml = buildLscslDict(radius, 20.0, 20.0, 60.0, 300.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0,
                                          "modeLcl": "none", "modeLscsl": "shiftArc"})
    optimizer.buildElementList()
    optimizer.findGroups()
    startIdx, endIdx = optimizer.groups[0]
    frame = optimizer.buildFixedFrame(optimizer.elements[startIdx - 1], optimizer.elements[endIdx])
    geometry = optimizer.buildCandidateGeometry(frame, radius, spiral, spiral)

    centre, arcStart = geometry["center"], geometry["arcStart"]
    radialError = math.hypot(arcStart[0] - centre[0], arcStart[1] - centre[1]) - radius
    assert abs(radialError) < 1e-6


# ---------------------------------------------------------------------------
# M3 / M9 — engine guards
# ---------------------------------------------------------------------------

def testCantCeilingNeverGoesNegativeOnATightRadius():
    calculator = GeometryCalculator({"settingsData": {}, "LandXML": {}})
    assert calculator.geometryMaxD(1 / 40.0) == 0.0
    assert calculator.geometryMaxD(1 / 300.0) == 166


def testOnlyAClothoidTransitionIsOptimized():
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 300.0)
    lxml["spiralType"] = np.array(["bloss", "bloss"])
    summary, optimizedElements = AlignmentOptimizer(
        lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftArc"}).run()
    assert summary["groups"][0]["status"] == "optSkipNotClothoid"
    assert optimizedElements is None


def testAnUnnamedTransitionIsStillTreatedAsAClothoid():
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 300.0)
    lxml["spiralType"] = np.array(["clothoid", "clothoid"])
    summary, _ = AlignmentOptimizer(
        lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftArc"}).run()
    assert summary["groups"][0]["status"] == "optOk"


# ---------------------------------------------------------------------------
# M6 / M11 — kinematics and parser hygiene
# ---------------------------------------------------------------------------

def testBrakingCombinesTheBrakesWithTheGradient():
    calculator = vehicle_engine.VehicleCalculator({"settingsData": {}, "LandXML": {}})
    calculator.loadVehicleParameters({})
    level = calculator.getTrackResistance(0.0, 0.0) / calculator.effectiveMass
    uphill = calculator.getTrackResistance(10.0, 0.0) / calculator.effectiveMass
    downhill = calculator.getTrackResistance(-10.0, 0.0) / calculator.effectiveMass
    # Uphill helps the brakes, downhill works against them, and neither replaces them
    assert uphill > level > downhill
    assert calculator.trainBrakeDecel + uphill > calculator.trainBrakeDecel
    assert calculator.trainBrakeDecel + downhill < calculator.trainBrakeDecel


def testMaxCantDeficiencyIgnoresElementsInCantExcess():
    curvature = np.array([1 / 300.0, 1 / 300.0, -1 / 300.0, -1 / 300.0])
    # Second curve is a left hand one, so its deficiency is stored negative; the first is in excess
    cantDef = np.array([-40.0, -40.0, -90.0, -90.0])
    assert batch_metrics.maxCantDeficiency(cantDef, curvature) == pytest.approx(90.0)
    assert batch_metrics.maxCantDeficiency(None, curvature) is None


# ---------------------------------------------------------------------------
# H4 — the certification gate applies to the batch pipeline too
# ---------------------------------------------------------------------------

def batchVariant(maxCantDeficiencyMm):
    import batch_runner

    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 300.0)
    lxml["stationCant"] = np.asarray(lxml["stationHorizontal"], dtype=float).copy()
    lxml["cant"] = np.zeros(len(lxml["stationHorizontal"]))
    lxml["stationVertical"] = np.array([0.0, float(lxml["stationHorizontal"][-1])])
    lxml["slope"] = np.array([0.0])

    settings = copy.deepcopy(default_values.defVal)
    settings["vehicles"] = [{"speedLimitPlot": ["stationSpeed150", "speedLimits150"],
                             "trainMaxSpeed": 120,
                             "maxCantDeficiencyMm": maxCantDeficiencyMm,
                             "trainParam": settings["trainParam"],
                             "trainRes": settings["trainRes"],
                             "trainTrac": settings["trainTrac"]}]
    leanStorage = {"settingsData": settings, "LandXML": lxml}
    spec = {"variantId": "v001", "variantIndex": 0, "designProfile": "I150",
            "runVehicles": True, "calculationMode": "design"}
    return batch_runner.runSingleVariant(leanStorage, spec)


def testCertifiedVehicleStillRunsInABatch():
    result = batchVariant(150.0)
    assert result["status"] == "ok"
    assert result["dataStorage"].get("kinematicsWarning_0") is None
    assert "kinematicsTimeS_0" in result["dataStorage"]


def testUncertifiedVehicleContributesNoBatchRun():
    result = batchVariant(130.0)
    assert result["status"] == "ok"
    assert result["dataStorage"]["kinematicsWarning_0"] == "profileNotCertified"
    assert "kinematicsTimeS_0" not in result["dataStorage"]
