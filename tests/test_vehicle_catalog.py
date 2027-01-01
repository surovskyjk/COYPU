"""
Unit tests for the vehicle catalog CSV parser and F(v) sampler.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import pytest
from vehicle_catalog import VehicleCatalog, CatalogVehicle


BEMU_CSV = """Section,Col1,Col2,Col3,Col4,Col5,Col6
Meta,vehicleName,Generic BEMU
Meta,maxSpeedKmh,160
Meta,massTonnes,113.5
Meta,lengthM,52.9
Meta,brakeDecelMs2,1.0
Meta,maxTractiveForceKN,112.5
Param,Generic BEMU,1.08,113.5,52.9
Res,Generic BEMU,1.6616,0.00415,0.00017
Trac,Generic BEMU,0,53.724,112.5,0,0
Trac,Generic BEMU,53.724,95.72,264.1023212,-3.758085809,0.017385477
Trac,Generic BEMU,95.72,160,152.6900328,-1.247380411,0.003296517
"""

# Legacy file with no Meta rows at all, must still parse using the tabular fallback
LEGACY_CSV = """Section,Col1,Col2,Col3,Col4,Col5,Col6
Param,LegacyVehicle,1.1,50,20
Res,LegacyVehicle,1.5,0.001,0.0002
Trac,LegacyVehicle,0,100,50,0,0
"""


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def test_parseCsvText_readsMetadata():
    catalog = VehicleCatalog()
    vehicle = catalog.parseCsvText(BEMU_CSV, "generic_bemu.csv")

    assert vehicle.vehicleName == "Generic BEMU"
    assert vehicle.maxSpeedKmh == 160.0
    assert vehicle.massTonnes == 113.5
    assert vehicle.lengthM == 52.9
    assert vehicle.brakeDecelMs2 == 1.0
    assert vehicle.maxTractiveForceKN == 112.5
    assert vehicle.resCoefficients == pytest.approx([1.6616, 0.00415, 0.00017])
    assert len(vehicle.tracBands) == 3


def test_parseCsvText_legacyFileWithoutMeta():
    catalog = VehicleCatalog()
    vehicle = catalog.parseCsvText(LEGACY_CSV, "legacy.csv")

    assert vehicle.vehicleName == "LegacyVehicle"
    assert vehicle.massTonnes == 50.0
    assert vehicle.lengthM == 20.0
    # No Meta max speed, falls back to the top of the last traction band
    assert vehicle.maxSpeedKmh == 100.0


# ---------------------------------------------------------------------------
# toVehicleSettings shape
# ---------------------------------------------------------------------------

def test_toVehicleSettings_matchesEngineExpectedShape():
    catalog = VehicleCatalog()
    vehicle = catalog.parseCsvText(BEMU_CSV, "generic_bemu.csv")
    settings = vehicle.toVehicleSettings()

    assert settings["trainParam"][0][0] == "Generic BEMU"
    assert settings["trainParam"][0][1] == pytest.approx(1.08)
    assert settings["trainParam"][0][2] == pytest.approx(113.5)
    assert settings["trainParam"][0][3] == pytest.approx(52.9)

    assert settings["trainRes"][0][0] == "Generic BEMU"
    assert settings["trainRes"][0][1:] == pytest.approx([1.6616, 0.00415, 0.00017])

    assert len(settings["trainTrac"]) == 3
    assert settings["trainTrac"][0][0] == "Generic BEMU"
    assert settings["trainTrac"][0][1:] == pytest.approx([0, 53.724, 112.5, 0, 0])

    assert settings["trainMaxSpeed"] == pytest.approx(160.0)
    assert settings["trainBrakeDecel"] == pytest.approx(1.0)
    assert "speedLimitPlot" in settings
    assert "runReversed" in settings


# ---------------------------------------------------------------------------
# Round trip
# ---------------------------------------------------------------------------

def test_serialiseVehicle_roundTrip():
    catalog = VehicleCatalog()
    vehicle = catalog.parseCsvText(BEMU_CSV, "generic_bemu.csv")
    settings = vehicle.toVehicleSettings()

    csvText = catalog.serialiseVehicle(settings, vehicleName="Generic BEMU")
    reparsed = catalog.parseCsvText(csvText, "roundtrip.csv")

    assert reparsed.vehicleName == "Generic BEMU"
    assert reparsed.massTonnes == pytest.approx(113.5)
    assert reparsed.lengthM == pytest.approx(52.9)
    assert reparsed.resCoefficients == pytest.approx(vehicle.resCoefficients)
    assert len(reparsed.tracBands) == len(vehicle.tracBands)
    for original, reparsedBand in zip(vehicle.tracBands, reparsed.tracBands):
        assert reparsedBand == pytest.approx(original)


# ---------------------------------------------------------------------------
# Tractive curve sampling, mirrors vehicle_engine.getTractiveForce semantics
# ---------------------------------------------------------------------------

def test_tractiveForceAt_matchesBandSemantics():
    catalog = VehicleCatalog()
    vehicle = catalog.parseCsvText(BEMU_CSV, "generic_bemu.csv")

    # Flat first band: constant 112.5 kN up to 53.724 km/h
    assert vehicle.tractiveForceAt(0.0) == pytest.approx(112.5)
    assert vehicle.tractiveForceAt(53.724) == pytest.approx(112.5)

    # Outside every band, the force must be zero
    assert vehicle.tractiveForceAt(200.0) == 0.0
    assert vehicle.tractiveForceAt(-10.0) == 0.0


def test_sampleTractiveCurve_coversFullRange():
    catalog = VehicleCatalog()
    vehicle = catalog.parseCsvText(BEMU_CSV, "generic_bemu.csv")

    speeds, forces = vehicle.sampleTractiveCurve(stepKmh=1.0)

    assert speeds[0] == pytest.approx(0.0)
    assert speeds[-1] == pytest.approx(160.0)
    assert len(speeds) == len(forces)
    assert max(forces) == pytest.approx(vehicle.peakTractiveForceKN(), rel=1e-3)


def test_peakTractiveForceKN_usesMetaWhenPresent():
    catalog = VehicleCatalog()
    vehicle = catalog.parseCsvText(BEMU_CSV, "generic_bemu.csv")
    assert vehicle.peakTractiveForceKN() == pytest.approx(112.5)


def test_peakTractiveForceKN_fallsBackToCurveWithoutMeta():
    vehicle = CatalogVehicle(vehicleName="NoMeta")
    vehicle.tracBands = [[0, 10, 50, 0, 0], [10, 20, 30, 0, 0]]
    assert vehicle.peakTractiveForceKN() == pytest.approx(50.0)


# ---------------------------------------------------------------------------
# Catalog scanning against the real shipped vehicles/ folder
# ---------------------------------------------------------------------------

def test_scanCatalog_findsShippedVehicles():
    catalog = VehicleCatalog()
    vehicles = catalog.scanCatalog()
    names = {vehicle.vehicleName for vehicle in vehicles}

    assert "Generic BEMU" in names
    assert "DMU BR 650 (CD 840)" in names
    assert "DMU CD 810" in names
    assert not catalog.scanErrors


def test_vehicleByName_isCaseInsensitive():
    catalog = VehicleCatalog()
    catalog.scanCatalog()
    assert catalog.vehicleByName("generic bemu") is not None
    assert catalog.vehicleByName("does not exist") is None


# ---------------------------------------------------------------------------
# The bundled Expres (230 km/h) preset and the baseline trio
# ---------------------------------------------------------------------------

import numpy as np

import default_values
import vehicle_engine


@pytest.fixture(scope="module")
def bundledCatalog():
    catalog = VehicleCatalog()
    catalog.scanCatalog()
    return catalog


def test_expresIsFoundInTheBundledCatalogWithItsDataSheet(bundledCatalog):
    expres = bundledCatalog.vehicleByName("Expres (230 km/h)")

    assert expres is not None
    assert expres.maxSpeedKmh == pytest.approx(230.0)
    assert expres.massTonnes == pytest.approx(400.0)
    assert expres.lengthM == pytest.approx(200.0)
    assert expres.rotMassFactor == pytest.approx(1.06)
    assert expres.brakeDecelMs2 == pytest.approx(0.45)
    assert expres.maxTractiveForceKN == pytest.approx(300.0)
    # Non tilting, so the cant deficiency tier above 150 mm stays gated
    assert expres.maxCantDeficiencyMm == pytest.approx(150.0)
    assert expres.resCoefficients == pytest.approx([1.25, 0.0055, 0.000165])
    assert expres.curveTopSpeedKmh() == pytest.approx(230.0)


def test_expresTractionBandsAreContinuousAtEveryJoint(bundledCatalog):
    expres = bundledCatalog.vehicleByName("Expres (230 km/h)")

    assert len(expres.tracBands) == 4
    for lowerBand, upperBand in zip(expres.tracBands, expres.tracBands[1:]):
        jointSpeed = lowerBand[1]
        assert upperBand[0] == pytest.approx(jointSpeed)
        lowerForce = lowerBand[2] + lowerBand[3] * jointSpeed + lowerBand[4] * jointSpeed ** 2
        upperForce = upperBand[2] + upperBand[3] * jointSpeed + upperBand[4] * jointSpeed ** 2
        assert lowerForce == pytest.approx(upperForce, abs=0.05)
    assert [band[1] for band in expres.tracBands] == pytest.approx([72.0, 110.0, 160.0, 230.0])


def test_expresFollowsTheConstantPowerHyperbolaAboveTheKnee(bundledCatalog):
    expres = bundledCatalog.vehicleByName("Expres (230 km/h)")

    assert expres.tractiveForceAt(10.0) == pytest.approx(300.0)
    for speedKmh in (72.0, 90.0, 110.0, 135.0, 160.0, 200.0, 230.0):
        # 6 MW wheel power, F[kN] = 3.6 * P[kW] / v[km/h] / 1000 * 1000
        hyperbolaKN = 3.6 * 6000.0 / speedKmh
        assert expres.tractiveForceAt(speedKmh) == pytest.approx(hyperbolaKN, rel=0.005)


def test_expresAcceleratesLikeTheDataSheetOnLevelTrack(bundledCatalog):
    settings = bundledCatalog.vehicleByName("Expres (230 km/h)").toVehicleSettings()
    settings["speedLimitPlot"] = ["stationSpeedLimits", "speedLimits"]
    storage = {"stationSpeedLimits": np.array([0.0, 20.0]), "speedLimits": np.array([230.0, 230.0]),
               "settingsData": {"trainStops": [], "vehicles": [settings]}}

    vehicle_engine.VehicleCalculator(storage).calculateKinematics()

    stationsM = np.asarray(storage["kinematicsStationM_0"])
    timesS = np.asarray(storage["kinematicsTimeS_0"])
    speedsKmh = np.asarray(storage["kinematicsSpeedM_0"]) * 3.6

    def reach(targetKmh):
        index = int(np.argmax(speedsKmh >= targetKmh))
        return timesS[index], stationsM[index]

    assert reach(100.0)[0] == pytest.approx(43.0, abs=2.0)
    assert reach(160.0)[0] == pytest.approx(91.0, abs=3.0)
    assert reach(160.0)[1] == pytest.approx(2400.0, abs=150.0)
    assert reach(200.0)[0] == pytest.approx(144.0, abs=4.0)
    assert reach(200.0)[1] == pytest.approx(5100.0, abs=250.0)
    assert speedsKmh.max() == pytest.approx(230.0, abs=0.5)


def test_baselineTrioIsDefinedAndEveryMemberIsInTheCatalog(bundledCatalog):
    names = default_values.defVal["baselineVehicleNames"]

    assert names == ["DMU BR 650 (CD 840)", "Generic BEMU", "Expres (230 km/h)"]
    for vehicleName in names:
        assert bundledCatalog.vehicleByName(vehicleName) is not None, vehicleName


def test_catalogVehiclesCarryEmptyDirectionLabels(bundledCatalog):
    settings = bundledCatalog.vehicleByName("Generic BEMU").toVehicleSettings()
    assert settings["directionLabels"] == {"forward": "", "reverse": ""}
