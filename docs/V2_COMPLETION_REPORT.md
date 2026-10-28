# V2 completion follow-up — historical implementation checkpoint

**Current follow-up:** Read [V2_LIVE_AI_VALIDATION.md](V2_LIVE_AI_VALIDATION.md) and
[the updated matrix](V2_REQUIREMENTS_VERIFICATION.md):125 complete,1 team-acceptance
partial,1 hosted verification pending. Subsequent authorized live testing corrected
and validated the AI issues described below;140 Python tests and the current browser
checks pass. This document preserves the preceding no-live-calls checkpoint and its
historical132-test evidence; those old counts/restrictions are not the current status.

**October 28, 2026.** Authority: the complete `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx`, its supporting specifications and confirmed conversation decisions. This report follows the Phase6 checkpoint; it does not retroactively change earlier test evidence.

**All identified local functionality gaps have been implemented.** The [updated requirement matrix](V2_REQUIREMENTS_VERIFICATION.md) retains all 127 requirement groups: **120 fully implemented,6 partially implemented,1 pending**. Fourteen of the previous21 partial/pending groups are now complete. The other seven have code/local verification in place but still require actual revised AI, human or hosted acceptance. Full-v2 acceptance and persistent Render readiness are therefore **not yet claimed**.

No new live GWU request, Git command, commit, push, publication or Render action occurred. No new dependency or architecture replacement was introduced, and no authoritative survey dataset was regenerated or replaced. IQ12 Old and Codex configuration remain untouched.

## Implemented remaining functionality

