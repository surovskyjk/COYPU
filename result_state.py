# Which inputs changed after a result was calculated. An old result stays on screen, but it says so.
# The record lives only while the program runs, the project file does not change
import hashlib

import profile_state
import scenario_matrix
import simulation_runner

# Parts of the input, in the order they are named
PART_LINE = "line"
PART_STOPS = "stops"
PART_VEHICLE = "vehicle"
PART_SPEEDS = "speeds"
PART_LIMITS = "limits"
PART_APPROACH = "approach"

# Elements of the line the cant design reads
DESIGN_LANDXML_KEYS = ("stationHorizontal", "geometryType", "curvature", "curvatureSign", "spiralType")
AS_BUILT_LANDXML_KEYS = ("stationCant", "cant")

LIMIT_SETTING_KEYS = ("I", "dI", "nLin", "nILin", "maxD", "vInit", "iterationStep", "maxIterations")
APPROACH_SETTING_KEYS = ("designApproach", "disableGeometryMaxD", "balanceInflectionCants")


# A settings window gives back 150.0 where the project held [150], which is no change
def canonical(value):
    if isinstance(value, dict):
        return {key: canonical(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return canonical(value[0]) if len(value) == 1 else [canonical(item) for item in value]
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    return value


def signature(values):
    digest = hashlib.sha1()
    for value in values:
        digest.update(scenario_matrix.signatureBytes(canonical(value) if value is not None else []))
    return digest.hexdigest()


# What the engine reads from a vehicle. A new name moves no train, and every speed profile is calculated at once,
# so only a vehicle that drives by its own limits carries a profile
def vehicleInputs(vehicle):
    inputs = {key: vehicle.get(key) for key in scenario_matrix.VEHICLE_SIGNATURE_KEYS}
    for tableKey in ("trainParam", "trainRes", "trainTrac"):
        inputs[tableKey] = [list(row[1:]) for row in vehicle.get(tableKey) or []]
    for speedKey in ("trainInitialSpeed", "trainFinalSpeed"):
        inputs[speedKey] = vehicle.get(speedKey) or 0.0
    if not profile_state.isVehicleOverridden(vehicle):
        inputs["speedLimitPlot"] = None
    return inputs


# Everything a run of the train depends on
def runInputs(dataStorage, projectedStops):
    dataStorage = dataStorage or {}
    settingsData = dataStorage.get("settingsData") or {}
    lxml = dataStorage.get("LandXML") or {}
    vehicles = scenario_matrix.matrixVehicles(settingsData)
    # The speeds typed by hand count only for a vehicle that runs by them
    hasManualSpeeds = any("manualSpeedLimits" in (vehicle.get("speedLimitPlot") or []) for vehicle in vehicles)
    return {
        PART_LINE: signature(lxml.get(key) for key in simulation_runner.SIMULATION_LANDXML_KEYS),
        PART_STOPS: signature([list(stop[:2]) for stop in projectedStops] or [None]),
        PART_VEHICLE: signature(vehicleInputs(vehicle) for vehicle in vehicles),
        PART_SPEEDS: signature([settingsData.get("manualSpeedLimits") if hasManualSpeeds else None]
                               + [dataStorage.get(storageKey) for profileKey in profile_state.PROFILE_KEYS
                                  for storageKey in profile_state.storageKeysFor(profileKey)]),
    }


# Everything the cant design depends on. The measured cant counts only when it is what was calculated with
def designInputs(dataStorage, isAsBuilt):
    settingsData = (dataStorage or {}).get("settingsData") or {}
    lxml = (dataStorage or {}).get("LandXML") or {}
    lineKeys = DESIGN_LANDXML_KEYS + (AS_BUILT_LANDXML_KEYS if isAsBuilt else ())
    return {
        PART_LINE: signature(lxml.get(key) for key in lineKeys),
        PART_LIMITS: signature(settingsData.get(key) for key in LIMIT_SETTING_KEYS),
        PART_APPROACH: signature(settingsData.get(key) for key in APPROACH_SETTING_KEYS),
    }


# Names of the parts that differ, in the order they are named on screen
def changedParts(calculatedWith, current):
    if not calculatedWith:
        return []
    return [part for part, value in current.items() if calculatedWith.get(part) != value]
