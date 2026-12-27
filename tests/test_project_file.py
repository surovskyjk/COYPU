import json
import zipfile

import numpy as np
import pytest

import project_file
import project_metadata


# Minimal stand-in for the source stack entries a saved project serializes
class FakeSourceEntry:
    def __init__(self, sourceId, kind, fileName, payload, stationStart, stationEnd, rawText=""):
        self.sourceId = sourceId
        self.kind = kind
        self.fileName = fileName
        self.payload = payload
        self.stationStart = stationStart
        self.stationEnd = stationEnd
        self.rawText = rawText


def testEncodeDecodeRoundTripKeepsNumpyDtypeAndShape():
    original = {
        "floats": np.array([1.5, 2.5, np.nan]),
        "strings": np.array(["Line", "Curve"]),
        "nested": {"ints": np.array([1, 2, 3], dtype=np.int64)},
        "tupleList": [(1.0, 2.0), (3.0, 4.0)],
    }

    decoded = project_file.decodeValue(json.loads(json.dumps(project_file.encodeValue(original))))

    assert isinstance(decoded["floats"], np.ndarray)
    assert decoded["floats"].dtype == original["floats"].dtype
    assert np.allclose(decoded["floats"][:2], [1.5, 2.5])
    assert np.isnan(decoded["floats"][2])
    assert list(decoded["strings"]) == ["Line", "Curve"]
    assert decoded["nested"]["ints"].dtype == np.int64
    assert decoded["tupleList"] == [[1.0, 2.0], [3.0, 4.0]]


def testCalculatedKeysAreSplitOutOfTheParsedGeometry():
    landXmlData = {
        "stationHorizontal": np.array([0.0, 1.0]),
        "cant": np.array([0.0, 60.0]),
        "stationCant": np.array([0.0, 1.0]),
        "cantPossible": np.array([0.0, 90.0]),
        "stationCantPossible": np.array([0.0, 1.0]),
        "cDef150": np.array([0.0, 40.0]),
        "cantDef150": np.array([0.0, 130.0]),
        "dDdt150": np.array([0.0, 0.5]),
        "util_D_I150": np.array([0.0, 0.9]),
        "speedLimits150": np.array([120.0, 160.0]),
    }

    parsedGeometry, calculatedResults = project_file.splitLandXmlData(landXmlData)

    assert set(parsedGeometry) == {"stationHorizontal", "cant", "stationCant"}
    assert set(calculatedResults) == {"cantPossible", "stationCantPossible", "cDef150",
                                      "cantDef150", "dDdt150", "util_D_I150", "speedLimits150"}


def testOptimizerOutputKeysAreClassifiedAsCalculated():
    # The active geometry is parser data, only the baseline comparison and the summary are calculated
    landXmlData = {
        "stationHorizontal": np.array([0.0, 1.0]),
        "geometryType": np.array(["Line", "Line"]),
        "curvature": np.array([0.0, 0.0]),
        "stationHorizontalBaseline": np.array([0.0, 1.0]),
        "curvatureBaseline": np.array([0.0, 0.0]),
        "alignmentCoordinatesBaseline": [],
        "chainageMapBaselineKm": np.array([0.0, 1.0]),
        "chainageMapActiveKm": np.array([0.0, 1.02]),
        "optimizationSummary": {"optimizedGroupCount": 0},
        "stationCantPossible": np.array([0.0, 1.0]),
        "cantPossible": np.array([0.0, 0.0]),
        "cDef100": np.array([0.0, 0.0]),
    }

    parsedGeometry, calculatedResults = project_file.splitLandXmlData(landXmlData)

    assert set(parsedGeometry) == {"stationHorizontal", "geometryType", "curvature"}
    assert set(calculatedResults) == set(landXmlData) - parsedGeometry.keys()


def testArchiveWriteAndReadRoundTrip(tmp_path):
    manager = project_file.ProjectFileManager()
    payload = {"formatVersion": project_file.PROJECT_FORMAT_VERSION, "projectMetadata": {"projectTitle": "Praha"}}
    rawAssets = {"assets/001_demo.xml": "<LandXML>demo</LandXML>"}
    archivePath = tmp_path / "demo.coypu"

    manager.writeProjectArchive(archivePath, payload, rawAssets)
    loadedPayload, loadedAssets = manager.readProjectArchive(archivePath)

    assert zipfile.is_zipfile(archivePath)
    assert project_file.PROJECT_JSON_NAME in zipfile.ZipFile(archivePath).namelist()
    assert loadedPayload["projectMetadata"]["projectTitle"] == "Praha"
    assert loadedAssets == rawAssets


