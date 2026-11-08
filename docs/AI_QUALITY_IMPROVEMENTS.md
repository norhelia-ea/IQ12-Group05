# AI response and Suggested Questions quality improvements

Status: implemented locally with real GWU comparisons completed within the approved budget. **Content-quality acceptance is partial, not a blanket pass.** Live testing exposed additional defects; the corrections and remaining limitations are detailed below. Existing GWU integration remains the generation path; there are no production canned answers or substitute questions.

## Requirements and boundaries

Authority: `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx` §6.5 (detection-specific questions, exactly three, noncausal exploration, overlapping findings, Saved Notes and failure recovery), §6.6 (natural chat, scoped evidence, readable sources), and `Goal Prompting/DNSC Practicum_ Defining Success Measures.docx`, §3 Practical / Actionable Generation Metrics (relevance, specificity, relationship awareness, actionability, balanced interpretation and nonredundancy). The user's two current improvement specifications further define formatting, descriptive IQNotes and distinct question purposes.

This change does not reopen the already approved local V2 statistical policy. No statistical function, detection qualification, threshold, dataset, progress rule, database schema, credential configuration, RAG document/index or frontend source was changed. Existing records and immutable snapshots were not rewritten. No Git or deployment operations were performed.

## Causes and targeted corrections

| Area | Confirmed cause in previous code | Implemented correction | Evidence / limitation |
|---|---|---|---|
| Repetitive questions | Required What/When/How starters, one generic example and fixed pair rotation imposed on overlapping trios. Three different pairs could still elicit the same information. | Remove required starters/example and forced pair rotation. Supply three distinct informational purposes, item themes, overlapping suggestions and a self-review instruction. Preserve one coherent request, employee address, noncausal language and collective theme coverage. | `service.py`: SYSTEM, context, generate. `quality.py`: question_plan, validate_question_diversity. Real GWU trials were reviewed; see the live acceptance table below. |
| Detection specificity | Same three generic conversation angles across relationship types; sustaining strengths was only a general instruction. | Weakness: experience, variation, employee priority. Strength: joint experience, variation, valued practice to sustain. Unique: coexistence, contrasting situations, team-specific context without assuming value or cause. Score Difference: single-item experience, variation, priority (or sustaining a valued practice for above-benchmark findings). | Purposes guide generation; they are not predefined questions. The schema remains exactly three strings. |
| Saved Notes | Full notes reached generation, but retrieval did not use the manager's qualitative context. | Include a bounded 600-character tail of the already supplied feedback in the retrieval query; preserve full feedback and the latest captured note in model context. | Existing captured-note-ID isolation and note regeneration tests pass. Notes never become statistical evidence. |
| RAG balance | Retrieval favored measurement/theme matches; the Q00 postfilter could discard useful conversation guidance. | For generation, request conversation guidance explicitly; reserve up to two relevant substantive guidance pages and an item-definition page, then fill by existing semantic/lexical rank. Keep original sources/pages. Q00 retains its scope safeguard without excluding all general guidance. | Same embedding model/index and one cached query embedding path. Relevance floor limits forced guidance selection; live retrieval selected relevant existing conversation and item-definition passages; see the remaining content-quality limits below. |
| Bibliography | Only retrieved passages starting with References were removed, after the top-five limit; continuation chunks survived and slots were wasted. | Filter whole reference-list pages before top-k, including continuation chunks and clearly reference-dense pages; refill from substantive ranked results. Context repeats the filter defensively. | Existing 185 indexed chunks remain intact; 16 chunks on six AACN reference pages are ineligible for new retrieval, leaving 169 eligible chunks. Historical citations remain intact. |
| Semantic redundancy | Only identical strings were rejected. | Add bounded purpose classification and synonym-normalized similarity checks. Reject recognizable repeated purposes/paraphrases; never replace with canned wording or automatically retry. | Heuristic, not complete semantic understanding: may miss subtle redundancy or reject acceptable wording. The model also reviews informational diversity in the same response request. |
| Technical numbers | Every decimal was rounded to one decimal; punctuation inconsistently prevented matching. | Preserve comparisons, constants, p/q/alpha, technical values, ranges and unclassified decimals. Only identifiable descriptive means/gaps/ratings use one decimal; descriptive correlations use two. | Formatting changes only newly generated prose, never analytical facts or historical payloads. Regression includes commas, periods, parentheses, semicolons and scientific notation. |
| Chat verbosity | Chat inherited the entire Detection Details generation prompt, including report sections and three-question instructions. | Dedicated chat instructions inherit only shared evidence/detection meaning rules. Answer first, adapt detail to the request, no unsolicited question lists or report sections. No universal new word cap. | Greeting, clarification, follow-up and detailed-request contracts; final live simple/shorter replies improved to 64/47 words; see the comparison below. |
| Brackets, Markdown and citations | Plain-text rendering displayed model Markdown and citation wrappers literally. | Request plain text; locally normalize paired Markdown and obvious whole-answer prose/greeting wrappers in new chat replies. Resolve wrappers around machine passage IDs to actual titles/pages. Preserve numbered references, meaningful brackets and safe link text. Reject unknown new inline IDs. | Frontend remains React-escaped text; no HTML injection or renderer dependency. Paired citation metadata/source links retain the existing path. Ambiguous brackets are deliberately preserved. |
| IQNotes | Descriptive categories used relationship-generation instructions. | Dedicated descriptive IQNotes prompt: one included item per question, no inferred relation between category means, item-by-item direction, concise guidance. A bounded guard rejects clear affirmative multi-Q statistical claims without a supplied detection. | All five category request/response contracts pass. The guard cannot understand every implied connection; real outputs were reviewed and revealed leading wording and a double-request failure; see below. |
| History and retrieval | Raw old assistant style fed back into chat; every non-greeting follow-up retrieved new passages. | Normalize a copy of assistant history only; preserve stored records. Recognizable rephrase/shorten/clarify requests use history/displayed output, optionally reusing cited local passages without embedding. Research requests continue retrieval. | No deletion, rewriting or numerical re-rounding of old records. Current facts and instructions take precedence over history. |

