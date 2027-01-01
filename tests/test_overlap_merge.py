"""
Overlapping LandXML imports: appending a survey that restarts before the running alignment ends
crops the overlap away. Every per element array has to lose exactly the elements the element
stream loses, otherwise each element past the seam reads a neighbour's coordinates and the
alignment silently falls apart from that chainage on.

These build a real MainWindow on the offscreen Qt platform.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import copy
import os

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication, QMessageBox

import default_values
import gui
import landxml_merger
import readfile
from geometry_engine import GeometryCalculator
from test_landxml_seam import INCOMING, existingTangent, parse

# First survey, a straight kilometre split into two Lines
SURVEY_A = """<LandXML>
<Alignments>
<Alignment name="SurveyA" length="1000" staStart="0">
<CoordGeom>
<Line staStart="0" length="600"><Start>0 0</Start><End>600 0</End></Line>
<Line staStart="600" length="400"><Start>600 0</Start><End>1000 0</End></Line>
</CoordGeom>
<Profile><ProfAlign><PVI>0 100</PVI><PVI>1000 105</PVI></ProfAlign></Profile>
<Cant><CantStation station="0" appliedCant="0"/><CantStation station="1000" appliedCant="0"/></Cant>
</Alignment>
</Alignments>
</LandXML>"""

# Second survey, restarting 200 m inside the first one. Its two leading Lines fall entirely inside
# the overlap, so the crop drops them and the Curve behind them exposes any per type index drift.
SURVEY_B = """<LandXML>
<Alignments>
<Alignment name="SurveyB" length="800" staStart="800">
<CoordGeom>
<Line staStart="800" length="150"><Start>800 0</Start><End>950 0</End></Line>
<Line staStart="950" length="50"><Start>950 0</Start><End>1000 0</End></Line>
<Line staStart="1000" length="200"><Start>1000 0</Start><End>1200 0</End></Line>
<Curve rot="ccw" radius="100" staStart="1200" length="157.0796327"><Start>1200 0</Start><Center>1200 100</Center><End>1300 100</End></Curve>
<Line staStart="1357.0796327" length="242.9203673"><Start>1300 100</Start><End>1300 342.9203673</End></Line>
</CoordGeom>
<Profile><ProfAlign><PVI>800 104</PVI><PVI>1600 108</PVI></ProfAlign></Profile>
<Cant><CantStation station="800" appliedCant="0"/><CantStation station="1600" appliedCant="0"/></Cant>
</Alignment>
</Alignments>
</LandXML>"""

# Index of the end station of survey B's second Line inside its paired stationHorizontal array
SEAM_DUST_INDEX = 3


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


# Modal dialogs would block a headless run, the junction gap warning is not under test here
@pytest.fixture(autouse=True)
def silencedDialogs(monkeypatch):
    for name in ("information", "warning", "critical"):
        monkeypatch.setattr(QMessageBox, name, staticmethod(lambda *args, **kwargs: None))


# One window serves the whole module, a web view per test is slow and its teardown can stall
@pytest.fixture(scope="module")
def sharedWindow(qtApplication):
    return gui.MainWindow()


@pytest.fixture
def parsedSurveyA():
    return readfile.ReadFile().ParseLandXML(SURVEY_A, "EPSG:32633", 0)


@pytest.fixture
def parsedSurveyB():
    return readfile.ReadFile().ParseLandXML(SURVEY_B, "EPSG:32633", 0)


# Drive the real import merge the way appendLandXMLContent does, and hand back the merged dict
def mergeSurveys(window, baseData, appendedData):
    window.dataStorage["LandXML"] = copy.deepcopy(baseData)
    window.mergeLandXMLData(copy.deepcopy(appendedData))
    return window.dataStorage["LandXML"]


# Number of elements of one type in the element stream, which stores a start and an end per element
def elementCount(mergedData, elementType):
    return int((np.asarray(mergedData["geometryType"])[::2] == elementType).sum())


# Every element's own start and end point, taken from the per type array its index addresses
def elementEndpoints(mergedData):
    typeIdx = {"Line": 0, "Spiral": 0, "Curve": 0}
    endpoints = []
    for elementType in np.asarray(mergedData["geometryType"])[::2]:
        idx = typeIdx[elementType]
        typeIdx[elementType] += 1
        prefix = elementType.lower()
        endpoints.append(((float(mergedData[f"{prefix}StartX"][idx]), float(mergedData[f"{prefix}StartY"][idx])),
                          (float(mergedData[f"{prefix}EndX"][idx]), float(mergedData[f"{prefix}EndY"][idx]))))
    return endpoints


def testOverlapCropKeepsElementArraysInStepWithGeometryType(sharedWindow, parsedSurveyA, parsedSurveyB):
    merged = mergeSurveys(sharedWindow, parsedSurveyA, parsedSurveyB)

    assert elementCount(merged, "Line") == len(merged["lineStartX"])
    assert elementCount(merged, "Curve") == len(merged["curveRadius"])
    assert len(merged["lineStationStart"]) == len(merged["lineStartX"])
    assert len(merged["curveStationStart"]) == len(merged["curveRadius"])


def testOverlapCropDropsOnlyTheElementsInsideTheOverlap(sharedWindow, parsedSurveyA, parsedSurveyB):
    merged = mergeSurveys(sharedWindow, parsedSurveyA, parsedSurveyB)

    # Survey A keeps both Lines, survey B contributes the two past the seam plus its Curve
    assert elementCount(merged, "Line") == 4
    assert elementCount(merged, "Curve") == 1


def testOverlapCropLeavesTheElementChainContinuous(sharedWindow, parsedSurveyA, parsedSurveyB):
    merged = mergeSurveys(sharedWindow, parsedSurveyA, parsedSurveyB)

    endpoints = elementEndpoints(merged)
    for index in range(1, len(endpoints)):
        previousEnd = endpoints[index - 1][1]
        currentStart = endpoints[index][0]
        gapM = float(np.hypot(currentStart[0] - previousEnd[0], currentStart[1] - previousEnd[1]))
        assert gapM < 1e-6, f"element {index} starts {gapM:.3f} m off the previous element's end"


def testOverlapCropKeepsPerElementPolylinesInStep(sharedWindow, parsedSurveyA, parsedSurveyB):
    merged = mergeSurveys(sharedWindow, parsedSurveyA, parsedSurveyB)

    elementTotal = len(np.asarray(merged["geometryType"])) // 2
    assert len(merged["alignmentCoordinates"]) == elementTotal
    assert len(merged["alignmentCoordsOriginal"]) == elementTotal


def testSeamDustElementIsDroppedRatherThanClampedToZeroLength(sharedWindow, parsedSurveyA, parsedSurveyB):
    # Two surveys rarely close on the same float, so an element can clear the seam by rounding dust.
    # Clamping its start to the seam would leave a zero length element carrying 50 m of geometry.
    dusted = copy.deepcopy(parsedSurveyB)
    dusted["stationHorizontal"] = np.asarray(dusted["stationHorizontal"], dtype=float)
    dusted["stationHorizontal"][SEAM_DUST_INDEX] = 1.0 + 1e-12

    merged = mergeSurveys(sharedWindow, parsedSurveyA, dusted)

    stations = np.asarray(merged["stationHorizontal"], dtype=float)
    spans = stations[1::2] - stations[0::2]
    assert spans.min() > landxml_merger.SEAM_TOLERANCE_KM
    assert elementCount(merged, "Line") == len(merged["lineStartX"])


def testElementTypeMasksSplitOneKeepDecisionPerElementByType():
    geometryType = ["Line", "Line", "Curve", "Curve", "Spiral", "Spiral", "Line", "Line"]
    masks = landxml_merger.elementTypeMasks(geometryType, [False, True, True, False])

    assert list(masks["Line"]) == [False, False]
    assert list(masks["Curve"]) == [True]
    assert list(masks["Spiral"]) == [True]


# The existing tangent runs on past the point where the appended clothoid began. Cutting the
# clothoid there started it at a finite radius straight off the tangent, and the cant design
# found no permissible speed at all at that start, a 0 km/h hole in the speed profile.
@pytest.mark.parametrize("existingEndM", [964.0, 960.0095])
def testAppendOntoARunOnTangentLeavesNoZeroSpeedSection(sharedWindow, existingEndM):
    merged = mergeSurveys(sharedWindow, parse(existingTangent(existingEndM)), parse(INCOMING))
    storage = {"LandXML": merged, "settingsData": copy.deepcopy(default_values.defVal)}

    GeometryCalculator(storage).runCalculationLoopI()

    for profile in ("I100", "I130", "I150", "K"):
        assert not np.any(merged[f"zeroSpeed_{profile}"]), f"0 km/h section in profile {profile}"
