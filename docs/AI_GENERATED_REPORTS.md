# AI-generated Engagement Progress reports

> **Report redesign (November 18, 2026):** Individual-team reports now use a fixed analyst structure, Word download, and revised print layout. The content-category checkboxes and expandable full draft described in older sections below are historical behavior. See [the redesign validation record](report-redesign/IMPLEMENTATION_VALIDATION.md) for implementation evidence and outstanding live/page-count acceptance checks. Confirm the currently deployed version separately.

The feature is implemented locally. It reuses IQ12 analytics, the active profile, existing GWU Azure OpenAI authentication, and indexed RAG documents. No dataset, statistical formula, threshold, detection identity, deduplication rule, progress rule, existing note/history record, Git repository or deployment was changed.

## Using it

1. Restart the local backend with the existing `./start.sh` workflow, then open `http://127.0.0.1:8000`.
2. In **Engagement Progress**, choose the team and survey year. The **Report** button is immediately left of those filters.
3. Choose **1–10 requested pages** and an audience (**Myself**, **Senior Leadership**, **Employees I Manage**). The report now uses a fixed content structure; there are no content-category checkboxes.
4. Generate the report. The selected team/year is inherited; no second selector is needed. Opening the dialog does not call GWU.
5. Review the report, then choose **Print / Save PDF** or **Download Word (.docx)**. A Word download reads the already-generated report and does not make a new AI request. Changing the page target for the next generated report requires generation again.

All Teams is now available in Engagement Progress for the existing cross-team manager profile. It activates organization-wide reporting; individual-team detection exploration remains available after selecting a team. Team managers retain their existing team-only access.

**Live verification is qualified:** the first three report attempts returned GWU HTTP 429. A smaller request subsequently generated a real report, but manual review caught a Unique Relationship explanation error. The corrected request produced accurate association explanations, then failed local evidence-list validation. Its unchanged real AI text now passes the corrected processing in an explicitly offline replay. That distinction is preserved in the evidence below; do not label every audience or organization report fully live-validated.

## Requirements and behavior

| Requirement | Implementation / evidence | Status |
|---|---|---|
| Report button beside filters, inherited scope | `frontend/src/main.tsx`, `ReportLauncher`; Chrome verifies position and inherited team/year. | Implemented, browser verified |
| Page/audience/content configuration | `ReportInput` validates pages, audience, unique selected categories; native labelled form controls. | Implemented, backend/browser verified |
| Audience-specific narrative | Dedicated `ai/reports.py` prompt and structured response; employee raw-comment exhibits removed; technical inference remains coordinator-only. | Implemented; live audience coverage remains limited |
| Exactly selected content | Input context projects only selected categories; output category schema/validation enforces each selected category once; standalone absence disclaimers about excluded notes/status are omitted, mixed-topic excluded claims fail. | Implemented, regression verified |
| Missing notes/questions/findings | Code-owned availability state prevents fabricated missing records. Missing sections show an explicit verified availability notice, not a substituted AI insight. | Implemented, regression verified |
| Existing descriptive analytics | `reporting.py` calls existing `score_summary` and detector outputs; renderer owns exact tables/visuals. No analytical recomputation by the model. | Implemented, numerical-source checks verified |
| Connected/Unique explanation | Only currently displayed relationships are inputs. Unique includes team/benchmark association evidence even when detailed statistics are not selected. It is not a score contrast. | Corrected after real-output review; captured corrected output verified |
| Detailed relationships | Key cited relationships show actual item wording and, where authorized/requested, correlations and existing Welch/Fisher/BH evidence. | Implemented, offline verified |
| Existing Suggested Questions | Read exact saved snapshots, or compatible pre-Saved-Notes generation records; date/provenance retained. No automatic per-detection generation to fill gaps. | Implemented, offline verified |
| Notes/feedback/actions | Read existing Saved Notes, preserved feedback and actual completion/note/feedback events. Reports do not infer an action from AI refresh/chat events. | Implemented, scoped/read-only checks verified |
| Historical comparisons | Include only waves through the selected year. First wave explicitly lacks an earlier comparison. | Implemented, verified |
| All Teams structure | Organization performance, question-level changes/coverage, contributing teams, recorded team progress bars and recent activity; no individual team networks. | Backend/browser verified; organization live generation rate-limited |
| Progress accuracy | Existing `progress_payload` supplies actual addressed/total counts. Charts are labelled recorded findings addressed, not engagement improvement percentages. No completion propagation or new progress entries. | Implemented, exact-source/read-only checks verified |
| Visuals and readable report | Score/benchmark meters, history, score tables, actual progress bars, relationship exhibits and chronological activity; existing green/serif design preserved. | Browser/PDF verified |
| Responsive, keyboard and failures | Native modal focus/escape/restore, loading, explicit retries, previous report preserved after failure, stale response ignored after scope changes. | Browser verified at desktop/tablet/mobile |
| Export | Native browser Print / Save PDF; no server-side PDF dependency. Actual PDF output inspected. | Verified with offline fixtures and replayed real GWU output |

