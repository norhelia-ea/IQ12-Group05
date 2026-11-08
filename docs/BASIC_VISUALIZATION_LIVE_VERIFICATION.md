# Basic Visualization and Text Adjustments — live local verification

**Result: PASS for all 14 requirement sections, including real GWU/RAG generation.** Verified November 5, 2026, using the America/New_York application date. The UTC execution records fall on November 6. This report concerns the requested adjustments; it does not claim universal correctness of every possible future AI response or unrelated application requirements.

## Authoritative reference and method

Reviewed the complete 14-section “Basic Visualization and Text Adjustments” request supplied with IQ12 Updates, available in the original attached `Pasted text.txt` (attachment `ff15080e-9ac9-499b-80f7-bfaddaf522dc`). No separately named IQ12 Updates document was found in the workspace. The complete supplied section, rather than the earlier implementation summary, was used as the checklist.

Actual Chrome tests used the built React interface and FastAPI routes with **no mocked successful responses or browser route interception**. The normal local database was used for read-only interface checks and the accepted daily tip. A private SQLite copy was used for deliberate failure injection, controlled calendar advancement, note saving, manager-access setup and completion changes. Existing data was backed up privately before restarting the old backend.

## Actual accepted tip

> In your next State of the Team conversation, listen more than you speak, ensure every team member contributes, and have the group co-create clear, actionable goals and a roadmap assigning who does what to improve engagement.

This is a **36-word real gpt-5-mini response from gw-sb-05**, cached for **2026-11-05**. The original configured authentication path, endpoint and API version were preserved.

Its retained provenance identifies:

- **Gallup: Effective Team Conversations**, PDF page 1 — collaborative participation, manager listening, clear actionable goals, and responsibility for follow-through.
- **AHA: Healthcare Team Engagement**, PDF page 2 — clear objectives, a defined roadmap and leaders understanding their roles.

Both stored passages were matched exactly to fresh extraction from the existing source PDFs. The stored corpus fingerprint matches those files. No research document, index or embedding matrix was modified. The suggestion is practical advice grounded in those passages; it makes no numerical benefit estimate or claim about a particular team's results. There are no source links or passage IDs beneath the tip; titles, pages, passages, model/resource, prompt version and corpus fingerprint remain in SQLite for traceability.

## Issues found and resolved

1. **Stale running backend:** The previously running local process returned HTTP 405 for the new daily-tip route; its database had no daily-tip table. After a verified private backup, the process was restarted with the current implementation. The additive table was created without altering existing history. The final application was restarted through its ordinary `./start.sh`, with validation-only routes removed.
2. **Research scope overstated in the first live test:** The initial response converted “team members speak more than the manager” into “every member speaks more than the manager,” and added a numeric goal count. The dedicated daily-tip prompt now preserves collective versus individual scope, avoids unsupported numeric targets and meeting frequencies, and favors one coherent practice. Its version is `daily-tip-2`. The original test output and provenance were archived privately before one explicit quality-correction generation. This was a controlled correction during validation, **not** a new automatic same-day regeneration policy. No existing chat/details/suggestion prompt was changed.

## GWU request ledger

All network requests succeeded and targeted **gw-sb-05**. The existing SDK configuration has automatic retries disabled. The validation harness delegated to the real client and recorded only operation/model/resource, status, timing and token counts; it did not record keys, headers or request bodies.

| Purpose | Embeddings | Responses | Total real requests |
| --- | ---: | ---: | ---: |
| Initial daily tip and concurrency check | 1 | 1 | 2 |
| Corrected accepted daily tip after prompt review/restart | 1 | 1 | 2 |
| Explicit retry in the private database copy | 1 | 1 | 2 |
| New-calendar-day tip in the private copy | 0 | 1 | 1 |
| Actual note save and AI refresh in the private copy | 1 | 1 | 2 |
| **Total** | **4** | **5** | **9** |

The controlled failure was injected **before network dispatch** and is excluded from these totals. No failed authentication was manufactured; the existing credential/configuration was not changed. Navigation, all 55 Home contexts, page reloads, independent browser sessions, manager cache reuse, hierarchy/zero-count checks, and Saved Notes restoration added **zero GWU requests** after the relevant successful generations.

## SQLite, date and lifecycle evidence

