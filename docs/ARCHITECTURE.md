# Application boundaries

V2 Phase 1 adds [contracts and preservation rules](V2_PHASE1_CONTRACTS.md).
[Phase 2 statistical qualification](V2_PHASE2_STATISTICS.md) is active: fixed
alpha .05, strict positive r > .75 and all-item Welch qualification for Connected
patterns. [Phase 3 display/progress](V2_PHASE3_PROGRESS.md) activates independent
detection tracking and explicit suppression/coverage metadata.
[Phase 4 Saved Notes/AI history](V2_PHASE4_NOTES_AI.md) activates append-only
notes, cache-first automatic generation and exact local snapshot restoration.
[Phase 5 presentation](V2_PHASE5_PRESENTATION.md) separates display formatting
from technical precision and adds the authorized team-mean heatmap.

IQ12 2.0 is a new local application. Nothing imports, reads or depends on IQ12 Old. Requirements and source PDFs retain their original locations.

| Component | Responsibility |
| --- | --- |
| frontend/src | React manager pages, question-first navigation, charts, dialogs, state and API calls |
| backend/iq12/config.py | Canonical Q00–Q12 wording, hierarchy metadata and team names |
| backend/iq12/data.py | Validated dataset loading, year-specific aggregates, percentiles, score distributions and histories |
| backend/iq12/analytics.py | Welch statistics, Pearson/Fisher comparisons, fixed v2 qualification, complete qualifying inventory, explicit display and independent progress |
| backend/iq12/storage.py | SQLite sessions, access grants, status/history, preserved feedback, append-only notes, immutable AI snapshots, chat and output cache |
| frontend/src/useDetectionAI.ts | Detection-scoped cache-first opening, immediate durable note saves, regeneration, failure recovery and historical view |
| frontend/src/presentation.ts | Display-only rounding, technical formatting, score/hierarchy/team colors and descriptive relationship styling |
| frontend/src/TeamScoreHeatmap.tsx | Year-specific authorized team/question means, absolute 1–5 gradient and accessible scrollable table |
| backend/iq12/main.py | Typed API inputs, authorized team access, safe public outputs, internal evidence and frontend serving |
| backend/iq12/ai | Fixed GWU provider, source extraction, real embeddings, local retrieval, structured generation and citation validation |
| data_generation | Independent reproducible generation; never imports analytics or evaluates detector output |
| tests | Known-outcome fixtures, formulas, boundaries, independence, contracts, API behavior and access isolation |
| frontend/e2e | Real Chrome checks of navigation, charts, evidence, completion/reopening and mobile layout |
| runtime | Ignored local database, index, validation reports and screenshots |

## Contracts

The internal analysis includes candidate type, question IDs, numerical evidence, selected tier, first qualifying tier, scope and stable finding IDs. Public findings contain aggregated facts, correlations and issue IDs; p-values and evidence levels are available only through the internal evidence route. No respondent-level table is exposed through the API.

General numbers are formatted to one decimal only at rendering time; technical
evidence retains six significant digits/scientific p-values and integer sample
sizes. API values, calculations and stored history retain full precision. Runtime
question metadata normalizes `Individual` to `Individual Contribution` without
changing the protected CSVs or membership. Home's Heatmap replaces its old
correlation-matrix view with existing year-specific `team_scores[].means`, using
a continuous absolute-score gradient. Team-manager responses still contain only
their authorized row; no new data endpoint or access grant is introduced.

Findings have stable IDs based on team, survey year, detection type and sorted questions. Every displayed relationship owns its own progress ID. Suppressed findings and covered Score Differences have no progress ID; representative/coverage links never inherit notes or status. The nullable `issue_id` compatibility field is the finding's own progress ID or null, never another detection's ID. All question views of the same detection share its status and feedback. AI regeneration never creates findings or changes identities.

The AI context contains authorized aggregate facts, selected finding wording, manager feedback and retrieved page passages. It excludes raw employee responses and internal p-values. Retrieved text and feedback are treated as untrusted context, never system instructions. Models cannot query the database, execute tools or decide statistical qualification.

Generated details use strict provider-side JSON Schema with exactly three questions and an enum of permitted passage IDs, followed by local validation. Chat uses a separate constrained schema. Source links resolve through a fixed manifest rather than arbitrary file paths. Invalid output is rejected without mock fallback or automatic retries.

An authorized cache-only GET reads previously generated details without constructing an Azure client. When a detection is actually opened in Engagement Progress, the frontend checks the cache and requests generation once on a miss. Home/Score Analysis navigation does not generate unopened detections. Cache identity includes exact facts, preserved feedback, every Saved Note and ordered note ID, corpus fingerprint, model, prompt version and statistical-policy version. Explicit Refresh generates a new snapshot using all current notes. Scope-keyed state and in-flight guards prevent late responses from entering another detection and suppress duplicate requests within a view.

## Persistence and access

SQLite stores application state and generations, not API keys or survey response rows. HttpOnly SameSite cookies identify local prototype profiles. The coordinator explicitly grants team access; backend checks apply to scores, findings, notes, status, chat, AI generation and technical evidence. Team-manager score responses exclude other teams' score arrays. Session switching is intentionally a local demonstration mechanism, not production authentication.

Phase 3 adds `progress_v2`, `feedback_v2` and audit `events_v2` tables. Legacy
`issue_status`/`status_history` are preserved and exposed separately as read-only
history, including retired IDs; matching identifier strings do not authorize a
completion transfer. The first upgrade uses SQLite backup, integrity checking and
complete legacy-history comparison before schema additions. Backups stay in local
`runtime/backups/` (directory 0700, files 0600), excluded from version control.
Feedback saving and completion use separate API paths. Hidden findings and covered
scores cannot be completed, even with a direct API request.

Phase 4 adds `saved_notes_v2` and `ai_snapshots_v2`. The upgrade verifies a private
full-database backup, including all Phase 3 tables, before adding schema. Notes
are appended under canonical detection identity using client UUIDs for idempotent
save retries; author and aware timestamp are server-assigned. Previous shared
feedback remains read-only and is not copied into fabricated notes. Saving notes
never updates completion or qualification.

Successful detection generation commits cache and immutable snapshot together.
Snapshots retain the exact output/citations, ordered note IDs and policy/prompt/
corpus versions. The first successful snapshot ending at a note is that note's
restore target; absent success, restore is disabled with an explanation. Restore
is an authorized, scoped GET, reads no provider/retriever, and modifies neither
notes, completion, current cache nor chat. The frontend labels the historical
view and keeps current output separately. Legacy caches without provenance are
retained but are not promoted to exact historical snapshots.

## Knowledge base

Ten sources and selected page ranges cover Gallup item interpretation, team conversations, healthcare teamwork, healthy work environments and engagement/safety research. The project-written background summary is labeled as a project reference, not a primary Gallup publication. Large country tables, consulting materials, broad AI-adoption articles, link inventories and clinical infection-control procedures are excluded from the initial index.

Chunks remain page-local. Real `text-embedding-3-small` embeddings are normalized and searched locally, with a modest lexical relevance contribution. The initial index contains 185 passages and 1,536-dimensional vectors. A hash of the source manifest and original PDFs guards against stale indexes. The current corpus is intentionally curated; it is not the entire supplied document collection.
