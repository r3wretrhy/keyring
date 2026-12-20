from types import SimpleNamespace
from unittest import mock

import pytest

from keyring.backends import SecretService
from keyring.errors import InitError, KeyringLocked
from keyring.testing.backend import BackendBasicTests
from keyring.testing.util import NoNoneDictMutator


@pytest.mark.skipif(
    not SecretService.Keyring.viable,
    reason="SecretStorage package is needed for SecretServiceKeyring",
)
class TestSecretServiceKeyring(BackendBasicTests):
    __test__ = True

    def init_keyring(self):
        print(
            "Testing SecretServiceKeyring; the following "
            "password prompts are for this keyring"
        )
        keyring = SecretService.Keyring()
        keyring.preferred_collection = '/org/freedesktop/secrets/collection/session'
        return keyring


class TestUnits:
    def test_supported_no_secretstorage(self):
        """
        SecretService Keyring is not viable if secretstorage can't be imported.
        """
        with NoNoneDictMutator(SecretService.__dict__, secretstorage=None):
            assert not SecretService.Keyring.viable

    def test_get_preferred_collection_closes_bus_on_init_error(self, monkeypatch):
        class FakeSecretStorageError(Exception):
            pass

        bus = mock.Mock()
        fake_ss = SimpleNamespace(
            dbus_init=lambda: bus,
            get_default_collection=mock.Mock(side_effect=FakeSecretStorageError('fail')),
        )
        fake_exc = SimpleNamespace(SecretStorageException=FakeSecretStorageError)
        monkeypatch.setattr(SecretService, 'secretstorage', fake_ss, raising=False)
        monkeypatch.setattr(SecretService, 'exceptions', fake_exc, raising=False)

        with pytest.raises(InitError):
            SecretService.Keyring().get_preferred_collection()

        bus.close.assert_called_once()

    def test_get_preferred_collection_closes_bus_when_locked(self, monkeypatch):
        class FakeSecretStorageError(Exception):
            pass

        bus = mock.Mock()
        collection = mock.Mock()
        collection.is_locked.return_value = True
        fake_ss = SimpleNamespace(
            dbus_init=lambda: bus,
            get_default_collection=lambda b: collection,
        )
        fake_exc = SimpleNamespace(SecretStorageException=FakeSecretStorageError)
        monkeypatch.setattr(SecretService, 'secretstorage', fake_ss, raising=False)
        monkeypatch.setattr(SecretService, 'exceptions', fake_exc, raising=False)

        with pytest.raises(KeyringLocked):
            SecretService.Keyring().get_preferred_collection()

        bus.close.assert_called_once()

    def test_get_preferred_collection_keeps_bus_open_on_success(self, monkeypatch):
        class FakeSecretStorageError(Exception):
            pass

        bus = mock.Mock()
        collection = mock.Mock()
        collection.is_locked.return_value = False
        fake_ss = SimpleNamespace(
            dbus_init=lambda: bus,
            get_default_collection=lambda b: collection,
        )
        fake_exc = SimpleNamespace(SecretStorageException=FakeSecretStorageError)
        monkeypatch.setattr(SecretService, 'secretstorage', fake_ss, raising=False)
        monkeypatch.setattr(SecretService, 'exceptions', fake_exc, raising=False)

        result = SecretService.Keyring().get_preferred_collection()

        assert result is collection
        bus.close.assert_not_called()
