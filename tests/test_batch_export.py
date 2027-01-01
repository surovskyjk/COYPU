import copy
import json
import zipfile
import numpy as np
import pytest
import default_values
from batch_runner import buildLeanBaseStorage, runSingleVariant
from batch_results import BatchResultStore
from batch_export import BatchArchiveExporter, slugifyLabel


def buildSyntheticDataStorage():
    settingsData = copy.deepcopy(default_values.defVal)
    settingsData["trainStops"] = [[0.0, 0.0, "A"], [2.0, 0.0, "B"]]
    landXml = {
        "stationHorizontal": np.array([0.0, 2.0]),
        "geometryType": np.array(["Curve", "Curve"]),
        "curvature": np.array([1 / 500, 1 / 500]),
        "curvatureSign": np.array([1.0, 1.0]),
        "cant": np.array([0.0, 0.0]),
        "stationCant": np.array([0.0, 2.0]),
        "stationVertical": np.array([0.0, 2.0]),
        "slope": np.array([0.0]),
    }
    return {"settingsData": settingsData, "LandXML": landXml}


def buildSpec(variantId, maxD):
    approach = {"I": "standard", "dI": "standard", "nLin": "standard", "nILin": "standard"}
    return {
        "variantId": variantId, "variantIndex": 0, "stopsProfileId": "default", "stopsProfileLabel": "Default",
        "trainStops": [[0.0, 0.0, "A"], [2.0, 0.0, "B"]], "approachId": "a1", "approachLabel": "Standard",
        "designApproach": approach, "sweepParamKey": "maxD", "sweepValue": maxD,
        "calculationMode": "design", "designProfile": "I150", "runVehicles": True,
        "label": f"maxD={maxD}",
    }


@pytest.fixture
def resultStore():
    dataStorage = buildSyntheticDataStorage()
    lean = buildLeanBaseStorage(dataStorage)
    results = [runSingleVariant(lean, buildSpec("v001", 100.0)), runSingleVariant(lean, buildSpec("v002", 160.0))]
    store = BatchResultStore()
    store.setResults(results)
    return store


def testSlugifyLabelProducesFilesystemSafeName():
    assert slugifyLabel("maxD=100.0") == "maxD_100_0"
    assert slugifyLabel(" Příliš žluťoučký kůň") != ""
    assert len(slugifyLabel("x" * 200)) <= 60


def testExportArchiveProducesExpectedStructure(resultStore, tmp_path):
    batchConfigData = {"configName": "test batch", "trackSources": [{"fileName": "track.xml"}]}
    exporter = BatchArchiveExporter(resultStore, batchConfigData, {}, mergedLandXml={}, junctions=[])
    zipPath = str(tmp_path / "batch.zip")
    exportFormats = {"txt": True, "csv": True, "tex": True, "pdf": False}

    result = exporter.exportArchive(zipPath, exportFormats)
    assert result["variantCount"] == 2

    with zipfile.ZipFile(zipPath) as archive:
        names = archive.namelist()
        assert "README.txt" in names
        assert "batchConfig.json" in names
        assert "manifest.json" in names
        assert "comparison/variantMatrix.csv" in names
        assert "comparison/travelTimeMatrix.csv" in names
        assert "comparison/speedProfileMatrix.csv" in names
        assert "comparison/cantDeficiencyMatrix.csv" in names
        assert "comparison/comparisonReport.txt" in names
        assert "comparison/comparisonReport.tex" in names
        assert "track/sourceFiles.txt" in names

        manifest = json.loads(archive.read("manifest.json"))
        assert set(manifest.keys()) == {"v001", "v002"}
        v001Folder = manifest["v001"]["folder"]
        assert f"{v001Folder}/variantSpec.json" in names
        assert f"{v001Folder}/calculationProtocol.txt" in names
        assert f"{v001Folder}/calculationProtocol.tex" in names
        assert f"{v001Folder}/data/speedProfile.csv" in names
        assert f"{v001Folder}/data/cantProfile.csv" in names
        assert f"{v001Folder}/data/kinematics_V1.csv" in names


def testVariantMatrixCsvHasOneRowPerVariant(resultStore, tmp_path):
    exporter = BatchArchiveExporter(resultStore, {}, {})
    zipPath = str(tmp_path / "batch.zip")
    exporter.exportArchive(zipPath, {"txt": True})
    with zipfile.ZipFile(zipPath) as archive:
        content = archive.read("comparison/variantMatrix.csv").decode("utf-8")
    rows = content.strip().splitlines()
    assert len(rows) == 3  # header + 2 variants
    assert "v001" in rows[1]
    assert "v002" in rows[2]


def testFailedVariantGetsErrorFileNotCrash(tmp_path):
    store = BatchResultStore()
    store.setResults([{
        "variantId": "v999", "variantIndex": 0, "spec": {"label": "broken"},
        "status": "failed", "errorText": "boom", "durationS": 0.1,
        "dataStorage": None, "metrics": {}, "seriesForPlot": {},
    }])
    exporter = BatchArchiveExporter(store, {}, {})
    zipPath = str(tmp_path / "batch.zip")
    exporter.exportArchive(zipPath, {"txt": True})
    with zipfile.ZipFile(zipPath) as archive:
        names = archive.namelist()
        matchingFolders = [n for n in names if n.startswith("variants/v999")]
        assert any(n.endswith("error.txt") for n in matchingFolders)
        assert archive.read([n for n in matchingFolders if n.endswith("error.txt")][0]).decode("utf-8") == "boom"


def testVariantMatrixHeaderIncludesOptimizationColumns(resultStore, tmp_path):
    exporter = BatchArchiveExporter(resultStore, {}, {})
    zipPath = str(tmp_path / "batch.zip")
    exporter.exportArchive(zipPath, {"txt": True})
    with zipfile.ZipFile(zipPath) as archive:
        content = archive.read("comparison/variantMatrix.csv").decode("utf-8")
    header = content.strip().splitlines()[0].split(",")
    for column in ("optimizedGroupCount", "skippedGroupCount", "maxSlewM", "meanSlewM",
                   "minRadiusOldM", "minRadiusNewM", "spiralLengthGainM"):
        assert column in header


def testProfileMatrixInterpolatesOntoCommonGrid(resultStore, tmp_path):
    exporter = BatchArchiveExporter(resultStore, {}, {})
    zipPath = str(tmp_path / "batch.zip")
    exporter.exportArchive(zipPath, {"txt": True})
    with zipfile.ZipFile(zipPath) as archive:
        content = archive.read("comparison/speedProfileMatrix.csv").decode("utf-8")
    rows = content.strip().splitlines()
    header = rows[0].split(",")
    assert header[0] == "stationKm"
    assert len(header) == 3  # stationKm + 2 variant columns
    assert len(rows) > 2
