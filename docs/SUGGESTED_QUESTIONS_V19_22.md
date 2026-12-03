# Suggested Questions v19.22: local implementation and validation

## Scope

The active `current` Detection Details profile uses `19.22-exploratory-followup-questions`. The archived `definitive-phase1` profile, Score Analysis IQNotes prompt and cache version, chat, reporting, statistics, datasets, RAG index, Saved Notes, and immutable snapshots were not changed. This is a local release candidate. The bounded live evaluation described below has since completed; output quality still requires human review.

## Step 0 diagnosis

The existing local index contains 185 chunks. The following counts are chunks that **mention** each ID, not passages returned by a live query. Q12 includes generic mentions of the Q12 instrument, so its count is not an item-specific relevance score. A real per-item ranked retrieval requires a new query embedding and is pending approval.

| Item | Indexed chunks mentioning ID | Main documents with explicit ID |
| --- | ---: | --- |
| Q00 | 1 | Gallup: Elements of Engagement |
| Q01 | 5 | Gallup: Elements of Engagement; Interpreting Your Engagement Results; Project Q12 background |
| Q02 | 4 | Gallup: Elements of Engagement; Project Q12 background |
| Q03 | 5 | Gallup: Elements of Engagement; Project Q12 background |
| Q04 | 3 | Gallup: Elements of Engagement; Project Q12 background |
| Q05 | 3 | Gallup: Elements of Engagement; Project Q12 background |
| Q06 | 5 | Gallup: Elements of Engagement; Interpreting Your Engagement Results; Project Q12 background |
| Q07 | 5 | Gallup: Elements of Engagement; Project Q12 background |
| Q08 | 3 | Gallup: Elements of Engagement; Project Q12 background |
| Q09 | 3 | Gallup: Elements of Engagement; Project Q12 background |
| Q10 | 4 | Gallup: Elements of Engagement; Project Q12 background |
| Q11 | 4 | Gallup: Elements of Engagement; Project Q12 background |
| Q12 | 17 | Gallup and other indexed documents; many mentions refer to the instrument |

`Retriever.retrieve` ranks by embedding plus lexical overlap, filters bibliography passages before limiting to five, and reserves conversation guidance and an item-definition passage when available (`backend/iq12/ai/rag.py`). The exact five returned passages vary with the full detection query; a simple per-item count cannot establish retrieval relevance.

The full Q12 item wording in `analytical_facts`, item-theme coverage instructions, and illustrative questions can pull generation toward literal survey paraphrases. Version 19.21 also offered four predefined purposes through `question_plan`, while the active text still referred to that field. That field is no longer sent in the active 19.22 profile. The archived profile retains its original plan. `manager_feedback` contains accumulated observations; `latest_manager_observation` identifies the newest note. The active prompt now uses these names consistently. Historical `manager_notes` remains only in the archived profile.

Existing deterministic checks enforce a strict three-question schema, direct employee address, basic noncausal and single-request framing, and lexical diversity. They cannot establish whether a workplace hypothesis is insightful, whether three questions explore genuinely different mechanisms, or whether a note has been incorporated meaningfully. Those are model and human-review judgments. The new exact-repeat check rejects any question identical to one in the latest same-finding snapshot; it preserves the prior output on failure and does not automatically retry.

## Changes

- `backend/iq12/ai/details_current.txt`: separates the three Detection Details roles; limits What This Means to one or two evidence-only sentences; permits conditional workplace hypotheses in Why It Matters and Potential Impact; removes the fixed purpose plan; asks for three distinct detection-level inquiries, with Score Difference confined to its one item; gives relevant saved observations priority over generic examples and uses prior questions as follow-up context. Keeps noncausal, timeframe, evidence and citation rules.
- `backend/iq12/ai/service.py`: versions the active prompt and cache as 19.22; omits `question_plan` from the active model context; supplies `conversation_stage` and the latest same-finding `previous_questions` without changing storage; strengthens final question review; rejects an exact repetition of a previous question. The separate IQNotes cache version remains unchanged.
- Focused tests cover active prompt context, version separation, note and previous-question context, and preservation of an earlier snapshot after a repeated-question validation failure.

## Validation and outstanding evidence

Offline tests use provider fixtures and temporary SQLite files. The focused AI, quality, notes and completion tests passed, and the final full Python suite passed **361/361 tests**. An earlier full run had one intermittent failure in the archived-profile subprocess test; that test passed both alone and in the final full run. These tests verify contracts and preservation, not GPT-5.4 output quality. No new GWU requests were made during this implementation. In particular, there is no evidence yet that 19.22 reliably yields better initial or follow-up questions across all four detection types.

The attached troubleshooting document requires approval before live calls. A bounded evaluation can use **at most 12 GWU requests: six GPT-5.4 Responses and six query embeddings, no automatic retries**. Proposed cases: two independent Nursing 2026 Q02/Q11 Connected Weakness generations, one follow-up after a saved observation, one Connected Strength, one Unique Relationship, and one Score Difference (including Q04 to check its seven-day wording). Use a disposable database seeded with relevant context, retain every output and validation failure, and compare against saved 19.21 outputs. Review naturalness, distinct mechanisms, note responsiveness, noncausal framing, Q04/Q11 timeframes, citation relevance, and Detection Details accuracy. The actual call count and quality results will be recorded only after approval and execution.

## Subsequent live validation (December 2, 2026)

The approved evaluation used the application's `AIService.generate` pipeline, GPT-5.4, the existing RAG index, and temporary SQLite copies. Six Responses generations completed and passed local validation: two independent Nursing Q02/Q11 Connected Weakness outputs, a saved-observation regeneration, a Connected Strength trio, a Unique Relationship trio, and a Score Difference. The ledger records three embedding attempts: two received and one failed at a sandbox network boundary before reaching GWU. No automatic retry occurred. The ordinary local database and its historical snapshots were preserved. The local backend on port 8001 returned the active validated-V2 health profile and existing GPT-5.4/19.22 cached snapshots. The full output and request ledger remain in the **local-only** `analysis/ai_quality_validation/v19_22_live/` directory; they are excluded from Git because they contain copied observations and provider captures. This live sample confirms connectivity and pipeline behavior, not consistent question quality across every finding.

## Recommendation

Keep 19.22 as a reviewed local candidate. Inspect its outputs with human reviewers before a quality acceptance claim; the bounded live test alone cannot prove consistency. Do not infer a Render deployment or hosted output quality from local results.
