"""Equivalence gate: the shared coypu_engines package must give COYPU v0.4.0's results, bit for bit.

The one exception is optimization mode 4 (invertedShift), corrected since and tested in test_solver_performance.py.

Quick tests run every time: the pinned engine blobs, the shims (module identity, attribute patches, from-import
names) and the unit tests of the comparator. The gate itself runs only when COYPU_ENGINES_GATE=1 (about 10 minutes).

Environment variables:
  COYPU_ENGINES_GATE=1          run the gate. Without it the gate test is skipped and the skip says so.
  COYPU_GATE_CORRIDORS=<paths>  os.pathsep-separated LandXML files, parsed with readfile.ParseLandXML (EPSG:5514)
                                and added to the synthetic corridors. Each file is read in place and never copied.
  GATE_BASE_REF=<ref>           reference commit or ref instead of the pinned v0.4.0 commit. A ref is accepted only
                                when its engine blobs have the pinned SHA-256 values, otherwise the tests fail.

The reference modules are read from git and loaded under other names. The package modules come from the installed
coypu_engines distribution. Both run on the same inputs. Every output array, value, key order and warning must match
exactly: dtype, shape and raw bytes for arrays (so NaN payloads and the sign of zero count), type and IEEE bytes for
scalars.

Geometry stops on a wall-clock budget, so a case counts only when every converged_<profile> flag is True. The gate
asserts that every case converged. The optimizer's timingMs fields measure the clock, not the engine: they are checked
to be non-negative floats and then left out of the comparison. Its summary line goes to the real stderr, so it shows
without -s.
"""

import ast
import copy
import hashlib
import os
import pathlib
import struct
import subprocess
import sys
import time
import types

import numpy as np
import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import default_values  # noqa: E402
import vehicle_catalog  # noqa: E402

REFERENCE_COMMIT = "4b295ffb8d81439fc02c13e7f0ea0db4935e525a"
PINNED_BLOB_SHA256 = {
    "vehicle_engine.py": "2d361b597d61333d7c55f81eb6fcde1b9a60aa5d9798ea5f1b42c62503e8eb13",
    "geometry_engine.py": "d468da7fb5b0a7faa1bbd861773c56e5a6092b97e1dab1c7a0ed47ed854adeeb",
}
# The installed package: optimization mode 4 is corrected since v0.4.0, everything else must still give its results
PACKAGE_SHA256 = {
    "vehicle_engine.py": PINNED_BLOB_SHA256["vehicle_engine.py"],
    "geometry_engine.py": "ae8ddd0208cb718fe5907899865ce0ca9bdb2a8cfa51a8594d81d7e12f90dc64",
}
BASE_REF = os.environ.get("GATE_BASE_REF", REFERENCE_COMMIT)
ENGINE_MODULES = ("geometry_engine", "vehicle_engine")
PROFILES = ("I100", "I130", "I150", "K")
PROFILE_KEYS = {
    "I100": ("stationSpeed100", "speedLimits100"),
    "I130": ("stationSpeed130", "speedLimits130"),
    "I150": ("stationSpeed150", "speedLimits150"),
    "K": ("stationSpeedK", "speedLimitsK"),
}
LOOPS = ("runCalculationLoop", "runCalculationLoopI")
APPROACHES = (
    "standard",
    "limit",
    "minmax",
    {"I": "limit", "dI": "minmax", "nLin": "standard", "nILin": "limit"},
)
STOP_PATTERNS = ([], [[1.2, 20.0]])
KINEMATICS_RESULT_KEYS = (
    "kinematicsStationM",
    "kinematicsSpeedM",
    "kinematicsTimeS",
    "kinematicsAcceleration",
    "kinematicsForceTractionKN",
    "kinematicsForceBrakingKN",
    "kinematicsForceResistanceKN",
    "kinematicsDwellTimesS",
)
OPTIMIZER_CONFIG = {
    "dMaxM": 0.5,
    "lMinM": 25.0,
    "lkMaxM": 250.0,
    "isRMaxEnabled": False,
    "ratioCPercent": 50,
    "modeLcl": "shiftArc",
    "modeLscsl": "shiftAndExtend",
}
# Every mode but the corrected invertedShift
UNCHANGED_OPTIMIZER_MODES = ("shiftAndExtend", "extendSpirals", "shiftArc", "ratioAllocation")
PLAN_KEYS = (
    "lineStartX", "lineStartY", "lineEndX", "lineEndY", "lineStationStart",
    "spiralStartX", "spiralStartY", "spiralPIX", "spiralPIY", "spiralEndX", "spiralEndY",
    "spiralStationStart", "spiralLength", "spiralRadiusStart", "spiralRadiusEnd", "spiralRot", "spiralType",
    "curveStartX", "curveStartY", "curveCenterX", "curveCenterY", "curveEndX", "curveEndY",
    "curveStationStart", "curveRot", "curveRadius",
)

