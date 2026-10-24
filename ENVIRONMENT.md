# IQ12 2.0 development environment

This workspace uses a newly created Python 3.11 virtual environment at `.venv`.
It is independent of IQ12 Old. The application now uses FastAPI, NumPy, pandas, SciPy and the approved GWU SDK
inside this environment. Direct dependencies are in `requirements.txt`; exact
installed versions are in `requirements-lock.txt`. React, TypeScript and Vite
dependencies are local to `frontend/node_modules`. See `README.md` to run IQ12 2.0.

## Local use

From the workspace root:

```sh
source .venv/bin/activate
python --version
python -m pip --version
```

Run `deactivate` when finished. VS Code's default Python interpreter is
`${workspaceFolder}/.venv/bin/python`; new Python terminals activate the environment.
If VS Code already has an interpreter selection cached, use **Python: Select
Interpreter** and select this workspace's `.venv/bin/python`.

To recreate the environment later, use the Homebrew Python 3.11 executable returned
by `brew --prefix python@3.11`, followed by `/bin/python3.11 -m venv .venv`.
Do not copy a virtual environment from another project. `requirements-connectivity.txt` records the two direct connectivity-test dependencies.
Application dependencies and validation tooling are now installed; see the root application manifests.

## GWU Azure OpenAI configuration

- Resource: `gw-sb-05`
- Endpoint: `https://gw-sb-05.openai.azure.com/`
- Required key variable: `GW_AZURE_OPENAI_KEY`
- The application fixes the endpoint server-side to the assigned `gw-sb-05` resource.

`.env.example` contains only the public endpoint and an empty key field. No `.env`
containing credentials has been created. The application first uses the backend's
environment variable, then reads its dedicated macOS Keychain item if the variable
is missing or blank. It does not load `.env` files automatically. The template
endpoint field is documentation, not a runtime endpoint override.

The existing credential was registered in the local user's macOS Keychain under
service `IQ12 2.0 / GWU Azure OpenAI`, account `GW_AZURE_OPENAI_KEY`. This is secure
local credential storage outside the project, not a new API key or a dependency on
IQ12 Old. No shell startup files or Codex configuration were changed. If macOS
requests access, permit this workspace's Python executable. A locked or denied
Keychain produces a sanitized error; credentials are never printed.

`scripts/configure_ai_credential.py` is an explicit one-time registration utility.
It reads an already configured process environment value directly into Keychain
using the native macOS Security API, without command-line secret arguments or
plaintext files. It refuses to overwrite a different existing item. Normal
`./start.sh` startup only reads the credential; registration need not be repeated.
On other platforms, an explicitly configured backend environment variable remains
required. See `docs/AI_CREDENTIAL_FIX.md` for diagnosis and verification.

Keep real credentials out of source files, notebooks, terminal commands, logs,
screenshots, and version control. Git ignore rules protect the listed paths from
normal staging, but cannot protect secrets placed in other files or force-added.

The professor's `basic_config_connect.ipynb` verified Chat Completions, Responses
and Embeddings against this resource; see `CONNECTION_TEST_RESULTS.md` for the
diagnosis and successful token-budget correction. The application uses the verified
Responses and embedding deployments for its AI functions. Generations are explicit
user actions or cache reads; the separate live-verification and index-building
scripts make real API requests only when intentionally invoked. Existing personal
Codex configuration remains unchanged.

## Scope

Git and Homebrew are retained. Application development and Goal Prompt review were
subsequently authorized and completed for the local prototype. The user authorized
the initial private GitHub upload to `norhelia-ea/IQ12-Group05` on October 24, 2026,
after checking credentials, ignore rules and publishable files. Local runtime state,
credentials and environments remain excluded. Repository configuration is local
to this project; IQ12 Old and personal Codex configuration remain untouched.
No Render or other deployment is configured or performed.