## Existing saved GWU evidence and intended improvement

The read-only comparison contains **81 provider-labelled saved generation sets**: 34 Score Analysis, 13 Connected Weakness, 12 Unique Relationship, 16 Score Difference and 6 Connected Strength. These are historical outputs, not new results from the revised prompts. No manager note text or credentials are copied into the comparison samples.

| Existing real saved output | Why it warrants improvement | Revised generation intent (not a newly generated answer) |
|---|---|---|
| Administration 2022 Connected Strength Q05–Q09–Q12: “What is one work situation, if any, when someone at work seemed to care about you and your fellow employees were committed to doing quality work?”; “When have you experienced someone at work seeming to care about you at the same time you had opportunities to learn and grow?”; “How do opportunities to learn and grow show up in work situations where your associates are committed to doing quality work?” | Three theme combinations, but all largely request experiences of co-occurrence; no clear existing practice worth sustaining. | One concrete joint experience, one contrasting situation, one valued practice to retain. Still cover care, quality and learning without inventing a causal mechanism. |
| Emergency Services 2025 Connected Weakness Q04–Q05–Q07 asks about experiencing recognition/care, a recognition/opinions moment, and routines where care/opinions count. | Rotating pairs does not itself guarantee distinct managerial information. | Learn an experience, an exception, and the employee's practical priority; use overlapping sibling suggestions to distinguish the current combination. |
| Nursing 2026 Q00 Score Difference includes “What do you notice about your satisfaction with the company as a place to work?” and “How would you describe your current level of satisfaction with the company as a place to work?” | Both seek essentially the employee's current satisfaction description. | Distinguish a concrete experience, variation, and a valued practice to sustain; keep the focus on Q00, not broad engagement outcome claims. |
| Saved Growth-category outputs combine Q11 progress and Q12 learning without a relationship finding. | Shared category membership does not establish an association. | Explore each included item descriptively; no automatic joint-relationship instruction. |

At the initial offline checkpoint, the bounded guard flagged 18 of the 81 historical sets for review: 9 Weakness, 3 Strength, 3 Unique and 3 Score Difference. This is **not** a measured AI improvement rate or proof that all other sets are good. All historical sets remain untouched. Subsequent real before/after trials are recorded below. The original offline checkpoint remains evidence of that earlier check, not a current semantic accuracy score. No fabricated “after” questions are presented here.

### Deterministic formatting comparisons

