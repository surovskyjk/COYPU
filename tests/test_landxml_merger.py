import numpy as np
import pytest
import readfile
from landxml_merger import concatAlignments, shiftChainage, junctionGapMeters, JUNCTION_GAP_WARN_M

# A two-line, one kilometre alignment starting at station 0
LANDXML_FILE_A = """<LandXML>
<Alignments>
<Alignment name="FileA" length="1000" staStart="0">
<CoordGeom>
<Line staStart="0" length="500">
<Start>500000 5500000</Start>
<End>500500 5500000</End>
</Line>
<Line staStart="500" length="500">
<Start>500500 5500000</Start>
<End>501000 5500000</End>
</Line>
</CoordGeom>
<Profile>
<ProfAlign>
<PVI>0 100</PVI>
<PVI>1000 105</PVI>
</ProfAlign>
</Profile>
<Cant>
<CantStation station="0" appliedCant="0"/>
<CantStation station="1000" appliedCant="0"/>
</Cant>
</Alignment>
</Alignments>
</LandXML>"""

# A single-line, 800 metre alignment surveyed far away from file A, to exercise the junction gap warning
LANDXML_FILE_B = """<LandXML>
<Alignments>
<Alignment name="FileB" length="800" staStart="0">
<CoordGeom>
<Line staStart="0" length="800">
<Start>510000 5500000</Start>
<End>510800 5500000</End>
</Line>
</CoordGeom>
<Profile>
<ProfAlign>
<PVI>0 105</PVI>
<PVI>800 110</PVI>
</ProfAlign>
</Profile>
<Cant>
<CantStation station="0" appliedCant="0"/>
<CantStation station="800" appliedCant="0"/>
</Cant>
</Alignment>
</Alignments>
</LandXML>"""


@pytest.fixture
def parsedFileA():
    return readfile.ReadFile().ParseLandXML(LANDXML_FILE_A, "EPSG:32633", 0)


@pytest.fixture
def parsedFileB():
    return readfile.ReadFile().ParseLandXML(LANDXML_FILE_B, "EPSG:32633", 0)


def testConcatLengthIsSumOfFiles(parsedFileA, parsedFileB):
    merged, junctions = concatAlignments([parsedFileA, parsedFileB])
    assert float(np.min(merged["stationHorizontal"])) == pytest.approx(0.0)
    assert float(np.max(merged["stationHorizontal"])) == pytest.approx(1.8)


def testStationHorizontalPairingPreserved(parsedFileA, parsedFileB):
    merged, junctions = concatAlignments([parsedFileA, parsedFileB])
    assert len(merged["stationHorizontal"]) == len(merged["geometryType"])
    assert len(merged["stationHorizontal"]) % 2 == 0
    expected = np.array([0.0, 0.5, 0.5, 1.0, 1.0, 1.8])
    assert np.allclose(merged["stationHorizontal"], expected)


def testJunctionRecordedWithGapAboveWarnThreshold(parsedFileA, parsedFileB):
    merged, junctions = concatAlignments([parsedFileA, parsedFileB])
    assert len(junctions) == 1
    assert junctions[0]["stationKm"] == pytest.approx(1.0)
    assert junctions[0]["gapMeters"] == pytest.approx(9000.0)
    assert junctions[0]["gapMeters"] > JUNCTION_GAP_WARN_M


# Each file's parse used to end with a self-duplicated terminal cant sample, because the parser
# extends the profile to the alignment end even when the last CantStation already sits there.
# Those exact repeats are now dropped at parse time, so the merged profile carries one sample per
# chainage: the start, the seam, and the end. A repeat with a *different* cant is a real step and
# is kept, which testCantStepAtOneChainageSurvivesParsing covers.
def testCantSeamDedupedWhenValuesMatch(parsedFileA, parsedFileB):
    merged, junctions = concatAlignments([parsedFileA, parsedFileB])
    assert len(merged["stationCant"]) == 3
    assert np.allclose(merged["stationCant"], [0.0, 1.0, 1.8])
    assert np.allclose(merged["cant"], [0.0, 0.0, 0.0])


# A cant table is allowed to step instantaneously at one chainage; only an exact repeat is noise
def testCantStepAtOneChainageSurvivesParsing():
    stepped = LANDXML_FILE_A.replace(
        '<CantStation station="1000" appliedCant="0"/>',
        '<CantStation station="500" appliedCant="0"/>'
        '<CantStation station="500" appliedCant="100"/>'
        '<CantStation station="1000" appliedCant="100"/>')
    parsed = readfile.ReadFile().ParseLandXML(stepped, "EPSG:32633", 0)
    assert np.allclose(parsed["stationCant"], [0.0, 0.5, 0.5, 1.0])
    assert np.allclose(np.abs(parsed["cant"]), [0.0, 0.0, 100.0, 100.0])


def testSlopeRecomputedWithoutSpuriousJunctionSegment(parsedFileA, parsedFileB):
    merged, junctions = concatAlignments([parsedFileA, parsedFileB])
    assert len(merged["stationVertical"]) == 3
    assert len(merged["slope"]) == len(merged["stationVertical"]) - 1
    assert np.allclose(merged["slope"], [5.0, 6.25])


def testDenseAlignmentIsMonotonic(parsedFileA, parsedFileB):
    merged, junctions = concatAlignments([parsedFileA, parsedFileB])
    stations = [point[0] for point in merged["denseAlignment"]]
    assert stations == sorted(stations)


def testPassthroughArraysAreConcatenatedNotOffset(parsedFileA, parsedFileB):
    merged, junctions = concatAlignments([parsedFileA, parsedFileB])
    assert len(merged["curvature"]) == len(merged["stationHorizontal"])
    assert np.allclose(merged["curvature"], 0.0)


def testMergeDoesNotAliasOrMutateInputArrays(parsedFileA, parsedFileB):
    originalStationHorizontalA = np.array(parsedFileA["stationHorizontal"], copy=True)
    merged, junctions = concatAlignments([parsedFileA, parsedFileB])
    assert merged["stationHorizontal"] is not parsedFileA["stationHorizontal"]
    assert np.allclose(parsedFileA["stationHorizontal"], originalStationHorizontalA)


def testShiftChainageCopiesRatherThanMutates():
    stationHorizontal = np.array([0.0, 1.0])
    parsedData = {"stationHorizontal": stationHorizontal}
    shifted = shiftChainage(parsedData, 5.0)
    assert np.allclose(shifted["stationHorizontal"], [5.0, 6.0])
    assert np.allclose(stationHorizontal, [0.0, 1.0])


def testJunctionGapMetersComputesEuclideanDistance():
    previousData = {"keyX": np.array([0.0, 100.0]), "keyY": np.array([0.0, 0.0])}
    nextData = {"keyX": np.array([100.0, 200.0]), "keyY": np.array([0.0, 0.0])}
    assert junctionGapMeters(previousData, nextData) == pytest.approx(0.0)


def testConcatAlignmentsRejectsEmptyList():
    with pytest.raises(ValueError):
        concatAlignments([])


def testConcatAlignmentsRejectsFailedParse(parsedFileA):
    with pytest.raises(ValueError):
        concatAlignments([parsedFileA, {"error": "boom"}])


def testConcatAlignmentsWithoutRebaseKeepsOriginalChainage(parsedFileA, parsedFileB):
    merged, junctions = concatAlignments([parsedFileA, parsedFileB], rebaseChainage=False)
    expected = np.array([0.0, 0.5, 0.5, 1.0, 0.0, 0.8])
    assert np.allclose(merged["stationHorizontal"], expected)
