# V2 Phase 2 — statistical qualification and coverage

**Historical phase report:** [Phase 3](V2_PHASE3_PROGRESS.md) subsequently activates
the approved display/progress rules. References below to pending Phase 3 work and
legacy progress describe the Phase 2 checkpoint, not the current implementation.

## Scope and authority

Phase 2 activates the authoritative `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx`
§§4.2–4.6 qualification rules and the user's confirmed descriptive coverage policy.
The architecture, datasets, RAG resources and statistical formulas are preserved.
Phase 3 display/progress changes are not activated. Saved-state migration and
the new notes/AI-generation workflow remain deferred.

## Active statistical rules

- Score Difference: existing two-sided Welch calculation, p <= .05.
- Unique Relationship: existing independent Fisher r-to-z calculation, p <= .05;
  no bootstrap, new effect-size threshold, multiplicity adjustment or .01 policy.
- Connected Strength/Weakness: every included question has the required strictly
  positive/negative benchmark gap AND a finite Welch p <= .05. Every team
  correlation is finite, positive and strictly > .75. Every trio has three edges.
- Every qualifying pair/trio remains in the raw internal inventory.
- There is no coverage-driven relaxation or minimum detection target.
- Full numerical precision is retained. The statistical evidence modal states the
  updated gate and threshold. General visualization rounding is a later UI phase.

The compatibility names `TIERS`, `choose_tier`, `ladder` and
`first_qualifying_tier` now refer only to .05. They cannot select .10/.15/.20.
The legacy `coverage_shortfall` field is null because no minimum was approved.
Zero counts are explicitly reported rather than interpreted as a target failure.

## Statistical coverage

Scope: Q00–Q12, 11 teams, five years, 55 analyses, 715 question/team/year cells.
Each raw finding is counted once globally. A pair/trio contributes once to each
participating question in the question-level distribution.

| Type | Pairs | Trios | Total records |
| --- | ---: | ---: | ---: |
| Score Difference (single-question records) | — | — | 382 |
| Connected Strength | 31 | 2 | 33 |
| Connected Weakness | 27 | 3 | 30 |
| Unique Relationship | 1,072 | — | 1,072 |
| **All types** | | | **1,517** |

- All 55 team/year analyses have at least one qualifying finding.
- 655/715 question/team/year cells have findings (91.6%); 60 have zero (8.4%).
- 32 team/year analyses contain at least one zero-count question.
- Counts range from 0 to 16 per question/team/year. No data was tuned to these counts.
- Nursing 2022: 44 raw records, no Connected patterns.
- Pharmacy 2023: 41 raw records, one Connected Weakness pair (Q02–Q11), no trios.

Detailed joint question-by-type counts and raw/current-display/legacy-progress
counts are in `runtime/coverage-v2-phase2.json`. This new report does not overwrite
the previous v1 coverage report. The writer refuses existing output paths.

| Findings per question/team/year | Number of cells |
| ---: | ---: |
| 0 | 60 |
| 1 | 123 |
| 2 | 129 |
| 3 | 97 |
| 4 | 65 |
| 5 | 65 |
| 6 | 48 |
| 7 | 41 |
| 8 | 30 |
| 9 | 19 |
| 10 | 20 |
| 11 | 10 |
| 12 | 4 |
| 13 | 2 |
| 14 | 1 |
| 16 | 1 |

### Every team/year

CS and CW totals include qualifying pairs and trios before display deduplication.

