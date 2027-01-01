# Stop records, the Os / Sp / Ex patterns, the stops CSV and the legacy migration

import copy

import pytest

import default_values
import stops_model


LEGACY_STOPS = [[0.0, 20.0, "Praha"], [12.5, 30.0, "Kolin"], [30.0, 45.0, "Brno"]]


# Four stops on a line, three of them in a municipality large enough for the Sp pattern
def buildRecords():
    return [
        stops_model.buildStopRecord("Start", 0.0, 20.0, "Start town", 12000, stopId="s001"),
        stops_model.buildStopRecord("Small", 5.0, 30.0, "Small town", 800, stopId="s002"),
        stops_model.buildStopRecord("Middle", 10.0, 30.0, "Middle town", 5400, stopId="s003"),
        stops_model.buildStopRecord("End", 20.0, 20.0, "End town", 300, stopId="s004"),
    ]


# --- CSV parsing ---

def testLegacyHeaderIsReadPositionally():
    csvText = "Station,Dwell Time,Name\n0.0,20,Praha\n12.5,30,Kolin\n30.0,45,Brno\n"

    parsed = stops_model.parseStopsCsv(csvText)

    assert parsed["isLegacyFormat"] is True
    assert parsed["hasPatternColumns"] is False
    assert stops_model.patternTrainStops(parsed["records"], "Os") == LEGACY_STOPS
    assert stops_model.patternTrainStops(parsed["records"], "Sp") == [LEGACY_STOPS[0], LEGACY_STOPS[2]]
    assert stops_model.patternTrainStops(parsed["records"], "Ex") == [LEGACY_STOPS[0], LEGACY_STOPS[2]]


def testUnknownHeaderIsReadPositionallyAndNumericFirstRowIsData():
    parsed = stops_model.parseStopsCsv("pos;sec;label\n1,5;10;Alfa\n2;20;Beta\n")
    assert [record["stationingKm"] for record in parsed["records"]] == [1.5, 2.0]
    assert [record["stopName"] for record in parsed["records"]] == ["Alfa", "Beta"]

    headerless = stops_model.parseStopsCsv("3.0,15,Gama\n4.0,25,Delta\n")
    assert [record["stopName"] for record in headerless["records"]] == ["Gama", "Delta"]


def testNewFormatColumnsMayComeInAnyOrder():
    csvText = ("stopInEx,population,stopName,stationingKm,stopInOs,dwellTimeS,municipalityName,stopInSp\n"
               "1,5000,Alfa,0,1,20,Alfa town,1\n"
               "0,300,Beta,10,1,30,Beta town,0\n"
               "1,,Gama,20,0,25,,1\n")

    parsed = stops_model.parseStopsCsv(csvText)

    assert parsed["isLegacyFormat"] is False
    assert parsed["hasPatternColumns"] is True
    alfa, beta, gama = parsed["records"]
    assert (alfa["stopName"], alfa["stationingKm"], alfa["dwellTimeS"], alfa["population"]) == \
        ("Alfa", 0.0, 20.0, 5000)
    assert alfa["municipalityName"] == "Alfa town"
    assert (beta["stopInOs"], beta["stopInSp"], beta["stopInEx"]) == (True, False, False)
    assert (gama["stopInOs"], gama["stopInSp"], gama["stopInEx"]) == (False, True, True)
    assert gama["population"] is None
    assert [record["stopId"] for record in parsed["records"]] == ["s001", "s002", "s003"]


def testSemicolonDelimiterWithDecimalCommas():
    csvText = "stopName;stationingKm;dwellTimeS\nAlfa;1,25;17,5\nBeta;7,5;30\n"

    parsed = stops_model.parseStopsCsv(csvText)

    assert [record["stationingKm"] for record in parsed["records"]] == [1.25, 7.5]
    assert [record["dwellTimeS"] for record in parsed["records"]] == [17.5, 30.0]


def testTabDelimiterIsSniffed():
    parsed = stops_model.parseStopsCsv("stopName\tstationingKm\nAlfa\t1.5\nBeta\t9\n")
    assert [record["stationingKm"] for record in parsed["records"]] == [1.5, 9.0]


@pytest.mark.parametrize("text,expected", [
    ("1", True), ("true", True), ("YES", True), ("ano", True), ("x", True), ("X", True),
    ("0", False), ("false", False), ("No", False), ("ne", False),
    ("", None), ("maybe", None),
])
def testBooleanSpellings(text, expected):
    assert stops_model.parseFlag(text) is expected


def testMissingColumnsGetDefaults():
    parsed = stops_model.parseStopsCsv("stopName,stationingKm\nAlfa,0\nBeta,4\nGama,8\n",
                                       defaultDwellS=45.0)

    assert [record["dwellTimeS"] for record in parsed["records"]] == [45.0, 45.0, 45.0]
    assert [record["stopInOs"] for record in parsed["records"]] == [True, True, True]
    assert [record["stopInEx"] for record in parsed["records"]] == [True, False, True]
    assert all(record["municipalityName"] == "" and record["population"] is None
               for record in parsed["records"])


