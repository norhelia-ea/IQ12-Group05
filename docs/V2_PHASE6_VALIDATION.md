# Phase 6 — final validation and deployment assessment

**Historical checkpoint:** the later authorized [completion follow-up](V2_COMPLETION_REPORT.md)
implements the local gaps listed here and updates the requirement matrix. The
results and live-request ledger below describe their original test checkpoint;
they are not silently relabeled as evidence for subsequent changes.

Reviewed **October 28, 2026** against the entire authoritative `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx`, its complementary specifications, current code and tests. The filename really is `Promp`, not `Prompt`.

**Result: the core local workflow works, but IQ12 2.0 is not yet fully Goal Prompt v2 compliant.** Local build/deployment configuration checks pass. Formal AI acceptance, several supporting Score Analysis/Home requirements, and hosted persistence/verification remain incomplete. A previous phase being called complete is not evidence that every requirement is satisfied.

Read [the requirement-by-requirement matrix](V2_REQUIREMENTS_VERIFICATION.md) for the complete current-code review: **127 cohesive requirement groups — 106 fully implemented, 16 partially implemented, 5 pending**. These are explicit matrix groups, not percentages of project effort. The Definition of Done and supplied-document directory are cross-referenced separately to avoid counting repeated requirements twice. Pending hosting verification is delivery acceptance, not an invented production feature.

## What Phase 6 verified and corrected

The existing architecture, real GWU integration, RAG corpus, deterministic formulas, datasets, overlap/progress policy, feedback and historical records are preserved. No Git operations, repository comparisons, deployment, new dependency installation or Codex configuration changes were performed. IQ12 Old was not accessed or modified.

1. **Chat now receives what the manager is actually looking at.** Frontend `send()` includes the displayed immutable `snapshot_id`. `ChatInput` accepts a UUID, and `/api/ai/chat` loads the exact snapshot under the authorized team/year/finding before supplying it as background context. This also works for restored historical snapshots. Unknown or other-finding snapshot IDs return404 before any provider call. Client-supplied generated facts or suggested-question text are not trusted as analytical evidence. Saved history remains unchanged. Pre-snapshot legacy caches cannot establish exact historical suggestion wording; the assistant is instructed to ask for it instead of inventing it.
2. **Home now resumes the exact relationship.** `resumeFinding` waits for the requested scope and opens its stable finding ID. Clicking Recent Activity previously returned only to the initial score comparison. Retired/suppressed historical findings produce a preservation message rather than arbitrary reassignment. Ordinary question selection still opens the score view first.
3. **Recent Activity now includes successful chat and fresh AI generation/refresh events.** These append metadata to existing `events_v2`; they do not alter progress or notes. Cache hits and failed provider calls are not logged as successful new generation. Existing old events are not rewritten or fabricated. The activity API supports authorized team/year filtering before its eight-item projection; the frontend clears stale Home data during filter changes and surfaces load errors.
4. **Invalid or missing synthetic data now produces an actionable safe error.** `main.repository()` converts load/validation failures into a fixed503 explanation; no missing responses are imputed and internal validation details are not exposed.
5. **AI instructions now state the actual detection rules and intended conversational questions more precisely.** Observed live text incorrectly described Connected Strength using stronger-than-benchmark relationships, sometimes implied intervention effects, and often asked isolated single-item questions. Revised instructions distinguish Connected qualification from Fisher/relative correlation, keep Unique neutral, prevent descriptive Score Analysis from inventing detections, request coherent relationship-focused employee questions, supply real team names and request one-decimal ordinary prose. This changes explanation guidance, not the detector. **The revised output quality has only offline contract coverage, not a fresh live acceptance test.**
6. **Cache versions distinguish revised instructions.** `6-grounded-details` / `6-grounded-saved-notes` avoid marking old-prompt outputs as current successes. Existing snapshots and caches are not deleted or rewritten. Older v2 pre-notes output is available as previous output using its original version2 key. On a later normal application visit, a cache miss can generate fresh content; no such call was made during resumed offline checks.

