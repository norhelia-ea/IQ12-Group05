# V2 live AI validation — October 28, 2026

Authority: `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx`, especially §§6.5–6.6, the complementary Success Measures, and confirmed fixed-alpha/overlap/history decisions. This is a new, expressly authorized validation run after the previous 14-request Phase 6 checkpoint. It does not relabel old samples as results of new prompts.

## Isolation and evaluation method

Actual FastAPI routes and the actual GWU SDK, embedding retriever and structured Responses integration were exercised against **gw-sb-05 only**, with SDK retries disabled. The existing backend credential accessor was used without printing or saving its value. Synthetic conversation feedback was written to a separate private QA SQLite database under ignored `runtime/live-v2-acceptance/`, never the application's ordinary database. The original datasets and page-preserving RAG index were used without regeneration or re-embedding the corpus.

Review separates (1) provider authentication/transport, (2) application validation, (3) sampled semantic quality, and (4) UI/history behavior. HTTP 200 and valid citation IDs alone do not establish accuracy. Real generated claims were compared with the captured deterministic facts and **full retrieved passages**, not just their titles or the UI's shortened excerpts. Conversational relevance, direct employee wording, distinct question purpose, joint-pattern relevance, noncausal interpretation and note attribution were reviewed separately. This is agent-performed acceptance sampling, **not a Group 05 human-manager sign-off or a guarantee about every future response**.