These are reproducible formatter inputs, not fabricated model responses.

| Input | Previous formatter | New result |
|---|---|---|
| `r > 0.75, alpha = 0.05,` | `r > 0.8, alpha = 0.1,` | Exact input retained. |
| `r > 0.75. alpha = 0.05.` | Terminal punctuation accidentally prevented the same rounding. | Exact input retained consistently. |
| `Pearson correlation .719, p-value .00321.` | Descriptive correlation could become 0.7. | `Pearson correlation 0.72, p-value .00321.` |
| `[Hi — how can I help with the team conversation?]` | Whole-answer brackets visible. | `Hi — how can I help with the team conversation?` |
| `**Short answer:**` plus `what_it_means: These are ratings, not causes.` | Literal Markdown/internal field label. | Plain `Short answer:` followed by `These are ratings, not causes.` |
| `Guidance [15741aab62a1-p2-c0]; evidence [1].` with known metadata | Machine reference could retain stray wrapper brackets. | Readable document title/page; numbered `[1]` stays. Source metadata/link preserved. |

## Modified and created files

Application code:
- `backend/iq12/ai/service.py`: task prompts, context construction, retrieval routing, validation and new-response formatting. Generation prompt versions advanced; existing historical snapshot/caches remain stored.
- `backend/iq12/ai/rag.py`: pre-top-k reference-page filtering and bounded guidance/definition prioritization.
- `backend/iq12/ai/quality.py` (new): presentation and bounded local quality guards; no provider calls or storage writes.

Tests:
- `tests/test_ai_quality.py` (new): 65 targeted offline cases, including all four detection types over real inventory contexts, different team/years, descriptive categories, Saved Notes, semantic guards and protected formatting.
- `tests/test_chat.py`: follow-up expectation now requires no extra retrieval.
- `tests/test_v2_notes.py`: explicitly offline fixture questions now have distinct purposes so persistence tests exercise successful generation under the new guard.
- `tests/test_v2_completion.py`: appropriate correlation precision, Q00 guidance retention and purpose-based overlapping-trio plan assertions.

Documentation/evidence:
- This report.
- `analysis/ai_quality_validation/protected-before.json`: 65 protected-file SHA-256 baselines.
- `analysis/ai_quality_validation/saved-gwu-samples.json`: existing saved generation excerpts used for comparison.
- `analysis/ai_quality_validation/offline-comparison.json`: retrospective guard results, deterministic examples, bibliography exclusions and protected-file comparison.

Frontend build/test output under ignored `frontend/dist/`, test-results and compiler cache is generated validation output, not a UI source change.

## Validation results

| Validation | Result | What this establishes |
|---|---|---|
| Full Python suite | **246 passed** | Includes statistical/data regression, provenance, cache, notes, history, failures, daily tip and new quality contracts. Temporary test databases only; no live Azure calls. |
| Focused AI/chat/notes/integration suite | **118 passed** | 65 new cases plus 53 existing cases, with modified expectations matching the requested behavior. |
| Frontend build | **PASS** | TypeScript compilation and Vite production build; no deployment. |
| Chrome chat, Saved Notes and presentation regression | **11 passed** | Desktop/mobile text wrapping, readable source links, Enter/Shift+Enter, team-switch race safety, five IQNotes category parameters/loading/error recovery, and exact note/snapshot restore. Uses explicitly labelled browser fixtures against a disposable server with live AI disabled; not proof of generated text quality. |
| Protected files | **65/65 unchanged** | Original/V2/benchmark datasets, statistical code, SQLite files, RAG documents/index, configuration and requirements baselines match. |
| New GWU comparisons | **36 actual requests; partial content acceptance** | 23 completed Responses calls and 13 completed query embeddings. See the live results below; application/content failures are not counted as passes. |

The initial sandbox prevented localhost binding/Chrome startup. The same checks passed with authorized local test execution; the disposable server never enabled GWU calls. Existing application state was not used by these tests.

Reproduction:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest -q -p no:cacheprovider -o addopts=''
cd frontend && npm run build
```

Browser regression uses `scripts/serve_test_app.py --port 8076` and `IQ12_E2E_BASE_URL=http://127.0.0.1:8076 ./node_modules/.bin/playwright test e2e/chat.spec.ts e2e/v2-notes.spec.ts e2e/presentation.spec.ts` from `frontend/`. The script disables live AI and isolates storage.