# (length m, kappa at start 1/m, kappa at end 1/m). Two samples per element, as the engines read them.
MIXED_ELEMENTS = (
    (600.0, 0.0, 0.0),
    (120.0, 0.0, 1 / 450),
    (400.0, 1 / 450, 1 / 450),
    (120.0, 1 / 450, 0.0),
    (500.0, 0.0, 0.0),
    (150.0, 0.0, -1 / 700),
    (500.0, -1 / 700, -1 / 700),
    (150.0, -1 / 700, 0.0),
    (800.0, 0.0, 0.0),
)
INFLECTION_ELEMENTS = (
    (200.0, 0.0, 0.0),
    (100.0, 0.0, 1 / 250),
    (100.0, -1 / 250, 0.0),
    (200.0, 0.0, 0.0),
    (120.0, 0.0, -1 / 400),
    (120.0, -1 / 400, -1 / 400),
    (150.0, -1 / 400, 0.0),
    (200.0, 0.0, 0.0),
)
TIGHT_S_ELEMENTS = (
    (300.0, 0.0, 0.0),
    (100.0, 0.0, 1 / 250),
    (200.0, 1 / 250, 1 / 250),
    (100.0, 1 / 250, 0.0),
    (200.0, 0.0, 0.0),
    (100.0, 0.0, -1 / 250),
    (200.0, -1 / 250, -1 / 250),
    (100.0, -1 / 250, 0.0),
    (300.0, 0.0, 0.0),
)
# Curves meet directly with a curvature step at the junction: the curve-curve boundary speed path.
CURVE_JUMP_ELEMENTS = (
    (300.0, 0.0, 0.0),
    (120.0, 0.0, 1 / 400),
    (300.0, 1 / 400, 1 / 400),
    (300.0, 1 / 250, 1 / 250),
    (120.0, 1 / 250, 0.0),
    (300.0, 0.0, 0.0),
)
SYNTHETIC_CORRIDORS = {
    "synthetic_mixed": {"elements": MIXED_ELEMENTS, "settings": {}},
    "synthetic_inflection": {"elements": INFLECTION_ELEMENTS, "settings": {"balanceInflectionCants": True}},
    "synthetic_tight_s": {"elements": TIGHT_S_ELEMENTS, "settings": {}},
    "synthetic_curve_jump": {"elements": CURVE_JUMP_ELEMENTS, "settings": {}},
}


# --- Reference and package modules -----------------------------------------------------------------------------------


def gitBlob(fileName):
    data = subprocess.run(
        ["git", "show", f"{BASE_REF}:{fileName}"], cwd=REPO, check=True, capture_output=True
    ).stdout
    digest = hashlib.sha256(data).hexdigest()
    if digest != PINNED_BLOB_SHA256[fileName]:
        raise AssertionError(f"{BASE_REF}:{fileName} has SHA-256 {digest}, expected {PINNED_BLOB_SHA256[fileName]}")
    return data


def loadReferenceModule(fileName):
    module = types.ModuleType("coypu_v040_" + fileName[: -len(".py")])
    exec(compile(gitBlob(fileName), f"{BASE_REF}:{fileName}", "exec"), module.__dict__)
    return module


def loadModules():
    referenceGeometry = loadReferenceModule("geometry_engine.py")
    referenceVehicle = loadReferenceModule("vehicle_engine.py")
    from coypu_engines import geometry_engine as packageGeometry
    from coypu_engines import vehicle_engine as packageVehicle

    assert referenceGeometry is not packageGeometry
    assert referenceVehicle is not packageVehicle
    assert referenceGeometry.GeometryCalculator is not packageGeometry.GeometryCalculator
    assert referenceGeometry.AlignmentOptimizer is not packageGeometry.AlignmentOptimizer
    assert referenceVehicle.VehicleCalculator is not packageVehicle.VehicleCalculator
    return referenceGeometry, packageGeometry, referenceVehicle, packageVehicle


# --- Comparator ------------------------------------------------------------------------------------------------------


class Comparison:
    def __init__(self):
        self.differences = []
        self.arrays = 0
        self.arrayElements = 0
        self.scalars = 0

    def add(self, path, message):
        self.differences.append(f"{path}: {message}")


