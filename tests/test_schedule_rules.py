# Scheduled travel time: margins, one time rounding and the largest remainder split over the legs

import pytest

import schedule_rules

NO_MARGIN = {"percent": 0.0, "minutesPer100Km": 0.0, "fixedMinutes": 0.0}


# --- quantisation ---

@pytest.mark.parametrize("valueS,expected", [
    (44.9, 30.0), (45.0, 60.0), (45.1, 60.0), (75.0, 90.0), (15.0, 30.0), (14.9, 0.0),
])
def testNearestRoundsHalfUpRatherThanToEven(valueS, expected):
    assert schedule_rules.quantizeSeconds(valueS, 30.0, "nearest") == pytest.approx(expected)


@pytest.mark.parametrize("valueS,expected", [(30.0, 30.0), (30.1, 60.0), (59.9, 60.0), (0.0, 0.0)])
def testRoundingUp(valueS, expected):
    assert schedule_rules.quantizeSeconds(valueS, 30.0, "up") == pytest.approx(expected)


@pytest.mark.parametrize("valueS,expected", [(30.0, 30.0), (59.9, 30.0), (60.0, 60.0), (29.9, 0.0)])
def testRoundingDown(valueS, expected):
    assert schedule_rules.quantizeSeconds(valueS, 30.0, "down") == pytest.approx(expected)


def testFloatNoiseDoesNotMoveAValueAcrossABoundary():
    noisy = 90.0 + 1e-12
    assert schedule_rules.quantizeSeconds(noisy, 30.0, "up") == pytest.approx(90.0)
    assert schedule_rules.quantizeSeconds(90.0 - 1e-12, 30.0, "down") == pytest.approx(90.0)


# --- the whole cell ---

def testPercentageAppliesToRunningTimeOnly():
    result = schedule_rules.computeScheduledTimes(
        [600.0, 600.0], 120.0, 40.0, {"percent": 10.0, "minutesPer100Km": 0.0, "fixedMinutes": 0.0},
        roundingStepMin=0.5, roundingMode="nearest")

    # 1200 s of running becomes 1320 s, the 120 s dwell passes through unchanged
    assert result["scheduledOriginDestS"] == pytest.approx(1440.0)
    assert result["scheduledRunningS"] == pytest.approx(1320.0)


def testDistanceAndFixedMarginsAreAddedInMinutes():
    margin = {"percent": 0.0, "minutesPer100Km": 3.0, "fixedMinutes": 1.0}

    result = schedule_rules.computeScheduledTimes([1800.0], 0.0, 100.0, margin, 0.5, "nearest")

    # 3 min per 100 km over 100 km plus 1 min fixed is 4 min on top of 30 min
    assert result["scheduledOriginDestS"] == pytest.approx(34 * 60.0)


@pytest.mark.parametrize("legTimes,dwellS", [
    ([300.0, 420.0, 180.0], 60.0),
    ([301.7, 422.3, 180.9], 45.0),
    ([301.7, 422.3, 180.9], 47.3),
    ([100.0], 0.0),
    ([55.5, 55.5, 55.5, 55.5], 100.0),
])
def testLegsPlusScheduledDwellsAlwaysAddUpToTheTotal(legTimes, dwellS):
    for roundingMode in schedule_rules.ROUNDING_MODES:
        result = schedule_rules.computeScheduledTimes(
            legTimes, dwellS, 25.0, {"percent": 7.0, "minutesPer100Km": 1.0, "fixedMinutes": 0.5},
            roundingStepMin=0.5, roundingMode=roundingMode)

        assert sum(result["scheduledLegsS"]) + sum(result["scheduledDwellsS"]) == pytest.approx(
            result["scheduledOriginDestS"], abs=1e-6)
        assert len(result["scheduledDwellsS"]) == len(legTimes) - 1
        assert all(leg >= 0.0 for leg in result["scheduledLegsS"])