- Three simultaneous requests against an empty daily cache returned `ready`, `generating`, `generating`; only one embedding and one Responses operation were dispatched for that generation.
- The accepted tip was reused across every team/year context, Home/Score Analysis/Engagement Progress, reloads and a second browser context. In the private copy, a separate authenticated team-manager profile received the same cached tip as the coordinator.
- After a normal `./start.sh` process restart, three repeated daily-tip requests returned the same tip and date. The exact stored payload hash was unchanged. Validation-only API routes were absent.
- A controlled pre-network failure produced the real application's unobtrusive error display. Home remained usable; navigation/filter changes did not retry. After the 60-second cooldown, clicking Try Again showed loading and completed a **real** GWU request.
- The private app's injectable service clock and its browser clock were advanced across the server-provided New York midnight. The real frontend requested the next day, the backend generated through real GWU/RAG, and SQLite retained separate ready rows for November 5 and November 6. No system clock, normal application's date, credentials or original history was changed.
- The November 6 test tip differed from the preceding tip and was supported by **AACN: Healthy Work Environments**, PDF page 34, on meaningful colleague recognition. It was confined to the private validation database.
- Existing cooldown, crashed-worker recovery, stale-owner protection, concurrent claims, persistent failure and DST tests passed offline as complementary coverage.

## Requirement-by-requirement verification

“Fully implemented” below refers to the requested scope. “None” means no outstanding defect identified by these checks. Actual running-app checks are distinguished from complementary offline regression checks.