| Area / matrix IDs | Current implementation | Verification |
| --- | --- | --- |
| Metadata — V2-006 | After the user's explicit **“Approve metadata-only correction”**, both questions.csv files and the embedded notebook metadata now use Individual Contribution for Q03–Q06. Updated manifest checksums reflect only those labels. Original CSV/notebook/config/manifest files are retained in private ignored `runtime/backups/v2-metadata-completion/`. No survey response/roster changed. | Both original standalone notebooks execute into temporary directories and export byte-identical copies of all 8 current CSVs. Metadata-only before/after checks pass. |
| Actual coverage — V2-038 | Coordinator Coverage report shows all 55 team/year totals, detection-type totals, all 13 question counts and zero-count questions. Underlying API returns full per-question/type distribution. No minimum, tuning or adaptive selection is added. | Fixed existing totals and no-target contract asserted. Human usefulness remains a separate acceptance task, not a statistical threshold decision. |
| Diagnostic-only sensitivity — V2-040 | Internal evidence can expand Welch/Fisher candidate comparisons at.05,.10,.15,.20. Every active detection still uses.05; Connected tests and r>.75 gate are untouched. Diagnostic records include nonqualifying score/Unique candidates, not a coverage-selected ladder. | Tests assert each comparison against its existing p-value and identical analysis/progress before/after; unauthorized access rejected. |
| Historical comparisons — V2-105,107,108 | Score Analysis Lookback selects any earlier wave. Overall/per-question changes, prior percentile/change and category reference counts follow that wave. Default is previous wave;2022 explicitly has no earlier comparison. Percentiles use each wave's20 unrounded equally weighted organization/exact-role references and the existing midrank formula. | Historical fields equal the established current-year calculations for all five waves in tested scopes; browser verifies nonadjacent2022→2026 and first-wave behavior. Existing score values are unchanged across all 55 team/year runs. |
| Calculation help — V2-109 | Accessible hover/focus/click help explains Q01–Q12 average/Q00 exclusion, category thresholds, percentile formula/ties/reference units and unrounded inputs. | Browser checks visibility, wording and narrow-screen layout. |
| Grouped Notes — V2-111 | Five real AI Notes cards are integrated into the question overview with rowspans1/2/4/4/2. Expand/minimize, source links, loading, failure, retry and refresh remain available; content scrolls within its existing group space instead of increasing a question row's height. | All five category requests pass existing tests; new browser test verifies rowspans, generation/expand/minimize and unchanged row height. No hardcoded production notes. |
| Manager feedback — V2-113 | Score Analysis receives all current-scope stored feedback/Saved Notes and manager user turns from chat, with explicit source/scope labels. Removed the8000-character truncation. Other years and assistant-written replies excluded. Coordinator All teams aggregates permitted teams; team-manager requests remain restricted. | Tests retain late feedback beyond8000 characters, reject other-team/year leakage and prove chat does not create Saved Notes or completion. |
| Defaults and Home scope — V2-096,098,106 | First ordinary Score Analysis entry defaults the coordinator to All teams; explicit team-result links preserve their intended team. Team managers remain restricted; later visits retain intentional filters. Home progress/recommendations/activity follow selected team/year. Results explicitly compare all authorized teams, as required for the heatmap. Added About the Assistant accordion. | Browser tests exercise first entry, retained later selection, Home Pharmacy filtering, About content and zero Home AI requests. |
| Relationship history — V2-127 | Expandable2022–2026 table compares each current pair/trio edge's annual team/benchmark Pearson r using equivalent-year individual samples. Centralized the existing unchanged `np.corrcoef(...,rowvar=False)` operation in `analytics.correlation_matrix`, reused by qualification, score summary and this view. | Every edge compared against independent descriptive reference; all 55 complete analytical payloads remain byte-equivalent JSON to baseline. Table explicitly makes no historical qualification/completion/causation claim. |
| Overlapping suggestions — V2-074 | Latest compatible saved questions for all overlapping findings in the same team/year/policy/corpus enter AI background as prior wording, not evidence. Generation rejects an exact repeated suggestion without retry or overwriting prior output. Own previous wording is excluded so refresh remains meaningful. | Provider-fixture tests verify overlapping context and rejection with saved notes/status unchanged. No sibling-dependent cache invalidation loop: ordinary cache keys remain stable. Semantic paraphrase/generic repetition still needs live/human review. |
| AI names/precision/grounding — V2-068,072–075 | New prose deterministically uses provided team names and one-decimal ordinary numbers before save/display; facts/citations/old snapshots remain unchanged. Strengthened instructions require directly supported research claims, accurate Connected vs Fisher explanation, neutral Unique, no causal benefits, employee-facing joint-pattern questions and no repetition of sibling suggestions. | Formatter and provider-context tests pass. Updated prompt versions are `7-completion-details` and `7-completion-saved-notes`; older snapshots/caches preserved. Actual new output quality is not asserted from fixtures. |

## Remaining acceptance, with no hidden implementation decisions

| Matrix IDs | Why not marked complete | What remains / authorization boundary |
| --- | --- | --- |
| V2-068 | Structural citation validation does not prove every claim is supported. | Generate permitted revised real outputs, inspect full cited passages, and confirm each research claim's scope/uncertainty. No live verification is authorized now. |
| V2-072 | Correct instructions and formula tests do not establish revised model language. | Live review of all four types: Connected must not require stronger benchmark correlations; Unique must remain neutral; no claim that improving one item changes another. |
| V2-073 | Exactly three strings and scoped facts cannot prove question usefulness/single-idea phrasing. | Real employee-facing question review, checking joint relationship focus, single coherent request and absence of assumed causes. |
| V2-074 | Exact duplicate guard cannot prove semantic nonredundancy. | Human evaluation of real overlapping-pattern suggestions, including paraphrases and generic content. |
| V2-087 | Offline greeting/history/snapshot/keyboard tests pass; prior actual follow-up hit429. | Permitted real greeting→finding question→displayed-suggestion follow-up sequence with no retries, preserving history/context. No existing live test is repeated now. |
| V2-124 | The team has not completed manager usability acceptance. | Group05 walkthrough of below checklist; no fabricated user approval or claim that an automated test represents their judgment. |
| V2-126 | Local checks cannot validate a service that has not been deployed. | Explicit authorization for later repository/deployment work, actual Linux build/cold start/hosted smoke checks, secure host credential setup, and a saved-history persistence/access decision. Docker/Podman are not installed locally; no installation/image download performed. |

