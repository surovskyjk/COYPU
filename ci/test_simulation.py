# Train runs over the test line, and the vehicle catalog they are based on
import numpy as np
import pytest

import simulation_runner
import vehicle_catalog
from conftest import TRAIN_STOPS, VEHICLE_NAMES

# Travel time [s] per vehicle at the V130 profile, version 0.4.0. A change here means the calculation itself changed.
REFERENCE_TIMES_S = {"forward": (382.202, 383.623, 395.287), "reverse": (381.715, 383.066, 394.287)}


def test_every_catalog_vehicle_loads():
    catalog = vehicle_catalog.VehicleCatalog()
    catalog.scanCatalog()
    assert set(VEHICLE_NAMES) <= set(catalog.vehicleNames())
    for name in catalog.vehicleNames():
        vehicle = catalog.vehicleByName(name)
        assert vehicle.peakTractiveForceKN() > 0
        assert vehicle.curveTopSpeedKmh() > 0


@pytest.mark.parametrize("direction", ["forward", "reverse"])
@pytest.mark.parametrize("index", range(len(VEHICLE_NAMES)))
def test_run(simulation, direction, index):
    storage, payload = simulation
    run = payload["resultsByProfile"]["130"][direction][str(index)]
    stations, speeds, times = (run[key] for key in
                               ("kinematicsStationM", "kinematicsSpeedM", "kinematicsTimeS"))

    # Never above the permitted speed of the element, its end points belong to both neighbours
    limits = storage["speedLimits130"]
    bounds = storage["stationSpeed130"] * 1000
    for start, end, first, last in zip(bounds[::2], bounds[1::2], limits[::2], limits[1::2]):
        inside = (stations > start + 1) & (stations < end - 1)
        assert np.all(speeds[inside] * 3.6 <= max(first, last) + 1e-6)

    # Stands still at every stop, and time never runs backwards
    for station, _ in TRAIN_STOPS:
        assert speeds[np.argmin(np.abs(stations - station * 1000))] == 0
    assert np.all(np.diff(times) > 0)
    assert times[-1] == pytest.approx(REFERENCE_TIMES_S[direction][index], abs=0.1)


# The CD 840 is approved up to 130 mm of cant deficiency, so it must never get a V150 travel time
def test_vehicle_above_its_cant_deficiency_gets_no_result(simulation):
    _, payload = simulation
    results = payload["resultsByProfile"]["150"]["forward"]
    assert results["0"]["kinematicsTimeS"] is None
    assert results["0"]["kinematicsWarning"] == simulation_runner.WARNING_NOT_CERTIFIED
    assert results["1"]["kinematicsTimeS"] is not None
