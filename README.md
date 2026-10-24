# IQ12 2.0

A local manager-workflow prototype built from the supplied Goal Prompt and complementary documents. React, TypeScript and Vite render the interface; FastAPI and Python perform all deterministic processing. The GWU Azure OpenAI sandbox supports only grounded AI explanations, questions and chat.

## Install from a fresh clone

Validated locally on macOS with **Python 3.11.16**, **Node.js 26.9.0**, and
**npm 11.19.1**. Use Python 3.11. Git, Python and Node/npm must be installed first;
browser tests also require Google Chrome. The Python lock file records the tested
macOS environment; frontend versions are locked in `frontend/package-lock.json`.

```sh
git clone https://github.com/norhelia-ea/IQ12-Group05.git
cd IQ12-Group05
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
npm --prefix frontend ci
npm --prefix frontend run build
```

The reviewed synthetic CSVs are included, so deterministic application features
can run immediately after installation. Do not regenerate them during setup.
Virtual environments, dependencies, production builds, local databases, saved
conversations and the local RAG index are intentionally excluded from Git. A
separate validated reference-only index is included in `knowledge/index/` for
deployment; it contains no local application state or credentials.

## Configure AI securely

The application only accesses the assigned `gw-sb-05` Azure OpenAI resource. Its
credential is **not included**. The backend first checks `GW_AZURE_OPENAI_KEY`,
then its dedicated macOS Keychain item. Each collaborator must configure their own
authorized local access; a Keychain entry on another Mac is not transferred by Git.

On macOS/zsh, this hidden prompt keeps the key out of shell command history:

```zsh
read -rs 'GW_AZURE_OPENAI_KEY?Enter the authorized GWU key (hidden): '
export GW_AZURE_OPENAI_KEY
.venv/bin/python scripts/configure_ai_credential.py
unset GW_AZURE_OPENAI_KEY
```

Enter the value only at the hidden prompt. Registration securely saves the existing
key in the IQ12-specific macOS Keychain item and refuses to replace a different
existing item. No new API key is created. Alternatively, supply the environment
variable securely through the backend's launch environment. `.env.example` is a
secret-free reference template; the backend **does not automatically load `.env`**.
The endpoint field in that template does not override the fixed backend endpoint.

Local startup defaults to the index in ignored `runtime/`. On a fresh clone,
reuse the included reference index without making embedding requests by setting
this variable in the same terminal before `./start.sh`:

```sh
export IQ12_RAG_DIR="$PWD/knowledge/index"
```

Alternatively, to deliberately build a new local index after configuring authorized
access, leave `IQ12_RAG_DIR` unset and run:

```sh
.venv/bin/python scripts/index_knowledge.py
```

**This command makes real GWU embedding requests.** It is not part of ordinary
installation or testing. Reference PDFs and the curated manifest are included;
the generated index stays in ignored `runtime/`. On an existing checkout with a
valid index, reuse it. Deterministic calculations work without AI credentials;
AI actions report unavailable configuration or a missing index explicitly.

## Run the application

From this workspace, run:

```sh
./start.sh
```

Then open **http://127.0.0.1:8000**. Home, Score Analysis and Engagement Progress are available. The application initially opens in the cross-team manager view. Use **Team access** to grant a team manager access, then switch the manager view. Profile switching is a local demonstration mechanism, not a production login system.

In Engagement Progress, select a question to see its score comparison first. **Next pattern** opens its relationship findings. Previously saved details and questions load automatically through a cache-only read that cannot call Azure. **Generate details & questions** makes an explicit AI request, or returns a valid cached result; **Refresh questions** intentionally requests fresh output. Feedback, addressed status, history and AI generations persist locally in `runtime/iq12.sqlite3`. “Addressed” records managerial review; it does not assert improved survey outcomes.

On the original development Mac, the existing credential is already registered in
Keychain. macOS may ask you to permit the workspace Python executable to access
that item. Restart the backend after updating its code. Never paste the key into
source code, browser fields, logs or shell commands. No key is sent to the frontend.
The endpoint is fixed to `https://gw-sb-05.openai.azure.com/`.

## Development

For a single-service Render demo, see [Render setup](docs/RENDER.md) for exact
dashboard fields, secure environment configuration, verification and Free-plan
persistence limitations. `start.sh` remains the local Mac launcher.

Use the workspace `.venv` for Python commands. Direct dependencies are described
in `requirements.txt`; installed versions are pinned in `requirements-lock.txt`.
Frontend exact versions are in `frontend/package-lock.json`.

```sh
# Backend
.venv/bin/python -m uvicorn iq12.main:app --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log

# Frontend development server, in a second terminal
npm --prefix frontend run dev

# Build the frontend for same-origin serving by FastAPI
npm --prefix frontend run build

# Deterministic tests; these do not call Azure
.venv/bin/python -m pytest

# Browser tests, with the backend running; uses installed Google Chrome
npm --prefix frontend run test:e2e
```

Restart the backend after changes to Python code. API documentation is at `/api/docs`.

Chat responds conversationally to the latest message and keeps the selected
finding and recent conversation available as context. **Enter** sends;
**Shift+Enter** inserts a new line. See `docs/CHAT_BEHAVIOR.md` for the behavior
changes and offline/live verification results.

## Data and knowledge

- `data_generation/willowmere/generate.ipynb`: standalone generation notebook; four CSVs in its `outputs/` folder.
- `data_generation/benchmark/generate.ipynb`: independent standalone generation notebook; four CSVs in its own `outputs/` folder.
- `data_generation/MANIFEST.json`: provenance and SHA-256 hashes of the eight included CSVs; all reproduce byte-for-byte from the generators. They contain fictional organizations and generated respondent IDs/scores, with no real employee or patient records.
- `scripts/generate_data.py`: generation, structural validation and reproducibility checks. **Refuses to overwrite existing CSVs.** Do not rerun to improve detection counts.
- `scripts/coverage_report.py`: downstream analysis QA only. Writes `runtime/coverage-report.json`; never changes data.
- `scripts/index_knowledge.py`: explicit real embedding-index build against the GWU API. **Makes billable API requests.** A fresh clone needs its own index; an existing valid index should be reused.
- `scripts/verify_live_ai.py --run`: opt-in real AI integration verification. **Makes API requests.** Ordinary automated tests do not run it.
- `scripts/verify_chat_behavior.py --run`: opt-in greeting, statistical question and follow-up verification, with a five-request cap. **Makes API requests.** It uses a temporary conversation database.

Ordinary Python and browser tests do not make Azure requests. Start `./start.sh`
before running browser tests; a cache-dependent browser check can skip on a fresh
checkout with no saved real AI generations. Do not generate real output just to
populate that test. The development server uses a local demonstration profile
selector; production authentication and hosting are not configured.

The curated RAG manifest is in `backend/iq12/ai/rag.py`. Sources remain in their original folders. The local vector index and extracted passages are ignored runtime artifacts. Changes to source PDFs invalidate the index fingerprint. No Goal Prompt instructions or consulting-course documents are ingested as manager-facing evidence.

See `docs/ASSUMPTIONS.md`, `docs/ARCHITECTURE.md` and `docs/VALIDATION.md` for policies, boundaries and verified behavior. Action Manager, forecasts, demographic analysis and production deployment are outside this implementation.
