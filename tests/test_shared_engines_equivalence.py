"""Equivalence gate: the shared coypu_engines package must give COYPU v0.4.0's results, bit for bit.

The reference modules are read from git (v0.4.0) and loaded under other names. The package modules come from the
installed coypu_engines distribution. Both run on the same inputs, and every output array and every warning must match
with np.array_equal (exact equality for everything else).

Geometry stops on a wall-clock budget, so a case counts only when every converged_<profile> flag is True. The gate
asserts that every case converged and reports the cases it compared.
"""

import copy
import hashlib
import pathlib
import subprocess
import sys
import time
import types

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import default_values  # noqa: E402
import vehicle_catalog  # noqa: E402

BASE_REF = "v0.4.0"
ENGINE_FILES = ("vehicle_engine.py", "geometry_engine.py")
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
CORRIDORS = {
    "synthetic_mixed": {"elements": MIXED_ELEMENTS, "settings": {}},
    "synthetic_inflection": {
        "elements": INFLECTION_ELEMENTS,
        "settings": {"balanceInflectionCants": True},
    },
    "synthetic_tight_s": {"elements": TIGHT_S_ELEMENTS, "settings": {}},
}


def gitBlob(fileName):
    return subprocess.run(
        ["git", "show", f"{BASE_REF}:{fileName}"], cwd=REPO, check=True, capture_output=True
    ).stdout


def loadReferenceModule(fileName):
    module = types.ModuleType("coypu_v040_" + fileName[: -len(".py")])
    exec(compile(gitBlob(fileName), f"{BASE_REF}:{fileName}", "exec"), module.__dict__)
    return module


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


def loadCatalogueVehicles():
    catalogue = vehicle_catalog.VehicleCatalog()
    vehicles = []
    for filePath in sorted((REPO / "vehicles").glob("*.csv")):
        vehicle = catalogue.parseCatalogFile(filePath)
        assert vehicle is not None, filePath.name
        vehicles.append(vehicle)
    assert not catalogue.scanErrors
    return vehicles


def buildStorage(lxml, approach, extraSettings):
    settings = copy.deepcopy(default_values.defVal)
    settings["designApproach"] = copy.deepcopy(approach)
    settings.update(copy.deepcopy(extraSettings))
    return {"settingsData": settings, "LandXML": lxml, "defaultProfile": "I150"}


def vehicleCase(catalogueVehicle, profile, reverse):
    settings = catalogueVehicle.toVehicleSettings({})
    settings["speedLimitPlot"] = list(PROFILE_KEYS[profile])
    settings["runReversed"] = reverse
    return settings


def diffValues(reference, candidate, path, differences, counts):
    if isinstance(reference, dict):
        if not isinstance(candidate, dict) or set(reference) != set(candidate):
            differences.append(f"{path}: keys differ")
            return
        for key in reference:
            diffValues(reference[key], candidate[key], f"{path}.{key}", differences, counts)
    elif isinstance(reference, np.ndarray):
        counts["arrays"] += 1
        if not isinstance(candidate, np.ndarray) or reference.dtype != candidate.dtype:
            differences.append(f"{path}: array type or dtype differs")
        elif reference.shape != candidate.shape or not np.array_equal(reference, candidate):
            differences.append(f"{path}: array differs")
    elif isinstance(reference, (list, tuple)):
        if not isinstance(candidate, (list, tuple)) or len(reference) != len(candidate):
            differences.append(f"{path}: sequence length differs")
            return
        for index, (left, right) in enumerate(zip(reference, candidate)):
            diffValues(left, right, f"{path}[{index}]", differences, counts)
    else:
        counts["values"] += 1
        if type(reference) is not type(candidate) or reference != candidate:
            differences.append(f"{path}: {reference!r} != {candidate!r}")


def runGeometry(module, lxml, approach, extraSettings, loopName):
    storage = buildStorage(lxml, approach, extraSettings)
    calculator = module.GeometryCalculator(storage)
    getattr(calculator, loopName)()
    return storage


def runVehicles(module, geometryStorage, vehicleSettings, stops):
    storage = copy.deepcopy(geometryStorage)
    storage["settingsData"]["vehicles"] = copy.deepcopy(vehicleSettings)
    storage["settingsData"]["trainStops"] = copy.deepcopy(stops)
    calculator = module.VehicleCalculator(storage)
    calculator.calculateKinematics()
    calculator.speedLimitsToTime()
    return storage


