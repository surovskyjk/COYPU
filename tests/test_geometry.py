# Reading a LandXML line, the cant and speed design, and the alignment optimization
import xml.etree.ElementTree as ET

import numpy as np
import pytest

import geometry_engine
import landxml_exporter
import project_metadata
import readfile
import sample_line

EPSG = "EPSG:5514"
PROFILE_LIMITS_MM = {"100": 100, "130": 130, "150": 150, "K": 240}


def test_file_types_are_recognised(landXmlText):
    reader = readfile.ReadFile()
    assert reader.XMLType(landXmlText) == 1
    assert reader.XMLType(sample_line.buildTtpXml()) == 2
    assert reader.XMLType("not an xml file") == 0


def test_elements_are_read(parsedLine):
    assert list(parsedLine["geometryType"][::2]) == [row[0] for row in sample_line.ELEMENTS]
    lengths = np.diff(parsedLine["stationHorizontal"])[::2] * 1000
    assert lengths == pytest.approx([row[1] for row in sample_line.ELEMENTS])
    curves = parsedLine["geometryType"] == "Curve"
    assert parsedLine["curvature"][curves] == pytest.approx([1 / 500, 1 / 500, -1 / 800, -1 / 800])
    assert parsedLine["slope"] == pytest.approx([5.0, -2.5, 0.0])


# The line is integrated independently of the application, so matching it proves the drawn geometry
def test_drawn_elements_join_and_have_the_right_length(parsedLine):
    polylines = [np.array(points) for points, _ in parsedLine["alignmentCoordsOriginal"]]
    for previous, following in zip(polylines, polylines[1:]):
        assert np.hypot(*(previous[-1] - following[0])) < 0.001
    for points, element in zip(polylines, sample_line.ELEMENTS):
        assert np.hypot(*np.diff(points, axis=0).T).sum() == pytest.approx(element[1], abs=0.01)


def test_line_lies_in_the_czech_republic(parsedLine):
    points = np.array(parsedLine["denseAlignment"])
    assert np.all((points[:, 1] > 50.0) & (points[:, 1] < 50.2))
    assert np.all((points[:, 2] > 14.3) & (points[:, 2] < 14.6))


def test_ttp_speeds_are_read():
    parsed = readfile.ReadFile().ParseXMLTTP(sample_line.buildTtpXml())
    assert parsed["stationSpeedLimits"] == pytest.approx([10.0, 10.6, 11.2, 13.49])
    assert parsed["speedLimits"] == pytest.approx([100, 80, 100, 100])


# Reference values of version 0.4.0. A change here means the design itself changed.
def test_cant_design_matches_reference(designedStorage):
    line = designedStorage["LandXML"]
    assert line["cantPossible"] == pytest.approx(
        [0, 0, 0, 133, 133, 133, 133, 0, 0, 0, 0, -95, -95, -95, -95, 0, 0, 0])
    assert designedStorage["speedLimits150"] == pytest.approx(
        [120, 120, 90, 90, 95, 95, 90, 90, 120, 120, 105, 105, 105, 105, 105, 105, 120, 120])


@pytest.mark.parametrize("profile", PROFILE_LIMITS_MM)
def test_cant_design_keeps_the_norm(designedStorage, profile):
    line = designedStorage["LandXML"]
    curves = line["geometryType"] == "Curve"
    speed = designedStorage[f"speedLimits{profile}"][curves]
    cant = line["cantPossible"][curves]
    deficiency = line[f"cDef{profile}"][curves]
    assert np.all(speed > 0)
    assert np.all(np.abs(cant) <= 150)
    assert np.all(np.abs(deficiency) <= PROFILE_LIMITS_MM[profile])
    # Equilibrium: D + I = 11.8 V^2 / R, the deficiency is rounded to whole millimetres
    assert cant + deficiency == pytest.approx(11.8 * speed ** 2 * line["curvature"][curves], abs=1)


def test_optimizer_enlarges_radii_inside_the_envelope(parsedLine):
    config = {"dMaxM": 0.5, "lMinM": 25.0, "lkMaxM": 250.0, "isRMaxEnabled": False, "rMaxM": 10000.0,
              "ratioCPercent": 50, "modeLcl": "shiftArc", "modeLscsl": "shiftAndExtend"}
    summary, elements = geometry_engine.AlignmentOptimizer(parsedLine, config).run()
    radii = np.asarray(elements["curveRadius"], dtype=float)
    assert np.all(radii >= [500, 800]) and np.any(radii > [500, 800])
    assert summary["optimizedGroupCount"] == 2
    assert 0 < np.max(np.abs(summary["slewProfileOffsetMm"])) <= 501


def test_landxml_export_reads_back(designedStorage):
    line = designedStorage["LandXML"]
    text = landxml_exporter.LandXmlExporter(
        line, project_metadata.buildDefaultMetadata(), designedStorage["settingsData"]).buildDocument()
    assert ET.fromstring(text).tag.endswith("LandXML")
    again = readfile.ReadFile().ParseLandXML(text, EPSG)
    assert list(again["geometryType"]) == list(line["geometryType"])
    for key in ("stationHorizontal", "curvature"):
        assert again[key] == pytest.approx(line[key], abs=1e-6)
    for key in ("curveCenterX", "curveCenterY", "spiralPIX", "spiralEndY"):
        assert again[key] == pytest.approx(line[key], abs=0.001)
    curves = again["stationHorizontal"][again["geometryType"] == "Curve"]
    middles = (curves[::2] + curves[1::2]) / 2
    assert np.interp(middles, again["stationCant"], again["cant"]) == pytest.approx([133, -95])
