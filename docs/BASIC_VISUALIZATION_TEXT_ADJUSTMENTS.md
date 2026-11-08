# Basic visualization and text adjustments

Implemented November 5, 2026, against the attached “Basic Visualization and Text Adjustments” request. No statistical thresholds, qualification rules, dataset files, detection identities, completion rules, existing AI prompts, or RAG indexes/documents were changed. The initial implementation used offline validation. Subsequently approved live GWU validation is recorded in [the live verification report](BASIC_VISUALIZATION_LIVE_VERIFICATION.md). No Git operations or deployments were performed.

## Interface changes

- Home replaces the people/orbit illustration with subtle two-node and three-node graphics and “X Detections Found” counters. The existing Engagement Progress callout remains functional.
- Home welcome text and the application slogan use the requested wording. The sidebar Coverage Report control is removed; its backend coverage API and statistical evidence remain available.
- The selected question badge uses the existing hierarchy palette, including Q00. Selector ring classifications and progress completion indicators remain unchanged.
- Step 1 displays retained relationship counts, including zero, rather than raw qualifying-finding counts. Score Difference stays available in the initial comparison view and retains its details and notes.
- Network labels and relationship-history team/benchmark correlations display two decimal places. Statistical evidence retains its existing precision; calculations use the original numbers.
- The Score Analysis Healthcare Percentile **column** uses rounded whole-number ordinals, including correct st/nd/rd/th suffixes. Other percentile displays and stored/calculated percentiles are unchanged.
- Engagement-level icons use Lucide UsersRound, UserRound and UserRoundX with existing category colors and consistent sizing.
- Both requested input placeholders are updated. The first remains the existing Conversation Notes input, with unchanged saving/context behavior. Its privacy reminder is now separate visible helper text.
- The Score Difference gray related-progress box is removed. Detection Details, Saved Notes, Conversation Notes, independent relationship completion, and existing Next Pattern navigation remain intact.

## How retained detections are counted

`displayedRelationships()` in `frontend/src/presentation.ts` filters the existing analysis inventory to `displayed === true`, excludes Score Difference, accepts two- and three-question relationships, and deduplicates by the stable finding ID.

Home separates these retained relationships by question count. Individual team/year results come from Home’s existing analysis requests. All Teams combines those existing individual-team inventories, without calculating a pooled analysis or introducing new suppression rules. Each finding is counted once across question views.

Step 1 counts the same retained relationship set containing each question. This presentation count is separate from `progress.questions`: its done/total values, status records, and completion semantics are unchanged.

## Shared Tip of the Day

The authenticated `POST /api/daily-tip` endpoint lazily generates and returns one application-wide daily tip. No team, year, question, manager notes or detection enters its generation context.

- **Calendar:** America/New_York, using timezone-aware local dates and midnight boundaries, including daylight-saving changes. This is an application-level technical default consistent with the project's location; browser timezone/filter changes cannot change the daily cache key.
- **AI/RAG:** The existing Retriever uses the existing reference index and GWU embedding integration. A dedicated short-tip prompt calls the existing gw-sb-05 client with gpt-5-mini. Live quality review refined this prompt to preserve collective versus individual research scope and avoid unsupported numeric targets (`daily-tip-2`). It requests one practical, research-supported tip and exact supporting passage IDs. It rejects empty/incomplete output, unknown source IDs, visible citation brackets, links or passage IDs. Existing explanation/chat/suggestion prompts are untouched.
- **Provenance:** The SQLite payload keeps selected passages with document titles/pages, source IDs, text, corpus fingerprint, model/resource, prompt version and generation timestamp. The public response contains only the tip and safe status/date/retry information; there are no source links beneath the tip.
- **Persistence:** A new additive `daily_tips` table, keyed only by date, stores ready, generating or failed states. Existing tables and historical rows are not migrated or rewritten. Reopening the same database reuses a successful daily tip.
- **Concurrency:** A short `BEGIN IMMEDIATE` transaction claims generation before any network call. Other workers return the in-progress state. Owner tokens prevent a stale worker from overwriting a newer attempt. A ready tip cannot be regenerated through the retry option.
- **Failures:** Safe errors are persisted, with no provider bodies, headers or secrets. Failures are never automatically retried. An explicit Try Again action is allowed after a 60-second cooldown; shared database claims prevent simultaneous retries. An interrupted generation can be explicitly recovered after five minutes.
- **Frontend:** One application-level hook requests the tip independently of navigation and filters. Desktop displays it in the sidebar; compact screens display the same state above the page heading. A subtle loading state does not block other workflows. Polling only checks an in-progress generation; it does not retry failed generation. The next request at the server-provided midnight starts the next day's tip.

