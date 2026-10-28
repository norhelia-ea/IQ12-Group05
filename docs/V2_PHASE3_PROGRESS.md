# V2 Phase 3 — display, independent progress and history preservation

**Historical checkpoint:** [Phase 4](V2_PHASE4_NOTES_AI.md) subsequently activates
Saved Notes/AI history. Statements below about deferred Phase 4 work describe the
Phase 3 checkpoint, not current authorization or implementation.

Completed locally on October 28, 2026. Phase 4 is not authorized or implemented.

## Authority and scope

Primary source: `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx` (actual filename),
§§4.7–4.8 and §6.3, resolved by the user's confirmed overlap/progress and Score
Difference decisions. See the decision record in
[V2_PHASE1_CONTRACTS.md](V2_PHASE1_CONTRACTS.md#confirmed-overlap-and-progress-rules).
Phase 3 extends the existing architecture; it does not change qualification,
formulas, synthetic responses, RAG resources, AI prompts or credentials.

## Implemented behavior

- Retain every qualifying statistical finding and evidence in the inventory.
- Hide a Connected pair contained in a displayed same-type Connected trio. Link
  it to **all** containing trios for provenance, never to one arbitrary parent.
- Hide a Unique Relationship on a pair already represented by a Connected
  detection, including a Connected pair suppressed inside a trio. Correlation
  sign reversal does not override this approved precedence rule.
- Display overlapping trios independently. Keep a Unique Relationship that
  shares only one question with a Connected detection.
- Each displayed relationship has its own stable progress ID and independent
  completion. The same detection across question views shares status/feedback;
  completed views are gray and marked Done. Reopening also propagates.
- Keep every qualifying Score Difference in its initial score comparison,
  including details, suggestions, evidence and the existing notes editor.
  A score covered by **any displayed relationship** has no progress ID or
  completion control, and links to its related relationships instead. An
  uncovered qualifying score owns an independent progress item.
- Save feedback through `/api/feedback`, separately from `/api/status`.
  Note saves cannot complete a relationship. The backend rejects completion
  of hidden findings and covered scores with HTTP 409, even for direct requests.
- Navigation, Home next actions and overall/question progress use explicit
  display/eligibility metadata. Completion responses update the same team/year
  across question navigation without replacing a newly selected team/year.

The nullable compatibility `issue_id` is now the detection's own `progress_id` or
null. `primary_representation` mirrors `displayed`; it must not be used to infer
progress eligibility. Suppression and score-coverage links never inherit status.
The three concepts remain separate: raw qualification, display, progress.

## Preservation and first-start behavior

The first `Store` initialization against an existing legacy database creates a
SQLite backup in `runtime/backups/`, checks SQLite integrity, and compares all
legacy status/history, cached generations, messages and citation rows before
adding tables. A failed backup/verification stops the upgrade. The backup
folder is private (0700), files are private (0600), and existing `.gitignore`
excludes both `runtime/` and SQLite files. Backups must remain local.

New tables are additive: `progress_v2`, `feedback_v2`, `events_v2`. Existing
`issue_status`, `status_history`, generations, messages, citations, sessions and
access grants are not deleted, rewritten or automatically reassigned.
Legacy feedback and all legacy completion events, including retired IDs and
history-only records with canonical team/year prefixes, are available in the
labeled read-only legacy panel for the selected team/year. Home marks old
activity as Legacy history. New feedback and completion also append audit events.

**Current v2 progress starts unaddressed.** Legacy grouping was not recorded with
enough provenance to prove a safe completion migration; identical ID text alone
is insufficient. No shared legacy note is copied into multiple detection notes.
This is the approved conservative preservation policy, not deletion of history.
Original records, actors and timestamps remain intact for subsequent review.
A manager can review the labeled legacy record and explicitly complete a v2
finding. There is no automatic cross-completion by overlapping questions.

The live user database was not migrated during development: tests used temporary
SQLite files and a verified disposable backend. Its bytes still match the
pre-Phase-3 fingerprint. Restarting the local backend activates the additive
upgrade on its first database access. Do not run old and new server versions
against the same database concurrently.

Cached AI payloads and conversation rows retain their original finding IDs and
are not cleared. Cache reuse still requires matching context; changed feedback
can mean an older cache is not current. Legacy caches are not labeled as exact
historical snapshots. The existing feedback editor remains; full append-only
Saved Notes, automatic generation and snapshot restoration await Phase 4.

## Actual coverage after display rules

Scope: 11 teams × 2022–2026 = 55 team/year analyses. A finding is counted once per
analysis here, not once for every question view in which it appears.

| Detection type | Raw qualifying findings | Displayed detections | Distinct progress items |
| --- | ---: | ---: | ---: |
| Score Difference | 382 | 382 | 60 |
| Connected Strength | 33 | 27 | 27 |
| Connected Weakness | 30 | 23 | 23 |
| Unique Relationship | 1,072 | 1,016 | 1,016 |
| **Total** | **1,517** | **1,448** | **1,126** |

- 13 contained Connected pairs and 56 overlapping Unique Relationships are
  hidden but retained internally: 69 suppressed findings in total.
- 322 displayed Score Differences are covered by displayed relationships and
  have no separate completion item; 60 are independently trackable.
- All five qualifying Connected trios remain visible. Emergency Services 2025
  shows CW Q04–Q05–Q07, Q04–Q05–Q08 and Q04–Q05–Q10 independently. Their common
  Q04–Q05 pair is hidden, linked to all three and has no completion item.
- Nursing 2022: 44 raw, 44 displayed, 34 progress items.
- Pharmacy 2023: 41 raw, 40 displayed, 35 progress items. The old v1 dense-trio
  examples are not current v2 statistical results.
- Statistical coverage is unchanged: 60/715 question/team/year cells have no
  qualifying finding. No minimum target or dataset calibration was introduced.
- The Phase 2 legacy progress total also happened to be 1,126. Equal aggregate
  totals do not establish equivalent identities, links, feedback or completion.

The new `runtime/coverage-v2-phase3.json` records every question/type count,
visible count and progress count for all 55 analyses. It does not overwrite the
Phase 2 report. `scripts/coverage_report.py` refuses an existing output filename.

### Every team and year

| Team | Year | Raw findings | Displayed detections | Distinct progress items |
| --- | ---: | ---: | ---: | ---: |
| Nursing | 2022 | 44 | 44 | 34 |
| Nursing | 2023 | 25 | 25 | 18 |
| Nursing | 2024 | 55 | 55 | 45 |
| Nursing | 2025 | 56 | 55 | 45 |
| Nursing | 2026 | 53 | 53 | 41 |
| Emergency Services | 2022 | 20 | 20 | 14 |
| Emergency Services | 2023 | 22 | 22 | 17 |
| Emergency Services | 2024 | 39 | 39 | 31 |
| Emergency Services | 2025 | 53 | 37 | 28 |
| Emergency Services | 2026 | 39 | 38 | 31 |
| Clinical Operations | 2022 | 50 | 50 | 41 |
| Clinical Operations | 2023 | 46 | 45 | 38 |
| Clinical Operations | 2024 | 32 | 31 | 21 |
| Clinical Operations | 2025 | 43 | 42 | 35 |
| Clinical Operations | 2026 | 38 | 37 | 29 |
| Pharmacy | 2022 | 24 | 24 | 20 |
| Pharmacy | 2023 | 41 | 40 | 35 |
| Pharmacy | 2024 | 28 | 27 | 23 |
| Pharmacy | 2025 | 24 | 23 | 17 |
| Pharmacy | 2026 | 36 | 36 | 31 |
| Laboratory | 2022 | 15 | 14 | 9 |
| Laboratory | 2023 | 15 | 15 | 11 |
| Laboratory | 2024 | 18 | 17 | 14 |
| Laboratory | 2025 | 30 | 28 | 21 |
| Laboratory | 2026 | 23 | 22 | 16 |
| Diagnostic Imaging | 2022 | 18 | 17 | 12 |
| Diagnostic Imaging | 2023 | 16 | 16 | 13 |
| Diagnostic Imaging | 2024 | 11 | 11 | 8 |
| Diagnostic Imaging | 2025 | 16 | 16 | 13 |
| Diagnostic Imaging | 2026 | 32 | 30 | 24 |
| Administration | 2022 | 30 | 22 | 16 |
| Administration | 2023 | 19 | 19 | 13 |
| Administration | 2024 | 33 | 29 | 23 |
| Administration | 2025 | 43 | 40 | 34 |
| Administration | 2026 | 45 | 44 | 40 |
| Finance | 2022 | 14 | 13 | 6 |
| Finance | 2023 | 25 | 23 | 17 |
| Finance | 2024 | 18 | 17 | 11 |
| Finance | 2025 | 34 | 28 | 20 |
| Finance | 2026 | 23 | 21 | 16 |
| Human Resources | 2022 | 17 | 17 | 15 |
| Human Resources | 2023 | 22 | 22 | 19 |
| Human Resources | 2024 | 16 | 15 | 12 |
| Human Resources | 2025 | 13 | 13 | 12 |
| Human Resources | 2026 | 22 | 21 | 17 |
| Information Technology | 2022 | 19 | 19 | 10 |
| Information Technology | 2023 | 18 | 18 | 14 |
| Information Technology | 2024 | 21 | 19 | 12 |
| Information Technology | 2025 | 16 | 16 | 11 |
| Information Technology | 2026 | 25 | 24 | 15 |
| Facilities and Operations | 2022 | 15 | 14 | 10 |
| Facilities and Operations | 2023 | 21 | 21 | 18 |
| Facilities and Operations | 2024 | 13 | 13 | 9 |
| Facilities and Operations | 2025 | 18 | 16 | 11 |
| Facilities and Operations | 2026 | 15 | 15 | 10 |

## Validation

- 94 distinct backend tests passed across the completed checks: the 93-test
  focused suite plus a subsequent five-test Phase 3 run including the new
  backup-failure regression (four repeated, one additional). Backup verification
  failure leaves the original database bytes and schema unchanged.
- Frontend TypeScript and Vite production build passed.
- Chrome/Playwright: 15 passed, 1 skipped. The skipped real persisted-output
  test requires previously generated output, absent in the disposable database;
  no provider request was made to populate it. Offline SDK/chat unit tests passed.
- Browser checks cover score notes without completion, no score completion button
  when covered, navigation to relationships, one shared completion across question
  views, gray/Done display, reopening, Enter/Shift+Enter chat, stale chat-response
  protection, evidence and all three pages. Responsive checks cover 320, 390,
  768, 1024, 1280, 1470 and 1920 pixel viewports at 100% browser zoom.
- The backend checks cover independent overlapping trios, a one-question-overlap
  Unique Relationship, suppression without resurrection, every representative
  link, covered/standalone scores, rejected API writes, scoped legacy records,
  full preservation and private verified backup behavior.
- All 55 raw finding/evidence fingerprints match the pre-Phase-3 baseline.
  All 60 protected dataset, requirement, RAG/index and live SQLite files match.
- Initial browser attempts were blocked by sandbox launch/bind restrictions.
  An automatic approval review also rejected an unverified test target. After
  verifying the disposable server's listener, PID, temporary SQLite path and
  disabled AI calls, the approved browser run passed. These were execution
  environment issues, not application test failures.
- No live AI calls, data generation/reproduction, Git operations or deployment.

## Files changed

- Backend: `backend/iq12/analytics.py`, `contracts.py`, `main.py`, `preservation.py`,
  `schemas.py`, `storage.py`.
- Frontend: `frontend/src/main.tsx`, `types.ts`, `style.css`,
  `frontend/playwright.config.ts`, `frontend/e2e/v2-progress.spec.ts`.
- Checks: `tests/test_statistics.py`, `tests/test_coverage.py`,
  `tests/test_v2_progress.py`, `scripts/coverage_report.py`.
- Documentation: `README.md`, `docs/ARCHITECTURE.md`, `docs/ASSUMPTIONS.md`,
  `docs/V2_PHASE1_CONTRACTS.md`, `docs/V2_PHASE2_STATISTICS.md`, this report.
- New ignored local QA output: `runtime/coverage-v2-phase3.json`.
  Build/browser checks also updated ignored build and test artifacts.

## Local review and next boundary

Stop the existing local server normally, then run `./start.sh` from the project
root. Open the local URL printed by the launcher and refresh the browser. On
first database use the verified backup and additive tables are created; this was
validated against temporary legacy databases, not applied to the user's live DB.
Check a score's related-relationship links, independent relationship completion,
the same relationship from another question, and labeled legacy history.

Remaining limitations: legacy completion requires explicit review before any v2
completion; exact historical AI restoration and the new Saved Notes experience
are Phase 4. Cross-browser/hosted Render verification is not claimed by these
local Chrome tests. No unresolved Phase 3 test failure is being carried forward.
**Stop here; Phase 4 requires explicit user approval.**
