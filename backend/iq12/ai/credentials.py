"""Backend-only credential lookup. Never log values or pass them as shell arguments."""

import ctypes
import os
import sys

VARIABLE = "GW_AZURE_OPENAI_KEY"
SERVICE = b"IQ12 2.0 / GWU Azure OpenAI"
ACCOUNT = VARIABLE.encode("ascii")
NOT_FOUND = -25300


class CredentialAccessError(Exception):
    """Sanitized Keychain failure; intentionally excludes native error details."""


def _security():
    if sys.platform != "darwin":
        raise CredentialAccessError("macOS Keychain is unavailable on this platform.")
    lib = ctypes.CDLL("/System/Library/Frameworks/Security.framework/Security")
    uint = ctypes.c_uint32
    pointer = ctypes.c_void_p
    lib.SecKeychainFindGenericPassword.argtypes = [
        pointer, uint, ctypes.c_char_p, uint, ctypes.c_char_p,
        ctypes.POINTER(uint), ctypes.POINTER(pointer), pointer,
    ]
    lib.SecKeychainFindGenericPassword.restype = ctypes.c_int32
    lib.SecKeychainItemFreeContent.argtypes = [pointer, pointer]
    lib.SecKeychainItemFreeContent.restype = ctypes.c_int32
    lib.SecKeychainAddGenericPassword.argtypes = [
        pointer, uint, ctypes.c_char_p, uint, ctypes.c_char_p,
        uint, ctypes.c_char_p, pointer,
    ]
    lib.SecKeychainAddGenericPassword.restype = ctypes.c_int32
    return lib


def keychain_credential():
    """Read only IQ12's named Keychain item; never inspect credential files."""
    lib = _security()
    length, data = ctypes.c_uint32(), ctypes.c_void_p()
    status = lib.SecKeychainFindGenericPassword(
        None, len(SERVICE), SERVICE, len(ACCOUNT), ACCOUNT,
        ctypes.byref(length), ctypes.byref(data), None,
    )
    if status == NOT_FOUND:
        return None
    if status != 0:
        raise CredentialAccessError("Unlock or permit access to the IQ12 macOS Keychain item, then restart the backend.")
    try:
        return ctypes.string_at(data, length.value).decode("utf-8")
    finally:
        lib.SecKeychainItemFreeContent(None, data)


def credential():
    """A supplied environment value takes precedence over the local secure store."""
    value = os.environ.get(VARIABLE)
    if value and value.strip():
        return value
    if sys.platform == "darwin":
        return keychain_credential()
    return None


def register_environment_credential():
    """Opt-in one-time registration. Never overwrite an existing Keychain entry."""
    value = os.environ.get(VARIABLE)
    if not value or not value.strip():
        raise CredentialAccessError("The credential is absent from this process environment; nothing was saved.")
    existing = keychain_credential()
    if existing is not None:
        if existing != value:
            raise CredentialAccessError("An existing IQ12 Keychain item differs; it was not changed.")
        return "Existing IQ12 Keychain item already matches; no change made."
    encoded = value.encode("utf-8")
    status = _security().SecKeychainAddGenericPassword(
        None, len(SERVICE), SERVICE, len(ACCOUNT), ACCOUNT, len(encoded), encoded, None,
    )
    if status != 0:
        raise CredentialAccessError("The IQ12 credential could not be saved to macOS Keychain.")
    return "Existing environment credential registered securely in the IQ12 macOS Keychain item."