def testLegsAreWholeStepsWhenDwellsAreMultiplesOfTheStep():
    margin = {"percent": 10.0, "minutesPer100Km": 0.0, "fixedMinutes": 0.0}
    result = schedule_rules.computeScheduledTimes([301.7, 422.3, 180.9], 60.0, 20.0, margin, 0.5, "up")

    assert result["isLegRoundingRelaxed"] is False
    for leg in result["scheduledLegsS"]:
        assert leg % 30.0 == pytest.approx(0.0, abs=1e-6)
    assert result["scheduledOriginDestS"] % 30.0 == pytest.approx(0.0, abs=1e-6)


def testNonQuantisedDwellIsScheduledInWholeSteps():
    result = schedule_rules.computeScheduledTimes([300.0, 300.0], 47.0, 10.0, NO_MARGIN, 0.5, "nearest")

    # No leg absorbs the fraction of the dwell, the dwell itself goes onto the grid
    for valueS in result["scheduledLegsS"] + result["scheduledDwellsS"]:
        assert valueS % 30.0 == pytest.approx(0.0, abs=1e-6)
    assert result["scheduledDwellsS"] == [pytest.approx(60.0)]
    assert sum(result["scheduledLegsS"]) + 60.0 == pytest.approx(result["scheduledOriginDestS"])


def testLargestRemainderGivesTheExtraStepToTheBiggestRemainder():
    steps, ranking = schedule_rules.apportionSteps(10, [0.34, 0.33, 0.33])

    assert sum(steps) == 10
    assert steps == [4, 3, 3]
    assert ranking[0] == 0


def testSingleLegTakesTheWholeRunningTime():
    result = schedule_rules.computeScheduledTimes([1010.0], 0.0, 50.0, NO_MARGIN, 0.5, "nearest")

    assert result["scheduledLegsS"] == [pytest.approx(1020.0)]
    assert result["scheduledOriginDestS"] == pytest.approx(1020.0)
    assert result["scheduledDwellsS"] == []
    assert result["isLegRoundingRelaxed"] is False


def testSingleLegIsRaisedWhenRoundingToNearestWouldCutIt():
    # 1000 s rounds to 990 s, below the raw time, so the run takes the next step instead
    result = schedule_rules.computeScheduledTimes([1000.0], 0.0, 50.0, NO_MARGIN, 0.5, "nearest")

    assert result["scheduledLegsS"] == [pytest.approx(1020.0)]
    assert result["scheduledOriginDestS"] == pytest.approx(1020.0)
    assert result["isLegRoundingRelaxed"] is True


def testZeroRawRunningTimeSplitsEqually():
    margin = {"percent": 0.0, "minutesPer100Km": 0.0, "fixedMinutes": 3.0}

    result = schedule_rules.computeScheduledTimes([0.0, 0.0, 0.0], 0.0, 10.0, margin, 0.5, "nearest")

    assert result["scheduledOriginDestS"] == pytest.approx(180.0)
    assert result["scheduledLegsS"] == [pytest.approx(60.0)] * 3


def testNoLegsGivesNothing():
    result = schedule_rules.computeScheduledTimes([], 0.0, 0.0, NO_MARGIN)
    assert result["scheduledOriginDestS"] is None


def testRoundedTotalNeverFallsBelowTheDwellOfTheJourney():
    result = schedule_rules.computeScheduledTimes([1.0, 1.0], 100.0, 1.0, NO_MARGIN, 1.0, "down")
    assert result["scheduledOriginDestS"] >= 100.0
    assert all(leg >= 0.0 for leg in result["scheduledLegsS"])


# --- settings and cells ---

def testSettingsAreNormalizedOverTheDefaults():
    normalized = schedule_rules.normalizeScheduleSettings({
        "recoveryMargins": {"Sp": {"percent": "8.5"}, "Ex": {"percent": -3.0}},
        "roundingStepMin": 0,
        "roundingMode": "sideways",
    })

    assert normalized["recoveryMargins"]["Sp"]["percent"] == 8.5
    assert normalized["recoveryMargins"]["Ex"]["percent"] == schedule_rules.DEFAULT_MARGIN["percent"]
    assert normalized["recoveryMargins"]["Os"] == schedule_rules.DEFAULT_MARGIN
    assert normalized["roundingStepMin"] == schedule_rules.DEFAULT_ROUNDING_STEP_MIN
    assert normalized["roundingMode"] == schedule_rules.DEFAULT_ROUNDING_MODE
    assert schedule_rules.normalizeScheduleSettings(None) == schedule_rules.defaultScheduleSettings()