| Requirement | Implementation status | Validation performed | Result (PASS / FAIL / BLOCKED) | Remaining issues, if any |
| --- | --- | --- | --- | --- |
| 1 — Remove old people/orbit illustration | Fully implemented | Actual Home DOM has no `.welcome-orbit`; desktop/mobile screenshots inspected | PASS | None |
| 1 — Subtle two-node graphic, then three-node graphic | Fully implemented | Both SVG sections visible in order at desktop/tablet/mobile widths | PASS | None |
| 1 — No question, score or correlation labels inside graphics | Fully implemented | Actual graphics contain shapes only; reviewed rendered Home | PASS | None |
| 1 — Exact “X Detections Found” labels, separated by relationship size | Fully implemented | Actual UI compared against retained size-two/size-three finding IDs in all 55 team/year contexts | PASS | None |
| 1 — Exclude Score Difference, suppressed findings and duplicates | Fully implemented | Counts reconciled to displayed relationship inventory; offline hidden-pair/duplicate-ID fixtures supplement real data | PASS | None |
| 1 — Match selected team/year and Engagement Progress inventory | Fully implemented | All 11 teams × 5 years checked through the real UI and analysis API; selector counts checked against the same inventory | PASS | None |
| 1 — All Teams reuses existing individual results without new pooled statistics | Fully implemented | All Teams counters reconciled with the 11 individual inventories for each year | PASS | None |
| 1 — Preserve qualification, prioritization and deduplication | Fully implemented | Statistical/contract regression tests passed across all 55 analyses; no calculation or deduplication code changed | PASS | None |
| 2 — Selected question badge uses existing hierarchy colors, including Q00 | Fully implemented | Actual Q00 plus Basic Needs, Individual Contribution, Teamwork and Growth contexts checked against palette colors | PASS | None |
| 2 — Preserve labels, hierarchy and survey data | Fully implemented | Actual labels/metadata checked; dataset hashes unchanged | PASS | None |
| 3 — Two-decimal team and benchmark correlation visualization labels | Fully implemented | Actual network edges checked against raw API correlations rounded for display; source and regression check includes benchmark labels | PASS | None |
| 3 — Two-decimal relationship-history correlations | Fully implemented | Actual five-year history table checked for two-decimal team/benchmark cells | PASS | None |
| 3 — Full numerical precision and qualification remain unchanged | Fully implemented | Evidence/calculation regression tests pass; dataset/index hashes unchanged; display formatting only | PASS | None |
| 4 — Exact replacement selector explanation | Fully implemented | Actual text equals “Questions with a red ring indicate a lower overall score, whereas questions with a green ring indicate a higher overall score.” | PASS | None |
| 4 — Preserve ring classifications/colors and hierarchy | Fully implemented | Actual score-ring styling and hierarchy mappings checked; presentation boundary tests pass | PASS | None |
| 5 — Remove Coverage Report button without unrelated navigation loss | Fully implemented | Button absent in actual Home; page/team navigation works; existing coverage API remains available and passes regression checks | PASS | None |
| 6 — Global “Discover. Understand. Improve.” slogan | Fully implemented | Actual Home, Score Analysis and Engagement Progress headings checked; old slogan absent from application source | PASS | None |
| 6 — Preserve slogan typography/style | Fully implemented | Existing class retained; responsive screenshot review and original-scale layout regression passed | PASS | None |
| 7 — Replace sidebar promotion with Tip of the Day | Fully implemented | Real tip visible in desktop sidebar and compact-screen page panel; old promotion removed | PASS | None |
| 7 — Use real existing GWU integration and RAG | Fully implemented | Successful real text-embedding-3-small and gpt-5-mini calls; client host asserted gw-sb-05 | PASS | None |
| 7 — Relevant, practical, professional and concise tip | Fully implemented | Accepted 36-word tip reviewed against retrieved original PDF passages after one wording correction | PASS | Future model outputs still require ordinary quality monitoring |
| 7 — Research grounding without fabricated findings | Fully implemented | Stored passages matched exact PDF extraction; current claim scope reviewed; no numerical benefits or selected-team claims | PASS | Semantic grounding cannot be guaranteed for every future stochastic response solely by schema validation |
| 7 — No direct source links, internal metadata or citation markers beneath tip | Fully implemented | Actual daily-tip widget has zero links and displays natural prose only | PASS | None |
| 7 — Preserve internal source provenance | Fully implemented | SQLite payload checked for titles, page numbers, passages, source IDs, corpus fingerprint, model/resource and prompt version | PASS | None |
| 7 — One shared daily tip, independent of team/year/question/detection | Fully implemented | All 55 Home contexts, page navigation, existing question/pattern views and independent browser/manager sessions reused cached result | PASS | None |
| 7 — Application-wide SQLite cache, beyond browser session | Fully implemented | Actual database ready row; repeated API/browser requests and normal process restart preserve exact payload | PASS | None for the tested local database |
| 7 — No repeated generation on rerender, refresh or navigation | Fully implemented | Real provider-operation ledger unchanged during repeat/filter/reload checks | PASS | None |
| 7 — One consistent application calendar and next-request rollover | Fully implemented | Real frontend/backend rollover across controlled New York midnight generated a distinct next-day GWU result in SQLite copy; DST regression passed | PASS | Clock control was confined to the test copy; no 24-hour wall-clock wait was required |
| 7 — Prevent simultaneous different tips for one day | Fully implemented | Real cold-cache concurrent requests plus database-claim regression tests | PASS | None |
| 7 — Subtle loading state; rest of app remains usable | Fully implemented | Actual loading shown during real retry; Home/navigation usable throughout generation | PASS | None |
| 7 — Clear failure, no fabricated fallback, controlled retry | Fully implemented | Real application failure injection before dispatch, no auto-retry on navigation, explicit cooled-down retry followed by successful real GWU generation | PASS | Actual GWU happened to return no outages/rate limits during testing |
| 7 — Preserve resource/auth, RAG files/indexing and no other provider | Fully implemented | Client host checked, configuration unchanged, all 12 recorded dataset/index hashes unchanged | PASS | None |
| 8 — Exact requested Home welcome message | Fully implemented | Actual interface text equality asserted for the complete requested sentence | PASS | None |
| 9 — Whole-number percentile ordinals throughout the column | Fully implemented | Real 13-question column checked for All Teams and each of 11 teams; ordinal edge cases pass offline | PASS | None |
| 9 — Preserve percentile calculations and unrelated precision | Fully implemented | Display helper only; API values and statistical precision regression pass | PASS | None |
| 10 — Exact first input placeholder | Fully implemented | Actual Conversation Notes placeholder equals “Ask about this finding, or let IQ12 know what you already know to help improve generated responses.” | PASS | None |
| 10 — Exact second input placeholder | Fully implemented | Actual Message IQ12 placeholder equals “What did you learn from your team? Type in feedback to help improve generated responses.” | PASS | None |
| 10 — Preserve privacy, chat/context and note-saving behavior | Fully implemented | Visible independent privacy reminder; real note save/AI refresh in copy; existing chat/context/keyboard regression passes | PASS | None |
| 11 — UsersRound/UserRound/UserRoundX icons | Fully implemented | Actual Lucide SVG class names checked for all three categories | PASS | None |
| 11 — Green/gold/red colors, consistent centering/size/stroke | Fully implemented | Actual computed icon colors, centered geometry, 24px size and 1.6 stroke checked | PASS | None |
| 11 — Preserve percentages, labels and calculations | Fully implemented | Existing numerical rendering untouched; actual score API and statistical regression checked | PASS | None |
| 12 — Q00–Q12 counts use displayed relationships only | Fully implemented | All 13 actual initial selector counts reconciled to retained non-Score findings | PASS | None |
| 12 — Exclude Score Difference by actual type, not subtract-one logic | Fully implemented | Actual-type filter reviewed and tested against inventory and fixtures | PASS | None |
| 12 — Show 0 when no additional relationships | Fully implemented | Actual Pharmacy 2022 Q09 shows 0; hierarchy/zero-count browser test passes | PASS | None |
| 12 — Preserve initial Score Difference view and progress/navigation | Fully implemented | Actual initial score remains visible; real note save does not complete a relationship; actual relationship completion/reopening works independently | PASS | None |
| 13 — Remove entire gray Score Difference related-progress box | Fully implemented | Actual box absent; no message or related-link list remains; same shared render path for all questions | PASS | None |
| 13 — Preserve Detection Details, Saved Notes and Conversation Notes | Fully implemented | Real generated details displayed, note saved, real snapshot restored with exact text/three suggestions and zero additional GWU calls | PASS | None |
| 13 — Preserve other detection types and avoid leftover spacing | Fully implemented | Actual relationship view/history and completion controls checked; desktop/mobile screenshot review | PASS | None |
| 14 — Responsive layout and existing navigation | Fully implemented | Unmocked actual Home/Score Analysis/Engagement Progress at 1920, 1440, 1024, 768, 390 and 320px; 100% zoom regression, no horizontal overflow | PASS | None |
| 14 — Preserve existing data, history and statistical results | Fully implemented | All 11 pre-existing non-session table hashes unchanged; all 12 recorded dataset/index asset hashes unchanged; full backend/statistical suite passed | PASS | None |
| 14 — Required implementation/validation report and local-only work | Fully implemented | This detailed report, original implementation file list, live ledger and test evidence; normal local service restored | PASS | No Git operations, deployment, production migration or Render-specific work performed |

