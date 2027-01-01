"""
Per group speed impact from two native D+I passes: element indices replace the old cross module
chainage window, so the columns fill in even when the optimization ran before any cant design.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import copy
import os

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from test_alignment_optimizer import buildLscslDict

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication, QMessageBox

import geometry_engine
import optimization_runner


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def silencedDialogs(monkeypatch):
    for name in ("information", "warning", "critical"):
        monkeypatch.setattr(QMessageBox, name, staticmethod(lambda *args, **kwargs: None))


def buildStorage():
    lxml = buildLscslDict(400.0, 60.0, 60.0, 25.0, 400.0)
    lxml["cant"] = np.zeros(len(lxml["stationHorizontal"]))
    lxml["stationCant"] = np.asarray(lxml["stationHorizontal"], dtype=float)
    return {
        "LandXML": lxml,
        "defaultProfile": "I150",
        "settingsData": copy.deepcopy(__import__("default_values").defVal),
    }


def optimizedStorage(**configOverrides):
    storage = buildStorage()
    baselineLandXml = copy.deepcopy(storage["LandXML"])
    config = dict({"dMaxM": 0.5, "lMinM": 25.0, "lkMaxM": 250.0,
                   "modeLcl": "none", "modeLscsl": "shiftArc"}, **configOverrides)
    geometry_engine.AlignmentOptimizer(storage["LandXML"], config).run()
    optimization_runner.promoteOptimizedGeometry(storage["LandXML"])
    return storage, baselineLandXml


def testGroupSpeedReadsItsOwnElementWindow():
    speeds = np.array([100.0, 100.0, 80.0, 80.0, 60.0, 60.0, 90.0, 90.0])
    # Every element owns two entries, so a group spanning elements 1 and 2 sees 80 and 60
    assert optimization_runner.groupSpeedFrom(
        speeds, {"startElemIndex": 1, "endElemIndex": 3}) == 60.0
    assert optimization_runner.groupSpeedFrom(
        speeds, {"startElemIndex": 0, "endElemIndex": 1}) == 100.0


def testGroupSpeedRejectsAnOutOfRangeWindow():
    speeds = np.array([100.0, 100.0])
    assert optimization_runner.groupSpeedFrom(speeds, {"startElemIndex": 0, "endElemIndex": 9}) is None
    assert optimization_runner.groupSpeedFrom(speeds, {"startElemIndex": 2, "endElemIndex": 1}) is None


def testGroupSpeedIgnoresNonPositiveAndNonFiniteSamples():
    speeds = np.array([np.nan, 0.0, 75.0, 90.0])
    assert optimization_runner.groupSpeedFrom(speeds, {"startElemIndex": 0, "endElemIndex": 2}) == 75.0


def testGroupSpeedHandlesAMissingArray():
    assert optimization_runner.groupSpeedFrom(None, {"startElemIndex": 0, "endElemIndex": 1}) is None


def testBothSpeedsAreEvaluatedWithoutAnyCachedCantRun(qtApplication):
    storage, baselineLandXml = optimizedStorage()
    summary = storage["LandXML"]["optimizationSummary"]
    # Nothing has ever run the cant design, which the old storage key lookup could not survive
    assert storage.get("speedLimits150") is None

    optimization_runner.evaluateGroupSpeeds(storage, baselineLandXml, summary)

    group = summary["groups"][0]
    assert group["speedOldKmh"] is not None
    assert group["speedNewKmh"] is not None
    assert group["speedDeltaKmh"] == pytest.approx(group["speedNewKmh"] - group["speedOldKmh"])


def testEnlargingTheRadiusRaisesThePermissibleSpeed(qtApplication):
    storage, baselineLandXml = optimizedStorage()
    summary = storage["LandXML"]["optimizationSummary"]
    optimization_runner.evaluateGroupSpeeds(storage, baselineLandXml, summary)

    group = summary["groups"][0]
    assert group["radiusNewM"] > group["radiusOldM"]
    assert group["speedNewKmh"] > group["speedOldKmh"]


def testTheEvaluationLeavesTheCallersStorageUntouched(qtApplication):
    storage, baselineLandXml = optimizedStorage()
    summary = storage["LandXML"]["optimizationSummary"]
    storageKeysBefore = set(storage)
    baselineStations = np.array(baselineLandXml["stationHorizontal"], dtype=float)

    optimization_runner.evaluateGroupSpeeds(storage, baselineLandXml, summary)

    # Both passes run on isolated copies, so neither alignment picks up the other's results
    assert set(storage) == storageKeysBefore
    assert np.allclose(np.asarray(baselineLandXml["stationHorizontal"], dtype=float), baselineStations)


def testAMissingBaselineLeavesTheColumnsEmptyRatherThanWrong(qtApplication):
    storage, _ = optimizedStorage()
    summary = storage["LandXML"]["optimizationSummary"]
    optimization_runner.evaluateGroupSpeeds(storage, None, summary)

    group = summary["groups"][0]
    assert group["speedOldKmh"] is None
    assert group["speedDeltaKmh"] is None


def testProfileSuffixMatchesTheGeometryEngineStorageKeys():
    assert optimization_runner.resolveProfileSuffix("I150") == "150"
    assert optimization_runner.resolveProfileSuffix("K") == "K"
    assert optimization_runner.resolveProfileSuffix(None) == "150"
