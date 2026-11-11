# Unique Relationship trios — approved local implementation

## Authority and boundary

Implemented November 8, 2026, following the team's conversation approval. Nicholas specified that all three pairwise Fisher comparisons must qualify and all three team correlations must be higher, or all three lower, than their corresponding benchmark correlations. The team confirmed Connected precedence and authorized implementation. These decisions extend the earlier pair-only implementation; they do not imply the original Word document already contained this exact algorithm. The Goal Prompt itself was not edited.

Enabled for the existing `validated-v2` profile, selected by normal local startup. Original-profile qualification remains unchanged. No dataset activation, data generation, benchmark replacement, new provider, new database or migration is introduced. Render and GitHub were not changed in this task.

## Exact rules

1. Compute the same 78 independent Fisher pair comparisons for each team/year, including Q00, and apply the existing BH-FDR correction once to that full family. Do not prefilter and do not add trio tests to the correction family.
2. A Unique trio requires all three pairwise BH-adjusted p-values at most 0.05 and strictly same-direction differences: all `team_r - benchmark_r > 0`, or all `< 0`. There is no Pearson cutoff, Welch gate, absolute-correlation rule or minimum effect-size requirement for Unique.
3. Preserve each edge's raw Fisher p-value, adjusted p-value, z, sample sizes and other original evidence. The trio has **no invented joint p-value**. It represents a conjunction of three pairwise findings, not a joint multivariate test.
4. Any qualifying Connected pair represented within a Unique trio prevents that Unique trio from being displayed. A qualifying Connected trio also covers each of its constituent pairs, including pairs hidden by Connected deduplication. Connected findings retain precedence.
5. After that precedence check, display every eligible Unique trio, including overlapping trios. Hide Unique pairs contained in any displayed Unique trio. Unique pairs not covered by Connected or another displayed Unique trio remain individually visible. Suppressed Unique trios do not hide their uncovered pairs.
6. Each displayed relationship has an independent progress ID and completion status. A trio starts pending unless that exact trio already has its own record. Sharing questions or a pair does not transfer completion.
7. Score Differences remain visible with their evidence and notes; those covered by any displayed relationship do not add a separate progress item. Existing Connected qualification, ordering, deduplication and completion behavior are retained.

## Identity and history preservation

Existing pair IDs and records are unchanged. Trio IDs use the existing canonical format with three sorted question identifiers. No direction, selected-question view, notes or mutable progress value is added to identity.

Hidden pairs remain in the inventory with `contained_unique_pair` suppression and links to every displayed representing trio. No notes, statuses, messages or snapshots are copied, deleted, reassigned or automatically completed. A read-only **Preserved pair notes and history** section in each displayed Unique trio exposes the original pair feedback, Saved Notes, completion/activity history, conversation history and immutable AI snapshots. Viewing those snapshots does not generate AI content or restore it into the new trio's context. Existing team access checks and exact snapshot scope checks apply.

`GET /api/notes/contained-pairs` requires a displayed Unique trio and returns only its contained pairs within the authorized team/year. Hidden pair mutation remains blocked. Existing notes, snapshot and conversation APIs are retained.

## AI and reporting integration

The existing GWU provider and RAG sources are retained. Detection Details and chat instructions now explain that a Unique trio groups three pairwise comparisons and does not establish a joint or causal effect. Suggested Question guidance covers all supplied themes, including the third theme. Reporting receives all three association comparisons rather than describing the trio using only its first edge. The internal statistical-evidence view renders all three original Fisher comparisons and their BH values.

No live GWU requests were made for this implementation. Offline provider fixtures validate interfaces; they are not application answers. Real generated content for the new trio context remains a live acceptance check, subject to approval.

## Statistical inventory

All 55 team/year contexts were independently reconstructed from the existing response files. Independent Fisher/BH calculations and a separate combination/display oracle match the implemented trio inventory. Removing the new Unique trios and remapping the remaining inventory reproduces **every field of the previous 55-context baseline**. This verifies preservation of the pre-extension pair findings, Connected results, Score Differences and original denominators without regenerating data.

| Metric, 2022–2026 | Before | After |
| --- | ---: | ---: |
| Visible Score Differences | 382 | 382 |
| Displayed Connected Strength | 58 | 58 |
| Displayed Connected Weakness | 71 | 71 |
| Displayed Connected trios | 55 | 55 |
| Qualifying Unique trios | 0 | 457 |
| Displayed Unique trios | 0 | 270 |
| Displayed Unique pairs | 584 | 258 |
| Total displayed Unique findings | 584 | 528 |
| Total displayed findings, including scores | 1,095 | 1,039 |
| Distinct progress items | 792 | 736 |

The new totals follow grouping and suppression, not changed data or pairwise significance. Of the 457 qualifying Unique trios, 187 are suppressed by Connected precedence. All remain internally available.

### 2026