## Validation

Offline backend tests cover persistent reuse, two-manager reuse, concurrent service claims, next-day generation, New York midnight/DST, safe failures, explicit/cooldown retries, interrupted-worker recovery, structured GWU request construction, source/format validation, internal provenance, authentication, and preservation of every pre-existing table row during the additive upgrade.

Browser tests cover actual retained-analysis counts for individual teams, different years and All Teams; exclusion of hidden/duplicate/Score Difference findings; all Q00–Q12 selector counts; hierarchy colors; two-decimal network labels; whole-number percentile ordinals; requested icons/text/placeholders; privacy text; tip reuse across navigation/filters; loading, failure and explicit retry; calendar rollover; note saves, snapshot restoration, independent progress, chat keyboard behavior, and responsive layouts at 100% zoom from 320px to 1920px.

Commands:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest -p no:cacheprovider -o addopts='' tests -q
npm --prefix frontend run build
# Separate terminal: temporary SQLite and live Azure disabled
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B scripts/serve_test_app.py --port 8079
IQ12_E2E_BASE_URL=http://127.0.0.1:8079 npm --prefix frontend run test:e2e
```

Final results: **150 backend tests passed** (14.57 seconds); **34 browser tests passed, 1 skipped** (43.0 seconds); **TypeScript/Vite production build passed**. The skipped browser test requires previously saved real AI output, which is deliberately absent from the disposable database. No live response was generated to satisfy it. Desktop and mobile Home screenshots were also visually inspected.

## Files changed

| Area | Files |
| --- | --- |
| Daily tip/backend | `backend/iq12/ai/daily_tip.py` (new), `backend/iq12/main.py`, `backend/iq12/storage.py` |
| Interface and presentation | `frontend/src/DailyTip.tsx` (new), `frontend/src/main.tsx`, `frontend/src/presentation.ts`, `frontend/src/components.tsx`, `frontend/src/CompletionPanels.tsx`, `frontend/src/style.css` |
| Backend tests | `tests/test_daily_tip.py` (new) |
| Browser tests/fixtures | `frontend/e2e/basic-adjustments.spec.ts` (new), `frontend/e2e/ai-fixture.ts`, `frontend/e2e/completion.spec.ts`, `frontend/e2e/presentation.spec.ts`, `frontend/e2e/v2-progress.spec.ts` |
| Isolated test server | `scripts/serve_test_app.py` |
| Report | `docs/BASIC_VISUALIZATION_TEXT_ADJUSTMENTS.md` (new) |

The frontend build and browser tests also regenerate ignored build, test-result and screenshot artifacts.

## Remaining verification and limitations

- **Live validation passed after approval.** A real 36-word GWU/RAG tip was generated and matched to supporting original PDF passages. Four unmocked local acceptance cases verified counts, typography/text/icons, shared cache, retry, real next-day generation with controlled clocks, Saved Notes and progress. The follow-up used 9 successful GWU requests (4 embeddings, 5 Responses); see the detailed requirement-by-requirement matrix in [the live verification report](BASIC_VISUALIZATION_LIVE_VERIFICATION.md).
- **Render Free SQLite remains ephemeral.** The shared daily cache survives app restarts only while the SQLite file survives. If Render discards that file, the previous daily tip and failure state cannot be recovered and another generation may occur that day. This inherits the previously accepted Free-service persistence limitation. The once-per-day/shared-tip guarantee applies to workers sharing the same surviving database; independent databases cannot share it.
- **Normal local startup restored.** The application is running through `./start.sh`; today's accepted tip survived the process restart with an unchanged SQLite payload. Test instrumentation was removed from the running normal service. No deployment was performed.