def compareTree(reference, candidate, path, comparison):
    if isinstance(reference, dict):
        if not isinstance(candidate, dict) or list(reference) != list(candidate):
            comparison.add(path, "keys or key order differ")
            return
        for key in reference:
            compareTree(reference[key], candidate[key], f"{path}.{key}", comparison)
    elif isinstance(reference, np.ndarray):
        compareArray(reference, candidate, path, comparison)
    elif isinstance(reference, (list, tuple)):
        if type(reference) is not type(candidate) or len(reference) != len(candidate):
            comparison.add(path, "sequence type or length differs")
            return
        for index, (left, right) in enumerate(zip(reference, candidate)):
            compareTree(left, right, f"{path}[{index}]", comparison)
    else:
        compareScalar(reference, candidate, path, comparison)


def compareArray(reference, candidate, path, comparison):
    comparison.arrays += 1
    if not isinstance(candidate, np.ndarray):
        comparison.add(path, "candidate is not an array")
        return
    if reference.dtype != candidate.dtype:
        comparison.add(path, f"dtype {reference.dtype} != {candidate.dtype}")
        return
    if reference.shape != candidate.shape:
        comparison.add(path, f"shape {reference.shape} != {candidate.shape}")
        return
    comparison.arrayElements += reference.size
    if reference.dtype.kind == "O":
        for index in np.ndindex(reference.shape):
            compareTree(reference[index], candidate[index], f"{path}{list(index)}", comparison)
        return
    left = np.ascontiguousarray(reference)
    right = np.ascontiguousarray(candidate)
    leftBytes = left.tobytes()
    rightBytes = right.tobytes()
    if leftBytes == rightBytes:
        return
    itemBytes = left.dtype.itemsize
    leftRows = np.frombuffer(leftBytes, dtype=np.uint8).reshape(left.size, itemBytes)
    rightRows = np.frombuffer(rightBytes, dtype=np.uint8).reshape(right.size, itemBytes)
    firstFlat = int(np.argmax(np.any(leftRows != rightRows, axis=1)))
    index = np.unravel_index(firstFlat, left.shape)
    comparison.add(
        path,
        f"bytes differ, first at index {tuple(int(i) for i in index)}: "
        f"{left.flat[firstFlat]!r} != {right.flat[firstFlat]!r}",
    )


def compareScalar(reference, candidate, path, comparison):
    comparison.scalars += 1
    if type(reference) is not type(candidate):
        comparison.add(path, f"type {type(reference).__name__} != {type(candidate).__name__}")
        return
    if isinstance(reference, (float, np.floating)):
        if struct.pack("<d", float(reference)) != struct.pack("<d", float(candidate)):
            comparison.add(path, f"{reference!r} != {candidate!r}")
        return
    if reference != candidate:
        comparison.add(path, f"{reference!r} != {candidate!r}")


def comparisonOf(reference, candidate):
    comparison = Comparison()
    compareTree(reference, candidate, "root", comparison)
    return comparison.differences


# --- Corridors -------------------------------------------------------------------------------------------------------


def elementKind(kappaStart, kappaEnd):
    if kappaStart == 0 and kappaEnd == 0:
        return "Line"
    if kappaStart == kappaEnd:
        return "Curve"
    return "Spiral"


def buildCorridor(elements, cantMm=100.0):
    stations, geometry, curvature, curvatureSign = [], [], [], []
    boundaries = [0.0]
    position = 0.0
    for length, kappaStart, kappaEnd in elements:
        kind = elementKind(kappaStart, kappaEnd)
        if kind == "Spiral":
            elementSign = np.sign(kappaStart) if kappaStart != 0 else np.sign(kappaEnd)
        else:
            elementSign = np.sign(kappaStart)
        stations.extend([position, position + length])
        curvature.extend([kappaStart, kappaEnd])
        geometry.extend([kind, kind])
        curvatureSign.extend([elementSign, elementSign])
        position += length
        boundaries.append(position)

    cant = []
    for index in range(len(elements) + 1):
        value = 0.0
        for neighbour in (index - 1, index):
            if 0 <= neighbour < len(elements):
                _, kappaStart, kappaEnd = elements[neighbour]
                if elementKind(kappaStart, kappaEnd) == "Curve":
                    value = float(np.sign(kappaStart)) * cantMm
        cant.append(value)

    return {
        "stationHorizontal": np.array(stations) / 1000.0,
        "geometryType": np.array(geometry),
        "curvature": np.array(curvature, dtype=float),
        "curvatureSign": np.array(curvatureSign, dtype=float),
        "stationCant": np.array(boundaries) / 1000.0,
        "cant": np.array(cant, dtype=float),
        "stationVertical": np.array([0.0, 1.5, position / 1000.0]),
        "slope": np.array([0.0, 8.0]),
    }


