# IQ12 2.0

A local manager-workflow prototype built from the supplied Goal Prompt and complementary documents. React, TypeScript and Vite render the interface; FastAPI and Python perform all deterministic processing. The GWU Azure OpenAI sandbox supports only grounded AI explanations, questions and chat.

## Current version and statistical profiles

`./start.sh` defaults to the approved **validated-v2 local profile**: existing
Willowmere V2 responses, unchanged healthcare benchmark, two-sided Welch p ≤ .05,
Connected strict positive Pearson r > .70 (all three edges for a trio), and
Unique independent Fisher comparisons with BH-FDR q = .05 across all 78 tests
per team/year. Approved display/deduplication and independent relationship
completion rules remain in effect. Covered Score Differences remain visible
without creating duplicate progress items.

`./start.sh --original` retains the original dataset and qualification (Connected
r > .75, raw Fisher p ≤ .05), with separate storage for reference. The approved
Render build/start scripts now explicitly select **validated-v2**, matching normal
local startup. This does not migrate Original history into V2 or upload the Mac's
SQLite. See [the local/Render alignment record](docs/RENDER_V2_ALIGNMENT.md) for
release checks and the distinction between prepared configuration and verified
hosted deployment.

Local V2 state lives in ignored `runtime/local-v2/`; original state lives in
ignored `runtime/`. SQLite, Saved Notes, chat and completion history are never
included in the repository. No migration between profiles is required to switch
back. The existing packaged reference index is shared read-only.

Recent improvements include the shared research-grounded Daily Tip, interactive
Team Performance legend, accessibility and workflow styling, task-specific AI
quality guards and retrieval, and audience-specific reports. The current local
team-report redesign uses a fixed analyst structure, a requested 1–10-page
length, PDF printing, and editable Word download. Final real-GWU content and
Word pagination checks remain pending. See [report behavior and validation](docs/AI_GENERATED_REPORTS.md),
[AI quality improvements](docs/AI_QUALITY_IMPROVEMENTS.md), and the
[GitHub update record](docs/GITHUB_UPDATE_2026_11_08.md).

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

The [Goal Prompt v2 requirement matrix](docs/V2_REQUIREMENTS_VERIFICATION.md)
and phase reports describe the earlier implementation milestones; they are not
proof of current hosted acceptance. Latest local regression: **277 Python tests
passed; 58 Chrome tests passed, 1 fixture-dependent test skipped; TypeScript/Vite
build passed**. Some report audiences still need fresh live validation, and
Safari native print pagination remains a manual check. Private saved GWU outputs,
notes/chat captures, databases and browser screenshots stay local rather than
being shipped with the source.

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
History stays in `runtime/local-v2/iq12.sqlite3` by default (`runtime/iq12.sqlite3` for `--original`). Restart the backend after code updates.

Score Analysis automatically loads all five IQ12 Notes categories when opened
and when team/year filters change. Requests are sequential, reuse the backend's
persistent cache, and retain explicit Refresh/Retry controls. See
[automatic notes](docs/AUTOMATIC_SCORE_ANALYSIS_NOTES.md). The initial selection
is All teams for the coordinator; explicit team links retain their scope. Lookback chooses an earlier comparison wave. Hover,
focus or click calculation-help icons, expand Notes inside each hierarchy group,
and inspect relationship history from a selected relationship. The former sidebar Coverage Report button is removed; backend coverage evidence remains available. Internal sensitivity diagnostics do not change active qualification.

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
# Serialize existing V2 views for layout tests; does not generate data or access SQLite
.venv/bin/python -B frontend/e2e/team-performance-fixture.py /tmp/iq12-team-performance-fixture.json
IQ12_TEAM_PERFORMANCE_FIXTURE=/tmp/iq12-team-performance-fixture.json IQ12_E2E_BASE_URL=http://127.0.0.1:8076 npm --prefix frontend run test:e2e
```

Restart the backend after changes to Python code. API documentation is at `/api/docs`.

Chat responds conversationally to the latest message and keeps the selected
finding and recent conversation available as context. **Enter** sends;
**Shift+Enter** inserts a new line. See `docs/CHAT_BEHAVIOR.md` for the behavior
changes and offline/live verification results.

## Data and knowledge

- `data_generation/willowmere/candidates/varied_correlations_v2/outputs/`: approved active local synthetic V2 data; provenance is in its adjacent `METHODOLOGY.json`.
- `data_generation/willowmere/candidates/minimal_correlation_diversity/`: inactive frozen research/test inputs, never selected by normal startup.
- `data_generation/willowmere/generate.ipynb`: standalone original generation notebook; four CSVs in its `outputs/` folder.
- `data_generation/benchmark/generate.ipynb`: independent standalone generation notebook; four CSVs in its own `outputs/` folder.
- `data_generation/MANIFEST.json`: provenance and SHA-256 hashes of the eight included CSVs; all reproduce byte-for-byte from the generators. They contain fictional organizations and generated respondent IDs/scores, with no real employee or patient records.
- `scripts/generate_data.py`: generation, structural validation and reproducibility checks. **Refuses to overwrite existing CSVs.** Do not rerun to improve detection counts.
- `scripts/coverage_report.py`: downstream analysis QA only. Writes `runtime/coverage-report.json`; never changes data.
- `scripts/index_knowledge.py`: explicit real embedding-index build against the GWU API. **Makes billable API requests.** Reuse the packaged `knowledge/index` for a fresh clone; rebuild only when separately authorized.
- `scripts/verify_live_ai.py --run`: opt-in real AI integration verification. **Makes API requests.** Ordinary automated tests do not run it.
- `scripts/verify_chat_behavior.py --run`: opt-in greeting, statistical question and follow-up verification, with a five-request cap. **Makes API requests.** It uses a temporary conversation database.

Ordinary Python and browser tests do not make Azure requests. Use the disposable
`scripts/serve_test_app.py` server above for browser tests; a cache-dependent browser check can skip on a fresh
checkout with no saved real AI generations. Do not generate real output just to
populate that test. The development server uses a local demonstration profile
selector; production authentication and hosting are not configured.

The curated RAG manifest is in `backend/iq12/ai/rag.py`. Sources remain in their original folders. The validated reference-only index is packaged under `knowledge/index`; local mutable indexes and caches remain ignored runtime artifacts. Changes to source PDFs invalidate the index fingerprint. No Goal Prompt instructions or consulting-course documents are ingested as manager-facing evidence.

See `docs/ASSUMPTIONS.md`, `docs/ARCHITECTURE.md` and `docs/VALIDATION.md` for policies, boundaries and verified behavior. Action Manager, forecasts, demographic analysis and production deployment are outside this implementation.
