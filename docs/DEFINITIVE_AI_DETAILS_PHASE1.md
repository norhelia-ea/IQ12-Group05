# Definitive Detection Details and Suggested Questions — Phase 1

November 10, 2026. Source: the user-provided `IQ12_Goal_Prompt_Codex_Definitive_EN.docx`, §§1–12 and Appendix A. The complete document was read. Its explicit first-phase boundary overrides an interpretation that every listed future round should be implemented immediately.

## Result and acceptance decision

**The requested candidate is implemented and evaluated locally, but is NOT accepted for adoption. The measured current version remains the default.** The candidate's first-attempt acceptance deteriorated, several live cases were blocked by GWU rate limits, and blind human review is pending. Passing automated tests does not establish usefulness or factual grounding of generated prose.

Use `IQ12_DETAILS_PROFILE=definitive-phase1` only for explicitly authorized candidate evaluation; normal `./start.sh` retains `current`. Both use the same application, schemas, GWU resource, statistical evidence and existing RAG system. The profile is a small reversible evaluation selector, not a second application or deployment. No configuration file was changed to enable the candidate. No Git operations or deployment were performed.

## Scope delivered

| Requirement | Implementation / verification |
| --- | --- |
| Measure the current version first on 12 inputs | Completed before application edits: 12 Responses attempts and 12 embeddings. Only seven model responses completed; five received HTTP 429. No failed case was retried. |
| Exact §5 prompt block | Candidate replaces the body beginning `PLAIN-LANGUAGE DETAILS`; the analytical interpretation prefix remains unchanged. Appendix reference answers were not inserted. |
| Candidate purposes, not a rigid sequence | Strength and Weakness have four candidates; the model chooses three in a natural order. Unique and Score Difference retain their three suitable candidates. No generated questions are replaced by fixed text. |
| Interpretation contract | Candidate Connected/Unique strings are the paraphrase-oriented contract from §6. Keys are unchanged. Score Analysis still has `required_relationship_statement == 'No relationship detection supplied.'`. |
| Real benchmark label | Existing metadata provided a verbose benchmark definition but no short label in the generation input. Added `DataRepository.benchmark_label = 'Healthcare benchmark (pooled employee responses)'`, reflecting the existing UI's healthcare / pooled-response comparison, and passed it through the Details endpoint. The candidate uses this supplied label; direct callers with no label retain the instruction to say “the benchmark.” No benchmark values or pooling changed. |
| Team context | Only the selected team, detection type and actual included item themes are supplied. Nursing vocabulary—patient care, shifts, handoffs—comes from the explicit permitted example in §5 and is labelled illustrative, never observed fact. No operational facts were invented for other departments. Score Difference is covered. |
| Validators | Existing checks remain fail-closed. Candidate adds explicit first-person forms, Potential Impact without you/your, question-title checks and expanded causal verb forms, without exemptions merely for may/might/could. Length ratio, section overlap, repeated starts and situation terms without notes are informational metrics, not automatic quality judgments. |
| Prior-output audit | Reviewed all 81 saved sample records and 16 additional complete saved outputs offline. The 81-record export omits Why It Matters and Potential Impact; those fields cannot be certified from that export. Regex false-positive limitations were recorded. |
| Notes compatibility | Exact Notes, Shared and Chat prompt equality checked under the same active V2 policy. All five Score Analysis contexts and existing cache keys match the baseline in both profiles. `NOTES_PROMPT_VERSION` remains v16. |
| Candidate cache/snapshot isolation | Candidate Details uses `18.1-definitive-manager-details`, including when note IDs are present. Old snapshot payloads are not relabelled or rewritten. Current-mode cache behavior is preserved. |
| Blind review | Four matched pairs of real GWU outputs prepared; reviewers must supply preferences and scores. No Codex/human approval was invented. |

## Live results — approved round only

The user approved at most **24 Responses and 14 embeddings**, no automatic retries. Actual use was **24 Responses attempts + 12 query embeddings = 36 total requests**. All used `gw-sb-05`. No other Azure resource or provider was accessed.

| Metric | Current baseline | Candidate |
| --- | ---: | ---: |
| Inputs attempted | 12 | 12 |
| Responses calls attempted | 12 | 12 |
| Completed model outputs | 7 | 5 |
| Accepted by native validators on first attempt | 6 | 1 |
| Rejected by native validators after a model output | 1 | 4 |
| Provider HTTP 429 responses | 5 | 7 |
| Overall first-attempt acceptance | 50.0% | 8.3% |
| Acceptance among completed model outputs | 85.7% | 20.0% |
| Median completed Responses latency | 22.657 s | 19.740 s |
| Recorded input tokens, completed Responses | 34,767 | 27,848 |
| Recorded output tokens, completed Responses | 19,927 | 14,606 |
| Reasoning tokens included in output tokens | 17,344 | 12,800 |
| New query embeddings | 12 | 0 |

