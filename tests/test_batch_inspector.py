"""
Batch Result Inspector: a finished variant must load back into the standard viewport tabs,
including the map polylines the lean batch storage deliberately leaves out.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import os

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from test_batch_runner import buildSpec, buildSyntheticDataStorage

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication, QMessageBox

import batch_results
import batch_runner
import gui


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def silencedDialogs(monkeypatch):
    for name in ("information", "warning", "critical"):
        monkeypatch.setattr(QMessageBox, name, staticmethod(lambda *args, **kwargs: None))


@pytest.fixture(scope="module")
def batchStore():
    baseStorage = buildSyntheticDataStorage()
    leanStorage = batch_runner.buildLeanBaseStorage(baseStorage)

    results = []
    # Values far enough apart that the two variants genuinely differ, as test_batch_runner uses
    for variantIndex, maxD in enumerate((80.0, 200.0)):
        spec = buildSpec(variantId=f"v{variantIndex + 1:03d}", variantIndex=variantIndex,
                         sweepParamKey="maxD", sweepValue=maxD)
        spec["label"] = f"maxD={maxD:.0f}"
        results.append(batch_runner.runSingleVariant(leanStorage, spec))

    store = batch_results.BatchResultStore()
    store.setResults(results)
    return store


@pytest.fixture(scope="module")
def sharedWindow(qtApplication):
    return gui.MainWindow()


@pytest.fixture
def mainWindow(sharedWindow, batchStore):
    sharedWindow.batchResults = batchStore
    sharedWindow.baselineAlignmentCache = None
    sharedWindow.loadedBatchVariantId = None
    sharedWindow.refreshBatchVariantSelector()
    return sharedWindow


def testAllVariantsRanSuccessfully(batchStore):
    assert len(batchStore.successfulResults()) == 2


def testSelectorListsEverySuccessfulVariant(mainWindow):
    labels = [mainWindow.batchVariantCombo.itemText(index)
              for index in range(mainWindow.batchVariantCombo.count())]
    assert labels == ["maxD=80", "maxD=200"]
    assert mainWindow.batchVariantCombo.isEnabled()
    assert mainWindow.loadBatchVariantAction.isEnabled()


def testSelectorIsDisabledWithoutAnyBatch(sharedWindow, qtApplication):
    sharedWindow.batchResults = batch_results.BatchResultStore()
    sharedWindow.refreshBatchVariantSelector()
    assert not sharedWindow.batchVariantCombo.isEnabled()
    assert not sharedWindow.loadBatchVariantAction.isEnabled()


def testLoadingAVariantPopulatesTheStandardViews(mainWindow):
    mainWindow.batchVariantCombo.setCurrentIndex(0)
    mainWindow.loadSelectedBatchVariant()

    assert mainWindow.loadedBatchVariantId == "v001"
    lxml = mainWindow.dataStorage["LandXML"]
    assert lxml.get("cantPossible") is not None
    assert mainWindow.dataStorage.get("speedLimits150") is not None
    # The lean batch storage carries no coordinates, they are derived when a variant is inspected
    assert "alignmentCoordinates" in lxml


def testDifferentVariantsProduceDifferentSpeedProfiles(mainWindow):
    mainWindow.batchVariantCombo.setCurrentIndex(0)
    mainWindow.loadSelectedBatchVariant()
    firstSpeeds = np.array(mainWindow.dataStorage["speedLimits150"])

    mainWindow.batchVariantCombo.setCurrentIndex(1)
    mainWindow.loadSelectedBatchVariant()
    secondSpeeds = np.array(mainWindow.dataStorage["speedLimits150"])

    assert mainWindow.loadedBatchVariantId == "v002"
    assert firstSpeeds.shape != secondSpeeds.shape or not np.allclose(firstSpeeds, secondSpeeds)


def testLoadingAVariantIsReversible(mainWindow):
    baselineStations = np.array(mainWindow.dataStorage["LandXML"]["stationHorizontal"])

    mainWindow.batchVariantCombo.setCurrentIndex(1)
    mainWindow.loadSelectedBatchVariant()
    mainWindow.revertToBaselineAlignment()

    restored = np.array(mainWindow.dataStorage["LandXML"]["stationHorizontal"])
    assert np.allclose(restored, baselineStations)


def testLoadingAVariantRefreshesTheReports(mainWindow):
    refreshed = []
    mainWindow.geometryCalculationFinished.connect(lambda: refreshed.append("geometry"))
    mainWindow.batchVariantCombo.setCurrentIndex(0)
    mainWindow.loadSelectedBatchVariant()
    assert refreshed == ["geometry"]