def buildPlanGeometry(elements, stepM=0.5):
    """Plan keys the optimizer reads, integrated from the same element list that buildCorridor uses."""
    plan = {key: [] for key in PLAN_KEYS}
    x, y, heading, stationKm = 0.0, 0.0, 0.0, 0.0
    for length, kappaStart, kappaEnd in elements:
        kind = elementKind(kappaStart, kappaEnd)
        steps = max(1, int(round(length / stepM)))
        ds = length / steps
        startX, startY, startHeading = x, y, heading
        for index in range(steps):
            kappa = kappaStart + (kappaEnd - kappaStart) * (index + 0.5) / steps
            midHeading = heading + kappa * ds / 2
            x += ds * np.cos(midHeading)
            y += ds * np.sin(midHeading)
            heading += kappa * ds
        if kind == "Line":
            plan["lineStartX"].append(startX)
            plan["lineStartY"].append(startY)
            plan["lineEndX"].append(x)
            plan["lineEndY"].append(y)
            plan["lineStationStart"].append(stationKm)
        elif kind == "Curve":
            sign = 1.0 if kappaStart > 0 else -1.0
            radius = 1.0 / abs(kappaStart)
            plan["curveStartX"].append(startX)
            plan["curveStartY"].append(startY)
            plan["curveCenterX"].append(startX - sign * radius * np.sin(startHeading))
            plan["curveCenterY"].append(startY + sign * radius * np.cos(startHeading))
            plan["curveEndX"].append(x)
            plan["curveEndY"].append(y)
            plan["curveStationStart"].append(stationKm)
            plan["curveRot"].append("ccw" if sign > 0 else "cw")
            plan["curveRadius"].append(radius)
        else:
            d0 = np.array([np.cos(startHeading), np.sin(startHeading)])
            d1 = np.array([np.cos(heading), np.sin(heading)])
            tangentLengths = np.linalg.solve(np.column_stack([d0, d1]), np.array([x - startX, y - startY]))
            pi = np.array([startX, startY]) + tangentLengths[0] * d0
            plan["spiralStartX"].append(startX)
            plan["spiralStartY"].append(startY)
            plan["spiralPIX"].append(pi[0])
            plan["spiralPIY"].append(pi[1])
            plan["spiralEndX"].append(x)
            plan["spiralEndY"].append(y)
            plan["spiralStationStart"].append(stationKm)
            plan["spiralLength"].append(length)
            plan["spiralRadiusStart"].append(np.inf if kappaStart == 0 else 1.0 / abs(kappaStart))
            plan["spiralRadiusEnd"].append(np.inf if kappaEnd == 0 else 1.0 / abs(kappaEnd))
            plan["spiralRot"].append("ccw" if kappaStart + kappaEnd > 0 else "cw")
            plan["spiralType"].append("clothoid")
        stationKm += length / 1000.0
    return {key: np.array(values) for key, values in plan.items()}


def externalCorridors():
    paths = [path for path in os.environ.get("COYPU_GATE_CORRIDORS", "").split(os.pathsep) if path]
    if not paths:
        return []
    import readfile

    corridors = []
    for path in paths:
        text = readfile.ReadFile().Read(path)
        parsed = readfile.ReadFile().ParseLandXML(text, "EPSG:5514", 0)
        assert "error" not in parsed, f"{path}: {parsed.get('error')}"
        corridors.append((f"external:{pathlib.Path(path).name}", parsed, {}))
    return corridors


def allCorridors():
    synthetic = [
        (name, buildCorridor(spec["elements"]), spec["settings"]) for name, spec in SYNTHETIC_CORRIDORS.items()
    ]
    return synthetic + externalCorridors()


# --- Runs ------------------------------------------------------------------------------------------------------------


def loadCatalogueVehicles():
    catalogue = vehicle_catalog.VehicleCatalog()
    vehicles = []
    for filePath in sorted((REPO / "vehicles").glob("*.csv")):
        vehicle = catalogue.parseCatalogFile(filePath)
        assert vehicle is not None, filePath.name
        vehicles.append(vehicle)
    assert not catalogue.scanErrors
    return vehicles


