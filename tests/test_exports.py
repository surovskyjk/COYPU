# Report files and the batch ZIP archive
import csv
import io
import json
import zipfile

import pytest

import batch_config
import batch_export
import batch_results
import batch_runner
import report_formats
from conftest import TRAIN_STOPS
from translation_manager import TranslationManager

LINES = ["Geometrie koleje", "", "Příliš žluťoučký kůň   120 km/h   R = 500 m"]


@pytest.mark.parametrize("extension", ["txt", "md", "tex"])
def test_text_reports(tmp_path, extension):
    path = tmp_path / f"report.{extension}"
    report_formats.writeReportFile(LINES, str(path), "Report")
    assert "Příliš žluťoučký kůň" in path.read_text(encoding="utf-8")


def test_pdf_report(application, tmp_path):
    path = tmp_path / "report.pdf"
    report_formats.writeReportFile(LINES, str(path), "Report")
    assert path.read_bytes().startswith(b"%PDF") and path.stat().st_size > 1000


def test_batch_run_and_zip(application, designedStorage, tmp_path):
    config = batch_config.BatchConfigStore().defaultConfig()
    # V130 is the highest profile all three vehicles are approved for
    config["designProfile"] = "I130"
    config["stopsProfiles"] = [{"stopsProfileId": "all", "label": "All stops", "trainStops": TRAIN_STOPS},
                               {"stopsProfileId": "none", "label": "No stops", "trainStops": []}]
    base = batch_runner.buildLeanBaseStorage(designedStorage)
    results = [batch_runner.runSingleVariant(base, spec)
               for spec in batch_config.expandVariantSpecs(config)]
    assert [(result["status"], result["errorText"]) for result in results] == [("ok", "")] * 2

    store = batch_results.BatchResultStore()
    store.setResults(results)
    path = tmp_path / "batch.zip"
    batch_export.BatchArchiveExporter(
        store, config, TranslationManager().getLanguage("en"), designedStorage["LandXML"]
    ).exportArchive(str(path), config["exportFormats"])

    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None
        names = archive.namelist()
        manifest = json.loads(archive.read("manifest.json"))
        assert [entry["status"] for entry in manifest.values()] == ["ok", "ok"]
        for entry in manifest.values():
            assert any(name.startswith(entry["folder"]) and name.endswith(".pdf") for name in names)
        tables = [name for name in names if name.endswith(".csv")]
        assert tables
        for name in tables:
            assert len(list(csv.reader(io.StringIO(archive.read(name).decode("utf-8"))))) > 1, name