def buildCell(status="ok"):
    return {
        "patternKey": "Sp", "status": status,
        "sections": [
            {"rawRunS": 600.0, "dwellAtToS": 60.0, "lengthKm": 20.0},
            {"rawRunS": 900.0, "dwellAtToS": 30.0, "lengthKm": 30.0},
        ],
    }


def testCellUsesTheMarginOfItsOwnPattern():
    settings = schedule_rules.defaultScheduleSettings()
    settings["recoveryMargins"]["Sp"]["percent"] = 20.0
    settings["recoveryMargins"]["Os"]["percent"] = 0.0

    scheduled = schedule_rules.scheduleCell(buildCell(), settings)

    # 1500 s of running at +20 % plus the 60 s dwell of the intermediate stop, the final dwell is not counted
    assert scheduled["scheduledOriginDestS"] == pytest.approx(1860.0)
    assert sum(scheduled["scheduledLegsS"]) + 60.0 == pytest.approx(1860.0)


def testCellWithoutResultsGivesNoSchedule():
    assert schedule_rules.scheduleCell(buildCell("notCertified"), None) is None
    emptyCell = buildCell()
    emptyCell["sections"] = []
    assert schedule_rules.scheduleCell(emptyCell, None) is None


# --- legs never shorter than the train needs ---

def testLegIsNeverScheduledBelowItsRawRunningTime():
    # Raw 74 s on a 30 s grid used to come out as 60 s with the plain largest remainder split
    margin = {"percent": 12.0, "minutesPer100Km": 0.0, "fixedMinutes": 0.0}
    result = schedule_rules.computeScheduledTimes([74.0, 300.0, 200.0], 30.0, 20.0, margin, 0.5, "nearest")

    assert result["isLegRoundingRelaxed"] is False
    for scheduledS, rawS in zip(result["scheduledLegsS"], [74.0, 300.0, 200.0]):
        assert scheduledS >= rawS - 1e-6
    assert sum(result["scheduledLegsS"]) + 30.0 == pytest.approx(result["scheduledOriginDestS"])


def testTooShortRoundedRunIsRaisedToTheFewestStepsThatKeepEveryLeg():
    result = schedule_rules.computeScheduledTimes([301.7, 422.3, 180.9], 60.0, 20.0, NO_MARGIN, 0.5, "up")

    # 964.9 s rounds up to 990 s, but the legs rounded up alone need 990 s before the 60 s dwell
    assert result["isLegRoundingRelaxed"] is True
    assert result["scheduledLegsS"] == [pytest.approx(330.0), pytest.approx(450.0), pytest.approx(210.0)]
    assert result["scheduledDwellsS"] == [pytest.approx(60.0), pytest.approx(0.0)]
    assert result["scheduledOriginDestS"] == pytest.approx(1050.0)


# --- dwells on the step grid ---

def testShortDwellsAreRoundedDownWhenTheNextLegsCoverThem():
    # Every leg rounded up gains 25, 29 and 20 s, enough to take back both 15 s stops
    assert schedule_rules.scheduleDwellSteps([95, 61, 100], [15, 15], 30) == ([4, 3, 4], [0, 0])


def testShortDwellIsRoundedUpWhenTheNextLegHasNoSlack():
    # The first two legs are whole steps, so the first stop keeps its 15 s as a whole step and the second
    # stop can then give its 15 s back
    assert schedule_rules.scheduleDwellSteps([90, 60, 100], [15, 15], 30) == ([3, 2, 4], [1, 0])


def testWholeStepDwellsStayAsTheyAre():
    assert schedule_rules.scheduleDwellSteps([95, 61, 100], [30, 60], 30) == ([4, 3, 4], [1, 2])


def testWithoutStopDwellsTheWholeDwellIsTakenAtTheFirstStop():
    aggregated = schedule_rules.computeScheduledTimes([100.0, 100.0, 100.0], 45.0, 3.0, NO_MARGIN, 0.5, "up")
    explicit = schedule_rules.computeScheduledTimes([100.0, 100.0, 100.0], 45.0, 3.0, NO_MARGIN, 0.5, "up",
                                                    [45.0, 0.0])

    assert aggregated == explicit
    assert len(aggregated["scheduledDwellsS"]) == 2


