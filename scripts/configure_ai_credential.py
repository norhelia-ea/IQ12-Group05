"""Explicitly register the existing environment credential in macOS Keychain.

No API request is made. No credential file, command-line secret or plaintext copy
is created. Normal application startup only reads the named Keychain item.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from iq12.ai.credentials import CredentialAccessError, register_environment_credential

if __name__ == "__main__":
    try:
        print(register_environment_credential())
    except CredentialAccessError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1) from None