There is no remaining numerical/statistical ambiguity requiring a new threshold decision. Fixed.05, strict positive.75, independent Fisher/Welch, confirmed overlap/progress, separate Score Difference completion, and no forced coverage remain binding. The residual diagnostic wording is satisfied by a separate read-only view, without reopening qualification.

## Test results

- **132 Python tests passed**, complete suite, with 8 new completion/harness regressions and strengthened notebook export-byte checks.
- **28 Chrome/Playwright tests passed,1 deliberately skipped**, complete29-test suite. The skip is the previously existing genuine-current-cache test: disposable storage has no real version7 output, and no provider call was spent to create one. Provider fixtures verify UI behavior; they do not certify real model quality.
- TypeScript/Vite production build passed with existing dependencies. No dependency lock or application framework changed.
- Responsive regressions pass at100% zoom for320,390,768,1024,1280,1470,1920px across all three pages. New Notes controls fit inside the scrollable overview; expanded content does not resize rows.
- Offline deployment preflight verifies all 8 canonical synthetic CSVs,185 real RAG chunks,1536-dimensional normalized vectors and corpus fingerprints, with 0 API calls. Existing origin, cookie, role/revocation, same-service frontend and assigned-PORT tests pass.
- `pip check` found no broken requirements; build/start shell syntax checks pass. Benign cache-permission and Chrome NO_COLOR/FORCE_COLOR warnings affect tooling, not application results.
- Existing immutable snapshot restore, feedback/legacy preservation, exact detection resume, Enter/Shift+Enter, stale-scope race protection, note-failure recovery and independent overlapping completion remain covered.

During browser regression, an existing progress assertion matched every `role=status` in the Explore panel; the new history-loading message made that locator ambiguous. It now specifically targets the addressed label. That initial failure prevented its test cleanup and affected the next shared-test-state check; final validation used a fresh disposable database and passed the full suite. No completion behavior was changed to satisfy the test.

### Reproducible, safe offline browser testing

New `scripts/serve_test_app.py` is a reviewable replacement for temporary launch scripts. It creates a temporary SQLite database, disables the credential accessor and all application Azure client factories, exposes a test-only identity marker, suppresses request logs, and removes its temporary database on exit. Normal `start.sh` is unchanged. Never point mutation tests at the user's normal database.

```sh
# Complete Python suite: no live provider calls
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest -p no:cacheprovider -o addopts='' tests -q
npm --prefix frontend run build

# Terminal 1: disposable test server (stop with Ctrl+C afterward)
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B scripts/serve_test_app.py

# Terminal 2: browser regression against that server
IQ12_E2E_BASE_URL=http://127.0.0.1:8076 npm --prefix frontend run test:e2e

# Asset/deployment preflight without checking or reading any actual credential
PYTHONDONTWRITEBYTECODE=1 IQ12_RAG_DIR="$PWD/knowledge/index" .venv/bin/python -B scripts/check_deployment.py
```

The guarded server was identity-checked before browser tests and stopped afterward. The user's existing application server was not stopped or mutated.

## Data/statistical/history preservation

Evidence: `runtime/v2-completion-preservation.json` (ignored local QA artifact).

- **All 55 full analytical outputs are unchanged**, including p-values, evidence, qualification, suppression/display, stable IDs and progress metadata.
- **All existing fields of all 55 score summaries remain identical.** Only additive historical percentile/category fields were introduced.
- Counts remain **1,517 qualified internal findings;1,448 displayed detections;1,126 independent progress items**. All 55 scopes contain findings;60/715 question cells have zero. No confidence relaxation or dataset tuning.
- Of60 baseline protected files,58 are byte-identical. The only two changed are the expressly approved question-metadata CSVs. Their changes are exactly four hierarchy labels each; original copies are retained privately. All organization/team/survey CSV bytes are unchanged.
- Notebook object comparisons verify only embedded hierarchy labels changed; all 8 exports reproduce exactly. Manifest changes are only the two corresponding metadata checksums. Shared generator response parameters and seeds were not altered; no production dataset was regenerated or replaced.
- RAG documents/index/vectors, Goal Prompt/supporting documents and live SQLite/history fingerprints remain unchanged. New tests use disposable stores only. No schema migration or historical reassignment was introduced.

