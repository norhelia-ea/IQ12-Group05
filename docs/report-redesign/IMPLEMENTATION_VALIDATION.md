# Manager report redesign: local implementation and validation

## Scope and references

The requested redesign uses the supplied `IQ12_Report_Example_2page.docx` and `IQ12_Report_Example_5page.docx` in this folder as visual and structural references. The report content is generated from the active, selected IQ12 dataset and existing findings. Example figures are never imported into application data. The report configuration now has a fixed content structure instead of category checkboxes.

## Implemented

- Individual-team reports use code-owned numbered sections, tables, two Matplotlib charts at most, a separate Q00 row, and selected displayed detection evidence. GPT-5.4 writes prose in named slots; code owns section names, scores, thresholds, progress, chart data, and page selection. A changed report version prevents reuse of older cached output.
- The same structured content appears in the screen preview and an editable Word file. The Word file has US Letter geometry, Calibri styles, real tables and lists, repeating table headers, chart alt text, and page fields. Compact reports use smaller margins and spacing to respect the requested length. The download uses the already generated report in memory and makes no AI request.
- The All Teams report retains its organization-level survey, history, team progress, question-level progress, relationship coverage, and recent activity views. It can also be downloaded to Word without another AI call.
- Report generation remains read-only. No detection rules, datasets, RAG documents, saved notes, progress records, or historical records were changed by this feature.

## Validation completed

| Check | Result |
| --- | --- |
| Python report tests, including 11 teams at 2 and 5 pages | 38 passed with offline provider fixtures after the latest corrections; Word packages opened as valid ZIP files |
| Full Python suite after final report changes | Passed with exit code 0; the earlier recorded run collected 351 tests |
| Frontend TypeScript and Vite production build | Passed |
| Local Chrome report workflow, including fixed options, download, All Teams, three viewport sizes, and PDF print | 9 passed, 1 previously captured live replay skipped |
| Full Chrome regression suite after final assertion change | 80 passed, 4 skipped; no failures. The Home header assertion now checks the intended layout relationship without assuming a fixed coordinate. |
| Disposable database preservation | Exact before/after database bytes matched in focused tests |
| Word visual inspection | Real GPT-5.4 Nursing 2026 reports were converted to PDF with LibreOffice and every page was visually inspected; the final 2-page and 5-page Word files rendered as exactly 2 and 5 US Letter pages, respectively, with readable tables, charts, headings and appendix |
| Chrome physical PDF pagination with complete offline Nursing 2026 fixture | Initially 3 pages for a 2-page request and 6 for a 5-page request; after line-spacing and section-spacing corrections, exactly 2 and 5 pages |
| Chrome physical PDF pagination for all 11 teams, 2026 | All 11 two-page previews printed on 2 pages. Initially Finance's 41 relationship pairs caused its five-page preview to print on 6 pages; the specified two-column Appendix B now retains all 41 pairs and prints on 5 pages. Other five-page previews printed on 4 or 5 pages. |

The offline prose fixtures establish structure and integration only. They are not examples of real GPT-5.4 writing and are not shipped as generated manager reports. Every pair in the Finance Appendix B was found in the resulting PDF text after compaction. The printed page counts can still vary with real AI prose length, user print settings, and Word's pagination engine.

## Live GWU validation and corrections (2026-11-19)

The user subsequently authorized the live calls needed for report validation. Requests used only the configured `gw-sb-05` resource, GPT-5.4 for Responses and `text-embedding-3-small` for query retrieval. No key was printed or saved. Intermittent `APIConnectionError` failures occurred during TLS setup on fresh SDK connections, before an HTTP status was available. Other calls to the same resource succeeded, so these failures do **not** establish an authentication failure or a GWU outage. No automatic retries were enabled. Exact aggregate request counts were not recorded; do not infer them from this document.

An actual GPT-5.4 report initially failed local prose validation because it cited historical survey years supplied by IQ12 (2022–2025), while the validator accepted only the selected year (2026). The validator now accepts only years present in the report's verified historical series; an unsupported year remains rejected. Another response ran out of output tokens and produced incomplete JSON. The report-specific output ceilings are now 5,200 tokens for 2 pages and 7,300 for 5 pages; the existing reasoning setting, model, schemas and statistical evidence are unchanged. Focused tests cover these limits and year validation.

Real Nursing 2026 manager reports were then generated successfully for **2 pages and 5 pages** through `ReportService` using the existing GWU client, RAG retrieval and a disposable SQLite database. Both passed the report validators. The Word export initially rendered 3 and 7 pages. Compact Word spacing, chart sizing and action-list layout were corrected without changing report facts or the application dataset. The final real reports rendered as **exactly 2 and 5 pages** in LibreOffice; every page was inspected. Their structured data remained code-owned, including the selected team/year, survey values, benchmark comparisons and progress. Retrieved context included the existing Gallup team-conversation and Q12 background documents. The longer narrative still merits human review before external sharing; passing validation is not a guarantee that every qualitative interpretation is ideal.

The current local server was restarted after the corrections. `/api/health` returned `status: ok`, `local_profile: validated-v2` and the expected V2 policy (BH q = 0.05, strict Connected r > 0.70). The successful real generations exercised the backend service and Word renderer; the browser's Generate Report click was not repeated with real GWU output after this last restart because the computer-use browser host was unavailable in this session. Existing Chrome offline workflows cover the HTTP/UI path.

After reviewing a manager-downloaded two-page Word file against the supplied two-page example, the Word renderer was adjusted again: Key findings now starts on page 2 for short reports, Recommended next steps uses the reference-style table, and the repeated header and footer align their left and right labels. This is a layout-only change; it does not alter the generated evidence or prose. Re-rendering the saved real GPT-5.4 outputs still produced exactly 2 and 5 US Letter pages, and all pages were visually inspected. The 38 focused report tests passed after the change. The local server was restarted and its validated-v2 health response confirmed. The previously downloaded Word file is unchanged; a new download is needed to see the revised formatting.

### Temporary provider interruption during report generation

A manager screenshot showed the generic red message “The AI service could not complete this request.” That message came from the safe exception wrapper, so the screenshot alone does not prove another IQ12 AI feature was running or identify a GWU outage. Earlier live validation observed intermittent SDK connection failures; a GWU rate limit is another possible transient condition. The report endpoint now labels only SDK connection/timeouts and HTTP 429 as transient, and labels a locally occupied report slot as busy. The frontend keeps the report in a loading state while it waits and makes a limited number of further attempts (at most three transient requests within a two-minute waiting window). If the wait is exhausted, it shows a neutral retry notice. Genuine schema, evidence, authentication and other validation failures stop immediately and remain visible as errors. No existing report, notes or progress records are changed by this waiting behavior. Focused backend and Chrome tests covered the transient, local-busy and genuine-error paths with offline fault injection; this update did not require another live GWU request.

## Remaining acceptance checks

1. Open the local IQ12 interface and generate 2- and 5-page Nursing 2026 reports through the browser to confirm the full click-to-download path against the running server. Review the prose for audience fit and factual nuance before sharing.
2. Confirm physical pagination in Microsoft Word if that is the intended viewer; LibreOffice produced the requested page counts, but printer settings and Word versions can differ.
3. Validate the All Teams report with a real GWU response when organization-wide live content is needed; its structure and Word export have been tested offline.

No GitHub or Render deployment was performed as part of these local validation corrections. The former long-summary pagination browser tests were skipped because their adjustable-summary contract was removed by this redesign; the current fixed-structure browser and physical-PDF checks cover the current workflow.
