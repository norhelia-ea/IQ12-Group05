# IQ12

**Application:** [https://iq12-group05.onrender.com/](https://iq12-group05.onrender.com/)

IQ12 is an academic employee-engagement decision-support application for healthcare managers. It turns fictional annual Q12-style survey responses into transparent statistical findings, research-grounded explanations, and practical conversation starters. Managers **Connect** results across questions, **Understand** evidence and employee context, and **Improve** through documented conversations and follow-up. IQ12 extends the engagement framework; it is not affiliated with or a replacement for Gallup's survey service.

The current local application uses the **validated V2** profile, GWU Azure OpenAI **GPT-5.4**, and Detection Details/Suggested Questions prompt **19.22**. AI output quality remains subject to human review. No real employee or patient responses are included.

## Contents

- [Features](#features)
- [Architecture](#architecture)
- [Statistical methodology](#statistical-methodology)
- [GWU Azure OpenAI integration](#gwu-azure-openai-integration)
- [RAG pipeline](#rag-pipeline)
- [Data and benchmark](#data-and-benchmark)
- [Installation and local setup](#installation-and-local-setup)
- [Environment and security](#environment-and-security)
- [Repository map](#repository-map)
- [Testing and validation](#testing-and-validation)
- [Limitations and future work](#limitations-and-future-work)
- [Project team](#project-team)

## Features

- **Home:** organization/team overview, relationship visualization, recent activity, and a shared daily AI tip.
- **Engagement Progress:** score comparisons; Score Difference, Connected Strength, Connected Weakness, and Unique Relationship findings; pair/trio navigation; statistical evidence; independent progress statuses; and Saved Notes.
- **Detection Details and Suggested Questions:** GPT-5.4 explains a selected finding and generates three employee-facing questions. Opening reuses an eligible snapshot or generates once; Refresh requests new content. Saving an observation preserves history and updates the AI context.
- **Chat with IQ12:** conversational follow-up about the selected finding, with prior messages and research citations when relevant. Enter sends; Shift+Enter adds a line.
- **Score Analysis:** scores, trends, benchmark percentiles, interactive team-performance chart, and five IQ12 Notes categories.
- **Reports:** team or organization reports for a selected audience and requested length, with structured preview, print/PDF, and editable Word export.

Deterministic evidence is available without an AI credential. AI actions require authorized GWU access. The local manager selector supports demonstration, not production authentication.

## Architecture

```mermaid
flowchart LR
    UI[React + TypeScript frontend] -->|same-origin /api| API[FastAPI backend]
    API --> STATS[Deterministic analytics and detection mapping]
    STATS --> DATA[Willowmere V2 and healthcare benchmark CSVs]
    API --> STORE[SQLite: notes, progress, chat, AI snapshots]
    API --> AI[AI services and output validation]
    AI --> RAG[Page-preserving RAG retrieval]
    RAG --> INDEX[Packaged research index and PDFs]
    AI --> GWU[GWU Azure OpenAI: GPT-5.4]
    RAG --> GWU
```

The [statistical engine](backend/iq12/analytics.py) qualifies findings. [AI services](backend/iq12/ai/) explain them and propose exploratory questions; they do not determine significance or change scores. [FastAPI routes](backend/iq12/main.py) serve the frontend, evidence, AI workflows, notes, and reports. See [architecture notes](docs/ARCHITECTURE.md).

## Statistical methodology

The active V2 profile applies one fixed policy to all 55 team/year combinations (11 teams × 2022–2026):

| Finding | Qualification |
| --- | --- |
| Score Difference | Same-year team mean versus pooled healthcare benchmark, using a two-sided Welch test, **p ≤ 0.05**. |
| Connected Strength / Weakness | Two or three questions, each with a significant Welch Score Difference in the **same direction**. Every within-team pairwise Pearson correlation must be **strictly r > 0.70** (all three edges for a trio). Above-benchmark questions form Strength; below-benchmark questions form Weakness. |
| Unique Relationship | Independent Fisher r-to-z comparison of team correlation with same-year pooled healthcare benchmark correlation. All **78** question-pair p-values per team/year form one Benjamini–Hochberg family; **adjusted q ≤ 0.05** qualifies a pair. A trio requires all three pairs to qualify and their team-minus-benchmark correlation differences to have the same sign. |

Approved display rules suppress a Connected pair contained in a displayed same-type Connected trio and suppress Unique edges represented by Connected findings. Distinct overlapping trios remain separate. Qualifying hidden evidence is retained internally. A Score Difference remains visible in its question view; if a displayed relationship covers that question, it adds no second progress item. Relationship statuses are independent, and saving notes never marks another finding addressed. See [V2 statistics](docs/V2_PHASE2_STATISTICS.md), [progress rules](docs/V2_PHASE3_PROGRESS.md), and [Unique trio rules](docs/UNIQUE_RELATIONSHIP_TRIOS.md). The older Original profile is retained separately for reference.

## GWU Azure OpenAI integration

The backend [Azure client](backend/iq12/ai/client.py) connects to the fixed GWU resource `https://gw-sb-05.openai.azure.com/` using API version `2025-03-01-preview`. [Model configuration](backend/iq12/ai/model.py) selects `gpt-5.4` for generation. The [RAG service](backend/iq12/ai/rag.py) uses `text-embedding-3-small` for query embeddings and the prebuilt research index. The key is obtained server-side from `GW_AZURE_OPENAI_KEY` or, on macOS, the dedicated IQ12 Keychain item; it is never sent to the browser.

[Detection generation](backend/iq12/ai/service.py) assembles verified detection facts, survey-item wording, team/year, retrieved research passages, Saved Notes, and relevant prior context. The active prompt is [details_current.txt](backend/iq12/ai/details_current.txt), version `19.22-exploratory-followup-questions`. [IQ12 Notes](backend/iq12/ai/service.py), [daily tips](backend/iq12/ai/daily_tip.py), chat, and [reports](backend/iq12/ai/reports.py) also use real GWU generation. Outputs pass schema and evidence-language validation. Model/prompt/context-aware cache keys prevent mixing versions, and immutable snapshots preserve earlier output. Refresh is deliberate; invalid output or provider failure preserves prior content rather than inventing an answer. The Azure SDK has no automatic retries. See [AI quality](docs/AI_QUALITY_IMPROVEMENTS.md) and [19.22 review](docs/SUGGESTED_QUESTIONS_V19_22.md).

## RAG pipeline

The curated corpus lists **10 PDFs** in [rag.py](backend/iq12/ai/rag.py): selected Gallup engagement and conversation guidance, healthcare work-environment and teamwork sources, and healthcare-engagement research. [Source PDFs](<RAG Model Documents/>) retain their original locations; one hierarchy PDF is under [Goal Prompting](<Goal Prompting/>). Page text is split into overlapping chunks without crossing page boundaries. The [packaged index](knowledge/index/) contains **185 passages** and 1,536-dimensional embeddings. Retrieval combines vector similarity with a lexical term score, filters bibliography pages, and diversifies source pages before supplying up to five passages. Manager-facing citations use document titles/pages and links rather than raw chunk IDs.

The packaged index lets a fresh clone run without re-embedding. Changing a PDF invalidates the corpus fingerprint and requires a deliberate rebuild with real GWU embedding requests. Retrieval relevance and limited access to proprietary Gallup research remain limitations; index size alone is not the issue. No new documents are ingested automatically.

## Data and benchmark

The active [Willowmere V2 CSVs](data_generation/willowmere/candidates/varied_correlations_v2/outputs/) contain **5,000 fictional survey rows**, 11 teams, five years (2022–2026), and Q00–Q12 ratings. The independent [healthcare benchmark CSVs](data_generation/benchmark/outputs/) contain **100,345 synthetic rows** from 20 fictional organizations and 220 role-matched teams across the same years. Original Willowmere and inactive candidate datasets remain available for reproduction/regression, but validated V2 loads only its approved Willowmere path. The benchmark is unchanged. [Data loading](backend/iq12/data.py) and [provenance](data_generation/) explain structure and reproducibility. Synthetic results cannot establish real employer outcomes.

## Installation and local setup

Prerequisites: Git, **Python 3.11** (project pin `3.11.16`), **Node.js 26** (pin `26.9.0`), npm, and private-repository access. Google Chrome is needed for the current browser tests. From a fresh checkout on macOS or Linux:

```sh
git clone https://github.com/norhelia-ea/IQ12-Group05.git
cd IQ12-Group05
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
npm --prefix frontend ci
npm --prefix frontend run build
export IQ12_RAG_DIR="$PWD/knowledge/index"
IQ12_PORT=8001 ./start.sh
```

Open **http://127.0.0.1:8001/**. Without `IQ12_PORT=8001`, `./start.sh` defaults to **http://127.0.0.1:8000/**. Reviewed CSVs and the packaged index are included; ordinary setup neither regenerates data nor calls GWU. Stop with **Ctrl+C**, then repeat the final command to restart. Rebuild after frontend changes. `./start.sh --offline` disables real provider access for local review; AI actions report unavailable generation. `./start.sh --original` selects a reference profile with separate storage.

To enable AI, supply an **authorized** GWU key to the backend launch environment or register it in the dedicated macOS Keychain with [the credential helper](scripts/configure_ai_credential.py), which prompts without putting a key in code or a command argument. Credentials are never supplied by this repository. Do not paste a key into `.env.example`, browser code, screenshots, or logs. The backend does **not** automatically load `.env`. If AI reports an unavailable credential, check the server-side configuration and restart. For a missing/stale index, set `IQ12_RAG_DIR` as above; [index_knowledge.py](scripts/index_knowledge.py) is an explicit, API-consuming rebuild. `/api/health` is a credential-free profile check; `/api/docs` shows local API documentation.

## Environment and security

The [safe template](.env.example) lists names without secrets. `GW_AZURE_OPENAI_KEY` is required for live AI when no Keychain item is available. `IQ12_PORT`, `IQ12_RAG_DIR`, and `APP_ORIGIN` are optional. The endpoint/API version are fixed in backend code; no endpoint environment variable is read. `start.sh` selects validated V2. The existing [Render scripts](scripts/) also select V2 and bind to assigned `PORT`. Render Free SQLite is **ephemeral**; local SQLite, notes, progress, chats, sessions, and snapshots are not published. See [Render operations](docs/RENDER.md) before a separately authorized deployment.

The [.gitignore](.gitignore) excludes keys, `.env`, virtual environments, dependencies, databases, analyses, browser artifacts, and backups. A private repository is not a credential store. Third-party research PDFs already present may have redistribution limits; private academic access does not grant a public reuse license.

## Repository map

```text
frontend/                 React, TypeScript, charts, styles, browser tests
backend/iq12/             FastAPI, statistics, data, storage, reports
backend/iq12/ai/          Active prompts, GWU integration, RAG, validators
data_generation/          Generators, benchmark, Original and V2 synthetic CSVs
knowledge/index/          Validated reference RAG index
Goal Prompting/           Authoritative requirements and complementary material
RAG Model Documents/      Curated and candidate research sources
scripts/                  Startup, validation, data and index utilities
tests/                    Python statistical, API, storage, AI contract tests
docs/                     Current guidance and historical implementation reports
archive/                  Superseded AI review notes
runtime/                  Local SQLite and mutable state (ignored by Git)
analysis/                 Private evaluation captures (ignored by Git)
```

The [documentation index](docs/README.md) provides further navigation. Historical phase reports do not override current code or later decisions. The [archive](archive/README.md) is provenance, not a deployment source.

## Testing and validation

These automated checks do not require a GWU key or call the provider:

```sh
.venv/bin/python -B -m pytest -q
npm --prefix frontend run build
IQ12_LOCAL_PROFILE=validated-v2 IQ12_RAG_DIR="$PWD/knowledge/index" .venv/bin/python -B scripts/check_deployment.py
```

Browser tests use [serve_test_app.py](scripts/serve_test_app.py), a disposable offline backend, plus Playwright/Chrome. See [Playwright configuration](frontend/playwright.config.ts) and [validation notes](docs/VALIDATION.md). Statistical tests check Welch, Fisher, BH, strict Pearson boundaries, pair/trio qualification, mapping, and progress identity. AI contract tests check schemas, quality guards, caching, preservation, and errors; they do not certify human-perceived quality.

Version 19.22 underwent bounded **live GWU GPT-5.4 evaluation** with the application generation pipeline and disposable state, including four detection types, pairs/trios, and a saved-observation follow-up. This demonstrates connectivity and sample generation, not consistently excellent output or real-world validity. [The 19.22 record](docs/SUGGESTED_QUESTIONS_V19_22.md) and local evaluation artifacts describe scope; private raw captures remain excluded. Current repository-preparation checks are recorded in [final validation](docs/FINAL_DELIVERABLE_VALIDATION.md), rather than copied from older reports.

## Limitations and future work

- Synthetic responses and benchmark are demonstrations, not real organizational inference.
- AI outputs vary; automated guards cannot guarantee naturalness, contextual sensitivity, or citation relevance. Human review remains necessary.
- Some proprietary Gallup research is absent from the curated corpus. Extension requires rights and relevance review.
- Local manager access is a demo mechanism; Render Free SQLite cannot guarantee durable records. Production authentication, durable storage, privacy controls, and broader accessibility/browser acceptance require separate work.
- Inactive data experiments and historical reports are not active V2 policy.

## Project team

IQ12 Group 05, **George Washington University Business Practicum**: Norhelia Echevarria, Emilia Puskas, Nicholas Botti, Naina Magadzire, and Ramin Gamzaev.