def test_package_modules_are_the_v040_blobs():
    import coypu_engines

    packageDirectory = pathlib.Path(coypu_engines.__file__).parent
    for fileName in ENGINE_FILES:
        packageDigest = hashlib.sha256((packageDirectory / fileName).read_bytes()).hexdigest()
        assert packageDigest == hashlib.sha256(gitBlob(fileName)).hexdigest(), fileName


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
            shimValue, packageValue = getattr(shim, name), getattr(package, name)
            assert shimValue is packageValue or (type(shimValue) is type(packageValue) and shimValue == packageValue), name


def test_shared_engines_match_v040_on_every_case():
    started = time.perf_counter()
    referenceGeometry = loadReferenceModule("geometry_engine.py")
    referenceVehicle = loadReferenceModule("vehicle_engine.py")
    from coypu_engines import geometry_engine as packageGeometry
    from coypu_engines import vehicle_engine as packageVehicle

    vehicles = loadCatalogueVehicles()
    assert len(vehicles) == 4

    differences = []
    counts = {"arrays": 0, "values": 0}
    geometryCases = 0
    vehicleCases = 0
    kinematicRuns = 0
    kinematicWarnedRuns = 0
    skipped = []

    for corridorName, corridor in CORRIDORS.items():
        for approach in APPROACHES:
            for loopName in LOOPS:
                caseName = f"{corridorName}/{loopName}/{approach if isinstance(approach, str) else 'dict'}"
                lxml = buildCorridor(corridor["elements"])
                referenceStorage = runGeometry(
                    referenceGeometry, copy.deepcopy(lxml), approach, corridor["settings"], loopName
                )
                packageStorage = runGeometry(
                    packageGeometry, copy.deepcopy(lxml), approach, corridor["settings"], loopName
                )
                geometryCases += 1
                diffValues(referenceStorage, packageStorage, caseName + ".geometry", differences, counts)

                unconverged = [
                    profile
                    for profile in PROFILES
                    if not (referenceStorage["LandXML"][f"converged_{profile}"] is True
                            and packageStorage["LandXML"][f"converged_{profile}"] is True)
                ]
                if unconverged:
                    skipped.append((caseName, unconverged))
                    continue

                for stops in STOP_PATTERNS:
                    for reverse in (False, True):
                        for vehicle in vehicles:
                            for profile in PROFILES:
                                vehicleSettings = [vehicleCase(vehicle, profile, reverse)]
                                caseLabel = f"{caseName}/{vehicle.vehicleName}/{profile}/{reverse}/{bool(stops)}"
                                referenceResult = runVehicles(
                                    referenceVehicle, referenceStorage, vehicleSettings, stops
                                )
                                packageResult = runVehicles(packageVehicle, packageStorage, vehicleSettings, stops)
                                vehicleCases += 1
                                diffValues(referenceResult, packageResult, caseLabel, differences, counts)
                                arrayRuns, warnedRuns = _checkKinematics(
                                    referenceResult, packageResult, 1, caseLabel
                                )
                                kinematicRuns += arrayRuns
                                kinematicWarnedRuns += warnedRuns

                        vehicleSettings = []
                        for index, vehicle in enumerate(vehicles):
                            profile = PROFILES[index % len(PROFILES)]
                            vehicleSettings.append(vehicleCase(vehicle, profile, reverse != (index % 2 == 1)))
                        caseLabel = f"{caseName}/all-vehicles/{reverse}/{bool(stops)}"
                        referenceResult = runVehicles(referenceVehicle, referenceStorage, vehicleSettings, stops)
                        packageResult = runVehicles(packageVehicle, packageStorage, vehicleSettings, stops)
                        vehicleCases += 1
                        diffValues(referenceResult, packageResult, caseLabel, differences, counts)
                        arrayRuns, warnedRuns = _checkKinematics(
                            referenceResult, packageResult, len(vehicles), caseLabel
                        )
                        kinematicRuns += arrayRuns
                        kinematicWarnedRuns += warnedRuns

    elapsed = time.perf_counter() - started
    print(
        f"\nshared engines gate: geometry cases {geometryCases}, vehicle cases {vehicleCases}, "
        f"kinematic runs with all eight arrays {kinematicRuns}, runs stopped by a warning {kinematicWarnedRuns}, "
        f"arrays compared {counts['arrays']}, values compared {counts['values']}, "
        f"differences {len(differences)}, unconverged skipped {len(skipped)}, time {elapsed:.1f} s"
    )
    assert skipped == [], skipped
    assert differences == [], differences[:20]


def _checkKinematics(referenceResult, packageResult, vehicleCount, label):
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