These latency/token totals are **not a controlled aggregate cost or speed win**: different cases completed in each version, and only four have outputs from both. Candidate end-to-end timings also benefit from reusing the baseline query cache. No currency charge is returned by the SDK, and the resource's billed tariff was not inspected; observed USD cost is therefore **unknown**, not zero. Token usage and individual request durations are preserved in the ledger.

HTTP 429 means the sandbox responded with a usage limit; it does not establish a service outage. No automatic retries, repair calls, cooldown probes or availability-monitoring loop were performed. These observations cannot establish how long an outage lasted or how long a rate limit remained active. No observed timeout/authentication failure is being inferred from these 429s.

All 12 matched request inputs were checked offline: the analytical facts, retrieved passages, schema, model (`gpt-5-mini`), reasoning effort (`medium`) and 4,000-token output limit are identical between versions. The changes are the intended prompt/contract/context changes. The finalized opt-in profile exactly reproduces the candidate prompt and context captured during this live round; adding the acceptance selector did not silently create a different untested candidate.

## Test cases and unavailable scenarios

Three Strength cases: Nursing 2026 Q00/Q07/Q12, Information Technology 2026 Q00/Q03, and Nursing 2026 Q00/Q03/Q07. There is **no existing All Teams Connected detection**; the third real team case replaces that requested scenario rather than fabricating an organization-level statistical finding.

Three Weakness cases: Nursing 2026 Q02/Q11 and Facilities and Operations 2026 Q00/Q04/Q05 both without notes and with a clearly labelled synthetic manager observation about short staffing since spring.

Three Unique cases: Nursing 2026 Q00/Q01; Nursing 2026 Q00/Q01/Q10; Emergency Services 2025 Q02/Q04. The Nursing Q00/Q01 anchor still qualifies statistically but is suppressed by the approved Unique trio display rules. It was exercised directly as a preserved statistical anchor, not falsely described as a displayed manager workflow.

Three Score Difference cases: Nursing 2026 Q00 (above benchmark), Q04 (below) and Q05 (below). These are Detection Details cases, not the out-of-scope Score Analysis IQNotes task.

Five baseline cases and seven candidate cases have provider rate limits. Consequently, this round does **not** provide paired live quality coverage across all four types. No missing response was simulated or replaced by a saved output with a different input/version.

## Confirmed quality findings and real examples

1. **First-person framing remains a generation defect despite explicit instructions.** Candidate Strength outputs used “Tell me about a recent shift…” and “Tell me about a recent day…”. The new guard correctly rejected them. No automatic rewrite or repair concealed the failures.
2. **The requested prompt alone did not reliably prevent combined requests.** Other candidate outputs were rejected by the existing causal/multiple-request guard. This is not a GWU authentication failure.
3. **A guard pass is not a semantic pass.** The candidate Score Difference output passed the bounded checks, but its Potential Impact says “which aspects of the company drive this satisfaction,” and one question says “Describe one recent experience … that affected your satisfaction.” Those formulations violate the requested noncausal interpretation even though they evade the bounded subject/verb and question-pattern checks. Another question appends “Give a specific example.” These are concrete limitations to address in a separately authorized revision, not reasons to weaken the checks.
4. **Numerical presentation needs review at halfway values.** That output renders the supplied mean `4.05` as approximately `4.1`; the application's existing one-decimal formatter renders it `4.0`. This is a presentation-consistency issue, not a changed underlying statistic or proof of a fabricated raw result.
5. **Managerial prose became more action-oriented in some drafts, but that is not acceptance.** For the Nursing Strength anchor, the baseline What This Means uses “strong positive associations.” The candidate instead discusses the pattern in ratings and proposes identifying a practice worth preserving with clear ownership. Its questions still failed the first-person rule. Human reviewers must judge whether its managerial implication is specific, supported and preferable; Codex has not scored it as a winner.
6. **Lexical checks have known false positives.** A saved “rather than assigning causes” formulation can still be rejected by the existing causal guard. That guard was not weakened. Explicit inflected verb forms avoid the noun “drivers” when screening the expanded rule. The audit is not a claim of exhaustive semantic validation.
7. **Operational vocabulary is not observed context.** Nursing vocabulary makes questions concrete but can also assume patient-facing duties. Reviewers should check whether questions remain appropriate for an employee whose role is unknown.

## Existing manager-note flow and privacy

The actual pre-existing context field is **`manager_feedback`**, containing preserved feedback and Saved Notes assembled by `Store.note_context()`. `latest_manager_observation` can additionally contain the latest included note. The candidate adds **`manager_notes`** as a compatibility alias for the existing text; it remains outside `analytical_facts` and is explicitly untrusted qualitative context.