| Team | Qualifying Unique trios | Displayed Unique trios | Displayed Unique pairs | Progress items |
| --- | ---: | ---: | ---: | ---: |
| Nursing | 8 | 5 | 8 | 16 |
| Emergency Services | 2 | 2 | 1 | 8 |
| Clinical Operations | 10 | 8 | 9 | 18 |
| Pharmacy | 0 | 0 | 4 | 6 |
| Laboratory | 0 | 0 | 1 | 7 |
| Diagnostic Imaging | 1 | 1 | 0 | 7 |
| Administration | 0 | 0 | 4 | 6 |
| Finance | 67 | 46 | 2 | 52 |
| Human Resources | 0 | 0 | 6 | 8 |
| Information Technology | 0 | 0 | 0 | 7 |
| Facilities and Operations | 23 | 14 | 1 | 24 |
| **Total** | **111** | **76** | **36** | **159** |

2026 retains 80 visible Score Differences, 10 Connected Strengths and 15 Connected Weaknesses. Its 12 Connected trios are unchanged; including Unique gives 88 displayed trios. Nursing 2026 has 16 progress items instead of 22. Individual team denominators may increase or decrease because all distinct overlapping trios are retained.

Evidence:

- [Complete qualifying trio inventory](UNIQUE_TRIOS_INVENTORY.csv): all 457 trios, direction and display/suppression outcome.
- [All 55 new context counts](../tests/fixtures/unique_trio_v2_context_counts.csv).
- [Preserved baseline before this extension](../tests/fixtures/validated_v2_context_counts.csv).
- `tests/test_unique_trios.py::test_all_55_contexts_match_independent_pairwise_trio_and_display_oracle` reproduces qualification and display independently.

## Modified implementation and tests

- `backend/iq12/analytics.py`: group adjusted pair tests; qualification and display mapping.
- `backend/iq12/contracts.py`: three-question Unique identity and validated suppression links.
- `backend/iq12/storage.py`, `backend/iq12/main.py`: read-only contained-pair history route and storage reads.
- `backend/iq12/ai/service.py`, `backend/iq12/ai/quality.py`, `backend/iq12/ai/reports.py`: trio-aware interpretation and question guidance.
- `backend/iq12/reporting.py`: all trio association comparisons and edge evidence.
- `frontend/src/main.tsx`, `frontend/src/CompletionPanels.tsx`: grouped interpretation and preserved-history interface. The existing Network component already supports three nodes and is reused.
- `tests/test_unique_trios.py`: statistical boundaries, BH family, overlap/precedence, identity, history, access controls, cache/snapshot preservation and independent all-context reconstruction.
- `tests/test_v2_contracts.py`: revised allowed Unique pattern sizes.
- `tests/test_deployment.py`: compare the extended inventory and reconstruct all previous baseline counts without deploying.
- `frontend/e2e/unique-trios.spec.ts`: real local UI with temporary V2 storage; three edges/nodes, history, snapshot display and internal inference across viewport sizes.
- `frontend/e2e/completion.spec.ts`: updated expected inventory count for the approved extension.
- New evidence CSVs, this report and the documentation index link.

## Verification and limitations

- Complete Python suite: 296 tests passed before the last two focused cases were added. The final 14-test Unique suite also passed, including those two additions (298 distinct Python cases verified across the runs).
- TypeScript/Vite frontend build passed.
- Chrome: 22 distinct selected workflows passed after targeted retesting, covering trios at 1440/768/390px, internal evidence, preserved pair snapshots, notes, independent progress, navigation, report UI/printing and basic visualization behavior. One optional captured-live-report replay was skipped because no replay artifact was supplied. One existing desktop report test initially exceeded its five-second content wait and passed on targeted rerun without an application change for that failure.
- Browser validation found and corrected a duplicate React sibling key in the newly added history panel before acceptance.
- All survey/benchmark CSV fingerprints and the other checked database-file fingerprints remained unchanged. The already-running normal local V2 SQLite file changed its binary fingerprint during validation. Its inspected manager-record timestamps predated this work; the cause of the binary change could not be established. No reset or migration was executed. A binary identity guarantee for that open database is therefore **not claimed**. Tests used temporary databases, with exact logical-history preservation assertions on those databases.
- Finance 2026 has 46 displayed Unique trios. This is a potential repetition/navigation concern, not a qualification defect. No unapproved count cap or display filter was added.
- Real GWU quality for trio-specific explanations/questions and hosted rollout are not newly verified here. No Git commit, push or Render deployment was performed.

## Review locally

The frontend build is prepared. Restart the normal backend with `./start.sh` so its in-memory inventory uses the new implementation. Open `http://127.0.0.1:8000`, select Nursing / 2026, and explore a Unique trio. Verify all three correlations and the read-only preserved-pair history. Existing application records should not be reset to review the feature.

Do not apply these files to Render until a separate authorized rollout. Existing Render Free SQLite persistence limitations still apply.