def testRowsWithoutAStationingAreSkipped():
    parsed = stops_model.parseStopsCsv("stopName,stationingKm\nAlfa,0\nBroken,abc\nGama,8\n")
    assert [record["stopName"] for record in parsed["records"]] == ["Alfa", "Gama"]


def testEmptyTextGivesNoRecords():
    assert stops_model.parseStopsCsv("")["records"] == []


def testSerializedCsvReadsBackIdentically():
    records = buildRecords()
    stops_model.applySpRule(records, 2000)
    records[1]["stopInEx"] = True

    text = stops_model.serializeStopsCsv(records)
    reparsed = stops_model.parseStopsCsv(text)["records"]

    assert text.splitlines()[0] == ("stopName,stationingKm,dwellTimeS,municipalityName,population,"
                                    "stopInOs,stopInSp,stopInEx")
    for original, restored in zip(records, reparsed):
        for key in ("stopName", "stationingKm", "dwellTimeS", "municipalityName", "population",
                    "stopInOs", "stopInSp", "stopInEx"):
            assert restored[key] == original[key]


# --- pattern rules ---

def testSpRuleTakesEndpointsAndPopulousStops():
    records = buildRecords()

    stops_model.applySpRule(records, 2000)

    assert [record["stopInSp"] for record in records] == [True, False, True, True]


def testSpRuleSkipsRowsWithAManualOverride():
    records = buildRecords()
    records[1]["stopInSp"] = True
    records[1]["stopInSpIsManual"] = True
    records[2]["stopInSp"] = False
    records[2]["stopInSpIsManual"] = True

    stops_model.applySpRule(records, 2000)

    assert records[1]["stopInSp"] is True
    assert records[2]["stopInSp"] is False
    # The endpoints carry no override, so they still follow the rule
    assert records[0]["stopInSp"] is True and records[3]["stopInSp"] is True


def testResetOverridesClearsTheFlagAndAppliesTheRule():
    records = buildRecords()
    records[1]["stopInSp"] = True
    records[1]["stopInSpIsManual"] = True

    stops_model.resetSpOverrides(records, 2000)

    assert records[1]["stopInSp"] is False
    assert not any(record["stopInSpIsManual"] for record in records)


def testThresholdChangeMovesTheSpColumn():
    records = buildRecords()

    stops_model.applySpRule(records, 500)
    assert [record["stopInSp"] for record in records] == [True, True, True, True]

    stops_model.applySpRule(records, 100000)
    assert [record["stopInSp"] for record in records] == [True, False, False, True]


def testSpRuleIsIgnoredWhenAutoIsOff():
    records = buildRecords()
    before = [record["stopInSp"] for record in records]
    stops_model.applySpRule(records, 2000, isAuto=False)
    assert [record["stopInSp"] for record in records] == before


def testEndpointsAreTheLowestAndHighestStationing():
    records = list(reversed(buildRecords()))
    assert stops_model.endpointIndices(records) == {0, 3}
    assert stops_model.endpointIndices([]) == set()


def testExplicitSpValueDifferingFromTheRuleBecomesAManualOverride():
    csvText = ("stopName,stationingKm,population,stopInSp\n"
               "Alfa,0,100,1\n"
               "Beta,5,9000,0\n"
               "Gama,10,100,0\n")

    records = stops_model.parseStopsCsv(csvText)["records"]

    # Alfa and Gama are endpoints so the rule says on, Beta is above the threshold so it says on too
    assert [record["stopInSp"] for record in records] == [True, False, False]
    assert [record["stopInSpIsManual"] for record in records] == [False, True, True]


def testPatternCountsAndIds():
    records = buildRecords()
    stops_model.applySpRule(records, 2000)
    records[2]["stopInEx"] = True

    assert stops_model.patternStopCounts(records) == {"Os": 4, "Sp": 3, "Ex": 1}
    assert stops_model.patternStopIds(records, "Sp") == ["s001", "s003", "s004"]


# --- legacy migration and the train stop sync ---

def testMigrationKeepsTheSimulatedStopsIdentical():
    records = stops_model.recordsFromLegacyStops(LEGACY_STOPS)
    settingsData = {"stopRecords": records, "activeStopPattern": "Os"}

    stops_model.syncTrainStops(settingsData)

    assert settingsData["trainStops"] == LEGACY_STOPS
    assert [record["stopId"] for record in records] == ["s001", "s002", "s003"]
    assert [record["stopInSp"] for record in records] == [True, False, True]
    assert [record["stopInEx"] for record in records] == [True, False, True]