def testValidatePayloadRejectsForeignAndNewerFiles():
    manager = project_file.ProjectFileManager()

    with pytest.raises(ValueError):
        manager.validatePayload({})
    with pytest.raises(ValueError):
        manager.validatePayload({"formatVersion": project_file.PROJECT_FORMAT_VERSION + 1})

    manager.validatePayload({"formatVersion": project_file.PROJECT_FORMAT_VERSION})


def testAssetNameOnlyBuiltForSegmentsThatKeptTheirRawText():
    manager = project_file.ProjectFileManager()
    withRaw = FakeSourceEntry(1, "landxml", "Praha Kacov.xml", {}, 0.0, 1.0, "<LandXML/>")
    withoutRaw = FakeSourceEntry(2, "landxml", "second.xml", {}, 1.0, 2.0)

    assert manager.assetNameForEntry(withRaw) == "assets/001_Praha_Kacov.xml"
    assert manager.assetNameForEntry(withoutRaw) == ""


def testRecoveryPathFollowsTheProjectFile(tmp_path):
    projectPath = tmp_path / "praha.coypu"

    assert project_file.recoveryPathFor(projectPath).name == "praha.coypu.bak"
    assert project_file.recoveryPathFor(None).name == project_file.UNTITLED_RECOVERY_NAME


def testMetadataNormalizationFillsEveryFieldAndKeepsOptionalCodes():
    normalized = project_metadata.normalizeMetadata({"projectTitle": "Praha", "trackUnitCode": "TUDU-1"})

    assert set(normalized) == set(project_metadata.METADATA_FIELD_KEYS)
    assert normalized["projectTitle"] == "Praha"
    assert normalized["trackUnitCode"] == "TUDU-1"
    assert normalized["definitionSection"] == ""
    assert normalized["coordinateSystemName"] == project_metadata.DEFAULT_COORDINATE_SYSTEM_NAME


class FakeSettings:
    def __init__(self):
        self.values = {}

    def value(self, key, default=None, **kwargs):
        return self.values.get(key, default)

    def setValue(self, key, value):
        self.values[key] = value


def testRecentProjectsKeepsNewestFirstAndTrimsToLimit(tmp_path):
    store = project_file.RecentProjectsStore(FakeSettings())
    createdPaths = []
    for index in range(project_file.MAX_RECENT_PROJECTS + 2):
        projectPath = tmp_path / f"project{index}.coypu"
        projectPath.write_text("", encoding="utf-8")
        createdPaths.append(projectPath)
        store.rememberProject(projectPath)

    remembered = store.recentProjects()
    assert len(remembered) == project_file.MAX_RECENT_PROJECTS
    assert remembered[0] == str(createdPaths[-1].resolve())

    # Re-opening an older project promotes it instead of duplicating the entry
    store.rememberProject(createdPaths[-3])
    remembered = store.recentProjects()
    assert remembered[0] == str(createdPaths[-3].resolve())
    assert len(remembered) == len(set(remembered))


def testRecentProjectsDropsDeletedFiles(tmp_path):
    store = project_file.RecentProjectsStore(FakeSettings())
    projectPath = tmp_path / "gone.coypu"
    projectPath.write_text("", encoding="utf-8")
    store.rememberProject(projectPath)
    projectPath.unlink()

    assert store.recentProjects() == []


def testSlewProfileKeysAreTreatedAsCalculatedResults():
    landXmlData = {
        "stationHorizontal": np.array([0.0, 1.0]),
        "slewProfileStationKm": np.array([0.2, 0.4]),
        "slewProfileOffsetMm": np.array([-12.0, -30.0]),
        "optimizationSummary": {"maxSlewM": 0.03},
    }

    parsedGeometry, calculatedResults = project_file.splitLandXmlData(landXmlData)

    assert set(parsedGeometry) == {"stationHorizontal"}
    assert set(calculatedResults) == {"slewProfileStationKm", "slewProfileOffsetMm",
                                      "optimizationSummary"}


