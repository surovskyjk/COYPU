import xml.etree.ElementTree as ET

import numpy as np
import pytest

import app_version
import landxml_exporter
import project_metadata
import readfile

# A line, a clothoid and an arc plus a profile whose middle grade break is deliberately tight
SAMPLE_LANDXML = """<LandXML>
<Alignments><Alignment name="Demo" length="2000" staStart="0">
<CoordGeom>
<Line staStart="0" length="600"><Start>-700000 -1050000</Start><End>-700600 -1050000</End></Line>
<Spiral staStart="600" length="100" radiusStart="INF" radiusEnd="800" rot="cw" spiType="clothoid">
<Start>-700600 -1050000</Start><PI>-700650 -1050000</PI><End>-700700 -1050002</End></Spiral>
<Curve staStart="700" length="700" radius="800" rot="cw" crvType="arc">
<Start>-700700 -1050002</Start><Center>-700700 -1050802</Center><End>-701300 -1050200</End></Curve>
</CoordGeom>
<Profile><ProfAlign>
<PVI>0 200</PVI><PVI>500 210</PVI><PVI>520 205</PVI><PVI>2000 240</PVI>
</ProfAlign></Profile>
<Cant><CantStation station="0" appliedCant="0"/><CantStation station="700" appliedCant="120"/></Cant>
</Alignment></Alignments></LandXML>"""

NAMESPACE = {"lx": landxml_exporter.LANDXML_NAMESPACE}


@pytest.fixture
def parsedAlignment():
    return readfile.ReadFile().ParseLandXML(SAMPLE_LANDXML, "EPSG:5514")


@pytest.fixture
def exportedRoot(parsedAlignment):
    parsedAlignment["stationCantPossible"] = np.array([0.0, 0.35, 0.7, 1.4])
    parsedAlignment["cantPossible"] = np.array([0.0, 60.0, 120.0, 0.0])
    parsedAlignment["stationSpeed150"] = np.array([0.0, 0.7, 1.4])
    parsedAlignment["speedLimits150"] = np.array([120.0, 145.0, 160.0])

    metadata = project_metadata.buildDefaultMetadata()
    metadata["projectTitle"] = "Praha - Kacov"
    metadata["authorName"] = "Engineer"
    metadata["coordinateSystemName"] = "S-JTSK / Bpv"

    exporter = landxml_exporter.LandXmlExporter(parsedAlignment, metadata,
                                                {"profileDefault": ["I150"], "vInit": [120]})
    return ET.fromstring(exporter.buildDocument())


def testHeaderCarriesApplicationAndCoordinateSystemTags(exportedRoot):
    assert exportedRoot.get("version") == "1.2"

    application = exportedRoot.find("lx:Application", NAMESPACE)
    assert application.get("name") == "COYPU"
    assert application.get("version") == app_version.__version__
    assert application.get("manufacturer") == "COYPU Team"

    coordinateSystem = exportedRoot.find("lx:CoordinateSystem", NAMESPACE)
    assert coordinateSystem.get("name") == "S-JTSK / Bpv"
    assert coordinateSystem.get("horizontalDatum") == project_metadata.DEFAULT_HORIZONTAL_DATUM
    assert coordinateSystem.get("verticalDatum") == project_metadata.DEFAULT_VERTICAL_DATUM


def testCoordGeomKeepsEveryElementTypeInChainageOrder(exportedRoot):
    coordGeom = exportedRoot.find(".//lx:CoordGeom", NAMESPACE)
    tagNames = [child.tag.split("}")[-1] for child in coordGeom]
    assert tagNames == ["Line", "Spiral", "Curve"]

    stationStarts = [float(child.get("staStart")) for child in coordGeom]
    assert stationStarts == sorted(stationStarts)

    spiral = coordGeom[1]
    assert spiral.get("radiusStart") == "INF"
    assert float(spiral.get("radiusEnd")) == pytest.approx(800.0)
    assert [child.tag.split("}")[-1] for child in spiral] == ["Start", "PI", "End"]

    curve = coordGeom[2]
    assert float(curve.get("radius")) == pytest.approx(800.0)
    assert [child.tag.split("}")[-1] for child in curve] == ["Start", "Center", "End"]


def testCantBlockCarriesCalculatedCantAndDesignSpeeds(exportedRoot):
    cantElement = exportedRoot.find(".//lx:Cant", NAMESPACE)
    assert "optimized" in cantElement.get("desc")

    stations = cantElement.findall("lx:CantStation", NAMESPACE)
    assert [float(station.get("station")) for station in stations] == [0.0, 350.0, 700.0, 1400.0]
    assert [float(station.get("appliedCant")) for station in stations] == [0.0, 60.0, 120.0, 0.0]

    speeds = [float(station.get("speed")) for station in stations]
    assert speeds[0] == pytest.approx(120.0)
    assert speeds[2] == pytest.approx(145.0)
    assert speeds[3] == pytest.approx(160.0)


