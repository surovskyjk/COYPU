"""
Regression guard for the TTP travel times that used to evaluate to zero.

An out of range stop used to snap onto a simulated endpoint with no distance check, so every
section collapsed to a fabricated 00:00 instead of reporting that it had no data.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import numpy as np

import batch_metrics


# A two vehicle-free storage covering chainage 0..3 km with one second per metre
def simulatedStorage(stops):
    return {
        "kinematicsStationM_0": np.array([0.0, 1000.0, 2000.0, 3000.0]),
        "kinematicsTimeS_0": np.array([0.0, 60.0, 120.0, 180.0]),
        "settingsData": {"trainStops": stops},
    }


def testLookupReturnsNoneOutsideTheSimulatedRange():
    stationsM = np.array([0.0, 1000.0, 2000.0])
    timesS = np.array([0.0, 60.0, 120.0])
    assert batch_metrics.lookupTimeAtStation(stationsM, timesS, 50.0) is None


def testLookupStillMatchesWithinTheTolerance():
    stationsM = np.array([0.0, 1000.0, 2000.0])
    timesS = np.array([0.0, 60.0, 120.0])
    # 1.5 m off grid is inside the 2.0 m window the vehicle report has always used
    assert batch_metrics.lookupTimeAtStation(stationsM, timesS, 1.0015) == 60.0
    assert batch_metrics.lookupTimeAtStation(stationsM, timesS, 1.0030) is None


def testOutOfRangeStopsReportNoDataInsteadOfZero():
    # TTP chainages against an alignment stationed from zero, the exact reported failure
    storage = simulatedStorage([[50.0, 0.0, "A"], [60.0, 60.0, "B"], [70.0, 0.0, "C"]])
    totalTime, originDestTime, legs = batch_metrics.computeTravelTimeSections(storage, 0)

    assert totalTime == 180.0
    assert originDestTime is None
    assert batch_metrics.formatDuration(originDestTime, "No data") == "No data"
    # The rows survive so the gap is visible, rather than the table silently emptying
    assert [label for label, _ in legs] == ["A → B", "B → C"]
    assert all(legTime is None for _, legTime in legs)
    assert all(batch_metrics.formatDuration(legTime, "No data") == "No data" for _, legTime in legs)


def testInRangeStopsStillComputeRealSections():
    storage = simulatedStorage([[0.0, 0.0, "A"], [1.0, 0.0, "B"], [3.0, 0.0, "C"]])
    _, originDestTime, legs = batch_metrics.computeTravelTimeSections(storage, 0)

    assert originDestTime == 180.0
    assert [legTime for _, legTime in legs] == [60.0, 120.0]


def testSimulatedStopsWinOverTheEnteredOnes():
    storage = simulatedStorage([[9.0, 0.0, "entered"]])
    assert batch_metrics.stopsList(storage) == [(9.0, 0.0, "entered")]

    # The engine ran against projected chainages, so those are the ones the statistics must read
    storage["simulatedTrainStops"] = [[1.0, 0.0, "projected"]]
    assert batch_metrics.stopsList(storage) == [(1.0, 0.0, "projected")]


# The same corridor driven against the stationing, times still increasing from the first stop reached
def reversedStorage(stops):
    return {
        "kinematicsStationM_0": np.array([3000.0, 2000.0, 1000.0, 0.0]),
        "kinematicsTimeS_0": np.array([0.0, 60.0, 120.0, 180.0]),
        "settingsData": {"trainStops": stops},
    }


def testDirectionSignFollowsTheSimulatedSamples():
    assert batch_metrics.runDirectionSign(np.array([0.0, 1000.0])) == 1.0
    assert batch_metrics.runDirectionSign(np.array([1000.0, 0.0])) == -1.0
    # A single sample or none at all cannot imply a direction, so the forward default stands
    assert batch_metrics.runDirectionSign(np.array([5.0])) == 1.0
    assert batch_metrics.runDirectionSign(None) == 1.0


def testReversedRunReportsPositiveTimesForAscendingStops():
    storage = reversedStorage([[0.0, 0.0, "A"], [1.0, 0.0, "B"], [3.0, 0.0, "C"]])
    _, originDestTime, legs = batch_metrics.computeTravelTimeSections(storage, 0)

    # The train reaches C first, so the journey reads C to A and never collapses to a zero
    assert originDestTime == 180.0
    assert [label for label, _ in legs] == ["C → B", "B → A"]
    assert [legTime for _, legTime in legs] == [120.0, 60.0]


def testDescendingCsvOrderIsHandledOnAForwardRun():
    # The timetable lists the stations backwards while the train drives with the stationing
    storage = simulatedStorage([[3.0, 0.0, "C"], [1.0, 0.0, "B"], [0.0, 0.0, "A"]])
    _, originDestTime, legs = batch_metrics.computeTravelTimeSections(storage, 0)

    assert originDestTime == 180.0
    assert [label for label, _ in legs] == ["A → B", "B → C"]
    assert [legTime for _, legTime in legs] == [60.0, 120.0]


def testDescendingCsvOrderOnAReversedRunKeepsTheListedOrder():
    storage = reversedStorage([[3.0, 0.0, "C"], [1.0, 0.0, "B"], [0.0, 0.0, "A"]])
    _, originDestTime, legs = batch_metrics.computeTravelTimeSections(storage, 0)

    assert originDestTime == 180.0
    assert [label for label, _ in legs] == ["C → B", "B → A"]
    assert [legTime for _, legTime in legs] == [120.0, 60.0]