def testOptimizationSummaryRoundTripsItsNestedArrays():
    summary = {
        "maxSlewM": 0.6,
        "maxSlewStationKm": None,
        "slewProfileStationKm": np.array([0.0, 0.5, 1.0]),
        "slewProfileOffsetMm": np.array([0.0, -600.0, 0.0]),
        "groups": [{"groupIndex": 0, "radiusOldM": 400.0, "spiralLengthsNewM": [80.0, 82.5]}],
    }

    decoded = project_file.decodeValue(json.loads(json.dumps(project_file.encodeValue(summary))))

    assert isinstance(decoded["slewProfileOffsetMm"], np.ndarray)
    assert np.allclose(decoded["slewProfileStationKm"], [0.0, 0.5, 1.0])
    assert decoded["maxSlewStationKm"] is None
    assert decoded["groups"][0]["spiralLengthsNewM"] == [80.0, 82.5]


# Just enough of the main window for the settings section of a project
class FakeMainWindow:
    def __init__(self, settingsData):
        self.dataStorage = {"settingsData": settingsData}


def testASavedProjectNeverCarriesTheBasemapKey():
    manager = project_file.ProjectFileManager()
    mainWindow = FakeMainWindow({"vehicles": [{}], "maxD": 150,
                                 "mapBasemapApiKey": "someonesKey"})

    section = manager.collectVehicleConfiguration(mainWindow)

    assert "someonesKey" not in json.dumps(section)
    assert section["settingsData"]["maxD"] == 150
    # The live settings are left untouched, only the saved copy is filtered
    assert mainWindow.dataStorage["settingsData"]["mapBasemapApiKey"] == "someonesKey"


def testALegacyKeyInAnOpenedProjectIsDropped():
    manager = project_file.ProjectFileManager()
    mainWindow = FakeMainWindow({})
    legacySection = {"settingsData": project_file.encodeValue(
        {"maxD": 150, "mapBasemapApiKey": "authorsKey"})}

    manager.applyVehicleConfiguration(mainWindow, legacySection)

    savedSettings = mainWindow.dataStorage["settingsData"]
    assert savedSettings["maxD"] == 150
    assert "mapBasemapApiKey" not in savedSettings


# --- format version 2: stops, migration, the Karto dataset ---

import copy

import default_values
import karto_export
import scenario_matrix
import stops_model

LEGACY_STOPS = [[0.0, 20.0, "Praha"], [12.5, 30.0, "Kolin"], [30.0, 45.0, "Brno"]]


# A version 1 payload exactly as 0.3.0 wrote it: no stop records, no line metadata
def buildVersionOnePayload():
    return {
        "formatVersion": 1,
        "application": {"name": "COYPU", "version": "0.3.0"},
        "projectMetadata": {"projectTitle": "Old project", "trackUnitCode": "TUDU-7"},
        "alignmentsData": {"landXml": {}, "sourceSegments": []},
        "stopsData": {"trainStops": copy.deepcopy(LEGACY_STOPS), "defaultDwellTime": 30.0,
                      "stationSpeedLimits": [], "speedLimits": []},
        "vehicleConfiguration": {"vehicleCount": 1, "settingsData": {
            "maxD": 150, "trainStops": copy.deepcopy(LEGACY_STOPS),
            "vehicles": [{"trainParam": [["Old unit", 1.08, 100.0, 40.0]], "runReversed": False}]}},
        "calculationCache": {},
        "viewportState": {},
    }


def testVersionsOneAndTwoAreAcceptedAndNewerOnesRejected():
    manager = project_file.ProjectFileManager()

    manager.validatePayload({"formatVersion": 1})
    manager.validatePayload({"formatVersion": 2})
    with pytest.raises(ValueError):
        manager.validatePayload({"formatVersion": 3})

    assert project_file.PROJECT_FORMAT_VERSION == 2


