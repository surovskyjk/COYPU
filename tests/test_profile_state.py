"""
Speed profile certification rules and the shared profile state manager.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import os

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication

import profile_state


@pytest.fixture(scope="module")
def qtApplication():
    return QApplication.instance() or QApplication([])


# A storage carrying only an imported TTP profile, which is what a bare import produces
def ttpOnlyStorage(maxCantDeficiencyMm=150.0):
    return {
        "stationSpeedLimits": np.array([0.0, 5.0, 10.0]),
        "speedLimits": np.array([80.0, 120.0, 80.0]),
        "settingsData": {"vehicles": [{"maxCantDeficiencyMm": maxCantDeficiencyMm}]},
    }


# --- certification predicate ---

def testTtpIsPermittedForEveryVehicle():
    # The published line speed must stay drivable however restrictive the vehicle's certificate is
    for ceilingMm in (0.0, 80.0, 100.0, 130.0, 150.0, 240.0):
        assert profile_state.isProfilePermitted("TTP", {"maxCantDeficiencyMm": ceilingMm})


def testTierCeilingGatesTheDesignProfiles():
    vehicleSettings = {"maxCantDeficiencyMm": 130.0}
    assert profile_state.isProfilePermitted("100", vehicleSettings)
    assert profile_state.isProfilePermitted("130", vehicleSettings)
    assert not profile_state.isProfilePermitted("150", vehicleSettings)
    assert not profile_state.isProfilePermitted("K", vehicleSettings)


def testTiltingVehiclePermitsEveryTier():
    vehicleSettings = {"maxCantDeficiencyMm": 240.0}
    assert all(profile_state.isProfilePermitted(profileKey, vehicleSettings)
               for profileKey in profile_state.PROFILE_KEYS)


def testMissingCeilingFallsBackToTheConventionalDefault():
    # A legacy vehicle file states no ceiling, so it behaves exactly as a 150 mm certificate
    assert profile_state.isProfilePermitted("150", {})
    assert not profile_state.isProfilePermitted("K", {})


def testOverriddenVehicleIgnoresEveryTierCeiling():
    overridden = {"maxCantDeficiencyMm": 100.0,
                  "speedLimitPlot": ["unlimited", "unlimited"]}
    assert profile_state.isVehicleOverridden(overridden)
    assert profile_state.isProfilePermitted("K", overridden)


def testTierCeilingsMatchTheGeometryEngineProfileLimits():
    # These literals are copied from geometry_engine's profileI switch and must not drift apart
    assert profile_state.PROFILE_CANT_DEFICIENCY_MM == {
        "TTP": None, "100": 100.0, "130": 130.0, "150": 150.0, "K": 240.0}


# --- availability ---

def testHasProfileDataRejectsMissingAndEmptyArrays():
    storage = ttpOnlyStorage()
    assert profile_state.hasProfileData(storage, "TTP")
    assert not profile_state.hasProfileData(storage, "150")
    storage["stationSpeed150"] = []
    storage["speedLimits150"] = []
    assert not profile_state.hasProfileData(storage, "150")


def testPermittedKeysIntersectDataAndCertification():
    storage = ttpOnlyStorage(maxCantDeficiencyMm=130.0)
    storage["stationSpeed150"] = np.array([0.0, 10.0])
    storage["speedLimits150"] = np.array([160.0, 160.0])
    vehicles = profile_state.vehicleSettingsList(storage)
    assert profile_state.permittedProfileKeys(storage, vehicles) == ["TTP"]


def testStorageKeysRoundTrip():
    for profileKey in profile_state.PROFILE_KEYS:
        storageKeys = profile_state.storageKeysFor(profileKey)
        assert profile_state.profileKeyFromStorageKeys(storageKeys) == profileKey
    assert profile_state.profileKeyFromStorageKeys(["manualSpeedLimits", "manualSpeedLimits"]) is None


# --- state manager ---

def testSetActiveProfileRefusesABlockedTier(qtApplication):
    manager = profile_state.ProfileStateManager()
    manager.refreshAvailability(ttpOnlyStorage())
    assert not manager.setActiveProfile("150")
    assert manager.activeProfileKey == "TTP"


def testSetActiveProfileIsIdempotent(qtApplication):
    storage = ttpOnlyStorage()
    storage["stationSpeed150"] = np.array([0.0, 10.0])
    storage["speedLimits150"] = np.array([160.0, 160.0])

    manager = profile_state.ProfileStateManager()
    manager.refreshAvailability(storage)
    emitted = []
    manager.activeProfileChanged.connect(emitted.append)

    assert manager.setActiveProfile("TTP")
    assert not manager.setActiveProfile("TTP")
    # One emission only, which is what stops three mirrored selectors echoing each other
    assert emitted == ["TTP"]


def testAvailabilityDemotesANowBlockedActiveTier(qtApplication):
    manager = profile_state.ProfileStateManager()
    emitted = []
    manager.activeProfileChanged.connect(emitted.append)

    # The default tier is V150, which a TTP only import cannot drive
    manager.refreshAvailability(ttpOnlyStorage())
    assert manager.activeProfileKey == "TTP"
    assert emitted == ["TTP"]


def testSelectorDisablesBlockedRowsOnly(qtApplication):
    selector = profile_state.ProfileSelectorBar({})
    selector.applyAvailability(["TTP", "100"], {"150": "blocked"})

    itemModel = selector.profileCombo.model()
    enabledByKey = {selector.profileCombo.itemData(row): itemModel.item(row).isEnabled()
                    for row in range(selector.profileCombo.count())}
    assert enabledByKey == {"TTP": True, "100": True, "130": False, "150": False, "K": False}


def testSelectorEmitsOnlyForUserDrivenChanges(qtApplication):
    selector = profile_state.ProfileSelectorBar({})
    requested = []
    selector.profileSelectionRequested.connect(requested.append)

    # Mirroring the shared state must never echo a request back out of the selector
    selector.applyActiveProfile("130")
    assert requested == []
    assert selector.profileCombo.currentData() == "130"