def buildStorage(lxml, approach, extraSettings, defaultProfile="I150"):
    settings = copy.deepcopy(default_values.defVal)
    settings["designApproach"] = copy.deepcopy(approach)
    settings.update(copy.deepcopy(extraSettings))
    return {"settingsData": settings, "LandXML": lxml, "defaultProfile": defaultProfile}


def runGeometry(module, lxml, approach, extraSettings, loopName, defaultProfile="I150"):
    storage = buildStorage(lxml, approach, extraSettings, defaultProfile)
    calculator = module.GeometryCalculator(storage)
    getattr(calculator, loopName)()
    return storage


def vehicleCase(catalogueVehicle, profile, reverse):
    settings = catalogueVehicle.toVehicleSettings({})
    settings["speedLimitPlot"] = list(PROFILE_KEYS[profile])
    settings["runReversed"] = reverse
    return settings


def runVehicles(module, geometryStorage, vehicleSettings, stops, settingsOverrides=None):
    storage = copy.deepcopy(geometryStorage)
    storage["settingsData"]["vehicles"] = copy.deepcopy(vehicleSettings)
    storage["settingsData"]["trainStops"] = copy.deepcopy(stops)
    storage["settingsData"].update(copy.deepcopy(settingsOverrides or {}))
    calculator = module.VehicleCalculator(storage)
    calculator.calculateKinematics()
    calculator.speedLimitsToTime()
    return storage


def runOptimizer(module, lxml, config):
    storage = copy.deepcopy(lxml)
    summary, optimizedElements = module.AlignmentOptimizer(storage, copy.deepcopy(config)).run()
    assert storage["optimizationSummary"] is summary
    timing = summary.pop("timingMs")
    assert all(isinstance(value, float) and value >= 0.0 for value in timing.values()), timing
    return {"summary": summary, "optimizedElements": optimizedElements, "lxml": storage}


def checkKinematics(referenceResult, packageResult, vehicleCount, label):
    arrayRuns = 0
    warnedRuns = 0
    for index in range(vehicleCount):
        warningKey = f"kinematicsWarning_{index}"
        if warningKey in referenceResult or warningKey in packageResult:
            assert warningKey in referenceResult and warningKey in packageResult, f"{label} {warningKey}"
            warnedRuns += 1
            continue
        for key in KINEMATICS_RESULT_KEYS:
            assert f"{key}_{index}" in referenceResult, f"{label} {key}_{index}"
            assert f"{key}_{index}" in packageResult, f"{label} {key}_{index}"
        arrayRuns += 1
    return arrayRuns, warnedRuns


def specialVehicleCases(vehicle, trackSpanM):
    """Vehicle runs on branches the regular grid never reaches: unlimited, manual limits, dwell, no track data.

    Each entry is (label, onEmptyTrack, vehicle settings, stops, settings overrides). The train is longer than the
    track, so the train-too-long branch is reached on any corridor.
    """
    base = vehicleCase(vehicle, "I150", False)
    assert isinstance(base["trainParam"][0], list)
    manual = dict(base, speedLimitPlot=["manualSpeedLimits", "manualSpeedLimits"])
    longTrain = dict(manual, trainParam=[[*base["trainParam"][0][:3], trackSpanM + 1000.0]])
    limits = {"manualSpeedLimits": [[0.0, 120.0], [0.9, 60.0], [1.8, 100.0]]}
    zeroLimits = {"manualSpeedLimits": [[0.0, 120.0], [0.8, 0.0], [1.2, 120.0]]}
    # A design profile with a zero speed reports zeroSpeedSection first, so the train length goes on manual limits
    return [
        ("unlimited", False, dict(base, speedLimitPlot=["unlimited", "unlimited"]), [], {}),
        ("manual", False, manual, [], limits),
        ("manualZeroDwell", False, manual, [], zeroLimits),
        ("manualZeroStop", False, manual, [[1.0, 20.0]], zeroLimits),
        ("noTrackData", True, manual, [], {"manualSpeedLimits": []}),
        ("trainTooLong", False, longTrain, [], limits),
    ]


def checkSpecialBranch(label, result):
    warning = result.get("kinematicsWarning_0")
    if label == "noTrackData":
        assert warning == "noTrackData", label
    elif label == "trainTooLong":
        assert warning == "train_too_long", label
    else:
        assert warning is None, (label, warning)
    if label == "manualZeroDwell":
        assert result["kinematicsDwellTimesS_0"].sum() == 30.0, label
    if label == "manualZeroStop":
        assert result["kinematicsDwellTimesS_0"].sum() == 20.0, label


# --- Quick tests -----------------------------------------------------------------------------------------------------