def testVersionOnePayloadMigratesInMemory():
    original = buildVersionOnePayload()

    migrated = project_file.migrateProjectPayload(original)

    # The input is left alone, the copy carries the new structures
    assert original["formatVersion"] == 1 and "stopRecords" not in original["stopsData"]
    assert migrated["formatVersion"] == project_file.PROJECT_FORMAT_VERSION
    assert set(migrated["projectMetadata"]) == set(project_metadata.METADATA_FIELD_KEYS)
    assert migrated["projectMetadata"]["projectTitle"] == "Old project"
    assert migrated["projectMetadata"]["lineCategory"] == ""
    records = migrated["stopsData"]["stopRecords"]
    assert [record["stopName"] for record in records] == ["Praha", "Kolin", "Brno"]
    assert stops_model.patternTrainStops(records, "Os") == LEGACY_STOPS
    assert migrated["stopsData"]["activeStopPattern"] == "Os"
    assert migrated["stopsData"]["trainStops"] == LEGACY_STOPS


def testVersionOneStopsAndSettingsLoadIntoTheCurrentModel():
    manager = project_file.ProjectFileManager()
    payload = project_file.migrateProjectPayload(buildVersionOnePayload())
    mainWindow = FakeMainWindow({})

    manager.applyVehicleConfiguration(mainWindow, payload["vehicleConfiguration"])
    manager.applyStopsData(mainWindow, payload["stopsData"])

    settingsData = mainWindow.dataStorage["settingsData"]
    assert settingsData["trainStops"] == LEGACY_STOPS
    assert len(settingsData["stopRecords"]) == 3
    assert settingsData["scheduleSettings"] == default_values.defVal["scheduleSettings"]
    assert settingsData["baselineVehicleNames"] == default_values.defVal["baselineVehicleNames"]
    assert settingsData["vehicles"][0]["directionLabels"] == {"forward": "", "reverse": ""}


def testUpgradeFillsEveryVersionTwoKeyOfAnOldSettingsDictionary():
    upgraded = project_file.upgradeSettingsData(
        {"maxD": 150, "vehicles": [{}, {"directionLabels": {"forward": "A"}}]})

    for keyName in project_file.V2_SETTINGS_KEYS:
        assert keyName in upgraded
    assert upgraded["vehicles"][0]["directionLabels"] == {"forward": "", "reverse": ""}
    assert upgraded["vehicles"][1]["directionLabels"] == {"forward": "A", "reverse": ""}
    assert upgraded["maxD"] == 150

    # Upgrading twice changes nothing, and the shared defaults are never aliased
    assert project_file.upgradeSettingsData(copy.deepcopy(upgraded)) == upgraded
    upgraded["scheduleSettings"]["recoveryMargins"]["Os"]["percent"] = 99.0
    assert default_values.defVal["scheduleSettings"]["recoveryMargins"]["Os"]["percent"] == 5.0


def testStopsDataRoundTripKeepsTheRecordsAndTheActivePattern():
    manager = project_file.ProjectFileManager()
    records = stops_model.recordsFromLegacyStops(LEGACY_STOPS)
    records[1]["municipalityName"] = "Kolin town"
    records[1]["population"] = 32000
    settingsData = {"stopRecords": records, "activeStopPattern": "Sp", "spPopulationThreshold": 3000,
                    "isSpThresholdAuto": False, "trainStops": [], "defaultDwellTime": 25.0}
    stops_model.syncTrainStops(settingsData)
    saved = manager.collectStopsData(FakeMainWindow(settingsData))

    reloaded = FakeMainWindow({})
    manager.applyStopsData(reloaded, json.loads(json.dumps(saved)))

    restored = reloaded.dataStorage["settingsData"]
    assert restored["stopRecords"] == records
    assert restored["activeStopPattern"] == "Sp"
    assert restored["spPopulationThreshold"] == 3000
    assert restored["isSpThresholdAuto"] is False
    assert restored["trainStops"] == [LEGACY_STOPS[0], LEGACY_STOPS[2]]
    assert restored["defaultDwellTime"] == 25.0


def testMetadataCarriesTheLineFieldsAndValidatesTheCategory():
    assert {"lineNumber", "lineName", "lineCategory"} <= set(project_metadata.METADATA_FIELD_KEYS)

    normalized = project_metadata.normalizeMetadata(
        {"lineNumber": "010", "lineName": "Praha - Kolin", "lineCategory": "national"})
    assert (normalized["lineNumber"], normalized["lineName"], normalized["lineCategory"]) == \
        ("010", "Praha - Kolin", "national")

    assert project_metadata.normalizeMetadata({"lineCategory": "express"})["lineCategory"] == ""
    assert project_metadata.normalizeMetadata({})["lineCategory"] == ""


