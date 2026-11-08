# Automatic IQ12 Notes in Score Analysis

## Requested behavior

Entering Score Analysis now automatically loads IQ12 Notes for all five displayed
categories: Overall Satisfaction, Basic Needs, Individual Contribution, Teamwork
and Growth. No Generate notes click is required. Generation still uses the real
existing GWU/RAG implementation; no predefined production notes were added.

## Implementation

`frontend/src/useScoreNotes.ts` queues the five category requests after scores
for the selected team/year are loaded. Requests are serialized because the
existing AI service allows one generation at a time. Each category displays its
own loading, output and error state; an error does not stop the other categories.

Every automatic request uses `refresh: false`. The unchanged backend computes its
evidence-, feedback-, corpus- and prompt-aware cache key and reads its existing
SQLite generation cache before constructing a GWU client. Re-entering the page
rechecks that cache so intervening Saved Notes changes are not ignored. On a cache
miss the real existing service generates notes. On a hit it makes no generation
request. Refresh notes explicitly sends `refresh: true`; Retry notes after a
failed first load sends `false` and can use a valid cache.

Display state is keyed by manager profile, team, year and category. Changing
filters/page cancels queued requests; an already-running response remains under
its original key and cannot populate another selected scope. No provider request
is automatically retried after failure within a visit. Previously displayed notes
remain readable after a failed refresh. Existing Show more/Show less, citations,
statistical evidence and manual Team Performance note generation are preserved.
The separate Team Performance action shares the queue rather than racing the
category requests.

## Files

- `frontend/src/useScoreNotes.ts` (new): category queue, scope isolation and states.
- `frontend/src/main.tsx`: enable the hook only on Score Analysis with matching
  loaded scores; wire the existing cards and Team Performance action.
- `frontend/e2e/automatic-score-notes.spec.ts` (new): entry, revisit/cache flags,
  sequential loading, explicit refresh/retry, filter changes and late responses.
- Existing browser fixtures and presentation/accessibility/completion/layout/Team Performance checks:
  expect automatic notes instead of clicking Generate, with offline responses.
- `tests/test_ai_quality.py`: all five category API contracts additionally verify
  cached repeat reads cause no extra provider generation and explicit refresh does.

## Verification

Validation uses the disposable test server, temporary SQLite and explicitly
labelled provider fixtures. No live GWU request, normal database write, statistical
change, dataset change, Git operation or deployment is part of this update.
Final results: TypeScript/Vite build passed; 81 focused backend tests passed;
full Chrome regression passed 61 tests, with 1 optional persisted-real-output
fixture test skipped. The captured real report replay passed separately within
that suite; it is not a new live generation. Initial obsolete navigation tests
were updated to allow the newly required, intercepted Score Analysis requests;
all layout, Team Performance, notes, progress, chat and report checks then passed.
The normal local service was checked by GET only and serves the updated frontend. The existing
real GWU connection/RAG generation code is unchanged; no new live acceptance is
claimed. The first visit for an uncached scope can take longer because five
requests are processed sequentially, and existing GWU availability/rate limits
still apply. Errors stay visible with manual retry.

The README links this behavior. No commit, push or Render deployment was performed.


## Render fix: shared AI request contention

Render's reported screenshot showed one completed category and other categories
with “Another AI request is in progress.” Its public health endpoint confirmed
`validated-v2` at release `e05148122f7583971f29f249606800db3574dee3`.

The existing frontend queue serialized category requests only within that
component. The cached `AIService` shares a nonblocking lock across generation and
chat for every browser/session in the process. An outstanding detection request
or another session can hold it. Cache hits return before the lock; uncached
categories were rejected immediately, allowing all remaining category requests
to fail in quick succession. This admission behavior is confirmed in code and a
controlled HTTP regression. The screenshot alone cannot establish which request
held the slot, or whether the completed category was cached. Different cache
contents/concurrent activity are plausible reasons it was not seen on the Mac.

### Correction

- A dedicated `AIBusy` admission exception returns HTTP 409, `code: ai_busy` and
  Retry-After 2. It is raised only before a provider request starts. Existing
  provider/authentication/validation/rate-limit failures retain their original
  failure handling and are not automatically repeated.
- The shared API helper preserves safe status/code/delay metadata. Score Notes
  waits with a visible “Waiting for another AI request to finish…” status only
  for that exact admission response, then reattempts admission serially.
- Waiting is bounded to two minutes per category. Expiry gives a manual retry
  rather than an infinite loop. Leaving the page/changing filters cancels queued
  or waiting work; already-running output remains under its original scope.
- Existing cache rechecks coalesce requests when another generation has already
  produced the same output. Previous notes survive failures; no SDK retry policy,
  AI prompt, RAG source, successful output schema, statistical method or database
  schema/history was changed.

Files: `backend/iq12/ai/client.py`, `backend/iq12/ai/service.py`,
`backend/iq12/main.py`, `frontend/src/api.ts`, `frontend/src/useScoreNotes.ts`,
`frontend/src/CompletionPanels.tsx`, `tests/test_ai_admission.py`, and the existing
`frontend/e2e/automatic-score-notes.spec.ts`.

### Verification boundary

Two focused backend tests reproduce a held global slot, verify cached reads,
prove no provider generation occurs on rejected admission, then confirm one
successful generation after release. They distinguish real provider failure from
admission and cover Chat admission. Three new browser cases verify visible
waiting and automatic completion, cancellation on team change and bounded
waiting, in addition to the three existing automatic-notes regressions. All use
explicit offline fixtures/disposable state; no live GWU calls or production
records are used. The previous offline UI fixtures did not reproduce contention
with the backend's shared lock, explaining why the original tests missed this.

The user approved publishing this correction while retaining the approved V2
configuration. The release requires another manual deploy on the existing Render
service. No hosted post-fix success is claimed before deployment and verification.


Final contention-fix checks: **281 Python tests passed; 68 Chrome tests passed,
1 optional persisted-output fixture skipped; TypeScript/Vite build passed**.
All six automatic-notes browser cases passed, including the three contention
regressions. Credential-pattern scan of the nine changed files found no matches.
Those tests involved no production post-fix execution or new GWU call. The
subsequent approved GitHub publication does not itself complete the manual Render
deployment; the handoff supplies the actual pushed commit.