## GWU usage

**New live GWU calls:0.** The previous Phase6 record remains unchanged at **6 embeddings +8 Responses =14**, including the429 attempt. No new allowance was inferred from this task. No retries, model calls, embedding rebuild or replacement/mock production responses occurred. Historical live samples were not relabeled as results from the revised version7 prompts.

Offline client fixtures are tests of request/validation/storage behavior, not a successful Azure connection claim. No credential was logged, copied into frontend, saved in documentation or newly configured.

## Deployment boundary

Local build, packaged data/RAG, secure origin/cookie contracts and PORT invocation are ready for the next authorized deployment step. Render settings remain root blank, build `bash scripts/render-build.sh`, start `bash scripts/render-start.sh`; only backend gets the existing secure GWU credential.

Render Free's filesystem is ephemeral and does not support persistent disks. SQLite history may be lost across service restart/redeploy/spin-down, even though local SQLite persists across application restarts and page refreshes. See [Render Free documentation](https://render.com/docs/free) and [RENDER.md](RENDER.md). A resettable controlled synthetic demo can be an explicit team choice; a promise to preserve hosted notes/history needs an approved durable storage arrangement. This is not a new mandatory enterprise-infrastructure requirement, and no unapproved database service or production identity system was added.

**Ready for local demonstration/review:** yes, with the real-AI quality acceptance limits stated above. **Fully verified Goal Prompt v2 compliance:** not yet, because the listed live/human checks are unperformed. **Ready for persistent public Render deployment:** not signed off; actual hosted checks and preservation/access choices remain. No Git or deployment action will occur without explicit instructions.

## Group05 acceptance checklist (human review, not assumed approval)

1. Switch team/year and Lookback, verify the displayed comparison wave and understand the category/percentile help. Review all five expandable Notes groups.
2. Read actual revised descriptions for all four finding types; confirm accuracy, neutral Unique framing, no promised causal benefit and readable sources supporting each research assertion.
3. Review three questions per finding and across overlapping trios/pairs; confirm they explore the specific shared experience without repetition, presumed causes or double-barrel requests.
4. Greet the assistant, ask a statistical interpretation, refer to the second displayed question, restore an older note's snapshot and repeat a contextual follow-up. Confirm history and the visible snapshot align. These live actions need a separately authorized allowance.
5. Complete/reopen one relationship from multiple question views, verify independent overlapping status and covered Score Difference behavior, then confirm notes do not change progress. Review sparse/zero coverage without asking the generator to force findings.
6. Decide whether a hosted demo may reset history. If preservation is required, approve a durable approach before deployment and verify restoration after a real host restart.

## Files changed

- Backend: `backend/iq12/data.py`, `main.py`, `storage.py`, `ai/service.py`, `config.py`; `analytics.py` only extracts the mathematically identical shared Pearson helper.
- Frontend: `frontend/src/main.tsx`, `types.ts`, `style.css`; new `CompletionPanels.tsx`.
- Authorized metadata: both `data_generation/*/outputs/questions.csv`, both `generate.ipynb`, `data_generation/MANIFEST.json`.
- Tests/tools: new `tests/test_v2_completion.py`, `frontend/e2e/completion.spec.ts`, `scripts/serve_test_app.py`; updated `tests/test_data.py` and the precise status locator in `frontend/e2e/v2-progress.spec.ts`.
- Documentation: this report, current requirement matrix, README, current validation/assumptions pointers; prior Phase6 report annotated as historical.
- Ignored artifacts: private metadata backups, preservation report, build outputs and browser QA artifacts. None contain a saved API credential.