## Test results and evidence

- **Backend:** 150 passed (14.64 seconds).
- **Offline browser regressions:** 34 passed, 1 skipped (31.8 seconds). The skipped case needs previously saved real output in the disposable offline database; its real-output/restore behavior was verified separately in the live application copy.
- **Unmocked live acceptance:** two main application/lifecycle cases passed together (27.2 seconds), plus the all-hierarchy/real-zero-count case passed (4.5 seconds) and actual Saved Notes restoration passed (4.0 seconds). Four live acceptance cases passed in total, without repeating the completed live generations.
- **TypeScript/Vite production build:** passed. Building locally did not deploy anything.
- **Restart check:** ordinary `./start.sh`; three requests returned identical date/tip and unchanged SQLite payload hash. Validation-only routes removed.

Local evidence (ignored `runtime/`, no credentials): `daily-tip-browser-verification.json`, `daily-tip-lifecycle-verification.json`, `daily-tip-hierarchy-zero-verification.json`, `daily-tip-saved-snapshot-verification.json`, `daily-tip-grounding-verification.json`, `daily-tip-preservation-verification.json`, `daily-tip-restart-verification.json`, and per-server `daily-tip-live-trace-*.json`. The lifecycle file was captured before the asynchronous note refresh finished; the later complete operation ledger and saved-snapshot verification confirm its successful completion and exact restoration. Screenshots: `runtime/screenshots/live-tip-home-desktop.png` and `runtime/screenshots/live-tip-home-mobile.png`.

## Files changed in this live-validation follow-up

- `backend/iq12/ai/daily_tip.py`: dedicated tip wording/grounding instruction clarification; prompt version 2.
- `scripts/serve_live_validation_app.py`: opt-in local harness that delegates real GWU calls and supports fault/clock controls **only on the private database copy**. Not part of normal startup.
- `frontend/playwright.live.config.ts`, `frontend/live-validation/basic-adjustments.spec.ts`, `frontend/live-validation/daily-tip-lifecycle.spec.ts`: separate opt-in, unmocked local acceptance coverage, excluded from the ordinary offline suite.
- `docs/BASIC_VISUALIZATION_TEXT_ADJUSTMENTS.md`: updated live-verification status.
- `docs/BASIC_VISUALIZATION_LIVE_VERIFICATION.md`: this complete requirement matrix and evidence report.
- Private local backups, trace/evidence JSON and screenshots were generated under ignored `runtime/`. No original history was deleted or reassigned. The first rejected tip output remains archived privately for traceability.

Live tests require explicit approval and `IQ12_LIVE_VALIDATION=1`. They use the opt-in harness on ports 8000 and 8082; normal use remains `./start.sh` on port 8000. Do not run the note/failure/clock lifecycle case against the original database. The harness refuses control operations unless started with `--copy`; it is not a production server.

## Remaining limitations

No unresolved functional defect was identified in this requested local scope. Future generated tips remain stochastic; stored provenance enables review, but structural source-ID checks are not a proof of semantic correctness. Error recovery was exercised with an injected local failure rather than an actual Azure outage. Calendar rollover was exercised with controlled clocks and real GWU generation in a private database copy. All current successful calls used the existing resource and credentials; no keys were regenerated or displayed. No deployment assessment is made here.
