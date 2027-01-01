"""Exact synthetic corridors with more than one curve group.

test_alignment_optimizer builds single group L-C-L and L-S-C-S-L dictionaries. These builders
walk a running position and heading instead, so they can chain several curves separated by
straights of a chosen length, which is what the shared tangent budget and the reverse curve
scope rule need in order to be exercised at all.
"""
import math

import numpy as np
from pyclothoids import Clothoid

import geometry_engine


def _arrays(geom, sta, curv, sign, lineS, lineE, spS, spE, spPI, spL, spRs, spRe, spRot,
            cS, cE, cC, cR, cRot):
    x = lambda points: np.array([p[0] for p in points], dtype=float)
    y = lambda points: np.array([p[1] for p in points], dtype=float)
    built = {
        "geometryType": np.array(geom),
        "stationHorizontal": np.array(sta, dtype=float) / 1000.0,
        "curvature": np.array(curv, dtype=float),
        "curvatureSign": np.array(sign, dtype=float),
        "lineStartX": x(lineS), "lineStartY": y(lineS),
        "lineEndX": x(lineE), "lineEndY": y(lineE),
        "curveStartX": x(cS), "curveStartY": y(cS),
        "curveEndX": x(cE), "curveEndY": y(cE),
        "curveCenterX": x(cC), "curveCenterY": y(cC),
        "curveRadius": np.array(cR, dtype=float), "curveRot": np.array(cRot),
    }
    if spS:
        built.update({
            "spiralStartX": x(spS), "spiralStartY": y(spS),
            "spiralEndX": x(spE), "spiralEndY": y(spE),
            "spiralPIX": x(spPI), "spiralPIY": y(spPI),
            "spiralLength": np.array(spL, dtype=float),
            "spiralRadiusStart": np.array(spRs, dtype=float),
            "spiralRadiusEnd": np.array(spRe, dtype=float),
            "spiralRot": np.array(spRot),
        })
    return built


# Straights and bare circular arcs alternating: tangents[k] is followed by curves[k].
# curves entries are (radius, deflection in degrees); a negative deflection turns right.
def buildLclChain(tangents, curves):
    pos = np.array([0.0, 0.0])
    heading = 0.0
    station = 0.0
    lineS, lineE, cS, cE, cC, cR, cRot = [], [], [], [], [], [], []
    geom, sta, curv, sign = [], [], [], []

    for index, tangentM in enumerate(tangents):
        unit = np.array([math.cos(heading), math.sin(heading)])
        end = pos + unit * tangentM
        lineS.append(pos.copy()); lineE.append(end.copy())
        geom += ["Line", "Line"]; sta += [station, station + tangentM]
        curv += [0.0, 0.0]; sign += [1.0, 1.0]
        station += tangentM
        pos = end

        if index >= len(curves):
            continue
        radius, deflectionDeg = curves[index]
        angle = math.radians(deflectionDeg)
        turn = 1.0 if angle > 0 else -1.0
        normal = turn * np.array([-unit[1], unit[0]])
        centre = pos + normal * radius
        offset = pos - centre
        rotated = np.array([math.cos(angle) * offset[0] - math.sin(angle) * offset[1],
                            math.sin(angle) * offset[0] + math.cos(angle) * offset[1]])
        arcEnd = centre + rotated
        arcLength = radius * abs(angle)

        cS.append(pos.copy()); cE.append(arcEnd); cC.append(centre)
        cR.append(radius); cRot.append("cw" if turn > 0 else "ccw")
        geom += ["Curve", "Curve"]; sta += [station, station + arcLength]
        curv += [turn / radius] * 2; sign += [turn] * 2
        station += arcLength
        pos = arcEnd
        heading += angle

    return _arrays(geom, sta, curv, sign, lineS, lineE, [], [], [], [], [], [], [],
                   cS, cE, cC, cR, cRot)


