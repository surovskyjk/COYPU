"""
CARTO key storage: the key lives in the credential vault, the environment is only a fallback,
a broken vault degrades to no key, and no message ever shows the key itself.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import pytest

import basemap_key


# In memory stand in for the operating system vault, so no test touches the real one
class FakeKeyring:
    def __init__(self, isBroken=False):
        self.entries = {}
        self.isBroken = isBroken

    def failIfBroken(self):
        if self.isBroken:
            raise basemap_key.KeyringError("vault unavailable")

    def get_password(self, service, entry):
        self.failIfBroken()
        return self.entries.get((service, entry))

    def set_password(self, service, entry, value):
        self.failIfBroken()
        self.entries[(service, entry)] = value

    def delete_password(self, service, entry):
        self.failIfBroken()
        if (service, entry) not in self.entries:
            raise basemap_key.PasswordDeleteError("nothing stored")
        del self.entries[(service, entry)]


@pytest.fixture
def fakeVault(monkeypatch):
    vault = FakeKeyring()
    monkeypatch.setattr(basemap_key, "keyring", vault)
    monkeypatch.delenv(basemap_key.ENVIRONMENT_VARIABLE, raising=False)
    return vault


def testAStoredKeyIsReadBack(fakeVault):
    assert basemap_key.saveKey("stored123")
    assert basemap_key.loadKey() == "stored123"
    assert fakeVault.entries == {(basemap_key.KEYRING_SERVICE, basemap_key.KEYRING_ENTRY): "stored123"}


def testDeletingRemovesTheKeyAndAMissingKeyCountsAsRemoved(fakeVault):
    basemap_key.saveKey("stored123")
    assert basemap_key.deleteKey()
    assert basemap_key.loadKey() == ""
    assert basemap_key.deleteKey()


def testTheEnvironmentIsOnlyAFallback(fakeVault, monkeypatch):
    monkeypatch.setenv(basemap_key.ENVIRONMENT_VARIABLE, " fromEnvironment ")
    assert basemap_key.loadKey() == "fromEnvironment"
    basemap_key.saveKey("stored123")
    assert basemap_key.loadKey() == "stored123"


def testABrokenVaultDegradesToNoKey(monkeypatch):
    monkeypatch.setattr(basemap_key, "keyring", FakeKeyring(isBroken=True))
    monkeypatch.delenv(basemap_key.ENVIRONMENT_VARIABLE, raising=False)
    assert basemap_key.loadKey() == ""
    assert not basemap_key.saveKey("stored123")
    assert not basemap_key.deleteKey()


def testAMissingKeyringPackageDegradesToNoKey(monkeypatch):
    monkeypatch.setattr(basemap_key, "keyring", None)
    monkeypatch.delenv(basemap_key.ENVIRONMENT_VARIABLE, raising=False)
    assert basemap_key.loadKey() == ""
    assert not basemap_key.saveKey("stored123")


def testRedactionMasksEveryKeyValue():
    text = ("https://a.basemaps.cartocdn.com/x.png?key=secret1 and "
            "https://b.basemaps.cartocdn.com/y.png?z=1&key=secret2#frag")
    redacted = basemap_key.redactKey(text)
    assert "secret1" not in redacted and "secret2" not in redacted
    assert redacted.count("key=***") == 2