Current cache inputs already include feedback text and note IDs inside the hashed cache input. Current UI saves a note explicitly, then starts one generation; typing alone does not regenerate. No second notes interface, editing workflow, dedicated notes-hash scheme or new regeneration trigger was implemented. The planned regeneration/notes round remains separately authorized work.

Feedback is currently sent in full in the model context; the retrieval query uses a bounded tail. `protect_text` protects against the configured API credential appearing in text but is **not** general PII anonymization. The UI already warns managers to keep notes free of employee names and sensitive information. This round sent only synthetic test observations, not existing real manager records. A future notes round must review privacy warnings/minimization before expanding what is sent.

## Compatibility and implementation files

- `backend/iq12/ai/service.py`: exact candidate prompt, opt-in profile, contract/context, scoped guards and version selection. The current/default prompt still matches the measured baseline exactly under the same policy.
- `backend/iq12/ai/quality.py`: candidate purposes, scoped causal/presentation checks and informational metrics. Existing guard behavior is retained for current mode, Score Analysis and reports.
- `backend/iq12/ai/details_current.txt` and `details_current_purposes.json`: preserved current prompt data, not predefined AI answers or a duplicate application. They allow one service to evaluate the candidate without adopting it.
- `backend/iq12/data.py`: canonical benchmark label metadata only.
- `backend/iq12/main.py`: pass that label to Detection Details generation.
- `tests/test_definitive_details.py`, `tests/fixtures/definitive_notes_compatibility.json`, and focused existing quality-test adjustments: scope, positive/negative guards, exact compatibility, opt-in cache/snapshot behavior and no automatic repair.
- `analysis/ai_quality_validation/definitive_phase1/`: separate round ledger, runner extension, raw provider outputs, request contexts, offline audit/comparison scripts and blind review. The exhausted earlier ledger and historical provider outputs were not overwritten. This analysis directory is locally retained evidence and is excluded from version control by the existing rules.
- This report and the documentation index link.

The earlier Details generation path stamped notes-aware snapshots/cache entries with the Notes version. The candidate corrects that distinction without rewriting historical records. Score Analysis historically used a v17 cache tag despite a v16 prompt; `SCORE_ANALYSIS_CACHE_VERSION` preserves that tag so the unchanged Notes cache is not invalidated.

## Validation and preservation

- **326 Python tests passed** in the final complete suite, including statistical, data, progress/history, deployment-contract, chat, reports and new Phase 1 checks. No frontend code or schema was changed, so no new visual/browser acceptance is claimed.
- Exact Notes/Shared/Chat prompt equivalence and all five Score Analysis contexts/cache keys checked under both profiles with the same V2 policy.
- Candidate profile tested with offline provider fixtures for a successful response, cache reuse, first-person rejection without retry, old-cache preservation and unchanged immutable snapshots. Fixtures are tests, not application fallback answers.
- Independent offline replay checked all 12 candidate request contexts against the finalized opt-in implementation without further API calls.
- Preservation checks: **96 CSV/index files unchanged**, and read-only logical table digests for **both existing SQLite databases unchanged** from the early baseline preservation snapshot through final validation. No rows or credentials were exported by those checks. All generation tests used separate temporary databases.
- No statistical formulas, qualification/deduplication/progress rules, survey responses, RAG resources, SDK model/reasoning limits, frontend waiting, Codex configuration, GitHub or Render configuration were changed.

## Review evidence and next decision

Start with [the blind human review packet](../analysis/ai_quality_validation/definitive_phase1/BLIND_REVIEW.md). Four real pairs are available. Reviewers should record preferences and reasons before consulting the separate `BLIND_REVIEW_KEY.json`; no human scores have been entered.

Other local evidence:

- [Round summary and metrics](../analysis/ai_quality_validation/definitive_phase1/summary.json)
- [Per-case results](../analysis/ai_quality_validation/definitive_phase1/case-results.csv)
- [Budget, timings, tokens and provider statuses](../analysis/ai_quality_validation/definitive_phase1/ledger.json)
- [Exact post-isolation replay](../analysis/ai_quality_validation/definitive_phase1/post-isolation-replay.json)
- [Preservation comparison](../analysis/ai_quality_validation/definitive_phase1/preservation-check.json)
- [81-sample audit](../analysis/ai_quality_validation/definitive_phase1/prior-causal-audit.json)
- [Complete-output audit](../analysis/ai_quality_validation/definitive_phase1/prior-complete-output-audit.json)

**Stop here.** The new version does not satisfy the adoption rule. Review the outputs and authorize a specific next round before changing the prompt again, adding one-repair behavior, waiting for busy requests, modifying RAG, comparing reasoning effort or changing note regeneration. A new live comparison would need a new explicitly bounded approval; the 24 approved Responses attempts are consumed. No deployment is recommended from this round.