### Actual files changed in Phase 6

| File | Change |
| --- | --- |
| `backend/iq12/main.py` | Safe validation failure, snapshot-scoped chat context, generation/chat activity, optional activity filters, generation team names and old-cache lookup. |
| `backend/iq12/schemas.py` | Optional validated chat snapshot UUID. |
| `backend/iq12/storage.py` | Append-only interaction event method using existing schema. |
| `backend/iq12/ai/service.py` | Displayed snapshot background, methodological/semantic guardrails and explicit prompt-versioned cache keys. |
| `frontend/src/main.tsx` | Send displayed snapshot ID; exact Home resume; activity filtering/labels and stale-load/error handling. |
| `tests/test_phase6_integration.py` | Seven new offline integration regressions. |
| `tests/test_ai.py`, `tests/test_v2_notes.py` | Current-vs-historical prompt cache fixtures retain their intended contract. |
| `frontend/e2e/phase6.spec.ts` | Displayed snapshot submission and exact relationship resume browser regressions. |
| `docs/V2_PHASE6_VALIDATION.md`, `docs/V2_REQUIREMENTS_VERIFICATION.md` | Current final assessment and comprehensive requirement inventory. |
| `README.md`, `docs/VALIDATION.md`, `docs/ASSUMPTIONS.md` | Current Phase6 pointers, acceptance limits and recorded integration choices; older results explicitly historical. |

Ignored QA reports/build artifacts were also created/refreshed. No statistical module, generator, original notebook, authoritative CSV, RAG source/index, live database or environment/credential configuration was edited. Temporary server/test harnesses lived outside application source and used disposable SQLite. The browser server is stopped after validation.

## Live GWU request reconciliation — no budget remains

The pre-interruption record, `runtime/phase6-live-validation.json`, contains guarded SDK-call counters, resource, per-test status and provider exception metadata. Its test runner counted each embedding/Responses invocation before dispatch, constrained the endpoint to **gw-sb-05**, used the existing secure credential path and disabled automatic retries. The report saved generated application outputs and readable citation metadata, not keys, headers or raw SDK dumps.

| Request type | Approved maximum | Consumed before resuming | Additional on resume | Remaining |
| --- | ---: | ---: | ---: | ---: |
| Embeddings | 6 | 6 | 0 | 0 |
| Responses | 8 | 8 | 0 | 0 |
| **Total** | **14** | **14** | **0** | **0** |

The failed429 request still counts as an attempted request. No automatic retry or repeated live test occurred. These counts cover **this Phase6 allowance**, not older connection/index/earlier-phase experiments. They are request counts, not an Azure invoice or token-cost calculation.

| Live test, performed before interruption | Scope | Embeddings | Responses | Result |
| --- | --- | ---: | ---: | --- |
| Score Difference details + three questions | Nursing2026, Q00 | 1 | 1 | HTTP200,5.16s; structured output and real source/page citations. |
| Connected Weakness details + questions | Emergency Services2025, qualifying trio | 1 | 1 | HTTP200,3.51s; content-quality cautions below. |
| Connected Strength details + questions | Administration2022, qualifying trio | 1 | 1 | HTTP200,4.27s; content-quality cautions below. |
| Unique Relationship details + questions | Nursing2026,Q00–Q04 | 1 | 1 | HTTP200,4.76s; content-quality cautions below. |
| Score Analysis notes | Nursing2026,Overall Satisfaction/Q00 | 1 | 1 | HTTP200,4.04s; only this category tested live, all five categories tested offline. |
| Natural chat greeting | Nursing2026,Q00 Score Difference | 0 | 1 | HTTP200,1.62s; brief natural greeting, no forced statistics or citations. |
| Chat reference to displayed second question | Same scope | 1 | 1 | Provider `RateLimitError`,HTTP429; app HTTP503,0.79s, clear quota message; not retried. |
| Save Note regeneration | Same scope; synthetic handoff/priorities note | 0 | 1 | HTTP200,4.00s; three questions reflected the new note; retrieval query vector reused. |
| **Provider calls total** | **gw-sb-05 only** | **6** | **8** | **Seven successful Responses generations; one429.** |
| Cache lookup and exact snapshot restore | Same temporary database | 0 | 0 | Cached output available; exact snapshot payload restored; provider count unchanged; note retained; progress done0. |