def testCantFallsBackToTheImportedSeriesWhenNothingWasCalculated(parsedAlignment):
    exporter = landxml_exporter.LandXmlExporter(parsedAlignment,
                                                project_metadata.buildDefaultMetadata(), {})
    root = ET.fromstring(exporter.buildDocument())

    cantElement = root.find(".//lx:Cant", NAMESPACE)
    assert "Imported" in cantElement.get("desc")
    assert len(cantElement.findall("lx:CantStation", NAMESPACE)) == len(parsedAlignment["stationCant"])


def testVerticalCurvesNeverOverlapAndPreferTheDefaultRadius():
    stationsM = np.array([0.0, 1000.0, 3000.0, 4000.0])
    elevations = np.array([100.0, 120.0, 100.0, 130.0])

    plan = landxml_exporter.buildVerticalCurvePlan(stationsM, elevations)

    assert plan[0]["radius"] == 0.0
    assert plan[-1]["radius"] == 0.0
    for point in plan[1:-1]:
        assert point["radius"] == pytest.approx(landxml_exporter.DEFAULT_VERTICAL_RADIUS_M)
    assertTangentsDoNotOverlap(plan)


def testVerticalRadiusIsScaledDownWhenGradeBreaksSitTooCloseTogether():
    stationsM = np.array([0.0, 500.0, 520.0, 2000.0])
    elevations = np.array([200.0, 210.0, 205.0, 240.0])

    plan = landxml_exporter.buildVerticalCurvePlan(stationsM, elevations)

    for point in plan[1:-1]:
        assert 0.0 < point["radius"] < landxml_exporter.DEFAULT_VERTICAL_RADIUS_M
    assertTangentsDoNotOverlap(plan)


def testDegenerateProfilesStayExportable():
    assert landxml_exporter.buildVerticalCurvePlan(np.array([]), np.array([])) == []

    plan = landxml_exporter.buildVerticalCurvePlan(np.array([0.0, 100.0, 100.0, 500.0]),
                                                   np.array([10.0, 12.0, 12.0, 20.0]))
    assertTangentsDoNotOverlap(plan)


def testProfileWritesCurvesOnlyWhereTheGradeActuallyChanges(exportedRoot):
    profAlign = exportedRoot.find(".//lx:ProfAlign", NAMESPACE)
    tagNames = [child.tag.split("}")[-1] for child in profAlign]
    assert tagNames == ["PVI", "CircCurve", "CircCurve", "PVI"]

    for child in profAlign:
        if child.tag.endswith("CircCurve"):
            assert float(child.get("radius")) > 0.0
            assert float(child.get("length")) > 0.0
        assert len(child.text.split()) == 2


def testExportedFileIsReadableByTheApplicationsOwnParser(tmp_path, parsedAlignment):
    targetPath = tmp_path / "export.xml"
    elementCount = landxml_exporter.exportAlignmentToFile(
        targetPath, parsedAlignment, project_metadata.buildDefaultMetadata(), {})

    assert elementCount == 3

    reparsed = readfile.ReadFile().ParseLandXML(targetPath.read_text(encoding="utf-8"), "EPSG:5514")
    assert list(reparsed["geometryType"]) == list(parsedAlignment["geometryType"])
    assert np.allclose(reparsed["stationHorizontal"], parsedAlignment["stationHorizontal"])
    assert np.allclose(reparsed["stationVertical"], parsedAlignment["stationVertical"])
    assert np.allclose(reparsed["elevation"], parsedAlignment["elevation"])


def testExportRefusesAnEmptyAlignment(tmp_path):
    with pytest.raises(ValueError):
        landxml_exporter.exportAlignmentToFile(tmp_path / "empty.xml", {},
                                               project_metadata.buildDefaultMetadata(), {})


def testSpeedProfileKeyIsResolvedFromTheProjectSettings():
    assert landxml_exporter.resolveSpeedProfileKey({"profileDefault": ["I130"]}) == "130"
    assert landxml_exporter.resolveSpeedProfileKey({"profileDefault": ["K"]}) == "K"
    assert landxml_exporter.resolveSpeedProfileKey({}) == landxml_exporter.DEFAULT_SPEED_PROFILE


# Adjacent vertical curves must always fit inside the tangent length available between them
def assertTangentsDoNotOverlap(plan):
    for index in range(len(plan) - 1):
        span = plan[index + 1]["stationM"] - plan[index]["stationM"]
        consumed = plan[index]["curveLength"] / 2.0 + plan[index + 1]["curveLength"] / 2.0
        assert consumed <= span + 1e-9, f"vertical curves overlap between PVI {index} and {index + 1}"