def testOnceRoundedRunIsKeptWhenTheGridFits():
    margin = {"percent": 40.0, "minutesPer100Km": 0.0, "fixedMinutes": 0.0}
    result = schedule_rules.computeScheduledTimes([95.0, 61.0, 100.0], 30.0, 5.0, margin, 0.5, "nearest",
                                                  [15.0, 15.0])

    # 256 s at 40 % plus 30 s rounds once to 390 s, the legs rounded up need 330 s and the two spare steps
    # go to the legs by their raw time
    assert result["isLegRoundingRelaxed"] is False
    assert result["scheduledOriginDestS"] == pytest.approx(390.0)
    assert result["scheduledDwellsS"] == [pytest.approx(0.0), pytest.approx(0.0)]
    assert result["scheduledLegsS"] == [pytest.approx(150.0), pytest.approx(90.0), pytest.approx(150.0)]


def testRaisedFlagMeansTheTotalIsAboveTheOnceRoundedRun():
    result = schedule_rules.computeScheduledTimes([100.0], 0.0, 1.0, {"percent": 4}, 0.5, "nearest", [])

    # 104 s rounds once to 90 s, below the raw 100 s, so the run is raised to the next step
    assert result["scheduledOriginDestS"] == 120.0
    assert result["isLegRoundingRelaxed"] is True


def assertTimetableNeverBelowTheRawRun(result, legTimes, dwellsS, stepS):
    legs = result["scheduledLegsS"]
    dwells = result["scheduledDwellsS"]
    for valueS in legs + dwells + [result["scheduledOriginDestS"]]:
        assert valueS / stepS == pytest.approx(round(valueS / stepS), abs=1e-6)
    assert sum(legs) + sum(dwells) == pytest.approx(result["scheduledOriginDestS"], abs=1e-6)
    # Every stretch from a departure to a later arrival, with the dwells in between
    for first in range(len(legs)):
        for last in range(first, len(legs)):
            scheduledS = sum(legs[first:last + 1]) + sum(dwells[first:last])
            rawS = sum(legTimes[first:last + 1]) + sum(dwellsS[first:last])
            assert scheduledS >= rawS - 1e-6


def testRandomizedSplitsKeepTheSumAndTheRawFloor():
    import random
    generator = random.Random(20260615)
    keptCount = 0
    for _ in range(600):
        legTimes = [generator.uniform(20.0, 900.0) for _ in range(generator.randint(1, 8))]
        dwellsS = [generator.choice([0.0, 15.0, 30.0, 47.3, 60.0, 90.0]) for _ in legTimes[:-1]]
        margin = {"percent": generator.uniform(0.0, 25.0), "minutesPer100Km": generator.uniform(0.0, 4.0),
                  "fixedMinutes": generator.uniform(0.0, 3.0)}
        stepMin = generator.choice([0.25, 0.5, 1.0])
        roundingMode = generator.choice(schedule_rules.ROUNDING_MODES)

        result = schedule_rules.computeScheduledTimes(legTimes, sum(dwellsS), 60.0, margin, stepMin,
                                                      roundingMode, dwellsS)

        assertTimetableNeverBelowTheRawRun(result, legTimes, dwellsS, stepMin * 60.0)
        unroundedS = (sum(legTimes) * (1.0 + margin["percent"] / 100.0)
                      + 60.0 * (margin["minutesPer100Km"] * 60.0 / 100.0 + margin["fixedMinutes"])
                      + sum(dwellsS))
        onceRoundedS = max(schedule_rules.quantizeSeconds(unroundedS, stepMin * 60.0, roundingMode),
                           schedule_rules.quantizeSeconds(sum(dwellsS), stepMin * 60.0, "up"))
        # The once rounded run is only ever raised, and only when the flag says so
        if result["isLegRoundingRelaxed"]:
            assert result["scheduledOriginDestS"] > onceRoundedS
        else:
            keptCount += 1
            assert result["scheduledOriginDestS"] == pytest.approx(onceRoundedS)
    # With these margins most random cells keep the once rounded run
    assert keptCount > 300