## Interpretation choices

These are reporting/presentation choices, not changes to analytical methodology:

- **“Impact” means descriptive priority here.** Largest positive/negative benchmark gaps and observed historical changes are shown. No causal importance model, new significance test or intervention effect was introduced.
- **Recorded progress and survey change are separate.** Addressed counts come from actual stored status. Historical mean changes are separate descriptive evidence. A manager marking a finding addressed never proves measured improvement or resolution.
- **Q00 stays separate.** Overall engagement is the existing pooled Q01–Q12 mean; Q00 satisfaction is included separately in the question table.
- **All Teams uses the existing pooled organization scores.** Relationship counts are summaries of existing individual-team findings, not new organization-wide qualification tests. Per-question totals can overlap across relationships and must not be summed as distinct issues.
- **Action Manager integration means existing records.** The repository has notes, feedback, completion/events and preserved history, rather than a separate structured task-owner/deadline subsystem. Reports use those available records and do not invent tasks, owners or deadlines.
- **Only currently displayed findings supply relationship narratives.** Hidden findings remain internally preserved by the existing application. Historical activity is labelled and is not reassigned to a current detection.
- **Printed page count is a maximum, not an appendix length.** The browser measures complete narrative passages and compact evidence blocks into 178 × 244 mm pages, compatible with A4 and US Letter at 100% scale and the report’s 16 mm margins. Every selected category gets a core block; additional complete passages/exhibits fill available space. All Teams includes recorded team progress bars. The original AI draft and existing detailed exhibits remain expandable on screen and are excluded from this PDF. No text is clipped, hidden inside an overflowing page, or reduced to fit. If the minimum content cannot fit legibly, printing is disabled with an explicit explanation. Fewer pages are used when content is insufficient; there is no filler. Nonstandard paper, user-overridden margins, scale or browser headers can alter native pagination.
- **Key evidence, not a dashboard dump.** AI selects relevant evidence entries. Named pairs/trios are checked against actual displayed findings; unambiguous exact matches receive their actual internal analytical references if the model omitted them. Unknown or ambiguous relationships fail. The page target guides length but never invalidates otherwise supported findings. This does not add research citations or create detections/progress items.
- **Historical generated questions remain historical.** The report does not claim employees were asked a suggestion merely because it was generated. Missing saved suggestions are reported as unavailable.
- **Employee-facing reports suppress raw comment exhibits.** Dated event metadata is retained, but raw feedback text is excluded from employee activity lists and the model is instructed to summarize without identifying details. Managers should review narrative summaries before sharing; automatic complete PII detection is not claimed.
- **Reports are read-only and not stored in SQLite.** The dialog retains its current preview; a bounded in-memory cache reuses unchanged inputs. Notes/status/data/options/corpus changes alter the cache key. Use Save PDF for a durable local copy. No report history table or migration was added.
- **Existing permissions stay in effect.** All Teams is cross-team-manager-only; team managers cannot access another team or the restricted internal inference through reporting. Selecting an intended audience does not grant access.

## Architecture and safeguards

`POST /api/ai/report?team_id=…&year=…` uses the existing session/origin checks and `ensure_team` before building any report context.

`backend/iq12/reporting.py` constructs scoped, selected-category evidence and code-owned exhibits. It reads existing scores, displayed detections, notes, prior suggestion outputs and recorded events. It calls the existing progress function, rather than building a second issue-counting system. Recorded events are newest-first; recent logs and long comments are explicitly limited/excerpted for readable reports, while saved records remain intact.

