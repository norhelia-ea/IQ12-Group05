from openai import AzureOpenAI
import os
from .credentials import CredentialAccessError, credential

class AIUnavailable(Exception):
    """Public-safe AI failure. Never includes provider bodies or headers."""

class AIBusy(AIUnavailable):
    """Local generation slot unavailable; no provider request has started."""

class AITransient(AIUnavailable):
    """A report provider connection or rate limit may recover after a short wait."""

    def __init__(self, message, retry_after=3):
        super().__init__(message)
        self.retry_after = retry_after


def azure_client():
    if os.environ.get("IQ12_DISABLE_LIVE_AI")=="1":
        raise AIUnavailable("Live GWU requests are disabled for this local validation session. No mock response was generated.")
    try:
        key = credential()
    except CredentialAccessError as exc:
        raise AIUnavailable(str(exc)) from None
    if not key or not key.strip():
        raise AIUnavailable("The GWU API credential is unavailable to the backend. Configure it securely and restart the server.")
    return AzureOpenAI(azure_endpoint="https://gw-sb-05.openai.azure.com/", api_key=key,
                       api_version="2025-03-01-preview", max_retries=0, timeout=60.0)

def protect_text(text):
    try:
        key = credential()
    except CredentialAccessError as exc:
        raise AIUnavailable(str(exc)) from None
    if key and key in text:
        raise AIUnavailable("Credential-like input was blocked. Do not include secrets in feedback or chat.")
    return text

def safe_error(exc):
    status = getattr(exc, "status_code", None)
    if status == 429:
        return "The GWU sandbox rate limit was reached. Wait before making another request."
    if status in [401,403]:
        return "The GWU sandbox rejected authentication or access. Check backend configuration securely."
    return "The AI service could not complete this request. No automatic retry was made."