# A straight alignment 10 km long, one sample per kilometre, with a latitude and longitude ramp
def buildDatasetStorage():
    denseAlignment = [(float(km), 50.0 + 0.01 * km, 14.4 + 0.02 * km) for km in range(0, 11)]
    records = stops_model.recordsFromLegacyStops([[0.0, 30.0, "Alfa"], [2.5, 30.0, "Beta"],
                                                  [10.0, 30.0, "Gama"]])
    records[1]["population"] = 5000
    records[1]["municipalityName"] = "Beta town"
    stops_model.applySpRule(records, 2000)
    settingsData = {
        "stopRecords": records, "activeStopPattern": "Os", "trainStops": [],
        "scheduleSettings": copy.deepcopy(default_values.defVal["scheduleSettings"]),
        "vehicles": [{"trainParam": [["Test unit", 1.08, 100.0, 40.0]], "trainMaxSpeed": 120.0,
                      "directionLabels": {"forward": "", "reverse": "Back"}}],
    }
    stops_model.syncTrainStops(settingsData)
    return {
        "settingsData": settingsData,
        "LandXML": {
            "stationHorizontal": np.array([0.0, 10.0]),
            "denseAlignment": denseAlignment,
            "keyStations": np.array([0.0, 4.0, 10.0]),
            "keyTypes": np.array(["ZÚ", "ZO", "KÚ"]),
        },
        "stationSpeedLimits": np.array([0.0, 10.0]),
        "speedLimits": np.array([80.0, 100.0]),
    }


def testKartoDatasetHasTheSchemaKeysAndStopsOnTheCenterline():
    dataStorage = buildDatasetStorage()

    dataset = karto_export.buildKartoDataset(
        dataStorage, project_metadata.normalizeMetadata({"projectTitle": "Synthetic", "lineNumber": "010",
                                                         "lineCategory": "regional"}), "EPSG:5514")

    assert set(dataset) == {"schemaVersion", "generatedAt", "application", "units", "line", "crs",
                            "centerline", "chainageMap", "keyPoints", "stops", "stopPatterns",
                            "speedProfiles", "vehicles", "travelTimes"}
    assert dataset["schemaVersion"] == karto_export.KARTO_SCHEMA_VERSION
    assert dataset["units"] == {"chainage": "km", "length": "m", "time": "s", "speed": "km/h"}
    assert dataset["line"]["lineNumber"] == "010" and dataset["line"]["lineCategory"] == "regional"
    assert dataset["line"]["lengthKm"] == 10.0 and dataset["line"]["isOptimizedAlignment"] is False
    assert dataset["crs"]["source"] == "EPSG:5514"
    assert dataset["crs"]["sourceAxisOrder"] == "easting,northing"
    assert dataset["chainageMap"] is None

    centerline = dataset["centerline"]
    assert centerline["sampleSpacingM"] == 10.0
    # One sample every 10 m over 10 km, both ends included
    assert len(centerline["stationingKm"]) == 1001
    assert centerline["stationingKm"][0] == 0.0 and centerline["stationingKm"][-1] == 10.0
    assert len(centerline["lat"]) == len(centerline["lon"]) == len(centerline["easting"]) == 1001
    # S-JTSK coordinates are negative in the standard EPSG:5514 axes
    assert centerline["easting"][0] < 0.0 and centerline["northing"][0] < 0.0

    beta = dataset["stops"][1]
    assert beta["stopName"] == "Beta" and beta["population"] == 5000
    assert beta["activeStationingKm"] == 2.5
    assert beta["lat"] == pytest.approx(50.0 + 0.01 * 2.5, abs=1e-7)
    assert beta["lon"] == pytest.approx(14.4 + 0.02 * 2.5, abs=1e-7)
    assert beta["easting"] < 0.0 and beta["northing"] < 0.0
    # The stop lies on the centreline sample at its own stationing
    sampleIndex = centerline["stationingKm"].index(2.5)
    assert centerline["lat"][sampleIndex] == pytest.approx(beta["lat"], abs=1e-6)
    assert centerline["easting"][sampleIndex] == pytest.approx(beta["easting"], abs=0.01)

    assert dataset["stopPatterns"]["Os"]["stopIds"] == ["s001", "s002", "s003"]
    assert dataset["stopPatterns"]["Ex"]["stopIds"] == ["s001", "s003"]
    assert [point["type"] for point in dataset["keyPoints"]] == ["ZÚ", "ZO", "KÚ"]
    assert set(dataset["speedProfiles"]) == {"TTP"}
    assert dataset["vehicles"][0]["directionLabels"] == {"forward": "Alfa → Gama", "reverse": "Back"}
    assert dataset["travelTimes"]["status"] == "missing" and dataset["travelTimes"]["scenarios"] == []

    # Compact JSON that round trips without any non finite number
    text = karto_export.serializeKartoDataset(dataset)
    assert json.loads(text)["stops"][1]["stopId"] == "s002"
    assert '": ' not in text[:200]