`backend/iq12/ai/reports.py` uses the existing GWU client and Retriever. It makes one Responses request and at most one query embedding on a cache miss, with the existing no-retry provider configuration. It does not alter the credential, resource, assistant configuration, corpus or index.

The narrative projection removes repeated item definitions and renderer-only inference fields from the model request. Notes and saved questions stay exact, edge values retain their full precision, and full numerical exhibits stay in the response. Compared with the first three captured payloads, request data was approximately **48–57% smaller**. Oversized contexts fail explicitly rather than silently dropping historical records. This reduction may help token quotas, but the exact GWU quota configuration was not available and HTTP 429 must not be attributed solely to payload size.

The model supplies structured headings/paragraphs/bullets, evidence references and optional research references. Exact numerical results are rendered by application code. Free report prose cannot introduce arbitrary digits, scores, p-values or percentages. Source identifiers must be known; model prose is rendered as escaped React text, never unsanitized HTML. Raw machine identifiers are resolved/rejected rather than shown as unexplained markers. Citations retain actual document titles/pages and existing source links.

There is no automatic retry, hardcoded report generator, simulated production provider or alternative AI vendor. Empty-data notices are authoritative interface states, not canned AI analysis. Semantic guards are bounded and do not prove the truth of every possible sentence.

## Validation results

### Automated/local

- **31 focused report tests passed**: schema validation, selected categories/scope, All Teams coverage, exact recorded progress, first-wave history, missing records, read-only generation/cache/failures, scoped notes, employee raw-comment suppression, prior suggestion provenance, access boundaries, cache invalidation, request compaction, correct Unique semantics, supported relationship references and excluded-content handling.
- **Full Python suite: 277 passed.** Final evidence-binding, selected-content and citation-provenance cases are included. Details are recorded in `analysis/report_validation/verification.json`.
- **Full Chrome regression:** **54 passed, 1 skipped**. The skipped existing test requires a separately supplied persisted AI fixture. Older layout/accessibility tests were updated to explicitly select an individual team for a network, since All Teams now correctly remains selected; the cross-team selector now has eleven teams plus All Teams.
- **Report-specific Chrome suite:** **9 passed**, including the real-output replay and PDF export. The fixture responses are explicitly labelled testing-only and are never used as application fallbacks.
- **TypeScript/Vite build passed.** No dependencies were installed.
- **Historical pre-pagination check:** the earlier all-category fixture printed in three pages despite a two-page target (`pdf-checks.json`). This did not adequately verify requested page limits and is superseded by the page-limit regression below. The later user-observed 16-page report exposed the same underlying problem with much larger exhibits.

### Real GWU usage and findings

Each additional test allowance was explicitly approved. Report-only usage:

| Trial | Responses | Embeddings | Result |
|---|---:|---:|---|
| Initial manager / organization leadership / employee reports | 3 | 2 | All three Responses calls returned HTTP 429; no report text returned. No automatic retry. |
| Approved compact Nursing leadership report | 1 | 1 | Real completion and application HTTP 200; identical cached read made zero further requests. Manual review found a wrong Unique score-contrast explanation and an overly long pair list. That trial is not a semantic acceptance pass. |
| Approved post-fix Pharmacy Unique-only report | 1 | 1 | Real completion correctly explained different association strengths versus benchmark. Local validation rejected missing analytical references for two additional named, valid findings. |
| Corrected processing of captured post-fix text | 0 | 0 | Explicit offline replay through the current endpoint returned HTTP 200, bound four exact existing analytical findings and removed absence disclaimers about unselected notes/actions. Not a new live call. |
| **Total actual report-validation requests** | **5** | **4** | **9 requests. Three rate-limit responses, two completed report responses.** |

The post-fix real text explains stronger Q07 associations and a weaker Q01/Q03 association for Pharmacy relative to the benchmark. It explicitly states that Unique qualification is not determined by item score directions. Existing statistics remain authoritative; no data/calculation change was made to obtain these results.

