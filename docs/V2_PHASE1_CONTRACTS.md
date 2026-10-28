# IQ12 v2 — Phase 1 contracts and preservation rules

**Subsequent update:** [Phase 2](V2_PHASE2_STATISTICS.md) activates the approved
statistical policy, and [Phase 3](V2_PHASE3_PROGRESS.md) activates display/progress
and additive legacy-preservation safeguards. The Phase 1 status and execution
results below are a historical record. [Phase 4](V2_PHASE4_NOTES_AI.md) subsequently
activates notes, automatic AI generation and historical snapshots.

Status: Phase 1 foundation only. The existing statistical policy, display logic,
API payloads, notes UI and completion behavior remain active. Phase 2 and later
work require separate user approval. Approval of a requirement is not evidence
that its implementation is complete.

## Authority and approved decisions

Primary source: `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx` (actual filename).
Use v1 only for comparison. The user's subsequent confirmed decisions resolve
the overlap, progress and Score Difference ambiguities in v2 §§4.7–4.8 and §6.3.
The Phase 1 authorization permits contracts, preservation safeguards and tests,
not activation of new detection criteria or the later manager workflow.

## Statistical policy for Phase 2

- Fixed two-sided alpha .05 for Welch and independent Fisher comparisons.
- Connected pairs/trios require the correct benchmark-relative direction,
  every included item's Welch p-value <= .05, and every team edge strictly > .75.
- No Fisher qualification gate for Connected findings; no automatic relaxation.
- Keep full calculation/storage precision. General visualizations use one decimal
  in the later UI phase; statistical inference retains appropriate technical precision.
- Report the actual team/year/question/type distribution, including zero counts.
  Separate raw qualifying findings, displayed findings and progress items. No
  minimum target, calibration, regenerated data or planted findings is authorized.
- Stale adaptive references elsewhere in v2 do not override its explicit policy.

`V2QualificationPolicy` declares this future contract. It is not wired into
`analytics.py` qualification. Existing v1 statistical tests remain valid for the
active code until the approved Phase 2 upgrade replaces that behavior.

## Stable finding identity

Canonical format remains:
`<team_id>:<survey_year>:<detection_type>:<sorted Q00-Q12 question IDs>`.
The new shared builder preserves every existing production finding ID. It rejects
duplicate/unknown questions and invalid pattern sizes. Scope, type and question
combination distinguish findings; current navigation question does not.

Do not add policy version, notes, completion status or model output to identity.
Store policy/prompt/corpus versions alongside AI snapshots instead. Identity
stability does not authorize transfer of legacy issue completion to a differently
grouped v2 finding. A retired finding's historical information remains retained.

## Confirmed overlap and progress rules

| Situation | Future display | Future progress |
| --- | --- | --- |
| Connected pair contained in a displayed same-type Connected trio | Hide pair; retain its statistical record | No separate pair item and no writable parent completion |
| Pair contained in several displayed same-type trios | Hide pair; retain links to all representatives | No first-ID parent; each displayed trio completes independently |
| Two trios share two questions but have different third questions | Display both | Independent items/statuses |
| Connected Q01-Q04-Q06 and Unique Q01-Q09 | Display both; one shared question is not duplication | Independent items/statuses |
| Connected and Unique qualify for the same pair | Display Connected only | Hidden Unique creates no extra item |
| Connected pair is itself suppressed inside a displayed trio | Do not resurrect that pair as Unique | Neither hidden representation creates an extra item |
| Same displayed relationship accessed through different questions | Same finding ID and saved content; show shared addressed state | One item globally; completing it in one view marks its other views done |

All qualifying records and evidence remain internally. Do not join overlapping
trios into a large graph or infer identical managerial issues merely from shared
questions. A primary/visible relationship owns its own progress ID. Suppressed
findings have no progress ID; their representative links are provenance, not
status/notes inheritance. The contract validates supplied metadata; the actual
selection/deduplication resolver is deferred to the separately approved phase.

## Confirmed Score Difference rule

A qualifying score remains in its initial score-comparison view with evidence,
Detection Details, suggestions and detection-specific Saved Notes.

- If its question belongs to **any displayed relationship**, Connected or Unique,
  it has no independent progress item and no independent addressed control.
- Otherwise it is an independent item with its own completion control.
- Do not select one arbitrary relationship parent or derive score completion
  from any/all related relationships. Relationship statuses remain independent.
