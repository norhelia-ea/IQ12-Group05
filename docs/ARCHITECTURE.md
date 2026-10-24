# Application boundaries

IQ12 2.0 is a new local application. Nothing imports, reads or depends on IQ12 Old. Requirements and source PDFs retain their original locations.

| Component | Responsibility |
| --- | --- |
| frontend/src | React manager pages, question-first navigation, charts, dialogs, state and API calls |
| backend/iq12/config.py | Canonical Q00–Q12 wording, hierarchy metadata and team names |
| backend/iq12/data.py | Validated dataset loading, year-specific aggregates, percentiles, score distributions and histories |
| backend/iq12/analytics.py | Welch statistics, Pearson/Fisher comparisons, evidence ladder, complete candidate inventory, separate issue mapping |
| backend/iq12/storage.py | SQLite sessions, access grants, addressed status, immutable status-history rows, feedback, chat and generated-output cache |
| backend/iq12/main.py | Typed API inputs, authorized team access, safe public outputs, internal evidence and frontend serving |
| backend/iq12/ai | Fixed GWU provider, source extraction, real embeddings, local retrieval, structured generation and citation validation |
| data_generation | Independent reproducible generation; never imports analytics or evaluates detector output |
| tests | Known-outcome fixtures, formulas, boundaries, independence, contracts, API behavior and access isolation |
| frontend/e2e | Real Chrome checks of navigation, charts, evidence, completion/reopening and mobile layout |
| runtime | Ignored local database, index, validation reports and screenshots |

## Contracts

The internal analysis includes candidate type, question IDs, numerical evidence, selected tier, first qualifying tier, scope and stable finding IDs. Public findings contain aggregated facts, correlations and issue IDs; p-values and evidence levels are available only through the internal evidence route. No respondent-level table is exposed through the API.

Findings have stable IDs based on team, survey year, detection type and sorted questions. Issue IDs link duplicate representations without deleting the analytical inventory. All views of the same issue share addressed status and notes. AI regeneration never creates findings or changes issue IDs.

The AI context contains authorized aggregate facts, selected finding wording, manager feedback and retrieved page passages. It excludes raw employee responses and internal p-values. Retrieved text and feedback are treated as untrusted context, never system instructions. Models cannot query the database, execute tools or decide statistical qualification.

Generated details use strict provider-side JSON Schema with exactly three questions and an enum of permitted passage IDs, followed by local validation. Chat uses a separate constrained schema. Source links resolve through a fixed manifest rather than arbitrary file paths. Invalid output is rejected without mock fallback or automatic retries.

An authorized cache-only GET route restores previously generated details when a finding is opened, without constructing an Azure client. Cache misses return an explicit unavailable result and do not trigger generation. Team/year changes discard the old active finding before looking up history or cached output, so requests cannot combine a stale finding ID with a new scope.

## Persistence and access

SQLite stores application state and generations, not API keys or survey response rows. HttpOnly SameSite cookies identify local prototype profiles. The coordinator explicitly grants team access; backend checks apply to scores, findings, notes, status, chat, AI generation and technical evidence. Team-manager score responses exclude other teams' score arrays. Session switching is intentionally a local demonstration mechanism, not production authentication.

## Knowledge base

Ten sources and selected page ranges cover Gallup item interpretation, team conversations, healthcare teamwork, healthy work environments and engagement/safety research. The project-written background summary is labeled as a project reference, not a primary Gallup publication. Large country tables, consulting materials, broad AI-adoption articles, link inventories and clinical infection-control procedures are excluded from the initial index.

Chunks remain page-local. Real `text-embedding-3-small` embeddings are normalized and searched locally, with a modest lexical relevance contribution. The initial index contains 185 passages and 1,536-dimensional vectors. A hash of the source manifest and original PDFs guards against stale indexes. The current corpus is intentionally curated; it is not the entire supplied document collection.