# A reverse (S) curve: Line, then spiral-arc-spiral turning one way immediately followed by
# spiral-arc-spiral turning the other, then Line. The two halves meet at the inflection point.
def buildReverseCurve(tangentM=300.0, radiusM=400.0, spiralM=60.0, sweepDeg=20.0):
    state = {"pos": np.array([0.0, 0.0]), "heading": 0.0, "station": 0.0}
    lineS, lineE = [], []
    spS, spE, spPI, spL, spRs, spRe, spRot = [], [], [], [], [], [], []
    cS, cE, cC, cR, cRot = [], [], [], [], []
    geom, sta, curv, sign = [], [], [], []

    def line(lengthM):
        unit = np.array([math.cos(state["heading"]), math.sin(state["heading"])])
        end = state["pos"] + unit * lengthM
        lineS.append(state["pos"].copy()); lineE.append(end.copy())
        geom.extend(["Line", "Line"]); sta.extend([state["station"], state["station"] + lengthM])
        curv.extend([0.0, 0.0]); sign.extend([1.0, 1.0])
        state["station"] += lengthM
        state["pos"] = end

    def spiral(turn, isEntry):
        pos, heading = state["pos"], state["heading"]
        startCurvature = 0.0 if isEntry else turn / radiusM
        rate = (turn / (radiusM * spiralM)) if isEntry else (-turn / (radiusM * spiralM))
        clothoid = Clothoid.StandardParams(pos[0], pos[1], heading, startCurvature, rate, spiralM)
        end = np.array([clothoid.X(spiralM), clothoid.Y(spiralM)])
        endHeading = heading + turn * spiralM / (2.0 * radiusM)
        intersection = geometry_engine.intersectLines(
            tuple(pos), (math.cos(heading), math.sin(heading)),
            tuple(end), (math.cos(endHeading), math.sin(endHeading)))
        spS.append(pos.copy()); spE.append(end); spPI.append(np.array(intersection))
        spL.append(spiralM)
        spRs.append(np.inf if isEntry else radiusM)
        spRe.append(radiusM if isEntry else np.inf)
        spRot.append("cw" if turn > 0 else "ccw")
        geom.extend(["Spiral", "Spiral"]); sta.extend([state["station"], state["station"] + spiralM])
        curv.extend([0.0, turn / radiusM] if isEntry else [turn / radiusM, 0.0])
        sign.extend([turn, turn])
        state["station"] += spiralM
        state["pos"] = end
        state["heading"] = endHeading

    def arc(turn):
        pos, heading = state["pos"], state["heading"]
        angle = turn * math.radians(sweepDeg)
        unit = np.array([math.cos(heading), math.sin(heading)])
        normal = turn * np.array([-unit[1], unit[0]])
        centre = pos + normal * radiusM
        offset = pos - centre
        rotated = np.array([math.cos(angle) * offset[0] - math.sin(angle) * offset[1],
                            math.sin(angle) * offset[0] + math.cos(angle) * offset[1]])
        end = centre + rotated
        cS.append(pos.copy()); cE.append(end); cC.append(centre)
        cR.append(radiusM); cRot.append("cw" if turn > 0 else "ccw")
        geom.extend(["Curve", "Curve"])
        sta.extend([state["station"], state["station"] + radiusM * abs(angle)])
        curv.extend([turn / radiusM] * 2); sign.extend([turn] * 2)
        state["station"] += radiusM * abs(angle)
        state["pos"] = end
        state["heading"] = heading + angle

    line(tangentM)
    spiral(1.0, True); arc(1.0); spiral(1.0, False)
    spiral(-1.0, True); arc(-1.0); spiral(-1.0, False)
    line(tangentM)

    return _arrays(geom, sta, curv, sign, lineS, lineE, spS, spE, spPI, spL, spRs, spRe, spRot,
                   cS, cE, cC, cR, cRot)


# Per element lengths in metres of an optimized alignment, from its re-chained station array
def elementLengthsM(lxml, stationKey="stationHorizontalNew"):
    stations = lxml[stationKey]
    return [(stations[i + 1] - stations[i]) * 1000.0 for i in range(0, len(stations), 2)]
