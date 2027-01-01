"""
Unit tests for the lateral slew profile, the optimized calculation pipeline and the slew report.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import copy

import numpy as np

import geometry_engine
import optimization_runner
import slew_report
from default_values import defVal
from geometry_engine import AlignmentOptimizer
from test_alignment_optimizer import buildLclDict, buildLscslDict


def runOptimizer(lxml, mode="shiftAndExtend", dMaxM=0.5, lMinM=25.0, modeLcl="none"):
    optimizer = AlignmentOptimizer(lxml, {"dMaxM": dMaxM, "lMinM": lMinM,
                                          "modeLcl": modeLcl, "modeLscsl": mode})
    return optimizer.run()


# Build a data storage the geometry engine and the vehicle engine can both consume
def buildStorage(lxml):
    lxml = copy.deepcopy(lxml)
    lxml["cant"] = np.zeros(len(lxml["stationHorizontal"]))
    lxml["stationCant"] = np.array(lxml["stationHorizontal"], dtype=float)
    return {"settingsData": copy.deepcopy(defVal), "defaultProfile": "I150", "LandXML": lxml}


# ---------------------------------------------------------------------------
# Slew profile arrays
# ---------------------------------------------------------------------------

def testSlewProfileIsEmittedForAnOptimizedGroup():
    summary, _ = runOptimizer(buildLscslDict(600.0, 100.0, 100.0, 30.0, 400.0))
    assert summary["optimizedGroupCount"] == 1
    assert len(summary["slewProfileStationKm"]) > 0
    assert len(summary["slewProfileStationKm"]) == len(summary["slewProfileOffsetMm"])
    assert np.all(np.isfinite(summary["slewProfileOffsetMm"]))


def testSlewProfilePeakMatchesReportedMaximum():
    summary, _ = runOptimizer(buildLscslDict(600.0, 100.0, 100.0, 30.0, 400.0))
    peakMm = float(np.max(np.abs(summary["slewProfileOffsetMm"])))
    np.testing.assert_allclose(peakMm, summary["maxSlewM"] * 1000.0, rtol=1e-6)


def testSlewProfileStationsAreMonotonic():
    summary, _ = runOptimizer(buildLscslDict(600.0, 100.0, 100.0, 30.0, 400.0))
    stations = summary["slewProfileStationKm"]
    assert np.all(np.diff(stations) >= -1e-12)


def testSlewProfileSpansTheOptimizedGroupAndReturnsToZero():
    summary, _ = runOptimizer(buildLscslDict(600.0, 100.0, 100.0, 30.0, 400.0))
    group = summary["groups"][0]
    stations = summary["slewProfileStationKm"]
    offsets = summary["slewProfileOffsetMm"]
    assert stations[0] == group["startKm"]
    assert stations[-1] == group["endKm"]
    # Zero anchors at both ends keep the plotted curve flat between groups
    assert offsets[0] == 0.0 and offsets[-1] == 0.0


def testSlewIsPositiveWhenTheRadiusIsEnlarged():
    # Positive slew points towards the centre of curvature, away from the PI apex, so R grows
    summary, _ = runOptimizer(buildLscslDict(600.0, 100.0, 100.0, 30.0, 400.0), mode="shiftArc")
    group = summary["groups"][0]
    assert group["radiusNewM"] > group["radiusOldM"]
    offsets = summary["slewProfileOffsetMm"]
    assert offsets[int(np.argmax(np.abs(offsets)))] > 0.0


def testSlewPeakStationLiesInsideItsGroup():
    summary, _ = runOptimizer(buildLscslDict(600.0, 100.0, 100.0, 30.0, 400.0))
    group = summary["groups"][0]
    assert group["startKm"] <= group["slewMaxStationKm"] <= group["endKm"]
    assert group["startKm"] <= summary["maxSlewStationKm"] <= group["endKm"]


def testSkippedRunProducesNoProfile():
    summary, optimizedElements = runOptimizer(buildLscslDict(600.0, 100.0, 100.0, 30.0, 400.0),
                                              mode="none")
    assert optimizedElements is None
    assert summary["optimizedGroupCount"] == 0
    assert len(summary["slewProfileStationKm"]) == 0
    assert summary["maxSlewStationKm"] is None
    assert summary["shiftedLengthKm"] == 0.0


def testShiftedLengthNeverExceedsEvaluatedLength():
    summary, _ = runOptimizer(buildLscslDict(600.0, 100.0, 100.0, 30.0, 400.0))
    assert 0.0 < summary["shiftedLengthKm"] <= summary["evaluatedLengthKm"]
    assert 0.0 < summary["shiftedLengthPercent"] <= 100.0


def testEveryGroupCarriesTheReportColumns():
    summary, _ = runOptimizer(buildLclDict(600.0, 30.0, 400.0), modeLcl="none")
    for group in summary["groups"]:
        for columnKey in ("elementPattern", "slewMaxStationKm", "startKm", "endKm", "status"):
            assert columnKey in group
    assert summary["groups"][0]["elementPattern"] == "L-C-L"


# ---------------------------------------------------------------------------
# Baseline immutability
# ---------------------------------------------------------------------------

def testOptimizerLeavesBaselineArraysUntouched():
    lxml = buildLscslDict(600.0, 100.0, 100.0, 30.0, 400.0)
    baseline = {key: copy.deepcopy(value) for key, value in lxml.items()}
    runOptimizer(lxml)
    for key in ("stationHorizontal", "curvature", "curvatureSign", "curveRadius", "spiralLength"):
        np.testing.assert_array_equal(np.asarray(lxml[key]), np.asarray(baseline[key]))


def testPipelineNeverWritesIntoTheCallersStorage():
    storage = buildStorage(buildLscslDict(400.0, 80.0, 80.0, 40.0, 600.0))
    baselineCurvature = copy.deepcopy(storage["LandXML"]["curvature"])

    workerStorage = optimization_runner.buildOptimizationStorage(storage)
    optimization_runner.runOptimizedPipeline(
        workerStorage, {"dMaxM": 0.6, "lMinM": 25.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"},
        "design", "EPSG:5514")

    np.testing.assert_array_equal(np.asarray(storage["LandXML"]["curvature"]),
                                  np.asarray(baselineCurvature))
    assert not [key for key in storage["LandXML"] if key.endswith("New")]
    assert "speedLimits150" not in storage


# ---------------------------------------------------------------------------
# Optimized calculation pipeline
# ---------------------------------------------------------------------------

def testPipelineProducesADifferentSpeedProfile():
    storage = buildStorage(buildLscslDict(400.0, 80.0, 80.0, 40.0, 600.0))

    baselineStorage = copy.deepcopy(storage)
    geometry_engine.GeometryCalculator(baselineStorage).runCalculationLoop()
    baselineSpeed = np.asarray(baselineStorage["speedLimits150"], dtype=float)

    workerStorage = optimization_runner.buildOptimizationStorage(storage)
    payload = optimization_runner.runOptimizedPipeline(
        workerStorage, {"dMaxM": 0.6, "lMinM": 25.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"},
        "design", "EPSG:5514")

    assert payload["hasOptimizedGeometry"]
    optimizedSpeed = np.asarray(payload["results"]["speedProfiles"]["150"]["speedLimits"], dtype=float)
    assert optimizedSpeed.size > 0
    assert not np.array_equal(baselineSpeed, optimizedSpeed)


def testPipelineProducesKinematicsForTheOptimizedProfile():
    storage = buildStorage(buildLscslDict(400.0, 80.0, 80.0, 40.0, 600.0))
    workerStorage = optimization_runner.buildOptimizationStorage(storage)
    payload = optimization_runner.runOptimizedPipeline(
        workerStorage, {"dMaxM": 0.6, "lMinM": 25.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"},
        "design", "EPSG:5514")

    results = payload["results"]
    assert results["vehicleCount"] >= 1
    times = results["kinematics"][0]["kinematicsTimeS"]
    assert times is not None and len(times) > 1
    assert float(times[-1]) > 0.0


def testPipelineReturnsMapOverlayArrays():
    storage = buildStorage(buildLscslDict(400.0, 80.0, 80.0, 40.0, 600.0))
    workerStorage = optimization_runner.buildOptimizationStorage(storage)
    payload = optimization_runner.runOptimizedPipeline(
        workerStorage, {"dMaxM": 0.6, "lMinM": 25.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"},
        "design", "EPSG:5514")

    assert len(payload["alignmentCoordinatesNew"]) > 0
    assert len(payload["denseAlignmentNew"]) > 0
    assert payload["curvatureNew"] is not None


def testPipelineSkipReturnsSummaryOnly():
    storage = buildStorage(buildLscslDict(400.0, 80.0, 80.0, 40.0, 600.0))
    workerStorage = optimization_runner.buildOptimizationStorage(storage)
    payload = optimization_runner.runOptimizedPipeline(
        workerStorage, {"dMaxM": 0.6, "lMinM": 25.0, "modeLcl": "none", "modeLscsl": "none"},
        "design", "EPSG:5514")

    assert payload["hasOptimizedGeometry"] is False
    assert "results" not in payload
    assert payload["summary"]["optimizedGroupCount"] == 0


# ---------------------------------------------------------------------------
# Slew report builders
# ---------------------------------------------------------------------------

def buildOptimizedStorage():
    storage = buildStorage(buildLscslDict(400.0, 80.0, 80.0, 40.0, 600.0))
    workerStorage = optimization_runner.buildOptimizationStorage(storage)
    payload = optimization_runner.runOptimizedPipeline(
        workerStorage, {"dMaxM": 0.6, "lMinM": 25.0, "modeLcl": "none", "modeLscsl": "shiftAndExtend"},
        "design", "EPSG:5514")
    storage["LandXML"]["optimizationSummary"] = payload["summary"]
    return storage


def testReportRowsAreRectangular():
    storage = buildOptimizedStorage()
    headerRow, dataRows = slew_report.buildSlewReportRows(storage, {})
    assert len(headerRow) == len(slew_report.SLEW_COLUMN_KEYS)
    assert len(dataRows) == len(storage["LandXML"]["optimizationSummary"]["groups"])
    for row in dataRows:
        assert len(row) == len(headerRow)


def testReportHandlesMissingOptimization():
    headerRow, dataRows = slew_report.buildSlewReportRows({"LandXML": {}}, {})
    assert len(headerRow) == len(slew_report.SLEW_COLUMN_KEYS)
    assert dataRows == []
    assert slew_report.buildSlewSummaryLines({"LandXML": {}}, {})


def testReportLinesCarryTitleSummaryAndTable():
    storage = buildOptimizedStorage()
    lines = slew_report.buildSlewReportLines(storage, {})
    assert lines[0].startswith("===")
    assert any("km" in line for line in lines)
    # Title, blank, six summary lines, blank, header, rule and at least one data row
    assert len(lines) >= 11


def testChainageFormatting():
    assert slew_report.formatChainage(12.345) == "km 12+345.00"
    assert slew_report.formatChainage(None) == slew_report.NO_VALUE_TEXT