def testEnsureStopSettingsMigratesALegacyProject():
    settingsData = {"trainStops": copy.deepcopy(LEGACY_STOPS)}

    stops_model.ensureStopSettings(settingsData)

    assert settingsData["activeStopPattern"] == "Os"
    assert settingsData["spPopulationThreshold"] == stops_model.DEFAULT_SP_POPULATION_THRESHOLD
    assert settingsData["isSpThresholdAuto"] is True
    assert len(settingsData["stopRecords"]) == 3
    assert settingsData["trainStops"] == LEGACY_STOPS


def testSyncWritesTheActivePatternInTheLegacyShape():
    records = buildRecords()
    stops_model.applySpRule(records, 2000)
    settingsData = {"stopRecords": records, "activeStopPattern": "Sp"}

    stops_model.syncTrainStops(settingsData)

    assert settingsData["trainStops"] == [[0.0, 20.0, "Start"], [10.0, 30.0, "Middle"],
                                          [20.0, 20.0, "End"]]


def testSyncLeavesLegacyDataAloneWithoutRecords():
    settingsData = {"trainStops": copy.deepcopy(LEGACY_STOPS)}
    stops_model.syncTrainStops(settingsData)
    assert settingsData["trainStops"] == LEGACY_STOPS


def testSyncAfterAPurgeEmptiesTheStops():
    settingsData = {"stopRecords": [], "trainStops": [[1.0, 1.0, "old"]]}
    stops_model.syncTrainStops(settingsData)
    assert settingsData["trainStops"] == []


def testStopIdsStayStableAndUnique():
    records = buildRecords()
    records.append(stops_model.buildStopRecord("New", 15.0))
    stops_model.assignStopIds(records)

    assert records[-1]["stopId"] == "s005"
    del records[1]
    # A freed number is never handed out again, the next id sits above the highest one
    assert stops_model.nextStopId(records) == "s006"
    assert stops_model.nextStopId([]) == "s001"


def testNormalizeStopRecordsRepairsStoredDictionaries():
    normalized = stops_model.normalizeStopRecords([
        {"stationingKm": "3,5", "stopName": "Alfa", "population": "1200"},
        {"stopName": "no stationing"},
        "garbage",
    ])

    assert len(normalized) == 1
    assert normalized[0]["stationingKm"] == 3.5
    assert normalized[0]["population"] == 1200
    assert normalized[0]["stopId"] == "s001"
    assert normalized[0]["stopInOs"] is True


def testDefaultsOfTheProjectMatchTheModel():
    assert default_values.defVal["activeStopPattern"] == stops_model.DEFAULT_ACTIVE_PATTERN
    assert default_values.defVal["spPopulationThreshold"] == stops_model.DEFAULT_SP_POPULATION_THRESHOLD
    assert default_values.defVal["isSpThresholdAuto"] is True
    assert default_values.defVal["stopRecords"] == []


# --- direction labels ---

def testEmptyDirectionLabelResolvesToOriginAndDestination():
    vehicleSettings = {"directionLabels": {"forward": "", "reverse": "Back to Praha"}}

    assert stops_model.resolveDirectionLabel(vehicleSettings, "forward", "Praha", "Brno") == "Praha → Brno"
    assert stops_model.resolveDirectionLabel(vehicleSettings, "reverse", "Brno", "Praha") == "Back to Praha"
    assert stops_model.resolveDirectionLabel({}, "forward", "A", "B") == "A → B"


def testLineEndpointCaptionsFollowTheStationing():
    assert stops_model.lineEndpointCaptions(list(reversed(buildRecords()))) == ("Start", "End")
    assert stops_model.lineEndpointCaptions([]) == ("", "")


# --- review fixes: delimiter, population, Ex override, ids ---

def testSemicolonWinsWhenDecimalCommasMakeTheCommaTie():
    csvText = "stopName;stationingKm;dwellTimeS\nAlfa;0,5;30\nBeta;12,5;30\n"

    assert stops_model.sniffDelimiter(csvText) == ";"
    records = stops_model.parseStopsCsv(csvText)["records"]
    assert [record["stationingKm"] for record in records] == [0.5, 12.5]


def testCommaInsideANameDoesNotBreakSemicolonFiles():
    csvText = "stopName;stationingKm;dwellTimeS\nPraha, hl. n.;12,5;30\nBrno;20;45\n"

    records = stops_model.parseStopsCsv(csvText)["records"]

    assert [record["stopName"] for record in records] == ["Praha, hl. n.", "Brno"]
    assert [record["stationingKm"] for record in records] == [12.5, 20.0]