| Team | Year | Score Difference | CS | CW | Unique | Raw total | Zero-count questions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Nursing | 2022 | 10 | 0 | 0 | 34 | 44 | None |
| Nursing | 2023 | 8 | 0 | 0 | 17 | 25 | Q06 |
| Nursing | 2024 | 10 | 0 | 0 | 45 | 55 | None |
| Nursing | 2025 | 11 | 0 | 1 | 44 | 56 | None |
| Nursing | 2026 | 12 | 0 | 0 | 41 | 53 | None |
| Emergency Services | 2022 | 7 | 0 | 0 | 13 | 20 | Q03 |
| Emergency Services | 2023 | 7 | 0 | 0 | 15 | 22 | None |
| Emergency Services | 2024 | 8 | 0 | 0 | 31 | 39 | None |
| Emergency Services | 2025 | 10 | 0 | 12 | 31 | 53 | None |
| Emergency Services | 2026 | 7 | 0 | 1 | 31 | 39 | Q03 |
| Clinical Operations | 2022 | 9 | 0 | 0 | 41 | 50 | None |
| Clinical Operations | 2023 | 7 | 0 | 1 | 38 | 46 | None |
| Clinical Operations | 2024 | 10 | 1 | 0 | 21 | 32 | None |
| Clinical Operations | 2025 | 7 | 1 | 0 | 35 | 43 | None |
| Clinical Operations | 2026 | 8 | 0 | 1 | 29 | 38 | None |
| Pharmacy | 2022 | 5 | 0 | 0 | 19 | 24 | Q09, Q10 |
| Pharmacy | 2023 | 6 | 0 | 1 | 34 | 41 | None |
| Pharmacy | 2024 | 6 | 1 | 0 | 21 | 28 | None |
| Pharmacy | 2025 | 8 | 1 | 0 | 15 | 24 | Q04 |
| Pharmacy | 2026 | 6 | 0 | 0 | 30 | 36 | None |
| Laboratory | 2022 | 6 | 0 | 1 | 8 | 15 | Q05, Q06, Q10 |
| Laboratory | 2023 | 6 | 0 | 0 | 9 | 15 | Q01, Q04, Q09 |
| Laboratory | 2024 | 8 | 0 | 1 | 9 | 18 | Q01 |
| Laboratory | 2025 | 7 | 0 | 2 | 21 | 30 | None |
| Laboratory | 2026 | 8 | 0 | 1 | 14 | 23 | None |
| Diagnostic Imaging | 2022 | 7 | 1 | 0 | 10 | 18 | Q05, Q10 |
| Diagnostic Imaging | 2023 | 3 | 0 | 0 | 13 | 16 | Q05, Q06, Q10 |
| Diagnostic Imaging | 2024 | 6 | 0 | 0 | 5 | 11 | Q01, Q05, Q06, Q09, Q10 |
| Diagnostic Imaging | 2025 | 5 | 0 | 0 | 11 | 16 | Q05 |
| Diagnostic Imaging | 2026 | 7 | 0 | 2 | 23 | 32 | None |
| Administration | 2022 | 6 | 6 | 0 | 18 | 30 | Q10, Q11 |
| Administration | 2023 | 6 | 0 | 0 | 13 | 19 | Q01, Q10, Q11 |
| Administration | 2024 | 7 | 4 | 0 | 22 | 33 | Q10 |
| Administration | 2025 | 6 | 3 | 0 | 34 | 43 | Q06 |
| Administration | 2026 | 4 | 1 | 0 | 40 | 45 | None |
| Finance | 2022 | 7 | 1 | 0 | 6 | 14 | Q03, Q04, Q10 |
| Finance | 2023 | 7 | 2 | 0 | 16 | 25 | Q04 |
| Finance | 2024 | 9 | 0 | 1 | 8 | 18 | None |
| Finance | 2025 | 8 | 4 | 0 | 22 | 34 | None |
| Finance | 2026 | 7 | 2 | 0 | 14 | 23 | Q06 |
| Human Resources | 2022 | 4 | 0 | 0 | 13 | 17 | Q01, Q06, Q09 |
| Human Resources | 2023 | 3 | 0 | 0 | 19 | 22 | Q06, Q07 |
| Human Resources | 2024 | 4 | 2 | 0 | 10 | 16 | Q02, Q06, Q09, Q10 |
| Human Resources | 2025 | 3 | 0 | 0 | 10 | 13 | Q08 |
| Human Resources | 2026 | 4 | 1 | 0 | 17 | 22 | Q03, Q07 |
| Information Technology | 2022 | 9 | 0 | 0 | 10 | 19 | Q01, Q08 |
| Information Technology | 2023 | 7 | 0 | 0 | 11 | 18 | Q01 |
| Information Technology | 2024 | 8 | 1 | 1 | 11 | 21 | None |
| Information Technology | 2025 | 6 | 0 | 0 | 10 | 16 | Q11 |
| Information Technology | 2026 | 9 | 1 | 0 | 15 | 25 | None |
| Facilities and Operations | 2022 | 6 | 0 | 1 | 8 | 15 | Q02, Q08 |
| Facilities and Operations | 2023 | 5 | 0 | 0 | 16 | 21 | Q08 |
| Facilities and Operations | 2024 | 6 | 0 | 1 | 6 | 13 | Q02, Q09 |
| Facilities and Operations | 2025 | 8 | 0 | 2 | 8 | 18 | Q03, Q10 |
| Facilities and Operations | 2026 | 8 | 0 | 0 | 7 | 15 | Q02 |

