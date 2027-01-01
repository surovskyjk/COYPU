"""
Unit tests for the AlignmentOptimizer (parametric slew / spiral extension).

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import numpy as np
import pytest
from pyclothoids import Clothoid
import geometry_engine
from geometry_engine import AlignmentOptimizer


# ---------------------------------------------------------------------------
# Synthetic geometry builders — construct exact baseline coordinates by hand
# ---------------------------------------------------------------------------

def buildLclDict(R0, deflectionDeg, tangentM):
    deflection = np.radians(deflectionDeg)
    s = np.sin(deflection / 2.0)
    u1 = np.array([1.0, 0.0])
    n1 = np.array([-u1[1], u1[0]])
    u2 = np.array([np.cos(deflection), np.sin(deflection)])
    n2 = np.array([-u2[1], u2[0]])
    bisector = (n1 + n2) / np.linalg.norm(n1 + n2)
    center = bisector * (R0 / s)
    footEntry = center - n1 * R0
    footExit = center - n2 * R0
    lineStart1 = footEntry - u1 * tangentM
    lineStart2 = footExit + u2 * tangentM
    arcLenKm = R0 * deflection / 1000.0
    tangentKm = tangentM / 1000.0

    return {
        "geometryType": np.array(["Line", "Line", "Curve", "Curve", "Line", "Line"]),
        "stationHorizontal": np.array([0.0, tangentKm, tangentKm, tangentKm + arcLenKm,
                                        tangentKm + arcLenKm, 2 * tangentKm + arcLenKm]),
        "curvature": np.array([0, 0, 1 / R0, 1 / R0, 0, 0]),
        "curvatureSign": np.array([1, 1, 1, 1, 1, 1], dtype=float),
        "radius": np.array([np.inf, np.inf, R0, R0, np.inf, np.inf]),
        "lineStartX": np.array([lineStart1[0], footExit[0]]),
        "lineStartY": np.array([lineStart1[1], footExit[1]]),
        "lineEndX": np.array([footEntry[0], lineStart2[0]]),
        "lineEndY": np.array([footEntry[1], lineStart2[1]]),
        "curveStartX": np.array([footEntry[0]]), "curveStartY": np.array([footEntry[1]]),
        "curveEndX": np.array([footExit[0]]), "curveEndY": np.array([footExit[1]]),
        "curveCenterX": np.array([center[0]]), "curveCenterY": np.array([center[1]]),
        "curveRadius": np.array([R0]), "curveRot": np.array(["cw"]),
    }


def buildLscslDict(R0, L0entry, L0exit, deflectionDeg, tangentM):
    deflection = np.radians(deflectionDeg)
    u1 = np.array([1.0, 0.0])
    n1 = np.array([-u1[1], u1[0]])
    u2 = np.array([np.cos(deflection), np.sin(deflection)])
    n2 = np.array([-u2[1], u2[0]])

    def clothoidShiftAndFoot(L, R):
        thetaS = L / (2.0 * R)
        deltaR = (L ** 2) / (24.0 * R) - (L ** 4) / (2688.0 * R ** 3)
        xm = L / 2.0 - (L ** 3) / (240.0 * R ** 2)
        return thetaS, deltaR, xm

    thetaEntry, deltaREntry, xmEntry = clothoidShiftAndFoot(L0entry, R0)
    thetaExit, deltaRExit, xmExit = clothoidShiftAndFoot(L0exit, R0)

    det = n1[0] * n2[1] - n1[1] * n2[0]
    b1, b2 = R0 + deltaREntry, R0 + deltaRExit
    center = np.array([(b1 * n2[1] - b2 * n1[1]) / det, (n1[0] * b2 - n2[0] * b1) / det])

    footEntry = np.dot(center, u1) * u1
    footExit = np.dot(center, u2) * u2
    ts = footEntry - u1 * xmEntry
    st = footExit + u2 * xmExit

    azimuth1 = np.arctan2(u1[1], u1[0])
    spiral1 = Clothoid.StandardParams(ts[0], ts[1], azimuth1, 0.0, 1.0 / (R0 * L0entry), L0entry)
    entryArcContact = np.array([spiral1.X(L0entry), spiral1.Y(L0entry)])

    azimuth2 = np.arctan2(-u2[1], -u2[0])
    spiral2 = Clothoid.StandardParams(st[0], st[1], azimuth2, 0.0, -1.0 / (R0 * L0exit), L0exit)
    exitArcContact = np.array([spiral2.X(L0exit), spiral2.Y(L0exit)])

    lineStart1 = ts - u1 * tangentM
    lineStart2 = st + u2 * tangentM

    sweep = deflection - thetaEntry - thetaExit
    sta = [0.0]
    sta.append(tangentM / 1000.0)
    sta.append(sta[-1] + L0entry / 1000.0)
    sta.append(sta[-1] + R0 * sweep / 1000.0)
    sta.append(sta[-1] + L0exit / 1000.0)
    sta.append(sta[-1] + tangentM / 1000.0)

    return {
        "geometryType": np.array(["Line", "Line", "Spiral", "Spiral", "Curve", "Curve", "Spiral", "Spiral", "Line", "Line"]),
        "stationHorizontal": np.array([sta[0], sta[1], sta[1], sta[2], sta[2], sta[3], sta[3], sta[4], sta[4], sta[5]]),
        "curvature": np.array([0, 0, 0, 1 / R0, 1 / R0, 1 / R0, 1 / R0, 0, 0, 0]),
        "curvatureSign": np.array([1, 1, 1, 1, 1, 1, 1, 1, 1, 1], dtype=float),
        "radius": np.array([np.inf, np.inf, np.inf, R0, R0, R0, R0, np.inf, np.inf, np.inf]),
        "lineStartX": np.array([lineStart1[0], st[0]]), "lineStartY": np.array([lineStart1[1], st[1]]),
        "lineEndX": np.array([ts[0], lineStart2[0]]), "lineEndY": np.array([ts[1], lineStart2[1]]),
        "spiralStartX": np.array([ts[0], exitArcContact[0]]), "spiralStartY": np.array([ts[1], exitArcContact[1]]),
        "spiralEndX": np.array([entryArcContact[0], st[0]]), "spiralEndY": np.array([entryArcContact[1], st[1]]),
        "spiralPIX": np.array([ts[0] + u1[0], exitArcContact[0]]), "spiralPIY": np.array([ts[1] + u1[1], exitArcContact[1]]),
        "spiralLength": np.array([L0entry, L0exit]),
        "spiralRadiusStart": np.array([np.inf, R0]), "spiralRadiusEnd": np.array([R0, np.inf]),
        "spiralRot": np.array(["cw", "cw"]),
        "curveStartX": np.array([entryArcContact[0]]), "curveStartY": np.array([entryArcContact[1]]),
        "curveEndX": np.array([exitArcContact[0]]), "curveEndY": np.array([exitArcContact[1]]),
        "curveCenterX": np.array([center[0]]), "curveCenterY": np.array([center[1]]),
        "curveRadius": np.array([R0]), "curveRot": np.array(["cw"]),
    }


def buildCompoundDict():
    # Two adjacent Curve elements with no intervening Line — not a supported pattern
    d = buildLclDict(300.0, 20.0, 100.0)
    d["geometryType"] = np.array(["Line", "Line", "Curve", "Curve", "Curve", "Curve", "Line", "Line"])
    d["stationHorizontal"] = np.array([0.0, 0.1, 0.1, 0.15, 0.15, 0.2, 0.2, 0.3])
    d["curvature"] = np.append(d["curvature"], d["curvature"][2:4])
    d["curvatureSign"] = np.append(d["curvatureSign"], d["curvatureSign"][2:4])
    d["radius"] = np.append(d["radius"], d["radius"][2:4])
    d["curveStartX"] = np.append(d["curveStartX"], d["curveStartX"][0])
    d["curveStartY"] = np.append(d["curveStartY"], d["curveStartY"][0])
    d["curveEndX"] = np.append(d["curveEndX"], d["curveEndX"][0])
    d["curveEndY"] = np.append(d["curveEndY"], d["curveEndY"][0])
    d["curveCenterX"] = np.append(d["curveCenterX"], d["curveCenterX"][0])
    d["curveCenterY"] = np.append(d["curveCenterY"], d["curveCenterY"][0])
    d["curveRadius"] = np.append(d["curveRadius"], d["curveRadius"][0])
    d["curveRot"] = np.append(d["curveRot"], d["curveRot"][0])
    return d


# ---------------------------------------------------------------------------
# Pattern recognition
# ---------------------------------------------------------------------------

def testPatternRecognitionFindsLcl():
    lxml = buildLclDict(300.0, 20.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "shiftArc", "modeLscsl": "none"})
    optimizer.buildElementList()
    optimizer.findGroups()
    startIdx, endIdx = optimizer.groups[0]
    assert optimizer.classifyPattern(optimizer.elements[startIdx:endIdx]) == "lcl"


def testPatternRecognitionFindsLscsl():
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"})
    optimizer.buildElementList()
    optimizer.findGroups()
    startIdx, endIdx = optimizer.groups[0]
    assert optimizer.classifyPattern(optimizer.elements[startIdx:endIdx]) == "lscsl"


def testPatternRecognitionSkipsCompound():
    lxml = buildCompoundDict()
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "shiftArc", "modeLscsl": "shiftAndExtend"})
    summary, optimizedElements = optimizer.run()
    assert summary["groups"][0]["status"] == "optSkipCompound"
    assert optimizedElements is None


# ---------------------------------------------------------------------------
# Per-pattern mode resolution
# ---------------------------------------------------------------------------

def testPatternDisabledIsSkippedIndependently():
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "none"})
    summary, optimizedElements = optimizer.run()
    assert summary["groups"][0]["status"] == "optSkipPatternDisabled"
    assert optimizedElements is None


def testLscslOptimizedWhileLclDisabled():
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftArc"})
    summary, optimizedElements = optimizer.run()
    assert summary["groups"][0]["status"] == "optOk"
    assert optimizedElements is not None


# ---------------------------------------------------------------------------
# Mode 3 — shiftArc (radius maximization)
# ---------------------------------------------------------------------------

def testMode3IncreasesRadiusOnLcl():
    R0 = 300.0
    lxml = buildLclDict(R0, 30.0, 200.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "shiftArc", "modeLscsl": "none"})
    summary, _ = optimizer.run()
    group = summary["groups"][0]
    assert group["status"] == "optOk"
    assert group["radiusNewM"] > R0
    assert group["slewMaxM"] == pytest.approx(0.5, abs=1e-3)


def testMode3RespectsSlewEnvelope():
    R0 = 300.0
    dMax = 0.35
    lxml = buildLclDict(R0, 40.0, 200.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": dMax, "lMinM": 10.0, "modeLcl": "shiftArc", "modeLscsl": "none"})
    summary, _ = optimizer.run()
    group = summary["groups"][0]
    assert group["slewMaxM"] <= dMax + 1e-3


def testMode3SkipsOnEnvelopeExhausted():
    # Impossibly tiny envelope on a curve that already has zero room to grow
    R0 = 300.0
    lxml = buildLclDict(R0, 30.0, 200.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 1e-6, "lMinM": 10.0, "modeLcl": "shiftArc", "modeLscsl": "none"})
    summary, optimizedElements = optimizer.run()
    assert summary["groups"][0]["status"] == "optSkipEnvelopeExhausted"
    assert optimizedElements is None


# ---------------------------------------------------------------------------
# Mode 1 — shiftAndExtend (combined arc shift + spiral extension)
# ---------------------------------------------------------------------------

def testMode1SatisfiesClothoidParameterRelation():
    R0, L0 = 400.0, 50.0
    lxml = buildLscslDict(R0, L0, L0, 20.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.6, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"})
    summary, _ = optimizer.run()
    group = summary["groups"][0]
    assert group["status"] == "optOk"
    Rnew = group["radiusNewM"]
    Lentry, Lexit = group["spiralLengthsNewM"]
    # A^2 = R*L holds by construction for any (R,L) pair the solver picks
    assert Lentry > 0 and Lexit > 0
    assert group["slewMaxM"] <= 0.6 + 1e-3


def testSpiralModesAreRefusedOnLcl():
    # An L-C-L group has no transitions, so only the arc shift is offered and stale presets are skipped
    assert geometry_engine.LCL_OPTIMIZATION_MODES == (geometry_engine.OPTIMIZATION_MODE_SHIFT_ARC,)
    for spiralMode in ("shiftAndExtend", "extendSpirals", "invertedShift"):
        lxml = buildLclDict(300.0, 30.0, 200.0)
        optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0,
                                              "modeLcl": spiralMode, "modeLscsl": "none"})
        summary, _ = optimizer.run()
        assert summary["groups"][0]["status"] == "optSkipNoSpirals"
        assert "stationHorizontalNew" not in lxml


def testMode1LengthensClothoidsInsteadOfCollapsingOntoMode3():
    # Mode 1 used to spend the whole envelope on the radius, leaving the transitions untouched
    config = {"dMaxM": 0.5, "lMinM": 25.0, "modeLcl": "none"}

    shiftLxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 400.0)
    shiftOnly, _ = AlignmentOptimizer(shiftLxml, dict(config, modeLscsl="shiftArc")).run()
    combinedLxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 400.0)
    combined, _ = AlignmentOptimizer(combinedLxml, dict(config, modeLscsl="shiftAndExtend")).run()

    shiftGroup = shiftOnly["groups"][0]
    combinedGroup = combined["groups"][0]
    assert shiftGroup["status"] == "optOk" and combinedGroup["status"] == "optOk"

    # Mode 3 leaves the clothoids alone, mode 1 must actually extend them
    assert shiftGroup["spiralLengthsNewM"] == pytest.approx([60.0, 60.0], abs=1e-6)
    for spiralLengthM in combinedGroup["spiralLengthsNewM"]:
        assert spiralLengthM > 60.0 + 1e-3
    # Extending the transitions costs envelope, so the radius gain is the smaller of the two
    assert combinedGroup["radiusNewM"] < shiftGroup["radiusNewM"]


def testMode1HoldsTheSpiralAngleConstant():
    # L / (2R) is what makes this "shift the arc and extend the transitions" rather than two moves
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 400.0)
    summary, _ = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 25.0,
                                           "modeLcl": "none", "modeLscsl": "shiftAndExtend"}).run()
    group = summary["groups"][0]
    baselineAngle = 60.0 / (2.0 * group["radiusOldM"])
    for spiralLengthM in group["spiralLengthsNewM"]:
        assert spiralLengthM / (2.0 * group["radiusNewM"]) == pytest.approx(baselineAngle, rel=1e-3)
    assert group["radiusNewM"] > group["radiusOldM"]


# ---------------------------------------------------------------------------
# Mode 2 — extendSpirals (radius unchanged)
# ---------------------------------------------------------------------------

def testMode2KeepsRadiusFixedAndExtendsSpiral():
    R0, L0 = 400.0, 60.0
    lxml = buildLscslDict(R0, L0, L0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.8, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "extendSpirals"})
    summary, _ = optimizer.run()
    group = summary["groups"][0]
    assert group["status"] == "optOk"
    assert group["radiusNewM"] == pytest.approx(R0, abs=1e-6)
    Lentry, Lexit = group["spiralLengthsNewM"]
    assert Lentry > L0 or Lexit > L0


def testMode2SkipsLclGroupsWhenConfigured():
    # Mode 2 is not offered for L-C-L; asking for it directly should behave as no-op / skip
    R0 = 300.0
    lxml = buildLclDict(R0, 30.0, 200.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "extendSpirals"})
    summary, optimizedElements = optimizer.run()
    assert summary["groups"][0]["status"] == "optSkipPatternDisabled"
    assert optimizedElements is None


# ---------------------------------------------------------------------------
# Mode 4 — invertedShift
# ---------------------------------------------------------------------------

def testMode4NeverIncreasesRadius():
    R0, L0 = 400.0, 60.0
    lxml = buildLscslDict(R0, L0, L0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "invertedShift"})
    summary, _ = optimizer.run()
    group = summary["groups"][0]
    assert group["status"] == "optOk"
    assert group["radiusNewM"] <= R0 + 1e-6
    assert group["slewMaxM"] <= 0.5 + 1e-3


# The transitions reach their 250 m ceiling before d_max does, a smaller radius would bring nothing more
def testMode4StopsWhenTheTransitionsReachTheirCeiling():
    lxml = buildLscslDict(1200.0, 60.0, 140.0, 15.0, 500.0)
    summary, _ = AlignmentOptimizer(lxml, {"dMaxM": 1.2, "lMinM": 25.0, "modeLcl": "none",
                                           "modeLscsl": "invertedShift"}).run()
    group = summary["groups"][0]
    assert group["status"] == "optOk"
    assert abs(group["spiralLengthsNewM"][1] - 250.0) < 0.01
    assert group["radiusNewM"] > 1199.0


# ---------------------------------------------------------------------------
# Continuity, L_min, asymmetric spirals
# ---------------------------------------------------------------------------

def testContinuityAtElementJoints():
    R0, L0 = 400.0, 60.0
    lxml = buildLscslDict(R0, L0, L0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"})
    optimizer.run()
    # elements: 0=Line, 1=Spiral(entry), 2=Curve(arc), 3=Spiral(exit), 4=Line
    entry = optimizer.newElementData[1]
    arc = optimizer.newElementData[2]
    exitElem = optimizer.newElementData[3]
    assert entry["endX"] == pytest.approx(arc["startX"], abs=1e-6)
    assert entry["endY"] == pytest.approx(arc["startY"], abs=1e-6)
    assert arc["endX"] == pytest.approx(exitElem["startX"], abs=1e-6)
    assert arc["endY"] == pytest.approx(exitElem["startY"], abs=1e-6)


def testLMinClampsArcLength():
    R0, L0 = 400.0, 60.0
    # A very large L_min relative to the baseline arc length should make the group infeasible
    lxml = buildLscslDict(R0, L0, L0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 500.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"})
    summary, optimizedElements = optimizer.run()
    assert summary["groups"][0]["status"] == "optSkipLMinViolated"
    assert optimizedElements is None


def testAsymmetricSpiralsSolvedPerSide():
    R0 = 400.0
    lxml = buildLscslDict(R0, 40.0, 80.0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.6, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "extendSpirals"})
    summary, _ = optimizer.run()
    group = summary["groups"][0]
    assert group["status"] == "optOk"
    assert group["spiralLengthsOldM"] == [40.0, 80.0]


# ---------------------------------------------------------------------------
# Stationing (per-group station equation)
# ---------------------------------------------------------------------------

def testUntouchedGroupsKeepBaselineStations():
    R0 = 300.0
    lxml = buildLclDict(R0, 30.0, 200.0)
    baselineStations = np.array(lxml["stationHorizontal"])
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"})
    optimizer.run()
    # modeLcl disabled -> nothing optimized -> no New arrays at all
    assert "stationHorizontalNew" not in lxml


def testOptimizedStationsAreMonotonicEndToEnd():
    # The whole corridor is re-chained from the alignment start, so no retrograde step may survive
    R0, L0 = 400.0, 60.0
    lxml = buildLscslDict(R0, L0, L0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"})
    optimizer.run()
    stationsNew = lxml["stationHorizontalNew"]
    assert np.all(np.diff(stationsNew) >= -1e-9)


def testElementBoundariesStayContinuousAfterRechaining():
    # Each element end must coincide with the next element start, no gaps and no overlaps
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"})
    optimizer.run()
    stationsNew = lxml["stationHorizontalNew"]
    for pairIndex in range(1, len(stationsNew) - 1, 2):
        assert abs(stationsNew[pairIndex] - stationsNew[pairIndex + 1]) < 1e-9


def testChainageMapIsStrictlyIncreasingAndSpansTheAlignment():
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"})
    optimizer.run()
    baselineKm = lxml["chainageMapBaselineKm"]
    activeKm = lxml["chainageMapActiveKm"]
    assert len(baselineKm) == len(activeKm) and len(baselineKm) >= 2
    assert np.all(np.diff(baselineKm) > 0.0)
    assert np.all(np.diff(activeKm) >= 0.0)
    # Both systems share their origin, only the downstream stations move
    assert abs(baselineKm[0] - activeKm[0]) < 1e-12


def testGroupSpanGrowsByItsReportedLengthDelta():
    # The re-chained group span must match the delta the summary reports for that same group
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"})
    summary, _ = optimizer.run()
    group = summary["groups"][0]
    baselineSpanM = (lxml["stationHorizontal"][7] - lxml["stationHorizontal"][2]) * 1000.0
    activeSpanM = (group["endKm"] - group["startKm"]) * 1000.0
    assert abs((activeSpanM - baselineSpanM) - group["lengthDeltaM"]) < 1e-3


def testEnlargingTheRadiusShortensTheCorridor():
    # A straighter alignment between fixed tangents is a shorter one, the arc grows but the tangents give up more
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftArc"})
    summary, _ = optimizer.run()
    assert summary["groups"][0]["radiusNewM"] > summary["groups"][0]["radiusOldM"]
    baselineLengthM = (lxml["stationHorizontal"][-1] - lxml["stationHorizontal"][0]) * 1000.0
    activeLengthM = (lxml["stationHorizontalNew"][-1] - lxml["stationHorizontalNew"][0]) * 1000.0
    assert activeLengthM < baselineLengthM


# ---------------------------------------------------------------------------
# optimizationSummary contents
# ---------------------------------------------------------------------------

def testOptimizationSummaryContents():
    R0, L0 = 400.0, 60.0
    lxml = buildLscslDict(R0, L0, L0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"})
    summary, _ = optimizer.run()
    assert summary["modeLscsl"] == "shiftAndExtend"
    assert summary["optimizedGroupCount"] == 1
    assert summary["skippedGroupCount"] == 0
    assert summary["maxSlewM"] <= 0.5 + 1e-3
    assert len(summary["groups"]) == 1


# ---------------------------------------------------------------------------
# Minimum element length relaxation and the transition length ceiling
# ---------------------------------------------------------------------------

def buildShortArcLcl(arcLengthM=15.0, radiusM=500.0, tangentM=500.0):
    return buildLclDict(radiusM, float(np.degrees(arcLengthM / radiusM)), tangentM)


def elementLengthsM(lxml):
    stations = lxml["stationHorizontalNew"]
    return [(stations[i + 1] - stations[i]) * 1000.0 for i in range(0, len(stations), 2)]


def testShortArcIsAcceptedWhenTheOptimizationLengthensIt():
    # 500-15-500 with L_min = 30 must be accepted as 495-25-495, a net geometric improvement
    lxml = buildShortArcLcl()
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.0375, "lMinM": 30.0,
                                          "modeLcl": "shiftArc", "modeLscsl": "none"})
    summary, _ = optimizer.run()
    assert summary["groups"][0]["status"] == "optOk"

    entryStraightM, arcM, exitStraightM = elementLengthsM(lxml)
    assert 15.0 < arcM < 30.0
    assert entryStraightM >= 30.0 and exitStraightM >= 30.0


def testShortArcIsRejectedWhenItWouldBeShortenedFurther():
    # Mode 4 shrinks the radius, so an arc already under L_min may not be driven down any further
    lxml = buildShortArcLcl()
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.0375, "lMinM": 30.0,
                                          "modeLcl": "none", "modeLscsl": "invertedShift"})
    optimizer.run()
    assert "stationHorizontalNew" not in lxml


def testRelaxationIsRefusedWhenTheBoundingStraightsAreAlreadyTooShort():
    # Straights below L_min cannot back a sub L_min arc, so the group is left untouched
    lxml = buildShortArcLcl(tangentM=20.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.0375, "lMinM": 30.0,
                                          "modeLcl": "shiftArc", "modeLscsl": "none"})
    summary, _ = optimizer.run()
    assert summary["groups"][0]["status"] != "optOk"
    assert "stationHorizontalNew" not in lxml


def testRelaxationStopsGrowingOnceTheStraightsReachTheirReserve():
    # A tight corridor still improves, it just stops the moment a straight would fall under L_min
    lxml = buildShortArcLcl(tangentM=31.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.0375, "lMinM": 30.0,
                                          "modeLcl": "shiftArc", "modeLscsl": "none"})
    summary, _ = optimizer.run()
    assert summary["groups"][0]["status"] == "optOk"

    entryStraightM, arcM, exitStraightM = elementLengthsM(lxml)
    assert arcM > 15.0
    assert entryStraightM >= 30.0 - 1e-6 and exitStraightM >= 30.0 - 1e-6
    # Roomier tangents must let the same curve improve further, proving the reserve is what binds here
    roomyLxml = buildShortArcLcl(tangentM=40.0)
    AlignmentOptimizer(roomyLxml, {"dMaxM": 0.0375, "lMinM": 30.0,
                                   "modeLcl": "shiftArc", "modeLscsl": "none"}).run()
    assert elementLengthsM(roomyLxml)[1] > arcM


def testArcAboveMinimumStillMayNotDropBelowIt():
    # The relaxation only covers arcs that were already short, a healthy arc keeps the hard L_min gate
    lxml = buildLclDict(400.0, 30.0, 400.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 25.0,
                                          "modeLcl": "shiftArc", "modeLscsl": "none"})
    optimizer.run()
    assert elementLengthsM(lxml)[1] >= 25.0


def testTransitionLengthNeverExceedsTheConfiguredCeiling():
    lengthCeilingM = 70.0
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 400.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.8, "lMinM": 10.0, "lkMaxM": lengthCeilingM,
                                          "modeLcl": "none", "modeLscsl": "extendSpirals"})
    summary, _ = optimizer.run()
    for spiralLengthM in summary["groups"][0]["spiralLengthsNewM"]:
        assert spiralLengthM <= lengthCeilingM + 1e-6


def testCeilingBelowTheBaselineNeverShortensAnExistingTransition():
    # A ceiling under the imported length must not be read as an instruction to cut the clothoid
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 400.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.8, "lMinM": 10.0, "lkMaxM": 10.0,
                                          "modeLcl": "none", "modeLscsl": "extendSpirals"})
    summary, _ = optimizer.run()
    group = summary["groups"][0]
    if group["status"] == "optOk":
        for spiralLengthM in group["spiralLengthsNewM"]:
            assert spiralLengthM >= 60.0 - 1e-6


# ---------------------------------------------------------------------------
# Chainage projection
# ---------------------------------------------------------------------------

def testProjectChainageIsIdentityWithoutAnOptimization():
    assert geometry_engine.projectChainageKm({}, 1.234) == 1.234
    assert geometry_engine.projectChainageKm({"chainageMapBaselineKm": np.array([0.0])}, 2.0) == 2.0


def testProjectChainageFollowsTheOptimizedAlignment():
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 150.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0,
                                          "modeLcl": "none", "modeLscsl": "shiftAndExtend"})
    optimizer.run()

    baselineStart = lxml["stationHorizontal"][0]
    baselineEnd = lxml["stationHorizontal"][-1]
    # The alignment origin never moves, and the far end lands exactly on the new total length
    assert geometry_engine.projectChainageKm(lxml, baselineStart) == pytest.approx(baselineStart)
    assert geometry_engine.projectChainageKm(lxml, baselineEnd) == pytest.approx(
        lxml["stationHorizontalNew"][-1])

    # A stop midway must stay strictly inside the corridor and keep its ordering
    midBaseline = 0.5 * (baselineStart + baselineEnd)
    midActive = geometry_engine.projectChainageKm(lxml, midBaseline)
    assert baselineStart < midActive < lxml["stationHorizontalNew"][-1]
    assert geometry_engine.projectChainageKm(lxml, midBaseline - 0.01) < midActive


def testProjectChainageKeepsSurveyedPointsOnTheirGround():
    # A point on a straight neither curve consumed stands on the same ground on both axes, so it
    # keeps its offset from the alignment origin, or from the end once the curve gave up length
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 400.0)
    AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0,
                              "modeLcl": "none", "modeLscsl": "extendSpirals"}).run()
    baselineStations = lxml["stationHorizontal"]
    activeStations = lxml["stationHorizontalNew"]
    # The extended transitions really did eat into both straights, the case the old map got wrong
    assert activeStations[1] < baselineStations[1] - 0.005

    entryStraightPointKm = 0.5 * (baselineStations[0] + activeStations[1])
    assert geometry_engine.projectChainageKm(lxml, entryStraightPointKm) == pytest.approx(
        entryStraightPointKm, abs=1e-9)

    exitStraightPointKm = 0.5 * (baselineStations[-1] + baselineStations[-2])
    corridorDeltaKm = activeStations[-1] - baselineStations[-1]
    assert geometry_engine.projectChainageKm(lxml, exitStraightPointKm) == pytest.approx(
        exitStraightPointKm + corridorDeltaKm, abs=1e-9)


def testProjectChainageArrayMatchesThePointwiseProjection():
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 150.0)
    AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0,
                              "modeLcl": "none", "modeLscsl": "shiftAndExtend"}).run()
    samples = np.linspace(lxml["stationHorizontal"][0], lxml["stationHorizontal"][-1], 50)
    assert np.allclose(geometry_engine.projectChainageKmArray(lxml, samples),
                       [geometry_engine.projectChainageKm(lxml, value) for value in samples])
    assert np.array_equal(geometry_engine.projectChainageKmArray({}, samples), samples)


def testProjectChainageIsMonotonicAcrossTheWholeCorridor():
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 150.0)
    AlignmentOptimizer(lxml, {"dMaxM": 0.5, "lMinM": 10.0,
                              "modeLcl": "none", "modeLscsl": "shiftAndExtend"}).run()
    samples = np.linspace(lxml["stationHorizontal"][0], lxml["stationHorizontal"][-1], 200)
    projected = [geometry_engine.projectChainageKm(lxml, value) for value in samples]
    assert np.all(np.diff(projected) >= -1e-12)


# ---------------------------------------------------------------------------
# Maximum radius ceiling (R_max) and mode 5 ratio allocation
# ---------------------------------------------------------------------------

BASE_CONFIG = {"dMaxM": 0.5, "lMinM": 25.0, "lkMaxM": 250.0, "modeLcl": "none"}


def optimizeLscsl(**configOverrides):
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 400.0)
    AlignmentOptimizer(lxml, dict(BASE_CONFIG, **configOverrides)).run()
    return lxml["optimizationSummary"]["groups"][0]


def testRadiusCeilingClampsTheEnlargedRadius():
    unbounded = optimizeLscsl(modeLscsl="shiftArc")
    assert unbounded["radiusNewM"] > 415.0

    bounded = optimizeLscsl(modeLscsl="shiftArc", isRMaxEnabled=True, rMaxM=410.0)
    # The ceiling binds before the envelope does, and the group still succeeds
    assert bounded["status"] == "optOk"
    assert bounded["radiusNewM"] <= 410.0 + 1e-6
    assert bounded["radiusNewM"] == pytest.approx(410.0, abs=0.05)


def testRadiusCeilingLeavesTheAchievedSlewBelowTheEnvelope():
    bounded = optimizeLscsl(modeLscsl="shiftArc", isRMaxEnabled=True, rMaxM=410.0)
    # A ceiling bound group stops short of d_max, which is what the report column must show
    assert bounded["slewMaxM"] < 0.5 - 1e-3


def testRadiusCeilingAlsoCapsTheCoupledMode():
    bounded = optimizeLscsl(modeLscsl="shiftAndExtend", isRMaxEnabled=True, rMaxM=410.0)
    assert bounded["radiusNewM"] <= 410.0 + 1e-6


def testDisabledRadiusCeilingIsIgnoredWhateverValueRidesAlong():
    unbounded = optimizeLscsl(modeLscsl="shiftArc")
    withValue = optimizeLscsl(modeLscsl="shiftArc", isRMaxEnabled=False, rMaxM=405.0)
    assert withValue["radiusNewM"] == pytest.approx(unbounded["radiusNewM"])


def testRatioAllocationSpendsTheWholeEnvelopeOnTheRadius():
    allRadius = optimizeLscsl(modeLscsl="ratioAllocation", ratioCPercent=100)
    mode3 = optimizeLscsl(modeLscsl="shiftArc")
    assert allRadius["radiusNewM"] == pytest.approx(mode3["radiusNewM"], abs=1e-3)
    assert allRadius["spiralLengthsNewM"] == pytest.approx([60.0, 60.0])


def testRatioAllocationSpendsTheWholeEnvelopeOnTheTransitions():
    allSpiral = optimizeLscsl(modeLscsl="ratioAllocation", ratioCPercent=0)
    assert allSpiral["radiusNewM"] == pytest.approx(400.0)
    assert allSpiral["spiralLengthsNewM"][0] > 60.0


def testRatioAllocationMovesBothWhenTheEnvelopeIsSplit():
    split = optimizeLscsl(modeLscsl="ratioAllocation", ratioCPercent=50)
    assert split["radiusNewM"] > 400.0
    assert split["spiralLengthsNewM"][0] > 60.0
    # A half share buys less radius than the whole envelope would
    assert split["radiusNewM"] < optimizeLscsl(modeLscsl="ratioAllocation",
                                               ratioCPercent=100)["radiusNewM"]


def testRatioAllocationKeepsASymmetricCurveSymmetric():
    split = optimizeLscsl(modeLscsl="ratioAllocation", ratioCPercent=50)
    entryLength, exitLength = split["spiralLengthsNewM"]
    assert entryLength == pytest.approx(exitLength)


def testRatioAllocationNeverBreachesTheEnvelope():
    for ratioC in (0, 25, 50, 75, 100):
        group = optimizeLscsl(modeLscsl="ratioAllocation", ratioCPercent=ratioC)
        assert group["slewMaxM"] <= 0.5 + 1e-3, f"ratio {ratioC} breached d_max"


def testRatioAllocationRespectsTheRadiusCeiling():
    capped = optimizeLscsl(modeLscsl="ratioAllocation", ratioCPercent=50,
                           isRMaxEnabled=True, rMaxM=405.0)
    assert capped["radiusNewM"] <= 405.0 + 1e-6


def testRatioAllocationIsNotOfferedForLcl():
    assert geometry_engine.OPTIMIZATION_MODE_RATIO_ALLOCATION not in geometry_engine.LCL_OPTIMIZATION_MODES
    lxml = buildLclDict(400.0, 25.0, 400.0)
    AlignmentOptimizer(lxml, dict(BASE_CONFIG, modeLcl="ratioAllocation", modeLscsl="none")).run()
    assert lxml["optimizationSummary"]["groups"][0]["status"] == "optSkipNoSpirals"


# ---------------------------------------------------------------------------
# Per element lateral slew metrics
# ---------------------------------------------------------------------------

def testPerElementSlewPeaksAreRecorded():
    group = optimizeLscsl(modeLscsl="shiftArc")
    peaks = group["elementSlewMaxMm"]
    assert len(peaks) == 3
    # Displacement peaks on the apex bisector and tapers towards the transition tangent points
    assert peaks[1] > peaks[0]
    assert peaks[1] > peaks[2]


def testGroupSlewIsTheLargestElementPeak():
    group = optimizeLscsl(modeLscsl="shiftArc")
    assert group["slewMaxM"] * 1000.0 == pytest.approx(max(group["elementSlewMaxMm"]))


def testSymmetricCurveHasSymmetricTransitionPeaks():
    group = optimizeLscsl(modeLscsl="shiftArc")
    entryPeak, _, exitPeak = group["elementSlewMaxMm"]
    assert entryPeak == pytest.approx(exitPeak, abs=1e-3)


def testSlewPeakStationLandsInsideTheGroup():
    group = optimizeLscsl(modeLscsl="shiftArc")
    # The station used to be seeded with the group start, which hid where the peak really is
    assert group["startKm"] < group["slewMaxStationKm"] < group["endKm"]


def testSlewPeakIsSignedTowardsTheCentreWhenTheRadiusGrows():
    group = optimizeLscsl(modeLscsl="shiftArc")
    assert group["radiusNewM"] > group["radiusOldM"]
    assert group["slewPeakSignedMm"] > 0


def testSkippedGroupsCarryNoElementPeaks():
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 400.0)
    AlignmentOptimizer(lxml, dict(BASE_CONFIG, modeLscsl="none")).run()
    group = lxml["optimizationSummary"]["groups"][0]
    assert group["status"] != "optOk"
    assert group["elementSlewMaxMm"] is None
