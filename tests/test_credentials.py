"""Credential regressions use synthetic values and never touch the real Keychain."""

import ctypes

import pytest

from iq12.ai import client, credentials


@pytest.fixture(autouse=True)
def isolated_credentials(monkeypatch):
    monkeypatch.setattr(credentials.os, "environ", {})
    monkeypatch.setattr(credentials.sys, "platform", "darwin")

    def forbidden():
        raise AssertionError("Unit tests must not access the real Keychain")

    monkeypatch.setattr(credentials, "_security", forbidden)


def test_environment_precedes_keychain(monkeypatch):
    monkeypatch.setitem(credentials.os.environ, credentials.VARIABLE, "synthetic-env-value")
    assert credentials.credential() == "synthetic-env-value"


def test_keychain_fallback_without_launch_environment(monkeypatch):
    monkeypatch.setattr(credentials, "keychain_credential", lambda: "synthetic-stored-value")
    assert credentials.credential() == "synthetic-stored-value"
    monkeypatch.setitem(credentials.os.environ, credentials.VARIABLE, "  ")
    assert credentials.credential() == "synthetic-stored-value"
    provider = client.azure_client()
    try:
        assert str(provider.base_url).startswith("https://gw-sb-05.openai.azure.com/")
        assert provider.max_retries == 0
    finally:
        provider.close()
    with pytest.raises(client.AIUnavailable, match="Credential-like input was blocked"):
        client.protect_text("Do not forward synthetic-stored-value")


def test_missing_and_locked_keychain_are_safe(monkeypatch):
    monkeypatch.setattr(credentials, "keychain_credential", lambda: None)
    with pytest.raises(client.AIUnavailable, match="credential is unavailable"):
        client.azure_client()

    def locked():
        raise credentials.CredentialAccessError("Unlock or permit access to the IQ12 macOS Keychain item, then restart the backend.")

    monkeypatch.setattr(credentials, "keychain_credential", locked)
    with pytest.raises(client.AIUnavailable, match="Unlock or permit access"):
        client.azure_client()


def test_non_macos_still_supports_environment_only(monkeypatch):
    monkeypatch.setattr(credentials.sys, "platform", "linux")
    assert credentials.credential() is None
    monkeypatch.setitem(credentials.os.environ, credentials.VARIABLE, "synthetic-env-value")
    assert credentials.credential() == "synthetic-env-value"


def test_registration_does_not_overwrite_existing_item(monkeypatch):
    with pytest.raises(credentials.CredentialAccessError, match="absent"):
        credentials.register_environment_credential()
    monkeypatch.setitem(credentials.os.environ, credentials.VARIABLE, "synthetic-env-value")
    monkeypatch.setattr(credentials, "keychain_credential", lambda: "synthetic-other-value")
    with pytest.raises(credentials.CredentialAccessError, match="was not changed"):
        credentials.register_environment_credential()
    monkeypatch.setattr(credentials, "keychain_credential", lambda: "synthetic-env-value")
    assert "no change made" in credentials.register_environment_credential()


def test_native_lookup_frees_password_buffer_and_handles_missing(monkeypatch):
    buffer = ctypes.create_string_buffer(b"synthetic-native-value")

    class FakeSecurity:
        status = 0
        freed = False

        def SecKeychainFindGenericPassword(self, keychain, service_len, service, account_len, account, length, data, item):
            assert service == credentials.SERVICE and account == credentials.ACCOUNT
            ctypes.cast(length, ctypes.POINTER(ctypes.c_uint32))[0] = len(buffer.value)
            ctypes.cast(data, ctypes.POINTER(ctypes.c_void_p))[0] = ctypes.addressof(buffer)
            return self.status

        def SecKeychainItemFreeContent(self, attributes, data):
            self.freed = True

    native = FakeSecurity()
    monkeypatch.setattr(credentials, "_security", lambda: native)
    assert credentials.keychain_credential() == "synthetic-native-value"
    assert native.freed
    native.status = credentials.NOT_FOUND
    assert credentials.keychain_credential() is None
    native.status = -25293
    with pytest.raises(credentials.CredentialAccessError, match="Unlock or permit access"):
        credentials.keychain_credential()