Authentication succeeded on successful requests; the observed failed chat was a rate limit, not a missing credential/authentication failure. A successful HTTP response establishes connectivity and transport/schema success, **not full semantic correctness**. The tests used temporary storage, removed afterward. Saved output evidence does not populate or overwrite the user's conversations.

### Content-quality findings that remain open

- Connected Strength live text incorrectly described benchmark-relative correlation as part of its definition, even though qualification requires per-item Welch/gap and strict positive team r>.75. Connected Weakness text suggested that addressing one area without the others may have limited effect, which the correlations cannot establish.
- Unique output described recognition as a lever and implied that changing recognition could affect satisfaction. That goes beyond a neutral independent Fisher difference. Some suggestions addressed only recognition rather than the unusual Q00–Q04 relationship.
- Some relationship suggestions were single-item or double-barrel rather than coherent joint exploration. Cross-detection nonredundancy is not established just because exactly three strings are returned.
- Some generated prose used internal team IDs or several decimal places. Team names and one-decimal prose are now requested explicitly; historical snapshots intentionally remain exact originals.
- Source IDs/titles/pages match real retrieved passages, but that does not independently establish that every retention/safety/quality claim is supported by its cited passage. Human source-to-claim review remains necessary.

The new instructions/context and cache isolation address the identifiable code-side causes. **No request remains to verify them live**, including the previously rate-limited follow-up. Those requirements remain partial in the matrix. No old live result is represented as evidence of a later prompt's quality.

## Offline regression and build results

| Check | Final result / scope |
| --- | --- |
| Complete Python suite | **124 passed**; includes all existing tests plus seven new Phase6 integration tests. No GWU network calls; synthetic credential fixtures, disposable databases. |
| Installed Chrome/Playwright complete suite | **24 passed,1 deliberately skipped**. No live AI available to browser server. Covers snapshot submission/exact Home resume plus notes, progress/overlap, scope races, real API deterministic results, source display, greetings/keyboard fixtures, all five note categories, heatmap and navigation. |
| Skipped browser test | `workflow.spec.ts`, persisted real AI output loads without a generation request. Empty disposable DB has no genuine current-version output; no API call was spent to fill it. Real prior live cache/snapshot check passed separately as above; these are different evidence. |
| Responsive/zoom checks | Home, Score Analysis and Engagement Progress at100% zoom:320,390,768,1024,1280,1470,1920px; no tested page-wide horizontal overflow; complete chat text/long-word wrapping. |
| TypeScript/Vite production build | Passed with existing dependencies. Tested local versions: Python3.11.16,Node26.9.0,npm11.19.1. |
| Python dependency consistency | `pip check`: no broken requirements. Benign sandbox cache-permission warning; no install/change. |
| Build/start shell syntax | `bash -n start.sh scripts/render-build.sh scripts/render-start.sh`: passed. |
| Offline deployment preflight |8 synthetic CSVs,185 reference chunks,1536-dimensional finite normalized vectors, matching reference fingerprints;0 provider requests. |
| Hosted contracts tested offline | HTTPS secure/HttpOnly/SameSite cookies, origin boundary, access revocation, assigned PORT binding/one-worker start invocation; not an actual hosted environment. |
| Notebook reproduction | Both standalone notebooks executed only into temporary folders; eight byte-for-byte CSV matches, original outputs untouched. Evidence:`runtime/phase6-reproducibility.json`. |
| Final preservation | All 60 protected file hashes unchanged; all 55 full analytical outputs and all 55 score summaries exactly match Phase6 baseline. Evidence:`runtime/phase6-preservation.json`. |

