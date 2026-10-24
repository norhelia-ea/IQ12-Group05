# Validation record

## Completed foundations

- Independent Willowmere and benchmark generation, structural validation and byte-for-byte reproduction from fixed seeds.
- Willowmere: 1 organization, 11 teams, 1,000 employees, 5,000 survey rows.
- Benchmark: 20 organizations, 220 teams, 20,069 employees, 100,345 survey rows.
- Exact schemas, column order, foreign keys, stable rosters, unique respondent/year records, integer 1–5 responses and full category representation validated.
- No identifiers overlap between datasets. No detector output influenced generation.

## Statistical and application tests

The offline pytest suite covers Welch against SciPy's independent reference implementation, Fisher formula, undefined cases, strict positive-correlation thresholds, all trio edges, score-direction rules, no t-test gate for connected patterns, candidate preservation, overlap deduplication, sign reversals, percentile ties, evidence-tier selection, reproducibility, schema failures, team authorization, progress persistence/reopening, no mocked AI fallback and structured-output citation constraints.

Final result: **35 tests passed**. This includes standalone execution of both generation notebooks into temporary test directories, existing-session access revocation, cache-only reads and feedback-based cache invalidation, plus six synthetic credential tests covering environment precedence, Keychain fallback, missing/denied access, non-macOS behavior, overwrite prevention and native-buffer release. Offline route tests do not read the real credential or Keychain. Authoritative dataset CSVs were not regenerated during resumed checks.

The downstream coverage report covers all 55 team/year combinations; 18 retain at least one question below the two-finding target. Counts are exploratory QA, not guarantees of 2–4 findings for every question. Uneven results are retained; no data was regenerated. The full report is `runtime/coverage-report.json`.

## Browser validation

Chrome/Playwright tests cover desktop question-first navigation, relationship diagrams, evidence modal, marking/reopening an issue, Score Analysis distributions, Home progress, mobile question selection, horizontal-overflow checks, JavaScript errors and the absence of automatic AI-generation requests during navigation. Screenshots are local ignored artifacts in `runtime/screenshots/`.

Final result: **4 browser tests passed**, including restored real AI output without a generation request, all-team score views, team-performance details and organization-wide correlation heatmaps. A filter-change race discovered by the final checks was fixed: stale findings are no longer used for history/cache requests after team/year selection changes.

The TypeScript check and Vite production build passed. `pip check` reported no broken requirements. Saved SHA-256 hashes of all eight authoritative CSVs still match their original validation record. The built frontend contains neither the backend key-variable name nor the Azure endpoint. No additional Azure requests were made during the resumed regression work.

## Real AI verification

- Real embedding-index build: 10 source documents, 185 passages, 1,536 dimensions, three batch requests.
- The first live explanation was rejected by output validation. Provider-side strict JSON Schema was then added, including an enum of exact permitted passage IDs; the invalid output was not shown as a valid result or replaced with hardcoded text.
- Corrected live verification passed for Detection Details, exactly three suggested questions, source/page citations, contextual chat, Score Analysis notes and cache reuse. No automatic retries were performed. Summary: `runtime/live-ai-validation.json`.
- Navigation and ordinary offline tests never call Azure. The opt-in live script is separate and clearly labeled.
- Credential-startup verification subsequently passed in a separate backend with the key variable absent: fresh Detection Details, exactly three Suggested Questions, cache restoration and contextual chat authenticated through the IQ12 macOS Keychain fallback. Three bounded provider requests were used (one query embedding and two Responses generations); no retries or rate limits were reported. See `AI_CREDENTIAL_FIX.md` and `runtime/keychain-ai-verification.json`. The user's pre-existing server was left running and requires a restart to load the fix.

## Chat presentation regression checks

The subsequent chat-display fix passed **39 Python tests** and **5 browser tests**.
One cached-real-generation browser check was skipped in the isolated, empty test
database; no Azure request was made to populate it. TypeScript and the production
build passed. Tests cover document title/page substitution for passage IDs,
legacy message retention, citation persistence, missing-index fallback, and full
response wrapping at desktop and phone widths. The user's live database was not
used for browser mutations. See `CHAT_DISPLAY_FIX.md` for details.

## Historical: enlarged layout and readable typography (subsequently reverted)

The shared layout update passed **12 browser tests**, with **1 cached-real-output
test skipped** in the isolated empty database, and **39 Python tests**. TypeScript
and the production build passed. At 100% browser zoom, all three pages were checked
at widths 1920, 1470, 1280, 1024, 768, 390 and 320px for full-width layout, 16px
body text, minimum visible secondary text, rendered SVG label sizes and absence
of page-wide overflow. Long chat replies and manager workflows remain covered.
No Azure requests were made. See `LAYOUT_READABILITY.md` for the cause, changes,
viewport heights and screenshot locations.

## Current: original compact layout restored

At the user's request, the general size increase was reverted: the original 13px
root typography, fixed font sizes, sidebar widths, 1640px main-content cap,
spacing, controls and chart proportions are restored. Chat source-title/page
formatting, complete-message wrapping, history persistence and Azure credential
configuration remain intact. Two small fitting rules apply only at widths up to
360px, without changing the original desktop proportions.

All 12 applicable browser checks were verified successfully across desktop, tablet
and phone layouts; one existing real-generation-cache check remains skipped in
the empty isolated database. The formerly failing 320px case passed its focused
recheck after fixing compact comparison-grid and section-header overflow.
TypeScript and the rebuilt production bundle passed. Screenshots are in
`runtime/screenshots/compact-*.png`. No backend logic, real conversation history,
datasets or credentials were modified, and no Azure requests were made.

## Conversational chat verification — October 24, 2026

**51 Python tests passed**, and **14 browser tests passed**, with one
real-generation-cache check skipped in the empty isolated browser database.
TypeScript checking and the production build passed. Coverage now includes native
conversation turns, current-message retrieval, courtesy without forced research,
selected-question validation, bounded history, Enter/Shift+Enter, IME handling,
draft preservation and ignoring stale replies after changing team.

Live GWU verification passed a greeting (13 words, no numeric finding/citations),
a grounded statistical question (95 words, 2 citations, correct supplied means),
and a follow-up (one 23-word opening question). The final three-turn flow made five
HTTP-200 requests; two preliminary greeting calls occurred while correcting the
verification harness. No automatic retries or user-history changes occurred.
See `CHAT_BEHAVIOR.md` and `runtime/chat-behavior-verification.json` for details.

## Practical limits

This is a functional local prototype, not a production deployment. Profile switching demonstrates role-specific workflows; it is not production authentication. Broader human evaluation of retrieval and generated explanations, production identity, hosting, and any new feature scope require subsequent work. API quotas and model availability can change; failure states remain explicit. No Git repository operation, commit, push, publication or access to IQ12 Old occurred.
