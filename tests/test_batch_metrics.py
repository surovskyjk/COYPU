import numpy as np
import pytest
import batch_metrics


def testHasData():
    assert batch_metrics.hasData([1, 2]) is True
    assert batch_metrics.hasData([]) is False
    assert batch_metrics.hasData(None) is False


def testFormatDuration():
    assert batch_metrics.formatDuration(125.0) == "02:05"
    assert batch_metrics.formatDuration(None) == batch_metrics.NO_DATA_PLACEHOLDER
    assert batch_metrics.formatDuration(None, "n/a") == "n/a"


def testStopsListSkipsMalformedRows():
    dataStorage = {"settingsData": {"trainStops": [[0.0, 30.0, "A"], ["bad"], [5.0, 20.0]]}}
    stops = batch_metrics.stopsList(dataStorage)
    assert stops == [(0.0, 30.0, "A"), (5.0, 20.0, "")]


def testComputeTrackLengthKm():
    dataStorage = {"LandXML": {"stationHorizontal": np.array([0.0, 0.5, 0.5, 10.0])}}
    assert batch_metrics.computeTrackLengthKm(dataStorage) == pytest.approx(10.0)
    assert batch_metrics.computeTrackLengthKm({"LandXML": {}}) is None


def testTravelTimeSectionsComputesLegsAndTotals():
    dataStorage = {
        "kinematicsStationM_0": np.array([0.0, 1000.0, 2000.0, 3000.0]),
        "kinematicsTimeS_0": np.array([0.0, 60.0, 130.0, 200.0]),
        "settingsData": {"trainStops": [[0.0, 0.0, "A"], [1.0, 10.0, "B"], [3.0, 0.0, "C"]]},
    }
    totalTime, originDestTime, legs = batch_metrics.computeTravelTimeSections(dataStorage, 0)
    assert totalTime == pytest.approx(200.0)
    assert len(legs) == 2
    assert legs[0][0] == "A → B"


def testLegMaxSpeedTakesTheHighestSampleBetweenTheTwoStops():
    stationsM = np.array([0.0, 1000.0, 2000.0, 3000.0])
    speedsMs = np.array([10.0, 20.0, 30.0, 15.0])

    assert batch_metrics.legMaxSpeedKmh(stationsM, speedsMs, 1.0, 3.0) == pytest.approx(108.0)
    assert batch_metrics.legMaxSpeedKmh(stationsM, speedsMs, 0.0, 1.0) == pytest.approx(72.0)
    # A reversed run reads the same samples whichever stop comes first
    assert batch_metrics.legMaxSpeedKmh(stationsM[::-1], speedsMs[::-1], 3.0, 1.0) == pytest.approx(108.0)


def testLegMaxSpeedIsMissingOutsideTheRunOrWithoutSpeeds():
    stationsM = np.array([0.0, 1000.0, 2000.0])
    speedsMs = np.array([10.0, 20.0, 30.0])

    assert batch_metrics.legMaxSpeedKmh(stationsM, speedsMs, 1.0, 2.5) is None
    assert batch_metrics.legMaxSpeedKmh(stationsM, None, 0.0, 1.0) is None
    assert batch_metrics.legMaxSpeedKmh(stationsM, speedsMs[:2], 0.0, 1.0) is None


def testResampleSeriesInterpolatesAndPadsWithNan():
    stationsKm = [0.0, 1.0, 2.0]
    values = [0.0, 10.0, 20.0]
    grid = [0.0, 0.5, 3.0]
    result = batch_metrics.resampleSeries(stationsKm, values, grid)
    assert result[0] == pytest.approx(0.0)
    assert result[1] == pytest.approx(5.0)
    assert np.isnan(result[2])


def testComputeVariantMetricsCollectsScalars():
    dataStorage = {
        "LandXML": {
            "stationHorizontal": np.array([0.0, 5.0]),
            "cDef150": np.array([50.0, -80.0]),
            "cantPossible": np.array([100.0, -120.0]),
            "util_D_150": np.array([0.5, 0.9]),
            "util_I_150": np.array([0.6, 0.95]),
            "limitReachedD_150": np.array([False, True]),
            "limitReachedI_150": np.array([True, True]),
        },
        "speedLimits150": np.array([100.0, 140.0]),
        "kinematicsSpeedM_0": np.array([10.0, 20.0]),
        "kinematicsStationM_0": np.array([0.0, 5000.0]),
        "kinematicsTimeS_0": np.array([0.0, 300.0]),
        "settingsData": {"trainStops": []},
    }
    metrics = batch_metrics.computeVariantMetrics(dataStorage, vehicleIndex=0, designProfileSuffix="150")
    assert metrics["trackLengthKm"] == pytest.approx(5.0)
    assert metrics["maxSpeedDesignKmh"] == pytest.approx(140.0)
    assert metrics["maxSpeedActualKmh"] == pytest.approx(72.0)
    assert metrics["maxCantDefMm"] == pytest.approx(80.0)
    assert metrics["maxCantMm"] == pytest.approx(120.0)
    assert metrics["limitCountD"] == 1
    assert metrics["limitCountI"] == 2
    assert metrics["maxSlewM"] is None
    assert metrics["optimizedGroupCount"] is None


def testComputeOptimizationMetricsAbsentSummaryReturnsAllNone():
    metrics = batch_metrics.computeOptimizationMetrics({})
    assert all(value is None for value in metrics.values())


def testComputeOptimizationMetricsFromSummary():
    lxml = {
        "optimizationSummary": {
            "optimizedGroupCount": 2, "skippedGroupCount": 1, "maxSlewM": 0.45, "meanSlewM": 0.30,
            "groups": [
                {"status": "optOk", "radiusOldM": 300.0, "radiusNewM": 320.0,
                 "spiralLengthsOldM": [60.0, 60.0], "spiralLengthsNewM": [80.0, 70.0]},
                {"status": "optOk", "radiusOldM": 400.0, "radiusNewM": 410.0,
                 "spiralLengthsOldM": [50.0, 50.0], "spiralLengthsNewM": [50.0, 55.0]},
                {"status": "optSkipLMinViolated", "radiusOldM": None, "radiusNewM": None},
            ],
        }
    }
    metrics = batch_metrics.computeOptimizationMetrics(lxml)
    assert metrics["optimizedGroupCount"] == 2
    assert metrics["skippedGroupCount"] == 1
    assert metrics["maxSlewM"] == pytest.approx(0.45)
    assert metrics["minRadiusOldM"] == pytest.approx(300.0)
    assert metrics["minRadiusNewM"] == pytest.approx(320.0)
    assert metrics["spiralLengthGainM"] == pytest.approx((80 - 60) + (70 - 60) + (50 - 50) + (55 - 50))