Commands (already executed; ordinary browser tests below require a separately prepared disposable, provider-disabled server):

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest -p no:cacheprovider -o addopts='' tests -q
npm --prefix frontend run build
# Run from frontend against the isolated server, not the user's live database:
IQ12_E2E_BASE_URL=http://127.0.0.1:8076 node_modules/.bin/playwright test
PYTHONDONTWRITEBYTECODE=1 IQ12_RAG_DIR="$PWD/knowledge/index" .venv/bin/python -B scripts/check_deployment.py
bash -n start.sh scripts/render-build.sh scripts/render-start.sh
.venv/bin/python -m pip check
```

The first browser attempt failed because the temporary `/tmp` launcher omitted the workspace root from Python's import path (`data_generation` not found). This was a test-harness error, corrected before the complete passing run. One new graph test initially used an incorrect accessible-name assertion; its corrected test verified the actual displayed exact relationship. A historical cache test fixture was corrected to use its original prompt-version key after the version change. Those initial failures were not silently counted as passes. Chrome's NO_COLOR/FORCE_COLOR warning is tooling-only. No outstanding final offline test failure remains.

## Statistical coverage — unchanged

Plain explanation: compare question scores using the same two-sided Welch formula at.05; require every Connected question to pass with the right direction and every positive edge to exceed.75; compare Unique correlations with the existing two-sided independent Fisher formula at.05. No adaptive relaxation, .01 substitution, practical-effect gate, multiplicity correction, bootstrap or dataset calibration was introduced.

| Type | Qualifying internal findings | Displayed detections | Distinct progress items |
| --- | ---: | ---: | ---: |
| Score Difference |382|382|60|
| Connected Strength |33|27|27|
| Connected Weakness |30|23|23|
| Unique Relationship |1,072|1,016|1,016|
| **Total** |**1,517**|**1,448**|**1,126**|

All 55 team/year analyses contain findings. Across 715 question/team/year cells,655 have at least one finding (**91.6%**),60 have zero (**8.4%**), and32 analyses have at least one zero-count question. Counts range0–16. These are raw qualified question participations, not unique global progress totals. A trio contributes to each participating question but remains one global progress item. Covered Score Differences remain visible with notes/evidence and no independent completion; every displayed relationship has its own status. No minimum target was imposed.

The full question-by-type/team/year distribution is in the preserved Phase2/3 coverage evidence and [Phase2 report](V2_PHASE2_STATISTICS.md); final aggregate preservation evidence is `runtime/phase6-preservation.json`. “Almost every question” and usefulness are team acceptance judgments; these counts must not be converted into permission to manipulate synthetic data.

## What is still left, and recommended order

These are current findings, not copied unresolved flags from old v1 reports. The existing Team Performance gauge was checked and is already implemented; it is **not** a new gap. Recent Activity/chat displayed context/exact Home resume gaps are now corrected, with the live follow-up acceptance limit retained.

| Order | Remaining work | Matrix references | Dependency / acceptance condition |
| --- | --- | --- | --- |
|1 — AI acceptance | Verify the revised explanations/questions and displayed-suggestion follow-up, including neutral Unique, correct Connected explanation, coherent single-idea questions and actual citation support. Evaluate redundancy on overlapping detections. |V2-068,072–075,087,124|Requires new explicit request allowance, after quota availability; no automatic retry. Offline context/schema tests already pass. Human review must assess meaning, not just three-string cardinality. |
|2 — existing written UI requirements | Complete selectable Lookback, prior percentile/change and prior engagement-category references, calculation help, Home About the Assistant, and grouped expandable IQ12 Notes. |V2-098,105,107–109,111|These are supporting feature requirements carried through v2§6.7, not optional production work. They remain unfinished; broader score-history payload/interaction work was not silently added during final Phase6 validation. Reuse existing formulas/data and test nonadjacent years/first-wave states, all/team scopes, expanded/collapsed behavior. |
|3 — resolve consequential interpretation/preservation items | Confirm per-page All-teams default vs retained scope; Home overview/filter semantics; requested historical relationship-comparison presentation; whether chat-only feedback should feed Score Analysis notes; whether residual diagnostic-tier wording is withdrawn; canonical exported metadata correction. |V2-006,040,096,106,113,127|Do not invent a new statistical policy or overwrite protected CSV/notebooks. For metadata, approve a metadata-only change, preserve observations, version manifests/notebook outputs and rerun reproduction. For feedback, do not convert ordinary chat into Saved Notes without an explicit workflow decision. |
|4 — manager walkthrough and coverage acceptance | Review actual findings across dense/sparse scopes, zero-detection questions, overlapping independent completion, preserved legacy state and note restoration. |V2-038,124; GP§8|Team accepts the documented fixed-.05 distribution without an artificial minimum. Feedback does not prove improvement; no data tweaking follows from low counts. |
|5 — deployment preservation and hosted validation | Agree durable saved-history storage or explicitly accept a resettable synthetic demo; define who may access the prototype, then authorize repository/deployment steps and host smoke checks. |V2-126; privacy/delivery rows|No public-deployment signoff from local tests. Verify clean Linux build, origin/PORT, packaged datasets/RAG, cold start, authorized AI and persistence across restart/redeploy. Any live hosted AI verification needs its own request authorization. |

Items in step3 are the consequential questions; fixed alpha, r threshold, Welch/Fisher formulas and already-confirmed overlap/Score Difference rules are **not reopened**. Small UI details can be implemented without additional methodological decisions when authorized as follow-up work. Production features such as enterprise identity, autoscaling, external HR integrations and a fully managed database are not declared mandatory by this audit; host-specific preservation requirements still need an honest decision.

## Deployment readiness and Render Free limitations

Existing single-service configuration remains:

- Root Directory: repository root (leave blank).
- Build Command:`bash scripts/render-build.sh`.
- Start Command:`bash scripts/render-start.sh`.
- Backend binds`0.0.0.0:${PORT}` with one worker; bundled frontend served by FastAPI.
- Secure backend environment: existing`GW_AZURE_OPENAI_KEY`; prescribed Python/Node versions and allowed origin/Render-provided URL as documented in [RENDER.md](RENDER.md). Do not put the credential into Vite/frontend configuration. Packaged `knowledge/index` and all8 CSVs are checked before startup; deployment does not rebuild embeddings.

On Render Free, local SQLite writes are ephemeral: they can be lost on a restart, redeploy or service spin-down, and Free web services do not support persistent disks. Packaged reference data can be rebuilt from the repository; saved notes, statuses, chats and immutable snapshots cannot be recovered merely by rebuilding static assets. See [Render's official Free service limitations](https://render.com/docs/free). Do not treat session-level refresh persistence as deployment-level durability.

**Local review:** ready to run and inspect the working core, including deterministic calculations and existing authenticated GWU integration. **Formal full-v2/demo acceptance:** not yet signed off because explicit supporting functionality and live AI quality/follow-up remain open. **Deployable build configuration:** passes local checks. **Ready for a persistent, generally accessible Render deployment:** no; storage/access decisions and actual hosted verification remain. A resettable, controlled synthetic demonstration may be acceptable only if the team explicitly accepts those limits. No new production architecture is presumed.

## How to run and review locally

Use the existing environment and secure credential configuration; no key needs to be re-entered into code or frontend. From the workspace:

```sh
npm --prefix frontend run build
./start.sh
```

Open`http://127.0.0.1:8000`. If that port already serves an older process, stop that process normally before restarting; this validation did not stop the user's server. A fresh clone can point`IQ12_RAG_DIR` to the included`knowledge/index` as documented in README, avoiding re-indexing requests.

Inspect Home's heatmap and exact relationship resume, Score Analysis's five note categories, and Engagement Progress's independent status/Saved Notes/restore. **Opening uncached detections or refreshing/generating/chatting makes real GWU requests during normal use**; that is separate from this completed test allowance. Historical snapshots restore without a new request. The final validation's disposable test server is not the app server and is stopped.

**Phase6 validation and its authorized fixes are concluded. No additional live requests, Git operations or deployment will be performed without new instructions. This report is a qualified verification result, not a claim of full completion.**