def test_package_modules_are_the_pinned_files():
    import coypu_engines

    packageDirectory = pathlib.Path(coypu_engines.__file__).parent
    for fileName, pinned in PACKAGE_SHA256.items():
        assert hashlib.sha256((packageDirectory / fileName).read_bytes()).hexdigest() == pinned, fileName
        gitBlob(fileName)


def test_shims_are_the_package_modules():
    import coypu_engines.geometry_engine as packageGeometry
    import coypu_engines.vehicle_engine as packageVehicle

    import geometry_engine
    import vehicle_engine

    assert geometry_engine is packageGeometry
    assert vehicle_engine is packageVehicle


def test_shims_export_every_public_name_of_v040():
    from coypu_engines import geometry_engine as packageGeometry
    from coypu_engines import vehicle_engine as packageVehicle

    import geometry_engine as shimGeometry
    import vehicle_engine as shimVehicle

    for reference, package, shim in (
        (loadReferenceModule("geometry_engine.py"), packageGeometry, shimGeometry),
        (loadReferenceModule("vehicle_engine.py"), packageVehicle, shimVehicle),
    ):
        publicNames = [name for name in vars(reference) if not name.startswith("__")]
        assert publicNames
        for name in publicNames:
            assert hasattr(shim, name), name
            assert getattr(shim, name) is getattr(package, name), name


def test_attribute_patch_on_the_shim_reaches_the_engine(monkeypatch):
    import geometry_engine as shimGeometry

    lxml = buildCorridor(MIXED_ELEMENTS)
    baseline = buildStorage(copy.deepcopy(lxml), "standard", {})
    shimGeometry.GeometryCalculator(baseline).runCalculationLoop()
    assert all(baseline["LandXML"][f"converged_{profile}"] is True for profile in PROFILES)

    with monkeypatch.context() as patch:
        patch.setattr(shimGeometry, "ITERATION_HARD_CAP", 3)
        capped = buildStorage(copy.deepcopy(lxml), "standard", {})
        shimGeometry.GeometryCalculator(capped).runCalculationLoop()
        assert [capped["LandXML"][f"converged_{profile}"] for profile in PROFILES] == [False] * 4
    assert shimGeometry.ITERATION_HARD_CAP == 4000


def test_attribute_patch_on_the_time_budget_reaches_the_engine(monkeypatch):
    import geometry_engine as shimGeometry

    with monkeypatch.context() as patch:
        patch.setattr(shimGeometry, "ITERATION_TIME_BUDGET_S", 0.0)
        storage = buildStorage(buildCorridor(MIXED_ELEMENTS), "standard", {})
        shimGeometry.GeometryCalculator(storage).runCalculationLoop()
        assert not all(storage["LandXML"][f"converged_{profile}"] is True for profile in PROFILES)
    assert shimGeometry.ITERATION_TIME_BUDGET_S == 20.0


