# What the panel of the element shows, read from the parsed alignment and the calculated profiles.
# Nothing here calculates a design value, it only looks the stored ones up
import numpy as np

import profile_state

# A permitted speed that falls and rises again this quickly is worth a look
SHORT_DROP_MAX_LENGTH_M = 50.0
SHORT_DROP_MIN_KMH = 20.0

# Factor of the cant equation, the one the geometry engine uses
CANT_EQUATION_FACTOR = 11.8

TYPE_CURVE = "Curve"
TYPE_SPIRAL = "Spiral"
TYPE_LINE = "Line"


def hasValues(values):
    return values is not None and len(values) > 0


# Start and end chainage of every element in kilometres, stored by the parser as pairs
def elementBounds(lxml):
    stations = np.asarray((lxml or {}).get("stationHorizontal", []), dtype=float)
    if stations.size < 2 or stations.size % 2 or len(lxml.get("geometryType", [])) != stations.size:
        return np.array([]), np.array([])
    return stations[::2], stations[1::2]


def elementCount(lxml):
    return len(elementBounds(lxml)[0])


# Position of the element under a chainage, None off the line
def elementIndexAt(lxml, stationKm):
    starts, ends = elementBounds(lxml)
    if starts.size == 0 or stationKm is None or stationKm < starts[0] or stationKm > ends[-1]:
        return None
    return int(max(0, np.searchsorted(starts, stationKm, side="right") - 1))


# Values of left curves are stored below zero. Turned by the side of the curve, a cant that helps
# is above zero for both sides and only a cant against the curve stays below it
def towardsCurve(lxml, stationsKm, values):
    values = np.asarray(values, dtype=float)
    signs = np.asarray((lxml or {}).get("curvatureSign", []), dtype=float)
    axisStations = np.asarray((lxml or {}).get("stationHorizontal", []), dtype=float)
    if signs.size == 0 or signs.size != axisStations.size:
        return np.abs(values)
    if values.size != signs.size:
        nearest = np.clip(np.searchsorted(axisStations, np.asarray(stationsKm, dtype=float)), 0, signs.size - 1)
        signs = signs[nearest]
    return values * np.where(signs < 0, -1.0, 1.0)


# Start and end value of one element from an array stored in the same pairs as the elements
def pairAt(lxml, key, index):
    values = lxml.get(key)
    if not hasValues(values) or len(values) != len(lxml.get("stationHorizontal", [])):
        return None
    pair = towardsCurve(lxml, lxml["stationHorizontal"], values)[2 * index:2 * index + 2]
    return (float(pair[0]), float(pair[1])) if np.all(np.isfinite(pair)) else None


# Permitted speed of one profile at a chainage, the limits are steps valid from their chainage on
def permittedSpeedAt(dataStorage, profileKey, stationKm):
    stationKey, speedKey = profile_state.storageKeysFor(profileKey)
    stations, speeds = dataStorage.get(stationKey), dataStorage.get(speedKey)
    if not (hasValues(stations) and hasValues(speeds)) or len(stations) != len(speeds):
        return None
    index = int(np.searchsorted(np.asarray(stations, dtype=float), stationKm, side="right") - 1)
    speed = float(speeds[index]) if index >= 0 else float("nan")
    return speed if np.isfinite(speed) else None


# Everything the panel shows about one element, None where the project has no such value
def elementInfo(dataStorage, index, profileKey):
    lxml = dataStorage.get("LandXML") or {}
    starts, ends = elementBounds(lxml)
    if index is None or not 0 <= index < starts.size:
        return None

    curvature = np.abs(np.asarray(lxml.get("curvature", []), dtype=float)[2 * index:2 * index + 2])
    signs = np.asarray(lxml.get("curvatureSign", []), dtype=float)[2 * index:2 * index + 2]
    elementType = str(lxml["geometryType"][2 * index])
    middleKm = (starts[index] + ends[index]) / 2.0

    cantPair = pairAt(lxml, "cantPossible", index)
    if cantPair is None and hasValues(lxml.get("cant")) and hasValues(lxml.get("stationCant")):
        measured = towardsCurve(lxml, lxml["stationCant"], lxml["cant"])
        cantPair = tuple(float(value) for value in np.interp([starts[index], ends[index]],
                                                             lxml["stationCant"], measured))
    deficiencyPair = None if profileKey == "TTP" else pairAt(lxml, f"cDef{profileKey}", index)

    settingsData = dataStorage.get("settingsData") or {}
    maxCant = settingsData.get("maxD", 150.0)
    return {
        "index": index, "count": int(starts.size), "type": elementType,
        "startKm": float(starts[index]), "endKm": float(ends[index]), "middleKm": float(middleKm),
        "lengthM": float((ends[index] - starts[index]) * 1000.0),
        "radiusM": 1.0 / float(curvature[0]) if elementType == TYPE_CURVE and curvature.size and curvature[0] > 0 else None,
        "isRight": bool(signs[0] > 0) if signs.size and elementType != TYPE_LINE else None,
        "cantMm": cantPair, "deficiencyMm": deficiencyPair,
        "maxCantMm": float(maxCant[0]) if isinstance(maxCant, (list, tuple)) else float(maxCant),
        "maxDeficiencyMm": profile_state.PROFILE_CANT_DEFICIENCY_MM.get(profileKey),
        "speedKmh": permittedSpeedAt(dataStorage, profileKey, middleKm),
    }


# Both sides of the cant equation for a curve with a finished design, None for anything else
def verifyDeficiency(info):
    if not info or not info["radiusM"] or not info["speedKmh"] or not info["cantMm"] or not info["deficiencyMm"]:
        return None
    return CANT_EQUATION_FACTOR * info["speedKmh"] ** 2 / info["radiusM"] - info["cantMm"][0]


# Places where the permitted speed falls for a moment only, between two faster stretches
def shortSpeedDrops(dataStorage, profileKey):
    stationKey, speedKey = profile_state.storageKeysFor(profileKey)
    stations, speeds = dataStorage.get(stationKey), dataStorage.get(speedKey)
    if not (hasValues(stations) and hasValues(speeds)) or len(stations) != len(speeds):
        return []
    stations, speeds = np.asarray(stations, dtype=float), np.asarray(speeds, dtype=float)

    # Neighbouring steps of the same speed are one stretch, a step without length is none
    runs = []
    for index in range(len(stations) - 1):
        if stations[index + 1] - stations[index] <= 1e-9 or not np.isfinite(speeds[index]):
            continue
        if runs and runs[-1][2] == speeds[index]:
            runs[-1][1] = stations[index + 1]
        else:
            runs.append([stations[index], stations[index + 1], speeds[index]])

    drops = []
    for before, run, after in zip(runs, runs[1:], runs[2:]):
        lengthM = (run[1] - run[0]) * 1000.0
        fall = min(before[2], after[2]) - run[2]
        if lengthM <= SHORT_DROP_MAX_LENGTH_M and fall >= SHORT_DROP_MIN_KMH:
            drops.append({"startKm": float(run[0]), "endKm": float(run[1]), "lengthM": float(lengthM),
                          "fromKmh": float(before[2]), "toKmh": float(run[2])})
    return drops