## Interim display and progress: Phase 3 still pending

Current frontend filtering yields 1,461 browseable records. Current legacy
`map_issues` yields 1,126 progress IDs. These are NOT the final approved v2
display/progress totals: the contained-pair suppression, independent relationship
completion and untrackable-covered-score rules still await Phase 3 approval.

The mapping function itself was not modified. A changed statistical inventory
can still change its derived parents and progress denominators. No saved status,
feedback or history was copied, deleted, migrated or reassigned in the database.
Some retired findings or old shared feedback may no longer be reachable from the
active inventory; their stored records remain intact for the preservation work.
Do not interpret an unchanged textual issue ID as evidence of unchanged grouping
semantics, or this phase as a completed state migration.

## AI cache compatibility

The details-generation cache key now includes qualification policy version
`iq12-v2`. Old-policy explanations are not automatically reused as v2 explanations
even if their displayed numerical facts happen to match. Existing cache rows are
retained, not overwritten or deleted. Cache misses still use the current manual
generation workflow; automatic generation is not implemented in this phase.
No API or embedding requests were made. Chat prompts, history and RAG are unchanged.

## Verification

- **89 focused tests passed**: statistics, coverage, v2 contracts/preservation,
  API, AI, chat and deployment tests. SQLite writes were confined to test fixtures.
- Both Connected types tested with known-outcome analytical fixtures, separate
  from demo datasets. Boundary tests include p=.05, immediately above .05,
  r=.75, immediately above .75, every trio item/edge, invalid p-values,
  zero coverage and no automatic relaxation.
- All 55 actual inventories matched independently calculated expected v2 ID sets
  recorded before editing the detector. All raw Welch score-evidence hashes matched.
- AST comparisons confirmed `welch_from_summary`, `fisher`, `percentile`, and
  the legacy `map_issues` function were unchanged.
- TypeScript no-emit validation and the frontend production build passed.
- Dataset files/manifests, source requirements, RAG sources/indexes, existing
  coverage artifacts and live SQLite files matched their pre-change fingerprints.
- Generation/reproduction tests, live API tests and database-writing browser
  workflows were deliberately not run. No dependencies were installed.
- No Git operations, deployment, statistical data calibration or Phase 3 work.

Tests:
```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest -p no:cacheprovider -o addopts='' tests/test_statistics.py tests/test_coverage.py tests/test_v2_contracts.py tests/test_v2_preservation.py tests/test_api.py tests/test_ai.py tests/test_chat.py tests/test_deployment.py -q
```

To create another report without overwriting this phase's evidence:
```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B scripts/coverage_report.py --output runtime/coverage-v2-review.json
```
Choose a fresh output path for subsequent runs. Restart the local backend to load
the changed qualification code; the frontend has already been rebuilt locally.