def testKartoTravelTimesAreStaleWhenTheInputsChanged():
    dataStorage = buildDatasetStorage()
    settingsData = dataStorage["settingsData"]
    dataStorage[scenario_matrix.MATRIX_STORAGE_KEY] = {
        "evaluatedAt": "2026-01-01T00:00:00",
        "inputSignature": scenario_matrix.computeInputSignature(dataStorage, ["TTP"], [0], ["Os"]),
        "profileKeys": ["TTP"], "patternKeys": ["Os"], "vehicleIndices": [0], "designContext": {},
        "cells": [{
            "profileKey": "TTP", "vehicleIndex": 0, "vehicleName": "Test unit", "patternKey": "Os",
            "direction": "forward", "status": "ok", "rawTotalRunS": 700.0, "rawOriginDestS": 600.0,
            "rawRunningS": 570.0, "dwellTotalS": 30.0, "originStopId": "s001", "destinationStopId": "s003",
            "sections": [
                {"fromStopId": "s001", "toStopId": "s002", "fromStationingKm": 0.0, "toStationingKm": 2.5,
                 "lengthKm": 2.5, "rawRunS": 150.0, "dwellAtToS": 30.0},
                {"fromStopId": "s002", "toStopId": "s003", "fromStationingKm": 2.5, "toStationingKm": 10.0,
                 "lengthKm": 7.5, "rawRunS": 420.0, "dwellAtToS": 30.0}],
        }],
    }
    records = stops_model.normalizeStopRecords(settingsData["stopRecords"])

    fresh = karto_export.buildTravelTimes(dataStorage, settingsData, records)
    assert fresh["status"] == "ok"
    scenario = fresh["scenarios"][0]
    assert scenario["scenarioId"] == "TTP|v0|Os|forward"
    assert scenario["directionLabel"] == "Alfa → Gama"
    assert scenario["scheduledOriginDestS"] >= 570.0
    assert sum(section["scheduledRunS"] for section in scenario["sections"]) + 30.0 == \
        pytest.approx(scenario["scheduledOriginDestS"], abs=0.2)

    settingsData["stopRecords"][1]["stationingKm"] = 3.0
    assert karto_export.buildTravelTimes(dataStorage, settingsData, records)["status"] == "stale"


def testArchiveHoldsTheKartoEntryAndTheLoaderIgnoresIt(tmp_path):
    manager = project_file.ProjectFileManager()
    payload = {"formatVersion": project_file.PROJECT_FORMAT_VERSION,
               "kartoDataset": {"entryName": karto_export.KARTO_ENTRY_NAME,
                                "schemaVersion": karto_export.KARTO_SCHEMA_VERSION}}
    dataset = karto_export.serializeKartoDataset(
        karto_export.buildKartoDataset(buildDatasetStorage(), None, "EPSG:5514"))
    archivePath = tmp_path / "karto.coypu"

    manager.writeProjectArchive(archivePath, payload, {"assets/001_demo.xml": "<x/>"}, dataset)

    with zipfile.ZipFile(archivePath) as archive:
        assert set(archive.namelist()) == {"project.json", "assets/001_demo.xml", "karto/dataset.json"}
        stored = json.loads(archive.read("karto/dataset.json").decode("utf-8"))
    assert stored["schemaVersion"] == 1 and stored["stops"][0]["stopId"] == "s001"

    loadedPayload, loadedAssets = manager.readProjectArchive(archivePath)
    assert loadedPayload["kartoDataset"]["entryName"] == "karto/dataset.json"
    assert list(loadedAssets) == ["assets/001_demo.xml"]

    # Without a dataset the archive is still written, as a failed export must never block a save
    manager.writeProjectArchive(tmp_path / "plain.coypu", payload, {})
    with zipfile.ZipFile(tmp_path / "plain.coypu") as archive:
        assert "karto/dataset.json" not in archive.namelist()


