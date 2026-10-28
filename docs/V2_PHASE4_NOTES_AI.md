# V2 Phase 4 — Saved Notes, automatic AI and exact history

**Historical checkpoint:** [Phase 5](V2_PHASE5_PRESENTATION.md) subsequently
activates the explicit manager-presentation updates. Statements below about
pending Phase 5 work describe the Phase 4 checkpoint.

Completed locally on October 28, 2026. Phase 5 requires separate approval.

## Authority and scope

Authoritative source: `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx` (actual
filename), §6.5, particularly **Saved Notes in Detection Details**, and §6.6 for
qualitative feedback in chat. The user's confirmed decisions additionally require
cache-first automatic generation on first opening, exact historical output
restoration without a provider request, and conservative legacy preservation.
The previously approved overlap/progress rules remain unchanged.

Phase 4 extends React/FastAPI/SQLite and the existing GWU integration. It does not
change datasets, statistical formulas or qualification, display deduplication,
progress eligibility, RAG sources/retrieval, Azure endpoint/model/API version,
credentials, general visualization precision or deployment. No Phase 5 work.

## Implemented manager workflow

1. Opening an actual detection in Engagement Progress checks local persisted AI
   cache. A valid hit displays immediately; a miss requests real GWU generation
   once. A loading state and safe error/retry controls are visible. Opening Home
   or Score Analysis does not generate unopened detections.
2. Save Notes appends a separately identified record under that team, year and
   stable detection ID. The server assigns its author and aware UTC timestamp.
   The list/count and confirmation update before AI finishes, without reloading.
3. After a successful save, details and exactly three suggested questions refresh
   automatically using **all** Saved Notes in chronological order, plus preserved
   prior detection feedback. Saving notes never marks anything addressed.
4. Saved Notes is expandable and lists newest first. With no notes it says
   **No Saved Notes**. Selecting a note opens a full-text dialog with its timestamp.
5. Successful generation records an immutable snapshot of all three explanation
   sections, all three questions, citations and provider/model metadata. It also
   records ordered note IDs, generation time and policy/prompt/corpus versions.
6. A note's restore icon reads its exact recorded output through an authorized
   GET. No provider request, retrieval, regeneration or context reconstruction
   occurs. Historical view is clearly labeled; current output stays separately
   available. Later notes, completion and chat history are unchanged. Chat still
   uses current context. Returning to current output needs no API request.
7. Refresh always uses every current note and creates a new output version. It
   never duplicates, edits or deletes notes. Failure retains the note and prior
   output, explains the failure, and permits regeneration retry without saving
   the note again. Viewing a historical snapshot does not erase a pending current
   generation error or its retry action.

Generation, note saving, and completion are separate operations. A covered Score
Difference supports its own notes/details/history while still having no completion
control. All question views of the same relationship share its notes and snapshots;
other overlapping relationships never inherit them.

## Persistence, preservation and security

- Additive tables: `saved_notes_v2` and `ai_snapshots_v2`. No schema replacement,
  statistical-data migration, historical reassignment or deletion is performed.
- Before first schema addition to an existing database, create a private SQLite
  backup and verify SQLite integrity, a complete in-memory SQL-state comparison
  of every table, and the existing legacy-history comparison. This covers all
  Phase 3 progress, feedback/events, chat, citations, sessions and access grants.
  Verification failure stops the upgrade. Backup directory 0700, files 0600.
- Legacy shared feedback/completion stays in the labeled read-only legacy view.
  Exact Phase 3 detection feedback also remains separately labeled read-only;
  it can inform AI context but is never copied into fabricated Saved Notes.
  Existing v2 completion stays unchanged; Phase 4 does not reset progress.
- Saving a note uses a client UUID with server-side idempotency and a serialized
  SQLite write transaction. Retrying an interrupted save with identical ID/text/
  scope/author returns the same note. Reusing an ID for different content is
  rejected. There are no note-edit/delete endpoints.
- Cache and snapshot commit together after successful validation. Snapshot payload
  rows are inserted only, never overwritten by refresh. Existing generation cache
  and conversation tables remain intact.
- Caches include complete analytical facts, feedback/note text, ordered note IDs,
  model, corpus fingerprint, statistical policy and prompt version. Detection
  snapshots use workflow prompt version `4-saved-notes`; the actual existing GWU
  model, request parameters and safety instructions are preserved. Existing Score
  Analysis generation retains its compatible cache path and team/year feedback
  context, now including newly appended Saved Notes alongside prior feedback.
  Its existing 8,000-character context cap is unchanged; detection-level Refresh
  includes every associated Saved Note without that truncation.
- A compatible pre-notes v2 cache may be shown as **previous output** while the
  current version is generated or when generation fails. It does not become a
  fabricated snapshot or a claim that current Saved Notes were used. Old v1 caches
  without the v2 qualification-policy key are not treated as current v2 output.
- New snapshot/notes routes enforce existing profile/team access and team/year/
  finding identity. Snapshot IDs from another scope return 404; unauthorized
  teams are rejected. Hidden findings cannot accept new notes/generation.
- Feedback/notes remain untrusted context under the existing system instructions.
  Credential-like input protection and public-safe provider errors remain active.
  No frontend credential, credential logging, or new browser storage of secrets.
- Frontend state and pending operations are keyed by canonical detection identity.
  In-flight guards deduplicate overlapping opens/saves/generations within the
  view, and late responses cannot replace another team's/year's/detection's view.
  The backend retains its single-provider-request lock and no automatic retries.