def testDelimiterNeedsAConsistentColumnCountAcrossLines():
    # A semicolon in one name only is no delimiter, the comma splits every line the same way
    csvText = "stopName,stationingKm\nA;B,1.5\nC,2.5\nD,3.5\n"

    assert stops_model.sniffDelimiter(csvText) == ","
    assert stops_model.sniffDelimiter("a b c") == ","
    assert stops_model.sniffDelimiter("") == ","


@pytest.mark.parametrize("text,expected", [
    ("12,500", 12500), ("12 500", 12500), ("12.500", 12500), ("12 500", 12500),
    ("800", 800), ("1 250 000", 1250000), ("", None), ("many", None),
])
def testPopulationIsAnIntegerWithThousandsSeparators(text, expected):
    assert stops_model.parseInteger(text) == expected


def testPopulationColumnOfACsvKeepsThousandsSeparators():
    csvText = "stopName;stationingKm;population\nAlfa;0;12 500\nBeta;5;\"12,500\"\nGama;10;12.500\n"

    records = stops_model.parseStopsCsv(csvText)["records"]

    assert [record["population"] for record in records] == [12500, 12500, 12500]


def testLegacyStopNameNoneMigratesToAnEmptyName():
    records = stops_model.recordsFromLegacyStops([[0.0, 20.0, None], [1.0, 20.0, "B"]])
    assert [record["stopName"] for record in records] == ["", "B"]


def testExRuleFollowsTheEndpointsUnlessManual():
    records = buildRecords()
    stops_model.applyPatternRules(records, 2000)
    assert [record["stopInEx"] for record in records] == [True, False, False, True]

    # A new terminus beyond the last stop takes over Ex, the old endpoint gives it up
    records.append(stops_model.buildStopRecord("Beyond", 25.0, stopId="s005"))
    stops_model.applyPatternRules(records, 2000)
    assert [record["stopInEx"] for record in records] == [True, False, False, False, True]
    assert records[-1]["stopInOs"] is True

    # A manual Ex tick sticks
    records[1]["stopInEx"] = True
    records[1]["stopInExIsManual"] = True
    records[0]["stopInEx"] = False
    records[0]["stopInExIsManual"] = True
    stops_model.applyPatternRules(records, 2000)
    assert records[1]["stopInEx"] is True and records[0]["stopInEx"] is False


def testResetOverridesClearsTheExFlagToo():
    records = buildRecords()
    records[1]["stopInEx"] = True
    records[1]["stopInExIsManual"] = True

    stops_model.resetSpOverrides(records, 2000)

    assert records[1]["stopInEx"] is False and records[1]["stopInExIsManual"] is False


def testCsvExValueDifferingFromTheRuleBecomesAManualOverride():
    csvText = "stopName,stationingKm,stopInEx\nAlfa,0,0\nBeta,5,1\nGama,10,1\n"

    records = stops_model.parseStopsCsv(csvText)["records"]

    assert [record["stopInEx"] for record in records] == [False, True, True]
    assert [record["stopInExIsManual"] for record in records] == [True, True, False]


def testExManualFlagSurvivesNormalizationAndLegacyMigrationHasNone():
    stored = [{"stationingKm": 1.0, "stopName": "A", "stopInEx": True, "stopInExIsManual": True}]
    assert stops_model.normalizeStopRecords(stored)[0]["stopInExIsManual"] is True
    assert not any(record["stopInExIsManual"] for record in stops_model.recordsFromLegacyStops(LEGACY_STOPS))


def testImportedRecordsKeepTheIdsOfMatchingExistingStops():
    existing = buildRecords()
    existing.append(stops_model.buildStopRecord("Extra", 30.0, stopId="s009"))
    imported = [
        stops_model.buildStopRecord("middle ", 10.0004, stopId="s001"),
        stops_model.buildStopRecord("Brand new", 12.0, stopId="s002"),
        stops_model.buildStopRecord("Start", 0.0, stopId="s003"),
        stops_model.buildStopRecord("Start", 0.5, stopId="s004"),
    ]

    stops_model.carryOverStopIds(imported, existing)

    assert imported[0]["stopId"] == "s003"
    assert imported[2]["stopId"] == "s001"
    # Unmatched rows are numbered above the highest id the table ever held
    assert imported[1]["stopId"] == "s010"
    assert imported[3]["stopId"] == "s011"
    assert len({record["stopId"] for record in imported}) == 4


def testCsvRoundTripKeepsEveryDigitOfAStationing():
    records = [stops_model.buildStopRecord("A", 4.41415926535898, 29.999999, stopId="s001"),
               stops_model.buildStopRecord("B", 0.1 + 0.2, 30.0, stopId="s002")]

    reparsed = stops_model.parseStopsCsv(stops_model.serializeStopsCsv(records))["records"]

    assert [record["stationingKm"] for record in reparsed] == [4.41415926535898, 0.1 + 0.2]
    assert [record["dwellTimeS"] for record in reparsed] == [29.999999, 30.0]