## Approved live validation — actual results

All calls used **gw-sb-05**, the existing GWU credential path, `gpt-5-mini` Responses and `text-embedding-3-small`, with SDK automatic retries disabled. The harness enforced the resource host before every client was used. It exercised the actual FastAPI application routes with the active local V2 dataset/policy and a **new isolated validation database** beneath `runtime/local-v2/ai-quality-acceptance-…/`. It never opened the normal application Store for writing.

Approval evolved explicitly from 16 Responses / 14 embeddings, to 20 / 14, then to **23 / 14**, maximum **37 total**. Actual consumption: **23 Responses + 13 embeddings = 36 requests**. No more live calls were made after that checkpoint.

| Provider result | Actual value |
|---|---:|
| Responses completed | 23 / 23 |
| Query embeddings completed | 13 / 13 |
| Authentication/access failures | 0 |
| Provider exceptions / rate limits | 0 |
| Responses input tokens | 96,570 |
| Responses output tokens, including reasoning | 48,141 |
| Reasoning tokens (part of output, not additional) | 38,400 |
| Embedding input tokens | 880 |
| Local application HTTP 200 results | 16 |
| Local application HTTP 503 quality rejections | 7 |

**An Azure completion or HTTP 200 is not proof of content quality.** Several successful generations still contained wording that failed manual review. Local 503 results came from response quality validation, not authentication or a GWU outage.

### Live findings and corrections

| Area / cases | Actual observed result | Correction / verification | Current acceptance |
|---|---|---|---|
| Nursing 2026 Strength Q00–Q03–Q07 | Initial questions combined separate requests. Revised questions elicited an example, variation, and a valued practice to keep. Some prose still described practices as “producing” experiences. | Strengthened question/schema instructions; expanded double-request checks; added bounded unsupported-causal-prose guard. Actual rejected clauses are offline regression inputs. | Question-purpose improvement demonstrated live; the final prose guard was tested offline against the real captured text, not with another fresh Strength request. |
| Finance 2026 Weakness Q00–Q04–Q11 and overlapping Q00–Q07–Q11 | Revised trios produced different item-specific questions and purposes, not copies of the shared pair. Initial outputs contained first-person “I”, double requests, or later “fewer progress talks” / “combinations shape” wording. | No-I/direct-address and appended and-which/and-can-you checks; neutral single-request prompt review; reject clear count/causal interpretations. All raw failures remain in evidence. | Overlapping question sets are distinguishable. Some otherwise accepted Details prose now correctly fails the strengthened offline guard. Fresh post-guard generation across both trios remains unverified. |
| Emergency Services 2025 Unique Q02–Q04 | Initial third question asked the employee to choose one item rather than explore the relationship. Saved Notes regeneration then included the actual synthetic observation about equipment/acknowledgement feeling separate at evening handoffs. | Strengthened relationship-focus instruction. Captured Saved Notes output has coexistence, a concrete contrasting situation, and employee context for both themes. | Real contextual generation demonstrated; its original endpoint result was 503 because of a local classifier false positive, resolved offline below. |
| Nursing 2026 Q00 Score Difference | Revised output had a single-item experience question, variation (“change from how it usually feels”), and an existing practice to keep. | The classifier incorrectly labelled the variation as another experience. Added recognition of this variation wording and coexistence intent, with actual captured question sets as tests. | Captured real output passes the corrected offline validator. No additional fresh request was made solely to confirm this deterministic classifier correction. |
| Overall Satisfaction IQNotes — All teams 2026 | Correct aggregate context, actual Q00 wording and source support; exactly three questions. | Complete source-page inspection confirmed that `15741aab62a1-p1-c0` **does include Q00**. An initial concern based on a truncated excerpt was mistaken and withdrawn. No special citation-removal rule was retained. | Core context/provenance passed. Questions still warrant review for causal-sounding “shaped/affects” language. |
| Basic Needs IQNotes — Nursing 2026 | Correct two below-benchmark items without an invented relationship. Prose said “fewer resources” and questions presumed unclear expectations/missing resources. | Strengthened neutral/non-presumptive instructions; resource-count interpretation now triggers a bounded guard. | Partial. Real sample exposes leading wording; fresh post-fix live validation was not available within the budget. |
| Individual Contribution IQNotes — Finance 2026 | Correct mixed item directions, four distinct item meanings, no invented Connected/Unique finding. | Descriptive task stayed separate from relationship-question generation. | Core descriptive scope passed. Some questions presume care/development occurred; neutral framing remains a quality risk. |
| Teamwork IQNotes — Facilities and Operations 2026 | First output failed on “Describe … and what happened afterward.” Explicit corrected retest succeeded with three separate item-specific requests, correct mixed directions and no invented relationship. | Final real retest returned HTTP 200; exactly three questions. | Core workflow/content scope passed. Three “Describe…” starters remain stylistically repetitive; no claim of perfect wording. |
| Growth IQNotes — Pharmacy 2023 | Q11 below and Q12 above benchmark were accurately separated. Questions did not invent a Q11–Q12 statistical relationship. One question assumed a “positive impact on your skills.” | Added a focused guard for this causal/positive-impact question construction and neutral prompt instructions. | Core no-invented-relationship requirement demonstrated; current framing guard rejects the recorded question offline. Fresh post-guard Growth output remains unverified. |
| Greeting | “Hi — how can I help with the Finance team finding or the Q00 question today?” (16 words), no research/citations/bracket wrapper. | Actual real provider response through chat endpoint. | PASS for this sample. |
| Simple explanation | First real answer was 421 words, with report headings, raw field labels and unsolicited topics. Final real retest was 64 words in two sentences. | Intent-specific final reply instructions, answer-schema guidance, and no retrieval for a simple selected-finding explanation. Tested with the earlier long responses still in conversation history. | PASS for final brief sample. |
| “Make that last answer shorter” | First answer was 157 words with another menu. Final was 47 words, one sentence. Neither edit made a new embedding request. | Edit-specific reply instruction; preserve essential meaning only. A subsequent offline fix restricts available citation passages to the actual latest answer or explicitly referenced displayed suggestions, not every older assistant message. | Brevity PASS live. The tighter citation-context selection was verified offline after this retest; no new API call. |
| Requested detailed explanation + causal challenge | Final answer was appropriately long (589 words), retained `r > 0.70` and alpha `0.05`, distinguished team evidence/research, and said changing recognition does not prove improved satisfaction or conversations. Machine policy-key names were absent in the final output. | Dynamic detailed mode plus readable-label normalization; no universal word cap. | Core detailed/statistical interpretation passed for the sample. An unsolicited closing offer and some frequency-oriented general language remain refinement opportunities. |