The captured text initially named Q00/Q07, Q07/Q11, Q07/Q12 and Q01/Q03 while supplying only two analytical evidence IDs. The current processing binds the additional exact known pairs; it never fabricates external source support. Unknown pairs and ambiguous relationships still fail. The former page-dependent relationship-count cap was removed after it rejected otherwise valid reports; conciseness remains a generation instruction rather than a validity criterion. Unselected absence disclaimers were omitted rather than claiming that notes/actions do not exist merely because they were excluded.

Live cache reads consumed **zero extra GWU calls**. In every trial/replay, the validation database hash was identical before and after report generation. All state used for live testing was in a disposable acceptance directory, with synthetic feedback/status and previously captured real GWU suggestions; normal application notes/history were not writable test state.

The broader three-audience/organization live acceptance remains **partial** because of rate limits. Current deterministic processing has been verified with real captured output, but a fresh live generation after the last evidence-binding/selected-content refinement was not performed. No further requests are authorized by these completed test allowances.

## Protected data and existing activity

`analysis/report_validation/protected-check.json` compares protected inputs with the previous AI-quality checkpoint. Original/V2/benchmark data, statistical code, RAG assets and GWU configuration match that earlier baseline. The normal V2 SQLite file has later recorded activity than that older checkpoint, so a blanket “all historical database hashes unchanged since the prior task” claim would be incorrect. No rollback, deletion, reassignment or restoration was attempted. Reporting's read-only behavior was verified by exact before/after database hashes on disposable state.

## Files created or modified

Application:

- `backend/iq12/schemas.py` — report option contracts.
- `backend/iq12/reporting.py` (new) — scoped read-only evidence and exhibits.
- `backend/iq12/ai/reports.py` (new) — dedicated real GWU synthesis, RAG, guards, provenance, compaction and bounded cache.
- `backend/iq12/main.py` — authenticated report route and cached report service.
- `frontend/src/Report.tsx` (new) — configuration, preview, code-owned visualizations and Print / Save PDF.
- `frontend/src/main.tsx` — launch button, All Teams option and small organization reporting summary.
- `frontend/src/style.css` — report-scoped responsive and print styles.

Validation/documentation:

- `tests/test_reports.py` (new).
- `frontend/e2e/reports.spec.ts` (new).
- `frontend/e2e/accessibility.spec.ts`, `frontend/e2e/layout.spec.ts` — existing network tests explicitly choose an individual-team scope.
- `scripts/serve_test_app.py` — explicitly disables the new report provider in offline test mode and clears report caches.
- This document and `analysis/report_validation/` safe validation metadata/scripts/captured real test outputs. `captured-gwu-report-preview.pdf` is an actual PDF of the captured real completion processed by the current code; its verification was an offline replay, not a new API generation.

No package/lockfile, SQLite schema, dataset, statistical module, existing AI prompt/service, RAG document, credential configuration, Codex configuration, GitHub repository or Render service was modified for this feature.

## Remaining limitations

1. GWU rate limits can still block generation. The UI reports failure, retains the previous preview and requires an explicit manual retry.
2. Fresh live acceptance for the complete All Teams report and employee audience remains pending; their backend/UI/privacy contracts passed offline checks.
3. Page-limit automation is verified in Chrome for A4 and US Letter at standard settings. Native Safari print-dialog behavior has not been automated or visually verified. Nonstandard printer overrides can affect pagination; the application no longer prints the full evidence appendix by default.
4. AI prose requires manager review. Known semantic errors are guarded, but complete natural-language verification and automatic PII detection are not claimed.
5. There is no independent structured action-plan subsystem or report-history persistence; existing actual records and local PDF export are used.
6. PDF source links use existing protected IQ12 source endpoints; readable source names/pages remain available, but opening the link requires an authorized running application session.

All work is local. The normal backend was not restarted automatically, avoiding untracked AI generations from other open views. No Git operations, push or Render deployment occurred.

## Fix: valid reports rejected at two and six pages

The screenshot message “The report listed too many relationships for its requested length” originated from `bind_named_relationships`, not GWU or the statistical detector. Its cap `min(8, max(4, pages * 4))` was eight for both two and six pages. A second check capped initially cited evidence at `min(5, pages + 1)`. Neither count limit was an application requirement.

