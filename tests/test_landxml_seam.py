"""
Seam trim of an appended LandXML file. The existing alignment wins the overlap, so the incoming
element crossing the seam is cut there, except where the cut would leave a curvature step at the
seam that neither file has.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import numpy as np
import pytest

import landxml_seam
import readfile

EPSG_INPUT = "EPSG:32633"

# A tangent, a clothoid from the tangent into R 300 and the arc behind it. The clothoid starts at
# 960 m, 80 m long, so an existing alignment ending anywhere up to 1040 m ends inside it.
INCOMING = """<LandXML>
<Alignments>
<Alignment name="Incoming" length="240" staStart="900">
<CoordGeom>
<Line staStart="900" length="60"><Start>900 0</Start><End>960 0</End></Line>
<Spiral staStart="960" length="80" radiusStart="INF" radiusEnd="300" rot="cw" spiType="clothoid">
<Start>960 0</Start><PI>1013.3831 0</PI><End>1039.8579 -3.551</End></Spiral>
<Curve staStart="1040" length="100" radius="300" rot="cw" crvType="arc">
<Start>1039.8579 -3.551</Start><Center>999.9763 -300.8883</Center><End>1134.9499 -32.9664</End></Curve>
</CoordGeom>
<Profile><ProfAlign><PVI>900 100</PVI><PVI>1140 101</PVI></ProfAlign></Profile>
<Cant><CantStation station="900" appliedCant="0"/><CantStation station="960" appliedCant="0"/>
<CantStation station="1040" appliedCant="100"/><CantStation station="1140" appliedCant="100"/></Cant>
</Alignment>
</Alignments>
</LandXML>"""

# The same clothoid's first 40 m ending the existing alignment, the seam lying inside the spiral
# both files share, where the incoming clothoid has R 600
EXISTING_INSIDE_SPIRAL = """<LandXML>
<Alignments>
<Alignment name="Existing" length="1000" staStart="0">
<CoordGeom>
<Line staStart="0" length="960"><Start>0 0</Start><End>960 0</End></Line>
<Spiral staStart="960" length="40" radiusStart="INF" radiusEnd="600" rot="cw" spiType="clothoid">
<Start>960 0</Start><PI>986.6682 0</PI><End>999.9956 -0.4444</End></Spiral>
</CoordGeom>
<Profile><ProfAlign><PVI>0 100</PVI><PVI>1000 100</PVI></ProfAlign></Profile>
<Cant><CantStation station="0" appliedCant="0"/><CantStation station="960" appliedCant="0"/>
<CantStation station="1000" appliedCant="50"/></Cant>
</Alignment>
</Alignments>
</LandXML>"""


# An existing alignment that is one tangent along the x axis, ending at endM
def existingTangent(endM):
    return f"""<LandXML>
<Alignments>
<Alignment name="Existing" length="{endM}" staStart="0">
<CoordGeom>
<Line staStart="0" length="{endM}"><Start>0 0</Start><End>{endM} 0</End></Line>
</CoordGeom>
<Profile><ProfAlign><PVI>0 100</PVI><PVI>{endM} 100</PVI></ProfAlign></Profile>
<Cant><CantStation station="0" appliedCant="0"/><CantStation station="{endM}" appliedCant="0"/></Cant>
</Alignment>
</Alignments>
</LandXML>"""


def parse(landXmlText):
    return readfile.ReadFile().ParseLandXML(landXmlText, EPSG_INPUT, 0)


@pytest.fixture
def parsedIncoming():
    return parse(INCOMING)


# The existing tangent runs on 4 m past the point where the incoming clothoid already began, and
# a 9.5 mm run past it is chainage rounding between two files. Either cut would start the clothoid
# at a finite radius straight off the tangent, a step the cant design read as a 0 km/h section.
@pytest.mark.parametrize("existingEndM", [964.0, 960.0095])
def testSpiralLeavingTheTangentIsNotCutWhereTheExistingTangentRunsPastIt(parsedIncoming, existingEndM):
    trimmed = landxml_seam.trimIncomingAtSeam(parse(existingTangent(existingEndM)), parsedIncoming,
                                              EPSG_INPUT)

    assert np.isinf(float(trimmed["spiralRadiusStart"][0]))
    assert float(trimmed["spiralLength"][0]) == pytest.approx(80.0)
    assert float(trimmed["curvature"][2]) == 0.0


def testSpiralIsCutWhereTheExistingAlignmentEndsInsideTheSameSpiral(parsedIncoming):
    existing = parse(EXISTING_INSIDE_SPIRAL)
    trimmed = landxml_seam.trimIncomingAtSeam(existing, parsedIncoming, EPSG_INPUT)

    assert float(trimmed["spiralRadiusStart"][0]) == pytest.approx(600.0, rel=1e-6)
    assert float(trimmed["spiralLength"][0]) == pytest.approx(40.0)
    assert float(trimmed["spiralStartX"][0]) == pytest.approx(999.9956, abs=1e-3)
    # The curvature carries on across the seam instead of stepping
    assert float(trimmed["curvature"][2]) == pytest.approx(float(existing["curvature"][-1]), rel=1e-6)


def testLineCrossingTheSeamIsStillCut(parsedIncoming):
    trimmed = landxml_seam.trimIncomingAtSeam(parse(existingTangent(930.0)), parsedIncoming, EPSG_INPUT)

    assert float(trimmed["lineStartX"][0]) == pytest.approx(930.0)
    assert float(trimmed["stationHorizontal"][0]) == pytest.approx(0.93)