The approach follows task-specific evaluation and review guidance in [OpenAI's evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices). Application requirements remain authoritative; no external guidance changes statistical qualification.

## Issues found and corrected

| Observed live issue | Correction and implementation | Preservation / failure behavior |
| --- | --- | --- |
| Early Connected descriptions implied a stronger-than-benchmark correlation was required; Unique language sometimes suggested a causal lever. | `backend/iq12/ai/service.py::SYSTEM/context` supplies an explicit type-specific interpretation contract: Connected requires the existing directional means/Welch and positive within-team relationship; Unique is a neutral independent Fisher difference. | Only generated explanation instructions changed. No p-values, formulas, thresholds, findings or progress were changed. |
| Early questions addressed staff in the third person, treated each trio item separately, assumed effects, or joined separate requests. | Employee-facing instructions, item-wording retrieval queries, a three-question theme-pair/angle plan for relationship findings, measurement limitations, and `validate_question_framing`. Final generation reasoning is `medium` on the same `gpt-5-mini` model; chat uses `low`. | Clear causal/two-request constructions are rejected safely without replacing prior content or automatically retrying. The guard allows a descriptive temporal change question. This narrow validator is not a general semantic proof; live review remains necessary. |
| Early outputs inferred recognition frequency or particular workplace events from means. | Explicitly distinguish agreement/satisfaction ratings, reported observations and hypotheses. Prohibit translating mean scores into staff consensus/frequency/events. | Manager feedback remains attributed context, not evidence that a relationship is causal or an intervention worked. |
| An all-team summary grouped purpose/meaning with above-benchmark items even though Q08 was below benchmark. | Explicit per-item above/below comparisons and aggregate-scope instructions require checking each described theme against its own supplied score direction. | This was a semantic failure despite HTTP 200; it is retained in the QA evidence and requires a fresh accepted sample. No underlying score was altered. |
| A response printed internal passage identifiers in prose. | Resolve known inline references to document title/page and retain their verified provenance; reject unknown inline references. | Exact historical snapshots are not rewritten. Existing chat presentation retains readable source names/pages. |
| Some generated text contained invisible control characters. One captured example was a NUL between “employees” and “who”; deleting characters indiscriminately could corrupt a word. | `ordinary_text` treats NUL as a word separator, preserving words; rejects other unreadable controls; allows ordinary paragraph/tab formatting. | No guessed word repair, automatic retry or rewrite of stored historical output, analytical facts or citation metadata. |
| Q00 explanations borrowed broad engagement/outcome research without adequately distinguishing the single satisfaction item. | Prefer retrieved passages explicitly identifying Q00 for single-item Q00 generation/chat; otherwise retain general context with an explicit evidence-limit instruction. Do not rename engagement research as satisfaction research. | The curated corpus/index are unchanged. Multi-item and relationship retrieval still use their full relevant passages; definitions are not fabricated research results. |
| A valid Score Analysis Q00 generation was rejected for repeating a question from an overlapping detection. | Grouped descriptive Score Analysis notes do not receive the detection-overlap question set. Detection nonredundancy still uses same-scope compatible suggestions. | Category generation is not blocked by an unrelated detection constraint. Existing notes and snapshots are preserved. |
| Superseded poor wording could enter new overlapping-finding context. | `Store.related_questions` accepts a prompt-version filter; current generation uses only compatible current-version sibling suggestions. | No snapshot or old prompt version is deleted. Current cache keys remain stable rather than mutually invalidating sibling findings. |
| The initial pair-per-question plan repeated the shared Q04–Q05 question across distinct trios. | When compatible sibling suggestions cover an edge, prefer the current trio's new edges and full three-theme situation. If every edge was covered, explore the distinct full combination with different angles. | This changes AI question planning only, not qualifying/displayed findings, statistical grouping, identities or progress. |
| Growth notes converted lower/higher agreement ratings into fewer conversations/more opportunities. | Strengthened the generated field's schema description and explicit Q11/Q12 measurement instructions; a focused live retest checks the actual output. | Q11/Q12 scores remain exactly as calculated. Conversations can investigate frequency, but mean ratings do not establish event counts. |
| Cumulative notes reached the model, but its questions could stay generic instead of using the latest concrete observation. | Add the latest **included** note as explicit qualitative context and request relevant concrete conversation focus. Filter by the generation's captured note IDs, so a later concurrent note cannot enter an older snapshot. | All notes remain in attributed background. No new note, destructive update or automatic completion is introduced by regeneration. |
| A recognition explanation included a citation to an AACN bibliography page rather than supporting study content. | Exclude retrieved passages beginning with a References-list heading from new model context. Keep substantive passages; do not infer findings from a study title. | PDF/index resources are unchanged. Prior snapshots/citations remain exact historical records. |

Final generation prompt versions are `13-evidence-reviewed-details` (Score Analysis) and `12-evidence-reviewed-notes` (Detection Details/Saved Notes). Chat uses the revised conversational instructions. Prompt-version changes cause normal generation/cache misses for new current output; old snapshots remain available exactly as saved. No code-generated or canned content substitutes for the GWU model.

## Final scenario results

**All final targeted cases passed.** “Passed” below means observed application behavior plus review of the actual content/facts/passages, not just an HTTP status. Tests were representative, not live generation of every detection in all 55 scopes.

| Actual workflow / scope | Final evidence and assessment | Goal Prompt / supporting requirement |
| --- | --- | --- |
| Score Difference, Nursing 2026 Q00 above benchmark and Q04 below | Correct average-rating direction and item/timeframe; three direct questions; no inferred event count, cause or clinical benefit. Q00 sources explain the item rather than borrowing broad healthcare outcome findings. Q04's retest cites substantive Gallup/project guidance, not a bibliography. | §6.5, Score Difference / Detection Details / Suggested Questions; Success Measures, Score-based relevance |
| Connected Weakness, Emergency Services 2025 Q04–Q05–Q07 | Every average below benchmark and positive rating associations accurately described. Q05 includes anyone at work. Later generation explicitly attributes helpful peer support and handoff concerns to manager notes, not statistical proof. | §6.5, Connected Weakness, exploratory questions and Saved Notes |
| Connected Strength, Administration 2022 Q05–Q09–Q12 | Every mean above benchmark; strong positive associations described. Any stronger-than-benchmark comparison is factually supported context, not an extra Fisher qualification rule. Questions explore care, quality and learning together without an intervention forecast. | §§4.5,6.5; Success Measures, Relationship awareness |
| Unique, Nursing 2026 Q00–Q04 and Nursing 2024 Q06–Q12 | Neutral difference in associations; no automatic strength/weakness or causal lever. Actual team/benchmark r are 0.7191/0.6026 and 0.4960/0.6022 respectively (technical evidence, not changed calculations). The latter confirms a weaker relationship can be explained without a Connected threshold. | §§4.6,6.5, Unique Relationship |
| Five Nursing 2026 Score Analysis Notes categories | Overall Satisfaction, Basic Needs, Individual Contribution, Teamwork and Growth all generated real responses through the correct category routes. Mixed item directions checked individually. Final Growth retest says lower/higher **average ratings**, not fewer/more events. | §6.7; Features, IQ12 Notes / Interpretations |
| All-team 2026 summary | All thirteen item directions checked: above Q00/Q01/Q03/Q05/Q07/Q10/Q12; below Q02/Q04/Q06/Q08/Q09/Q11. Describes the aggregate, not every team individually. Earlier wrong-purpose direction was not accepted as a passing sample. | §6.7; Features, Score Analysis scope |
| Overlapping Emergency Services trios Q04–Q05–Q07/Q08/Q10 | Retested questions emphasize voice, mission or coworker connection respectively. New-edge/full-trio planning prevents repeating the same shared recognition/care pair alone. Each question remains one coherent request, with all three themes covered across the set. Similar introductory phrasing is not presented as a new statistical issue. | §6.5, avoid generic repetition; Success Measures, Nonredundancy |
| Chat, five sequential real API turns | Greeting; two-sentence finding explanation; rephrase the displayed second suggestion; shorten the previous reply; reject the claim that improving recognition proves greater satisfaction. Correct scoped facts and conversation history used; no unsolicited statistical report or invented relationship. | §6.6; previously confirmed natural-chat behavior |
| Cumulative Saved Notes / failure recovery | Two synthetic observations persisted. Failed regeneration left the second note and earlier AI intact. Explicit retry regenerated from the existing two notes without resaving/duplicating them. Latest included observation is explicit context; final output names peer support and handoffs as qualitative observations, not proof. | §6.5, Save Notes / regeneration failure / refresh using all notes |
| Exact historical restoration and cache | Associated snapshots compare exactly with saved real payloads; first-note context contains only note 1, second-note context contains notes 1+2. Cached reads and restores consumed **0** GWU calls; no note/status deletion or recomputation on restore. | §6.5, historical icon; confirmed exact-snapshot decision |
| Real Chrome workflow, no intercepted requests | Real cached details/three questions loaded without generation. Enter sent a real greeting; Shift+Enter inserted a newline. Save Notes immediately showed count/confirmation, automatically generated real note-aware content, restored the exact payload, and survived reload. Actual source PDF returned200; complete chat text wrapped; seven assistant messages remained; no JavaScript errors. Final follow-up correctly rephrased the second newly displayed question. | §§6.5–6.6; keyboard/history/citation requirements |

The real browser follow-up was “When during your shift do you feel most satisfied with the company as a place to work?”, correctly referring to the displayed second question about satisfaction during a routine shift. The saved-note output explicitly distinguished the manager's feedback/recognition observation from a causal result. No canned greeting, substituted model output or mock provider was used in these live workflows.

### Source-to-claim checks

- **Gallup: Elements of Engagement, PDF p.1** explicitly lists Q00 separately from Q01–Q12. Final Q00 content uses this definition/context and does not infer patient safety or retention effects from it.
- **Gallup: Elements of Engagement, p.2** and **Project reference: Q12 engagement background, pp.3–5** support the item meanings: recognition, care from someone at work, voice, purpose, quality, connection and development. Project guidance is not mislabeled as an independent empirical study. **Gallup: Interpreting Your Engagement Results, p.2** explicitly discusses the first six elements/foundation, supporting that Basic Needs explanation.
- No clinical effect size, fabricated study or unsupported numerical uplift appears in accepted final samples. No internal passage IDs appear in their prose; identifiers remain metadata for traceability and the UI displays document names/pages.
- An AACN References-list page was explicitly rejected as support for findings about recognition. The final recognition retest uses actual substantive passages. Full passages, rather than the shortened400-character UI previews, were reviewed.

## API accounting and earlier failures

| This expressly authorized follow-up | Count |
| --- | ---: |
| All started SDK calls, conservatively counted | **141** |
| Query embeddings (`text-embedding-3-small`) | **69** |
| Responses (`gpt-5-mini`) | **72** |
| Recorded outcomes |140 |
| Provider HTTP429 |1 |
| Interrupted invocation with no recorded completion |1 |
| Automatic SDK retries |**0** |
| Real browser's share of the above calls |5 |
| Corpus rebuild / re-embedding requests |**0** |

All calls were guarded to `https://gw-sb-05.openai.azure.com/`, API version `2025-03-01-preview`. Final generation uses medium reasoning; chat uses low. These are not new statistical settings.

The total includes diagnostic samples and explicit retests after observed defects, not just final passing cases. Provider rate-limit call44 surfaced a safe application503. Five other recorded503s were local validation failures (duplicate question, causal/multiple-request framing, or unreadable controls), rather than authentication failures. All were preserved as failures in the evidence; subsequent targeted cases passed. There were no recorded401/403 authentication failures.

Invocation93 was interrupted when a temporary test batch was stopped to replace its queued older-code tests. Its provider completion/token usage cannot be recovered. It is **counted as used, never as passed**; subsequent final-code validation independently covered its scope. No result was invented for it.

Returned usage records total **358,753 known tokens**:269,122 Responses input,85,907 Responses output (including model reasoning where reported), and3,724 embedding prompt tokens. No token amount or cost is invented for the interrupted/rate-limited requests. This is not a provider billing statement. The earlier Phase6 allowance of14 requests remains a separate historical record;141 is this follow-up's additional usage, not lifetime application usage.

## Regression and preservation results

- **140 Python tests passed** on final code. Added coverage includes safe inline references, clear causal/double-request rejection with a temporal-change counterexample, bounded encoding repair, compatible sibling versions, descriptive-category generation, Q00/bibliography source selection, distinct-trio planning, and latest-included-note isolation.
- **28 existing Chrome/Playwright tests passed;1 intentionally skipped** in the provider-disabled disposable suite. The skipped real-cache case is not relabeled as a pass in that suite; real cache/reload/restore were separately verified in the actual browser workflow above.
- **1 additional real Chrome integration workflow passed**, with5 GWU calls, no mocked routes, correct keyboard behavior, full wrapping, live Saved Notes, citations, restored content and conversational follow-up.
- TypeScript/Vite production build passed; no frontend source or dependency changes were needed. `pip check` found no broken requirements; existing start/build shell scripts pass syntax checks.
- Offline deployment preflight: **8 canonical CSVs,185 chunks,1536-dimensional normalized embeddings**, verified fingerprints,0 API calls. The final test server was stopped; the user's ordinary server was not restarted or mutated.
- **All60 protected asset hashes remain identical**, including `runtime/iq12.sqlite3`, all survey/roster/metadata CSVs, RAG resources/index and authoritative/supporting documents. No authoritative dataset was regenerated or replaced; reproducibility tests create and remove isolated temporary exports.
- **All55 complete analytical outputs and every original score-summary field match baseline.** The historical score baseline predates earlier approved additive historical-percentile/category fields; those additions are not falsely attributed to this AI task. Counts stay **1,517 internal findings;1,448 displayed detections;1,126 progress items**.
- **34 captured real snapshot payloads compare exactly** with stored immutable data. Two-note historical prefix scopes are correct. Notes/chat did not mark progress; the checked QA scope remains0 addressed. The ordinary application's historical database is byte-identical.

Safe, private, ignored evidence is retained under `runtime/live-v2-acceptance/`: `calls.jsonl`, `call-outcomes.jsonl`, `results.jsonl`, `browser-results.json`, `usage-summary.json`, `preservation.json`, the QA database and screenshot. These contain synthetic QA observations/generated content and safe accounting, not credentials, provider headers or credential dumps. Nothing was copied into the normal application database.

## Requirement disposition and remaining limits

The [127-group matrix](V2_REQUIREMENTS_VERIFICATION.md) now records **125 fully implemented,1 partial,1 pending**. Live acceptance closes V2-068,072,073,074 and087. No remaining local implementation blocker was found after the corrections and final targeted retests.

- **V2-124, partial:** Group05's own manager comprehension/usefulness acceptance remains theirs to give. Agent review is not human-team approval or an additional mandatory formal study. Wording/style preferences and broader scenario sampling remain appropriate review topics.
- **V2-126, pending:** actual clean Linux/Render build, hosted cold start/AI smoke tests and persistence/access verification require later explicit authorization. [Render Free's ephemeral filesystem](https://render.com/docs/free) cannot promise durable hosted SQLite notes/history. No new infrastructure or production feature was invented to hide that limit.
- Model output remains stochastic; schema/phrase checks and accepted samples are not a universal entailment or language-quality guarantee. Transient rate limits, corrupt output and context-size failures remain explicit, with prior content/notes preserved and manual retry available. No automatic retry loop was added.
- Real live scope covers eight distinct finding contexts across Nursing2026/2024, Emergency Services2025 and Administration2022, plus five Nursing categories and the all-team2026 summary. It does not certify generated text for every one of the1,448 displayed detections. No reversed-correlation live example was fabricated; existing numerical/contract fixtures cover that direction.

**Ready for local team review/demo:** yes. **All local feature implementation and this sampled live AI acceptance:** complete. **Unqualified team/hosted sign-off or production readiness:** not claimed. No Git operation, commit, push or Render deployment occurred.

Restart the ordinary backend with `./start.sh` when ready to review these source changes. Existing saved notes/history remain in its normal database; the revised prompt versions will generate new current output as needed while retaining historical snapshots.

## Files changed in this live-validation follow-up

Application: `backend/iq12/ai/service.py`, `backend/iq12/storage.py`.
Tests: `tests/test_phase6_integration.py`, `tests/test_v2_completion.py`.
Documentation: this report, `docs/V2_REQUIREMENTS_VERIFICATION.md`, `docs/ASSUMPTIONS.md`, `docs/VALIDATION.md`, `docs/V2_COMPLETION_REPORT.md`, and `README.md`.

Built/test artifacts and private QA evidence are ignored local outputs. No application architecture, statistics/data-generation source, dataset, RAG file/index, credential accessor, dependency/lockfile, frontend source, Codex configuration, IQ12 Old, GitHub or Render configuration changed in this follow-up.
