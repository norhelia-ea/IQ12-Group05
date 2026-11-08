# Suggested Questions: keyword-classification false rejection

## Scope — November 8, 2026

Local correction following a hosted screenshot for Nursing, 2026, Q01/Q04. The screenshot's exact error is emitted by `validate_question_diversity` in `backend/iq12/ai/quality.py`. The rejected provider text is unavailable, so this review cannot establish whether those particular questions were genuinely repetitive. No live provider request or hosted log inspection was performed.

## Cause and correction

Previously, three recognized keyword-based purpose labels had to be different. Words such as “would” can label experience, unusual-case and practical-priority requests alike. The code therefore treated a coarse lexical classification as conclusive evidence of semantic failure, rejecting the entire combined Details/Questions output.

Removed only that categorical veto. The detection-specific three-purpose prompt plan, exactly-three schema, duplicate/paraphrase checks, employee-facing/noncausal framing, citation checks and evidence-language validation remain in place. No generated questions are substituted or rewritten. No extra provider request or automatic retry is introduced.

Details and Questions still use one validated response and one immutable snapshot. This patch deliberately does not persist a partial snapshot or display unvalidated suggestions. Genuine failures still preserve the previous accepted output. Separating the two generation lifecycles would require a broader contract/frontend change and is not implemented here.

## Offline verification

- 100 tests passed across `test_ai_quality.py`, `test_ai.py`, `test_v2_notes.py`, `test_chat.py` and `test_ai_admission.py`.
- 40 additional tests passed across `test_statistics.py`, `test_v2_progress.py` and `test_v2_preservation.py`.
- New regression examples reproduce three distinct requests receiving the same keyword label and verify they no longer cause rejection.
- An endpoint regression verifies successful Details/Questions persistence, cache reuse without a second provider call, explicit duplicate rejection, no automatic retry and exact preservation of the previous snapshot after a failed refresh. Provider fixtures are offline test doubles, not application fallbacks.

No frontend/schema, statistical policy, survey data, real SQLite records, RAG resources or credentials were changed. Existing caches and historical snapshots are not invalidated or rewritten.

## Limitations and rollout

Lexical similarity is a bounded check, not a general semantic evaluator. The prompt still requires three distinct informational purposes; actual generation quality cannot be guaranteed solely by these offline tests. No new live GWU validation was authorized or performed for this correction.

The fix is local only. GitHub and Render have not been updated by this task. Hosted users will continue running the previous validator until the approved code is committed/pushed and the existing service is redeployed. Render Free SQLite retention is not guaranteed across redeployment; this patch adds no database migration or reset.
