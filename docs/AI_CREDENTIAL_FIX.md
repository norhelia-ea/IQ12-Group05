# Backend credential startup fix — October 23, 2026

## Cause and evidence

`start.sh` directly executes the workspace Python/uvicorn process. Previously,
`azure_client()` looked only in that process's `GW_AZURE_OPENAI_KEY` environment
variable. The reported unavailable-credential message occurs locally, before any
Azure request, when that variable is missing or blank.

The credential was present in the coding session's inherited environment. That
does not make it available to an independently launched Terminal/VS Code process.
Neither Python virtual-environment activation nor `start.sh` transfers variables
from another process or loads shell startup files. Earlier successful notebook
tests therefore did not establish that every future backend launch would inherit
the key. This was a local credential-discovery failure, rather than evidence of
an Azure authentication rejection.

The exact original source of the inherited variable remains unverified. No shell
startup files, credential files, IQ12 Old files, personal Codex configuration, or
existing server environment values were inspected. Checks reported presence only.

## Fix

- Added backend-only credential resolution: a nonblank environment value first,
  then the named IQ12 macOS Keychain item. The GWU endpoint remains fixed to
  `gw-sb-05`; SDK automatic retries remain disabled.
- Registered the existing environment credential directly in macOS Keychain using
  the native Security framework. No new key was generated. No value was printed,
  supplied in shell arguments, written to a plaintext file, or sent to a browser.
- The dedicated item uses service `IQ12 2.0 / GWU Azure OpenAI` and account
  `GW_AZURE_OPENAI_KEY`. Registration refuses to overwrite a different item.
  Normal startup only reads this item; it does not change environment variables.
- Credential-like input/output protection uses the same resolver, so the Keychain
  credential receives the existing protection before AI text is saved or returned.
- Missing credentials and locked/denied Keychain access produce sanitized messages.
  macOS may require permission for the workspace Python executable to access the
  item. Non-macOS environments retain environment-variable configuration.

`start.sh` itself needs no shell-profile sourcing or secret-bearing configuration.
The backend no longer depends on the original shell session or anything in IQ12
Old. No frontend, statistical, dataset, prompt, model, or retrieval changes were
needed. No packages were installed and no Git operations were performed.

## Verification

A separate localhost uvicorn backend used the same workspace interpreter and app
as `start.sh`, on an unused port. Only that new child process omitted the key
variable; the parent environment and user's running server were not changed. The
child asserted that the variable was absent and the Keychain credential was
available before starting the app. Live tests went through authenticated local
HTTP endpoints, rather than calling isolated SDK examples.

| Check | Result |
| --- | --- |
| Fresh Detection Details (`refresh=true`) | HTTP 200; `gpt-5-mini`; nonempty interpretation, relevance and impact; 3 citations; `cached=false` |
| Suggested Questions | Exactly 3 distinct generated questions from the same fresh response |
| Cache-only read | HTTP 200; restored saved output without an Azure request |
| Chat with IQ12 | HTTP 200; 1,679 visible characters; 3 citations |
| Authentication | Succeeded using the Keychain fallback, with no key variable in the backend environment |
| Provider requests | 3: one retrieval embedding and two Responses generations, exclusively to `gw-sb-05`; a hard request cap prevented additional requests |
| Retries / errors | No automatic retries, authentication errors, or reported rate limits |
| Offline regression suite | 35 tests passed, including 6 new credential tests using synthetic values and no real Keychain access |

The existing RAG index was reused. No re-indexing, separate question-generation
request, or Score Analysis generation was needed. Fresh details and the test chat
are saved through the application's existing local persistence. Safe result
metadata is in `runtime/keychain-ai-verification.json`; it contains no credential
or complete AI response. The temporary verification backend was stopped.

## Use the fix

The already-running server retains its old Python code. Stop it with **Ctrl+C** in
its terminal, then run `./start.sh` again and open `http://127.0.0.1:8000`. No key
entry or repeated Keychain registration is needed. Permit the workspace Python
executable if macOS asks for Keychain access. Detection Details, Suggested
Questions and Chat now use the verified backend credential resolver.

## Project files changed

- Added `backend/iq12/ai/credentials.py`, `scripts/configure_ai_credential.py`,
  `tests/test_credentials.py`, and this document.
- Updated `backend/iq12/ai/client.py`, `tests/test_api.py`, `README.md`,
  `ENVIRONMENT.md`, `docs/ASSUMPTIONS.md`, and `docs/VALIDATION.md`.
- Runtime verification metadata and normal AI cache/chat records were updated;
  the existing credential was securely registered outside the project in Keychain.