# --- review fixes: Karto key points, TTP chainage, payload version ---

def testBooleanFormatVersionIsRejected():
    manager = project_file.ProjectFileManager()

    with pytest.raises(ValueError):
        manager.validatePayload({"formatVersion": True})
    with pytest.raises(ValueError):
        manager.validatePayload({"formatVersion": 2.0})


def testKartoTtpStationsAreWrittenAsStoredAfterAnOptimization():
    dataStorage = buildDatasetStorage()
    dataStorage["LandXML"]["chainageMapBaselineKm"] = np.array([0.0, 10.0])
    dataStorage["LandXML"]["chainageMapActiveKm"] = np.array([0.0, 11.0])
    dataStorage["stationSpeedLimits"] = np.array([0.0, 5.5, 11.0])
    dataStorage["speedLimits"] = np.array([80.0, 90.0, 100.0])

    dataset = karto_export.buildKartoDataset(dataStorage, None, "EPSG:5514")

    # The stored TTP stations already sit on the active chainage, so no second projection moves them
    assert dataset["speedProfiles"]["TTP"]["stationingKm"] == [0.0, 5.5, 11.0]
    assert dataset["chainageMap"] == {"baselineKm": [0.0, 10.0], "activeKm": [0.0, 11.0]}


def testKartoKeyPointsFollowTheActiveElements():
    dataStorage = buildDatasetStorage()
    lxml = dataStorage["LandXML"]
    # Line, spiral, curve, spiral, line on the active chainage, two entries per element
    lxml["geometryType"] = np.array(["Line", "Line", "Spiral", "Spiral", "Curve", "Curve",
                                     "Spiral", "Spiral", "Line", "Line"])
    lxml["stationHorizontal"] = np.array([0.0, 2.0, 2.0, 2.4, 2.4, 6.0, 6.0, 6.4, 6.4, 10.0])
    # The imported boundaries are stale, as after an optimization, and must not be used
    lxml["keyStations"] = np.array([0.0, 1.0, 10.0])
    lxml["keyTypes"] = np.array(["ZÚ", "ZO", "KÚ"])

    dataset = karto_export.buildKartoDataset(dataStorage, None, "EPSG:5514")

    assert [point["type"] for point in dataset["keyPoints"]] == ["ZÚ", "ZP", "ZO", "KP", "KP", "KÚ"]
    assert [point["stationingKm"] for point in dataset["keyPoints"]] == [0.0, 2.0, 2.4, 6.0, 6.4, 10.0]
    assert dataset["keyPoints"][1]["lat"] == pytest.approx(50.0 + 0.01 * 2.0, abs=1e-7)
    assert dataset["keyPoints"][1]["easting"] < 0.0


def testKartoStopsCarryTheManualOverrideFlags():
    dataStorage = buildDatasetStorage()
    dataStorage["settingsData"]["stopRecords"][1]["stopInEx"] = True
    dataStorage["settingsData"]["stopRecords"][1]["stopInExIsManual"] = True

    dataset = karto_export.buildKartoDataset(dataStorage, None, "EPSG:5514")

    assert dataset["stops"][1]["stopInExIsManual"] is True and dataset["stops"][1]["stopInEx"] is True
    assert dataset["stops"][0]["stopInExIsManual"] is False


def testKartoPointerIsOnlyWrittenOnRequest():
    manager = project_file.ProjectFileManager()
    payload = {"formatVersion": 2}

    assert "kartoDataset" not in payload
    manager.attachKartoPointer(payload)

    assert payload["kartoDataset"]["entryName"] == "karto/dataset.json"