### Actual before/after examples

**Simple chat:** the initial real response opened “Short summary” and continued through score tables, correlations, definitions, suggested manager actions and a task menu (421 words). The final real response was:

> This Connected Weakness means Finance rated overall satisfaction (Q00), recent recognition (Q04) and progress conversations (Q11) all below benchmark and those three items are strongly positively correlated within the team (each pair r > 0.70), so low ratings cluster together. Its limitation is that this describes association across responses—not causation—so the pattern doesn’t prove that changing recognition will necessarily increase satisfaction or progress conversations.

**Shortening:** the final real reply was:

> Connected Weakness: Finance’s Q00 (satisfaction), Q04 (recent recognition) and Q11 (progress conversations) are each below benchmark and strongly correlated (each pair r > 0.70), so low ratings cluster together; this describes association, not causation, and does not prove that changing recognition will increase satisfaction or progress conversations.

**Saved Notes-informed Unique questions:** these are actual GWU questions, not proposed templates or replacements:

1. “When you think about your shifts, how do your access to necessary equipment and recent recognition coexist or differ for you?”
2. “Can you describe a specific work situation, such as an evening-shift handoff, when your access to equipment and receiving praise looked different?”
3. “What do you most want your manager to understand about your access to materials and whether you receive recognition in the last seven days?”

They seek a general personal association, a concrete contrasting situation, and information the employee wants understood. The evening-handoff detail came from the Saved Note. The original live endpoint rejected the set because the classifier treated questions 1 and 2 as the same purpose; the corrected classifier now accepts the unchanged captured set in offline regression. That distinction is preserved in the ledger.

**Strength sustaining practice:** a revised real question was “What current practice helps you feel satisfied, do your best, and have your opinions count that you would want to keep?” This adds a sustaining-practice purpose absent from the three repetitive historical Administration experience questions. It remains a sample for review, not proof every future Strength set is neutral or distinct.