Report version `engagement-report-4` removes both page-dependent rejection conditions. Structured output is bounded by the actual evidence available in the selected scope. All unknown/ambiguous findings, category boundaries, numeric-evidence safeguards and source validation remain in effect. No valid findings are silently dropped to satisfy a count cap, and no automatic retry was added.

Four focused regressions exercise two/six pages with twelve actual scoped relationship records, both when fully cited and when exact references must be bound from narrative text. Each returns HTTP 200 without database writes. These are explicitly offline provider fixtures, not new GWU generations. Existing rejection tests still pass. No additional live GWU request was made for this correction.

The same two/six-page cases were also verified in an isolated **validated-v2** process using Nursing 2026 and all five content categories. Both returned HTTP 200 and retained twelve supported relationships; SQLite was unchanged and no live GWU calls were made. Evidence: `analysis/report_validation/relationship-count-fix.json`. The local backend was gracefully restarted on the existing URL to load this fix.


## Fix: two requested pages produced sixteen printed pages

### Cause and correction

The previous Number of Pages option guided the AI narrative but did not constrain the code-rendered tables, relationship exhibits, saved questions or activity log. Native printing included all those exhibits. Compact CSS spacing alone could not enforce the requested length.

`frontend/src/ReportPages.tsx` now selects complete passages and compact, data-backed exhibits within a browser-measured page budget. It reserves room for the repeated report header and interpretation/footer, retains each selected content category, and adds optional content only when it fits. It preserves the original result object and displays the original report separately in a closed disclosure. This is deterministic presentation of a real AI result, not a substitute AI provider or newly invented narrative. The backend generation, evidence guards, cache, RAG, statistics and databases are unchanged.

The two/six-page maximum is enforced on the printable summary. Full detailed tables no longer silently act as a sixteen-page appendix. The UI explains the separation, shows the actual planned page count, and disables Print until measurement completes. Changing the page limit reruns only browser layout; Generate remains an explicit AI-generation action. Print-specific font events cannot invalidate the prepared layout while the off-screen measurer is hidden.

### Verification and limits

`frontend/e2e/report-pagination.spec.ts` uses explicitly labelled long offline fixtures with all five selected categories, thirteen question rows, many relationship records, long saved questions/notes, and eleven-team organization progress. These are UI test inputs, never production AI responses. It exports actual PDFs at two and six pages on both Letter and A4, extracts every PDF with pypdf, checks physical versus preview page count and all five category headings, checks body overflow, and confirms the original long draft is still expandable. Only one intercepted generation occurs per report while the page count changes.

`frontend/e2e/reports.spec.ts` retains the replay of the previously captured real Pharmacy GWU result, scope/audience/category controls, keyboard/focus, failure/retry handling and responsive checks. This correction makes no live GWU requests and does not claim new AI acceptance. **Final results:** build passed; 277 Python tests passed; full Chrome suite 58 passed / 1 skipped; two targeted late-font-event PDF regressions passed. All eight long-fixture PDFs have exactly their requested 2 or 6 pages (team/organization × Letter/A4), with all five headings and nonempty text. The captured real Pharmacy output prints in one page. Example files: `analysis/report_validation/pagination-team-2-pages.pdf` and `pagination-organization-2-pages.pdf` (explicit offline layout fixtures). See `analysis/report_validation/pagination-verification.json` for counts and PDF hashes. Safari native printing remains a manual check: refresh the app, generate/reuse the chosen report, choose 2 pages, Print / Save PDF, use A4 or US Letter and 100% scale, then verify the displayed page count. Do not reduce scaling to disguise overflow.

### Pagination-specific files

- `frontend/src/ReportPages.tsx` — measured page planning and concise, complete evidence blocks (new).
- `frontend/src/Report.tsx` — printable summary/full-draft separation, page controls and print readiness.
- `frontend/src/style.css` — report-only page geometry and print styles.
- `frontend/e2e/report-pagination.spec.ts` — physical PDF/page-budget regressions (new).
- `frontend/e2e/reports.spec.ts` — wait for layout readiness and verify the preserved complete draft.
- This document and `analysis/report_validation/pagination-verification.json` — corrected behavior and evidence.

No additional dependencies, GWU requests, dataset/statistical changes, SQLite migrations/writes, Git operations or deployment are part of this correction.
