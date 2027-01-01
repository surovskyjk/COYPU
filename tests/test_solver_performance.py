"""
Equivalence, envelope and performance guards for the optimized lateral slew solver.

The golden fixture in data/solverGolden.json was captured from the pre-optimization solver
and pins every mode, radius, deflection and envelope combination the refactor must preserve.
Commit 621d0a7 then made both transitions of a curve grow by one shared factor. That changed 72
results of the modes extendSpirals and invertedShift. A separate calculation without COYPU code
agrees within 0.5 m with 71 of them, which are stored here. The last one was a fault of the optimizer,
corrected since, see testUnequalTransitionsStopAtTheFirstSlewLimit.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import json
import math
import os
import time

import numpy as np
import pytest

import geometry_engine
from geometry_engine import AlignmentOptimizer
from test_alignment_optimizer import buildLclDict, buildLscslDict

GOLDEN_PATH = os.path.join(os.path.dirname(__file__), "data", "solverGolden.json")

# Radius tolerance, an order of magnitude looser than the solver's own bisection tolerance
RADIUS_TOLERANCE_M = 1e-3

# Achieved slew must reproduce the golden value to well under the millimetre the report shows
SLEW_TOLERANCE_M = 1e-3

# Spiral lengths sit on a flat feasibility boundary where equally valid solutions differ slightly
SPIRAL_TOLERANCE_M = 0.2


def loadGolden():
    if not os.path.exists(GOLDEN_PATH):
        pytest.skip("golden solver fixture has not been captured")
    with open(GOLDEN_PATH, encoding="utf-8") as handle:
        return json.load(handle)


# Rebuild the exact input the golden record was captured from
def replayRecord(record):
    if record["pattern"] == "lcl":
        lxml = buildLclDict(record["radiusOldM"], record["deflectionDeg"], 500.0)
        config = {"dMaxM": record["dMaxM"], "lMinM": record["lMinM"],
                  "modeLcl": record["mode"], "modeLscsl": "none"}
    else:
        lxml = buildLscslDict(record["radiusOldM"], record["entryLengthM"], record["exitLengthM"],
                              record["deflectionDeg"], 500.0)
        config = {"dMaxM": record["dMaxM"], "lMinM": record["lMinM"],
                  "modeLcl": "none", "modeLscsl": record["mode"]}
    summary, _ = AlignmentOptimizer(lxml, config).run()
    return summary


# ---------------------------------------------------------------------------
# Golden equivalence
# ---------------------------------------------------------------------------

def testGoldenStatusesAreUnchanged():
    mismatches = []
    for record in loadGolden():
        summary = replayRecord(record)
        status = summary["groups"][0]["status"]
        if status != record["status"]:
            mismatches.append((record["mode"], record["radiusOldM"], record["deflectionDeg"],
                               record["dMaxM"], record["status"], status))
    assert not mismatches, f"solver status changed for {len(mismatches)} cases: {mismatches[:5]}"


def testGoldenRadiiAndSlewAreReproduced():
    worstRadius = 0.0
    worstSlew = 0.0
    for record in loadGolden():
        if record["status"] != "optOk":
            continue
        group = replayRecord(record)["groups"][0]
        worstRadius = max(worstRadius, abs(group["radiusNewM"] - record["radiusNewM"]))
        worstSlew = max(worstSlew, abs(group["slewMaxM"] - record["slewMaxM"]))
    assert worstRadius <= RADIUS_TOLERANCE_M, f"radius drifted by {worstRadius} m"
    assert worstSlew <= SLEW_TOLERANCE_M, f"achieved slew drifted by {worstSlew} m"


def testGoldenSpiralLengthsStayOnTheSameBoundary():
    # The analytic bracket reaches the constraint boundary by a different path than the old search,
    # so nearly flat cases settle a few centimetres apart while achieving the same slew
    worstSpiral = 0.0
    for record in loadGolden():
        if record["status"] != "optOk":
            continue
        group = replayRecord(record)["groups"][0]
        for actual, expected in zip(group["spiralLengthsNewM"], record["spiralLengthsNewM"]):
            worstSpiral = max(worstSpiral, abs(actual - expected))
    assert worstSpiral <= SPIRAL_TOLERANCE_M, f"spiral length drifted by {worstSpiral} m"


# Expected values come from the separate calculation, hence its 0.5 m. Up to engine 0.4.0 the search
# went on after a transition reached its maximum length, jumped over radii that break d_max and
# stopped at 1010 m.
def testUnequalTransitionsStopAtTheFirstSlewLimit():
    group = replayRecord({"pattern": "lscsl", "mode": "invertedShift", "radiusOldM": 1200.0,
                          "deflectionDeg": 15.0, "entryLengthM": 60.0, "exitLengthM": 140.0,
                          "dMaxM": 0.6, "lMinM": 25.0})["groups"][0]
    assert group["status"] == "optOk"
    assert group["slewMaxM"] <= 0.6 + SLEW_TOLERANCE_M
    assert group["radiusNewM"] == pytest.approx(1199.62, abs=0.5)
    assert group["spiralLengthsNewM"] == pytest.approx([87.36, 203.85], abs=0.5)


def testEnvelopeIsNeverBreachedAcrossTheGoldenSweep():
    breaches = []
    for record in loadGolden():
        summary = replayRecord(record)
        for group in summary["groups"]:
            if group["status"] != "optOk":
                continue
            if group["slewMaxM"] > record["dMaxM"] + 1e-3:
                breaches.append((record["mode"], record["dMaxM"], group["slewMaxM"]))
    assert not breaches, f"d_max was exceeded in {len(breaches)} cases: {breaches[:5]}"


# ---------------------------------------------------------------------------
# Closed form identities
# ---------------------------------------------------------------------------

def buildSolvedFrame(radius=600.0, entryLength=100.0, exitLength=100.0, deflectionDeg=30.0):
    lxml = buildLscslDict(radius, entryLength, exitLength, deflectionDeg, 500.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.4, "lMinM": 25.0,
                                          "modeLcl": "none", "modeLscsl": "shiftArc"})
    optimizer.buildElementList()
    optimizer.findGroups()
    startIdx, endIdx = optimizer.groups[0]
    frame = optimizer.buildFixedFrame(optimizer.elements[startIdx - 1], optimizer.elements[endIdx])
    return optimizer, frame


def testArcLengthClosedFormMatchesBuiltGeometry():
    optimizer, frame = buildSolvedFrame()
    for radius, entryLength, exitLength in ((600.0, 100.0, 100.0), (640.0, 100.0, 140.0),
                                            (700.0, 60.0, 60.0), (610.0, 0.0, 0.0)):
        geometry = optimizer.buildCandidateGeometry(frame, radius, entryLength, exitLength)
        if geometry is None:
            continue
        predicted = optimizer.arcLengthFor(frame, radius, entryLength, exitLength)
        assert abs(geometry["arcLength"] - predicted) < 1e-9


def testMinimumRadiusForArcLengthInvertsTheArcLength():
    optimizer, frame = buildSolvedFrame()
    entryLength, exitLength, minimumLength = 100.0, 140.0, 25.0
    radius = optimizer.minimumRadiusForArcLength(frame, entryLength, exitLength, minimumLength)
    assert abs(optimizer.arcLengthFor(frame, radius, entryLength, exitLength) - minimumLength) < 1e-9


def testSolvedRadiusReachesTheRequestedApexOffset():
    optimizer, frame = buildSolvedFrame()
    for targetSlew in (0.1, 0.25, 0.4, 0.6):
        radius = optimizer.solveRadiusForEnvelope(frame, 600.0, 100.0, 100.0, targetSlew)
        assert radius is not None and radius > 600.0
        apex = optimizer.slewApexFor(frame, radius, 100.0, 100.0, 600.0, 100.0, 100.0)
        assert abs(apex - targetSlew) < 1e-9


def testSolvedRadiusIsNoneOnADegenerateDeflection():
    optimizer, frame = buildSolvedFrame()
    straightFrame = dict(frame)
    straightFrame["deflection"] = 1e-9
    assert optimizer.solveRadiusForEnvelope(straightFrame, 600.0, 100.0, 100.0, 0.4) is None


# ---------------------------------------------------------------------------
# Distance kernels
# ---------------------------------------------------------------------------

def scalarMaxDistance(points, polyline):
    return max(geometry_engine.pointToPolylineDistance(point, polyline) for point in points)


def testVectorizedKernelMatchesTheScalarReference():
    rng = np.random.default_rng(20240904)
    for _ in range(20):
        polyline = np.cumsum(rng.normal(size=(60, 2)) + np.array([5.0, 0.0]), axis=0)
        points = polyline[:-1] + rng.normal(scale=0.4, size=(59, 2))
        segments = geometry_engine.prepareSegments(polyline)
        vectorized = geometry_engine.maxDistanceToPolyline(points, segments)
        assert abs(vectorized - scalarMaxDistance(points, polyline.tolist())) < 1e-9


def testKernelHandlesDegenerateAndTinyPolylines():
    polyline = [(0.0, 0.0), (0.0, 0.0), (10.0, 0.0), (10.0, 0.0), (20.0, 0.0)]
    segments = geometry_engine.prepareSegments(polyline)
    points = np.array([[5.0, 3.0], [15.0, -4.0], [0.0, 0.0]])
    assert abs(geometry_engine.maxDistanceToPolyline(points, segments)
               - scalarMaxDistance(points, polyline)) < 1e-9

    twoPoint = [(0.0, 0.0), (1.0, 0.0)]
    twoSegments = geometry_engine.prepareSegments(twoPoint)
    assert abs(geometry_engine.maxDistanceToPolyline(np.array([[0.5, 2.0]]), twoSegments) - 2.0) < 1e-12


def testBandedSearchAgreesWithTheFullSweep():
    optimizer, frame = buildSolvedFrame()
    startIdx, endIdx = optimizer.groups[0]
    runElements = optimizer.elements[startIdx:endIdx]
    baseline = optimizer.sampleBaselineAxis(optimizer.elements[startIdx - 1], runElements[0],
                                            runElements[1], runElements[2],
                                            optimizer.elements[endIdx], frame, 600.0, 100.0, 100.0)
    segments = geometry_engine.prepareSegments(baseline)

    for radius in (600.0, 605.0, 611.7, 620.0):
        geometry = optimizer.buildCandidateGeometry(frame, radius, 100.0, 100.0)
        points = np.asarray(geometry["samplePoints"], dtype=float)

        banded = geometry_engine.maxDistanceToPolyline(points, segments)
        residual, _ = geometry_engine.segmentResiduals(points, segments)
        full = float(np.sqrt(np.einsum("mij,mij->mi", residual, residual)).min(axis=1).max())
        assert abs(banded - full) < 1e-9


def testNearestOnPolylineMatchesTheScalarReference():
    optimizer, frame = buildSolvedFrame()
    startIdx, endIdx = optimizer.groups[0]
    runElements = optimizer.elements[startIdx:endIdx]
    baseline = optimizer.sampleBaselineAxis(optimizer.elements[startIdx - 1], runElements[0],
                                            runElements[1], runElements[2],
                                            optimizer.elements[endIdx], frame, 600.0, 100.0, 100.0)
    segments = geometry_engine.prepareSegments(baseline)
    points = np.asarray(optimizer.buildCandidateGeometry(frame, 611.0, 100.0, 100.0)["samplePoints"],
                        dtype=float)

    distances, nearestPoints, directions = geometry_engine.nearestOnPolyline(points, segments)
    for index in range(0, len(points), 7):
        expectedDistance, expectedPoint, _ = geometry_engine.pointToPolylineNearest(
            tuple(points[index]), baseline)
        assert abs(distances[index] - expectedDistance) < 1e-9
        assert abs(nearestPoints[index][0] - expectedPoint[0]) < 1e-9
        assert abs(np.hypot(directions[index][0], directions[index][1]) - 1.0) < 1e-12


# ---------------------------------------------------------------------------
# Instrumentation and speed
# ---------------------------------------------------------------------------

def testSummaryCarriesTheTimingBreakdown():
    lxml = buildLscslDict(600.0, 100.0, 100.0, 30.0, 500.0)
    summary, _ = AlignmentOptimizer(lxml, {"dMaxM": 0.4, "lMinM": 25.0,
                                           "modeLcl": "none", "modeLscsl": "shiftAndExtend"}).run()
    timing = summary["timingMs"]
    assert timing["curveSolvingMs"] > 0.0
    assert timing["samplingMs"] > 0.0


def testProgressCallbackReportsEveryGroup():
    reported = []
    lxml = buildLscslDict(600.0, 100.0, 100.0, 30.0, 500.0)
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": 0.4, "lMinM": 25.0,
                                          "modeLcl": "none", "modeLscsl": "shiftArc"},
                                   lambda done, total: reported.append((done, total)))
    optimizer.run()
    assert reported == [(index + 1, len(optimizer.groups)) for index in range(len(optimizer.groups))]


@pytest.mark.slow
def testSingleGroupSolvesWellUnderTheOldRuntime():
    # The pre-optimization solver needed 7.7 s for this exact case
    lxml = buildLscslDict(600.0, 100.0, 100.0, 30.0, 500.0)
    started = time.perf_counter()
    AlignmentOptimizer(lxml, {"dMaxM": 0.4, "lMinM": 25.0,
                              "modeLcl": "none", "modeLscsl": "shiftAndExtend"}).run()
    elapsedMs = (time.perf_counter() - started) * 1000.0
    assert elapsedMs < 500.0, f"single group took {elapsedMs:.0f} ms"


# ---------------------------------------------------------------------------
# Fixture capture
# ---------------------------------------------------------------------------

# Output fields the solver produces, everything else in a record is solver input
GOLDEN_RESULT_FIELDS = ("status", "radiusNewM", "spiralLengthsNewM", "slewMaxM", "startKm", "endKm",
                        "maxSlewM", "maxSlewStationKm", "meanSlewCurvedM", "shiftedLengthKm")


# Replay every stored case and write back what the current solver produces for it
def captureGolden():
    records = loadGolden()
    for record in records:
        summary = replayRecord(record)
        group = summary["groups"][0]
        for field in GOLDEN_RESULT_FIELDS:
            if field in group:
                record[field] = group[field]
            elif field in summary:
                record[field] = summary[field]
    with open(GOLDEN_PATH, "w", encoding="utf-8") as handle:
        json.dump(records, handle, indent=2)
    return len(records)


# Only re-run this after a deliberate behaviour change, and diff the result before keeping it
if __name__ == "__main__":
    print("recaptured %d golden records" % captureGolden())
