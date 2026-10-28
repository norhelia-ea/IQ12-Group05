# IQ12 2.0

A local manager-workflow prototype built from the supplied Goal Prompt and complementary documents. React, TypeScript and Vite render the interface; FastAPI and Python perform all deterministic processing. The GWU Azure OpenAI sandbox supports only grounded AI explanations, questions and chat.

V2 Phase 2 statistical qualification is active: fixed alpha .05 for Welch/Fisher,
and strict positive r > .75 plus a passing Welch test for every included Connected
item. See [Phase 2 coverage and verification](docs/V2_PHASE2_STATISTICS.md).
[Phase 3 display and progress rules](docs/V2_PHASE3_PROGRESS.md) are also active:
displayed relationships have independent completion; covered Score Differences
remain visible without a separate completion control. Legacy feedback/status history
is retained read-only, not reassigned to new progress. Restart the backend with
`./start.sh` to load the upgrade; its first database access creates and verifies a
private local backup before adding state tables. Existing v2 completion is
preserved; pre-v2 completion remains in the labeled legacy panel without an
automatic reassignment.

[Phase 4 Saved Notes and AI history](docs/V2_PHASE4_NOTES_AI.md) is active.
Opening a detection reuses valid cached AI or generates once on a cache miss.
Save Notes appends a timestamped record and automatically updates details and
three questions. Failed AI leaves notes and previous output intact; Retry does
not resave the note. A note's restore icon reads its exact saved AI snapshot
without a provider request.

[Phase 5 manager presentation](docs/V2_PHASE5_PRESENTATION.md) adds the Home
team-score heatmap, one-decimal general displays, detailed technical evidence,
score rings, hierarchy-colored networks, the v2 globe logo, and visible IQ12
Notes loading/error/retry states. Full numerical precision and existing saved
state are preserved. [The v2 completion follow-up](docs/V2_COMPLETION_REPORT.md)
implements the remaining local functionality: selectable Lookback, historical
percentiles/category references, calculation help, grouped expandable IQ12 Notes,
Home filtering/assistant explanation, descriptive relationship history, internal
sensitivity diagnostics and actual coverage reporting. The explicitly approved
hierarchy-metadata correction preserves all observations and statistical results.

The [current requirement matrix](docs/V2_REQUIREMENTS_VERIFICATION.md) records
**125 fully implemented, 1 awaiting the team’s manager acceptance, and 1 pending
hosted verification**. Current checks: **140 Python tests; 28 offline browser tests
passed with 1 intentional skip; 1 additional real-browser AI workflow passed**.
The [live AI report](docs/V2_LIVE_AI_VALIDATION.md) records actual GWU tests, fixes,
usage and source/content review. Datasets, statistical results and the normal history
database are unchanged. Team approval and hosted persistence/deployment verification
remain separate; earlier phase reports are historical.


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

In Engagement Progress, select a question to see its score comparison first.
**Next pattern** opens relationship findings. Opening an uncached detection
automatically generates real GWU details and three questions; valid caches are
reused. Refresh deliberately requests new output. Saving a note durably appends
it and regenerates using all current notes; exact historical snapshot restoration
requires no provider request. Addressed status remains independent of notes/chat.
History stays in `runtime/iq12.sqlite3`. Restart the backend after code updates.

Score Analysis initially selects All teams for the coordinator; explicit team
links retain their scope. Lookback chooses an earlier comparison wave. Hover,
focus or click calculation-help icons, expand Notes inside each hierarchy group,
and inspect relationship history from a selected relationship. Coordinator
**Coverage report** displays actual counts without a minimum target; internal
sensitivity diagnostics do not change active qualification.

For **cost-free offline browser review/testing**, use the disposable test harness
below instead of the normal server. It explicitly disables live AI rather than
inventing answers. The normal application retains its real GWU integration.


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

# In a separate terminal: disposable test backend, no real database/credential/API use
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B scripts/serve_test_app.py

# In another terminal: browser tests against that backend, installed Google Chrome
IQ12_E2E_BASE_URL=http://127.0.0.1:8076 npm --prefix frontend run test:e2e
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