def scanCoypuEngineNames():
    names = {module: set() for module in ENGINE_MODULES}
    for path in sorted(REPO.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        aliases = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module in ENGINE_MODULES:
                names[node.module].update(alias.name for alias in node.names)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name in ENGINE_MODULES:
                        aliases[alias.asname or alias.name] = alias.name
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in aliases:
                names[aliases[node.value.id]].add(node.attr)
    return names


def test_every_name_coypu_takes_from_the_engines_imports_from_the_shims():
    names = scanCoypuEngineNames()
    assert "*" not in names["geometry_engine"] and "*" not in names["vehicle_engine"]
    assert "AlignmentOptimizer" in names["geometry_engine"]
    assert "VehicleCalculator" in names["vehicle_engine"]
    assert "SLEW_VISIBLE_THRESHOLD_MM" in names["geometry_engine"]
    statements = "\n".join(f"from {module} import {', '.join(sorted(names[module]))}" for module in ENGINE_MODULES)
    subprocess.run([sys.executable, "-c", statements], cwd=REPO, check=True, capture_output=True)


def test_comparator_accepts_identical_nan_and_equal_values():
    values = np.array([1.0, np.nan, 3.0])
    assert comparisonOf({"a": values}, {"a": values.copy()}) == []
    assert comparisonOf(float("nan"), float("nan")) == []


def test_comparator_flags_signed_zero():
    assert comparisonOf(np.array([0.0]), np.array([-0.0])) != []
    assert comparisonOf(0.0, -0.0) != []


def test_comparator_flags_one_ulp_and_names_the_first_index():
    base = np.array([1.0, 2.0, 3.0])
    changed = base.copy()
    changed[1] = np.nextafter(changed[1], np.inf)
    differences = comparisonOf(base, changed)
    assert len(differences) == 1
    assert "index (1,)" in differences[0]


def test_comparator_flags_nan_moved_and_nan_payload():
    assert comparisonOf(np.array([1.0, np.nan]), np.array([np.nan, 1.0])) != []
    payloadNan = struct.unpack("<d", struct.pack("<Q", 0x7FF8000000000001))[0]
    assert comparisonOf(np.array([np.nan]), np.array([payloadNan])) != []


def test_comparator_flags_dtype_shape_type_and_key_order():
    assert comparisonOf(np.array([1.0]), np.array([1.0], dtype=np.float32)) != []
    assert comparisonOf(np.array([1.0, 2.0]), np.array([[1.0, 2.0]])) != []
    assert comparisonOf(1, 1.0) != []
    assert comparisonOf({"a": 1, "b": 2}, {"b": 2, "a": 1}) != []


# --- The gate --------------------------------------------------------------------------------------------------------


def gateCorridor(name, lxml, settings, modules, vehicles, comparison, stats):
    referenceGeometry, packageGeometry = modules[0], modules[1]
    for approach in APPROACHES:
        for loopName in LOOPS:
            caseName = f"{name}/{loopName}/{approach if isinstance(approach, str) else 'dict'}"
            referenceStorage = runGeometry(referenceGeometry, copy.deepcopy(lxml), approach, settings, loopName)
            packageStorage = runGeometry(packageGeometry, copy.deepcopy(lxml), approach, settings, loopName)
            stats["geometry"] += 1
            compareTree(referenceStorage, packageStorage, caseName + ".geometry", comparison)
            unconverged = [
                profile
                for profile in PROFILES
                if not (referenceStorage["LandXML"][f"converged_{profile}"] is True
                        and packageStorage["LandXML"][f"converged_{profile}"] is True)
            ]
            if unconverged:
                stats["skipped"].append((caseName, unconverged))
                continue
            gateVehicles(caseName, referenceStorage, packageStorage, vehicles, modules, comparison, stats)


def gateVehicles(caseName, referenceStorage, packageStorage, vehicles, modules, comparison, stats):
    referenceVehicle, packageVehicle = modules[2], modules[3]
    for stops in STOP_PATTERNS:
        for reverse in (False, True):
            for vehicle in vehicles:
                for profile in PROFILES:
                    vehicleSettings = [vehicleCase(vehicle, profile, reverse)]
                    label = f"{caseName}/{vehicle.vehicleName}/{profile}/{reverse}/{bool(stops)}"
                    referenceResult = runVehicles(referenceVehicle, referenceStorage, vehicleSettings, stops)
                    packageResult = runVehicles(packageVehicle, packageStorage, vehicleSettings, stops)
                    stats["vehicle"] += 1
                    compareTree(referenceResult, packageResult, label, comparison)
                    arrayRuns, warnedRuns = checkKinematics(referenceResult, packageResult, 1, label)
                    stats["arrayRuns"] += arrayRuns
                    stats["warnedRuns"] += warnedRuns
            vehicleSettings = []
            for index, vehicle in enumerate(vehicles):
                profile = PROFILES[index % len(PROFILES)]
                vehicleSettings.append(vehicleCase(vehicle, profile, reverse != (index % 2 == 1)))
            label = f"{caseName}/all-vehicles/{reverse}/{bool(stops)}"
            referenceResult = runVehicles(referenceVehicle, referenceStorage, vehicleSettings, stops)
            packageResult = runVehicles(packageVehicle, packageStorage, vehicleSettings, stops)
            stats["vehicle"] += 1
            compareTree(referenceResult, packageResult, label, comparison)
            arrayRuns, warnedRuns = checkKinematics(referenceResult, packageResult, len(vehicles), label)
            stats["arrayRuns"] += arrayRuns
            stats["warnedRuns"] += warnedRuns


def gateDefaultProfiles(name, lxml, settings, modules, comparison, stats):
    for defaultProfile in ("I100", "I130", "K"):
        referenceStorage = runGeometry(modules[0], copy.deepcopy(lxml), "standard", settings,
                                       "runCalculationLoop", defaultProfile)
        packageStorage = runGeometry(modules[1], copy.deepcopy(lxml), "standard", settings,
                                     "runCalculationLoop", defaultProfile)
        stats["defaultProfile"] += 1
        if not all(referenceStorage["LandXML"][f"converged_{p}"] is True
                   and packageStorage["LandXML"][f"converged_{p}"] is True for p in PROFILES):
            stats["skipped"].append((f"{name}/defaultProfile {defaultProfile}", "not converged"))
            continue
        compareTree(referenceStorage, packageStorage, f"{name}/defaultProfile={defaultProfile}", comparison)


def gateSpecialAndOptimizer(name, lxml, settings, modules, vehicles, comparison, stats):
    referenceGeometry, packageGeometry, referenceVehicle, packageVehicle = modules
    referenceStorage = runGeometry(referenceGeometry, copy.deepcopy(lxml), "standard", settings, "runCalculationLoop")
    packageStorage = runGeometry(packageGeometry, copy.deepcopy(lxml), "standard", settings, "runCalculationLoop")
    referenceEmpty = copy.deepcopy(referenceStorage)
    referenceEmpty["LandXML"] = {}
    packageEmpty = copy.deepcopy(packageStorage)
    packageEmpty["LandXML"] = {}
    stations = np.asarray(lxml["stationHorizontal"], dtype=float)
    trackSpanM = float(stations.max() - stations.min()) * 1000.0
    for label, onEmptyTrack, vehicleSettings, stops, overrides in specialVehicleCases(vehicles[0], trackSpanM):
        referenceResult = runVehicles(
            referenceVehicle, referenceEmpty if onEmptyTrack else referenceStorage, [vehicleSettings], stops, overrides
        )
        packageResult = runVehicles(
            packageVehicle, packageEmpty if onEmptyTrack else packageStorage, [vehicleSettings], stops, overrides
        )
        checkSpecialBranch(label, referenceResult)
        compareTree(referenceResult, packageResult, f"{name}/special/{label}", comparison)
        stats["special"] += 1
    optimizerLxml = copy.deepcopy(lxml)
    if name == "synthetic_mixed":
        optimizerLxml.update(buildPlanGeometry(SYNTHETIC_CORRIDORS[name]["elements"]))
    if "lineStartX" not in optimizerLxml:
        return
    for mode in UNCHANGED_OPTIMIZER_MODES:
        config = dict(OPTIMIZER_CONFIG, modeLscsl=mode)
        referenceOut = runOptimizer(referenceGeometry, optimizerLxml, config)
        packageOut = runOptimizer(packageGeometry, optimizerLxml, config)
        compareTree(referenceOut, packageOut, f"{name}/optimizer/{mode}", comparison)
        stats["optimizer"] += 1
        if referenceOut["optimizedElements"]:
            stats["optimized"] += 1


@pytest.mark.skipif(
    os.environ.get("COYPU_ENGINES_GATE") != "1",
    reason="set COYPU_ENGINES_GATE=1 to run the shared engines gate (about 10 minutes)",
)
def test_shared_engines_match_reference_on_every_case(capfd):
    started = time.perf_counter()
    modules = loadModules()
    vehicles = loadCatalogueVehicles()
    assert len(vehicles) == 4
    comparison = Comparison()
    stats = {"geometry": 0, "vehicle": 0, "arrayRuns": 0, "warnedRuns": 0, "special": 0, "optimizer": 0,
             "optimized": 0, "defaultProfile": 0, "skipped": []}
    corridors = allCorridors()
    for name, lxml, settings in corridors:
        gateCorridor(name, lxml, settings, modules, vehicles, comparison, stats)
        gateDefaultProfiles(name, lxml, settings, modules, comparison, stats)
        gateSpecialAndOptimizer(name, lxml, settings, modules, vehicles, comparison, stats)
    elapsed = time.perf_counter() - started
    summary = (
        f"\nshared engines gate: corridors {len(corridors)}, geometry cases {stats['geometry']}, "
        f"defaultProfile cases {stats['defaultProfile']}, vehicle cases {stats['vehicle']}, "
        f"kinematic runs with all eight arrays {stats['arrayRuns']}, runs stopped by a warning {stats['warnedRuns']}, "
        f"special vehicle runs {stats['special']}, optimizer runs {stats['optimizer']} "
        f"(changed the alignment {stats['optimized']}), "
        f"arrays compared {comparison.arrays}, array elements compared {comparison.arrayElements}, "
        f"scalars compared {comparison.scalars}, differences {len(comparison.differences)}, "
        f"unconverged skipped {len(stats['skipped'])}, time {elapsed:.1f} s\n"
    )
    with capfd.disabled():
        sys.__stderr__.write(summary)
        sys.__stderr__.flush()
    assert stats["skipped"] == [], stats["skipped"]
    assert comparison.differences == [], comparison.differences[:20]