### Preservation, RAG and source verification

- All **65 protected-file hashes remain unchanged**: active/original/benchmark datasets, statistical code, existing SQLite records, RAG files/index and GWU configuration.
- A failed real regeneration retained the newly saved synthetic note and the exact earlier successful Unique snapshot. Existing normal application notes/history were not used as writable test state.
- **Four** successful detection generations were read again through cache and exact snapshot routes: **zero additional GWU requests**. The later failed regeneration preserved its prior snapshot as well.
- All four actual cited source PDFs returned HTTP 200 and valid PDF content through authenticated application routes: Gallup Elements of Engagement, Effective Team Conversations, Interpreting Your Engagement Results, and the project Q12 engagement reference.
- Retrieved passages included substantive conversation guidance and survey definitions; no new bibliography page was used as model support. Source/page identifiers stayed attached to actual indexed documents. The complete hierarchy page includes the Q00 definition.
- Simple final explanation and final shortening consumed **zero new embeddings**. Detailed final retrieval reused the exact cached query embedding; research-dependent chat still received actual indexed passages.
- No test progress records were created. No normal application sessions, Saved Notes, chats, snapshots or completion statuses were overwritten.

### Additional files and final versions

The application changes remain confined to `backend/iq12/ai/service.py`, `rag.py`, and `quality.py`. Live findings added targeted regression cases to `tests/test_ai_quality.py` and updated the intent-specific chat instruction expectation in `tests/test_chat.py`.

Final generation versions are **17-live-reviewed-quality-guards** (descriptive notes path) and **16-live-reviewed-quality-guards** (detection/Saved Notes path). Versions were advanced after final guard changes so interim test generations cannot be mistaken for newly validated cached results. Earlier snapshots and cache rows remain historical, untouched records. Chat has no generation cache; its final intent-based reply instruction was exercised live.

Supporting live evidence under `analysis/ai_quality_validation/live/`:

- `run_validation.py`: explicit opt-in real-route runner with durable budget enforcement and resource checks. Do not rerun it without a new explicit API allowance; the Responses budget is consumed.
- `ledger.json`: 36 actual requests, safe usage/status metadata and exact application responses. No credential values, headers or provider error bodies.
- `*-provider.json` / `*-context.json`: actual captured GWU outputs and synthetic-test/real-retrieval contexts, including rejected cases.
- `review_results.py`, `review.json`, `case-results.csv`: offline retrospective schema/guard checks and word counts. These are not fresh API retests or a complete semantic quality metric.
- `preservation-and-links.json`: actual source PDF, saved-note, exact snapshot and progress checks with live calls disabled.

The isolated database and its query cache remain only inside the separate ignored acceptance folder for inspection. They are not connected to the normal app and are not merged into its history.

## Remaining limitations / acceptance decision

**Do not mark all AI response quality requirements fully passed.** Live testing established real GWU connectivity, substantive existing RAG retrieval, note-aware content generation, corrected chat brevity and detailed responses, source links and failure preservation. It also established that prompt instructions alone do not reliably prevent every leading question, unsupported event-count interpretation, duplicated request, or repetitive sentence starter.

The final bounded guards catch confirmed examples and preserve prior output on failure, but they do not constitute complete semantic verification. Some captured outputs now correctly fail the stricter final guards; those are not retrospectively relabelled successful. The two classifier false positives were resolved using unchanged real captured outputs, without new generation. Final citation-target refinement and final generation-guard revisions were offline-validated; no claim is made that every component received a fresh successful generation after those last revisions.

Any further live acceptance would need a **new explicit API allowance**, preferably focused on Strength/Weakness Details after the causal/count guard and on neutral Basic Needs/Growth questions. No additional RAG documents are justified by the observed problems: relevant definitions and conversation guidance are already available. Remaining issues concern generation adherence and bounded semantic validation, not missing source files.

The normal local backend was **not restarted**, avoiding untracked automatic generations outside the approved ledger. Restart it with the existing `./start.sh` workflow when ready to review the changes. Historical snapshots remain historical; a new generation/Refresh uses the revised prompts and may incur the normal GWU requests. No deployment, commit or push was performed.