- Saving score notes, refreshing AI or interacting with the score view never
  completes a relationship. Hidden relationships alone do not suppress score progress.

This clarifies §6.3's "available completion control": availability is conditional.
`DetectionPresentationContract` has no writable progress-parent field. Its progress
ID/eligibility are derived, and a covered score remains visible with a null ID.

## Legacy data preservation

Current feedback is issue-level and may be shared across several findings. Do not
copy that feedback into multiple detection notes, infer an author/date, overwrite
it with a new note, or silently reassign its completion to a new parent.

Preserve `issue_status`, every `status_history` row, generation payloads, chat
messages and citation records. Retired IDs and history without a current status
row remain historical records. Do not discard them because a new inventory omits
them. Existing caches are not historical AI snapshots and must not be represented
as such without evidence of their original context.

`read_legacy_history(path)` captures these tables using a read-only, consistent
SQLite transaction. It preserves raw values, including stored payload strings,
IDs, timestamps and actors. It does not include sessions/access tokens, create
databases, write files, migrate data or map old issues to new findings. This is an
in-memory verification primitive, **not** a durable backup or a migration itself.

No live application database has been opened for migration in Phase 1. Before a
future migration: capture/verify a durable backup; preserve old tables/records;
label legacy shared feedback as legacy; compare complete pre/post history; and
explicitly review changed progress semantics. Matching text IDs alone is not
proof of equivalent progress meaning. Do not transfer completion by question overlap.

## Future notes and AI contracts

New notes are append-only, separately identified and linked to team/year/finding,
with an actor and timezone-aware timestamp. Notes never change qualification or
completion. `SavedNoteContract` deliberately has no completion field.

An immutable AI snapshot retains exact output JSON (including citation metadata),
its ordered note IDs and policy/prompt/corpus versions. Restoration reads that
snapshot without a provider request, does not delete later notes or change
completion, and shows a historical view. New Refresh uses all current notes.
These models are contracts only; no new persistence tables, routes, snapshots or
note records are created in Phase 1.

Later automatic generation: read a valid cache first; generate on first opening a
cache miss; reuse valid output afterward. Saving a note first preserves the note,
then regenerates details and exactly three suggestions. If AI fails, retain the
note and previous output and allow regeneration retry without saving again.
Version cache inputs appropriately and guard scope changes/concurrent requests.

## Phase boundaries and verification

Phase 1 changes only the identity builder integration, additive backend/frontend
contracts, read-only legacy capture, focused tests and this documentation.
It does not enable fixed-alpha qualification, change correlation thresholds,
deduplicate the UI, migrate saved state, call Azure, rebuild RAG, regenerate data,
install dependencies, perform Git operations or deploy.

The current data hierarchy value `Individual` versus v2's `Individual Contribution`
is a future controlled metadata reconciliation, not permission to regenerate
survey responses. Earlier v1 audit documents describe the active v1 implementation;
their completion labels do not establish v2 completion or authorize future work.

Verification for this phase uses temporary test databases, provider-isolated tests,
TypeScript checking without emission, and pre/post fingerprints for all 55 active
analyses plus datasets, RAG resources/indexes, source requirements and live SQLite
files. Do not run generation/reproduction tests or live AI scripts as part of this phase.

### Phase 1 execution results

- 63 focused tests passed: `test_v2_contracts.py`, `test_v2_preservation.py`,
  `test_statistics.py`, `test_api.py`, `test_ai.py`, and `test_chat.py`.
  Executed with `PYTHONDONTWRITEBYTECODE=1`, Python `-B` and pytest's cache
  provider disabled. SQLite fixtures used temporary databases, not live state.
- TypeScript validation passed with `tsc -p frontend/tsconfig.json --noEmit
  --incremental false`; no frontend build or generated files were produced.
- All 55 complete active-analysis fingerprints matched their pre-change values,
  including finding IDs, selected alpha, evidence, issue mapping and coverage.
- Existing dataset files, RAG sources/indexes, Goal Prompt/supporting resources,
  and live SQLite files matched their pre-change fingerprints.
- No live AI, generation/reproduction tests, browser interactions, database
  migration, Git operations or deployment were performed. New notes/snapshot
  storage and UI behaviors remain future work, not completed features.
