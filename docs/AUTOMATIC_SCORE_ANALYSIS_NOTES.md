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