## Implementation choices within the approved scope

| Choice | Reason and limits |
| --- | --- |
| Keep SQLite and add repository methods | Existing storage already persists locally; no new framework or database is needed. Render Free's existing ephemeral-storage limitation remains. |
| Keep legacy records separate | Prevents inventing authors, dates or per-detection ownership for previously shared feedback. |
| The first successful snapshot whose note context ends at a note is its restore target | Preserves the first recorded output at that note boundary. Later Refresh snapshots remain immutable and do not rewrite that target. |
| If no successful snapshot exists for a note, disable its restore icon and explain why | Failed or superseded generations cannot honestly establish exact historical output. A later successful retry using that same complete prefix supplies a snapshot; it is not backdated. |
| Restore is a temporary, clearly labeled view | It changes displayed details/questions, not the current cache, note context, completion or conversation. Reopening reads the current valid cache. |
| Note persistence and generation use separate requests | The note can be confirmed immediately and survives provider failure; Retry cannot accidentally append it again. |
| Preserve every note in AI context without silent truncation | Meets the all-notes requirement. If an unusually long history exceeds provider limits, the request fails safely; no note/output is deleted. Summarization/retention changes would need separate review. |
| Use deterministic fixtures only in tests | The application still calls the real existing GWU client on an uncached generation. No mock/hardcoded response fallback was introduced into production code. |

If another manager adds a note during generation, that output keeps the precise
prefix actually used. The UI flags when current notes are not reflected and
allows Refresh; it does not silently claim a newer note was used or auto-retry
with another paid request.

## Validation

- Backend: the 101-test regression suite passed. After adding compatible
  previous-cache and Score Analysis feedback preservation checks, all 16 affected
  notes/API tests passed, including those two additions: **103 distinct backend tests passed** across
  these focused runs. No real credential/Keychain or Azure access was needed.
- Checks cover durable append-only saves, idempotent retries, validation, author/
  timestamp assignment, notes independent of progress, complete current context,
  cache hits, refresh versions, failure preservation, retry without a new note,
  exact restore with both provider and retriever disabled, scoped access, legacy
  feedback separation and the private full-state Phase 3-to-4 backup.
- TypeScript checking and the Vite production build passed.
- Chrome/Playwright final rerun: **17 passed, 1 skipped**. The skipped check
  requires real previously generated output, absent in the disposable database.
  The run includes immediate save confirmation before a delayed generation,
  chronological/newest-first note presentation, full-text dialog, reload/cache
  reuse without generation, failed regeneration with retained content, exact
  historical restore without any POST, return/retry without a duplicate note,
  Refresh with all notes, late-team-response isolation, shared completion,
  chat keyboard/history/citations and layout widths from 320 to 1920 pixels.
  One earlier browser failure exposed the retry error being cleared on restore;
  that defect was corrected and the complete browser suite passed on rerun.
- Browser tests use an explicitly identified disposable backend and explicit AI
  fixtures. Real provider access is disabled independently of those fixtures.
  The existing real-persisted-output browser check is skipped if no real saved
  output exists; tests do not call Azure to populate it.
- All 60 protected dataset/requirement/RAG/index/live-SQLite files match their
  Phase 4 baseline fingerprints. All 55 complete statistical, presentation and
  progress-analysis fingerprints match. Counts remain 1,517 qualifying findings,
  1,448 displayed detections and 1,126 distinct progress items. No data regeneration/reproduction tests,
  Git operations, live GWU requests or deployment are performed.

## Files changed

Backend: `backend/iq12/storage.py`, `schemas.py`, `main.py`, `contracts.py`,
`ai/service.py`.

Frontend: `frontend/src/useDetectionAI.ts` (new), `main.tsx`, `types.ts`, `style.css`.

Tests: `tests/test_v2_notes.py` (new), `tests/test_api.py`,
`frontend/e2e/v2-notes.spec.ts` (new), `frontend/e2e/ai-fixture.ts` (new),
`frontend/e2e/v2-progress.spec.ts`, `workflow.spec.ts`, `chat.spec.ts`,
`layout.spec.ts`. Existing navigation/layout checks now use explicit valid-cache
fixtures so their no-generation assertions remain meaningful with automatic AI.

Documentation: this report, `README.md`, `docs/ARCHITECTURE.md`,
`docs/ASSUMPTIONS.md`, `docs/V2_PHASE1_CONTRACTS.md`, `docs/V2_PHASE3_PROGRESS.md`.
Build/browser checks also update ignored build and test artifacts.

## Local review and remaining boundaries

Stop the old local server normally, run `./start.sh` from the project root and
refresh the browser. First database access creates/verifies the private backup
before adding notes/snapshot tables. Do not run old/new server versions against
the same database concurrently. The live user database was not upgraded during
these tests; upgrades were exercised only on temporary fixtures.

Review a detection's automatic generation/cache reuse; save a note and wait for
its automatic update; expand Saved Notes and view its full text; restore its AI
snapshot; return to current output and Refresh. Ordinary live generation uses
the already-configured GWU resource and consumes its normal API allowance.

Live GWU generation for this new workflow was not exercised in testing; provider
wiring and handling were tested with SDK fixtures. Historical output that was
never captured cannot be reconstructed exactly. Existing Render Free SQLite
persistence limitations and the prototype's existing access model are unchanged.
Phase 5 and hosted/GitHub/Render changes are not authorized by this phase.
