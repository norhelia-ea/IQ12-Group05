# Suggested Questions: few-shot revision and validation

Local evaluation, November 15–16, 2026. Active generation model: GPT-5.4 on the existing GWU `gw-sb-05` resource. No deployment or GitHub operation was performed.

## Cause and change

The previous prompt required all three questions to test different workplace mechanisms and instructed the model to choose three `hypothesis_topics` from a team list. For Nursing, that list prominently included workload, shift coordination, handoffs, and communication. The same themes consequently appeared even when a finding called for different employee input. There were no active few-shot question examples in the request.

The current prompt version is `19.12-fewshot-score-preference`. Each generation now receives **two explicitly hypothetical examples for its own detection type** from `backend/iq12/ai/question_examples.json`. Examples cover Score Difference, Unique Relationship, Connected Weakness, and Connected Strength. They demonstrate survey-item and department adaptation, score direction, relationship interpretation, and complementary employee-question purposes. The prompt and context identify them as style guidance, never evidence. Team hypothesis topics are optional, and manager notes remain qualitative context. The three questions may now seek a concrete experience, a refutable context, and an employee priority or valued practice, with theme coverage across a multi-item finding. For Score Difference, the last question now asks for a practical preference instead of another description of the same experience. The existing three-question schema, validators, citations, GWU client, RAG retrieval, and statistical evidence are unchanged.

The API combines Detection Details and Suggested Questions in one structured response. The examples therefore travel in that combined request; Detection Details instructions and output fields were not changed. The details-specific output budget increased from 4,000 to 5,000 tokens after one real response used all 4,000 on reasoning and returned no visible text. IQNotes remains at 4,000. The new prompt version segregates caches while preserving historical snapshots.

## Real before-and-after examples

The baseline questions below are previously saved **real GPT-5.4 outputs**, not simulated answers. Three revised sets came from `analysis/ai_quality_validation/few_shot/theme-diversity-results.json` and the Score Difference set from the targeted `score-preference-result.json`, using the active V2 dataset, existing RAG index, and temporary SQLite. All four outputs completed and passed the application validator. The final version changed only Score Difference question guidance after the four-type round; the other three types were not rerun under that last version label.

### Facilities and Operations · 2026 · Connected Weakness · Q00/Q04/Q05

Baseline (`reference_guided/style_iterations/01-facilities-weakness.json`):

1. If operational workload has felt especially heavy, how, if at all, might that be connected to whether your good work gets recognized?
2. Could scheduling be one factor in whether you feel cared about as a person by your supervisor or someone else at work?
3. If much of your facilities work happens behind the scenes, what role, if any, might that play in how satisfied you feel with the company as a place to work?

Revised:

1. What in the last seven days best reflects how noticed or valued you have felt at work?
2. How, if at all, does work that happens away from others fit with how recognized or cared about you feel in your role?
3. Which part of working in Facilities and Operations matters most to your satisfaction here?

The revision removes automatic workload/scheduling assumptions. The first two questions still overlap on recognition, so diversity remains a review item.

### Nursing · 2026 · Connected Strength · Q00/Q07/Q12

Baseline (`reference_guided/style_iterations/08-nursing-strength.json`):

1. When workload feels manageable for you, what difference, if any, do you notice in your willingness to speak up at work?
2. Which parts of shift coordination, if any, seem to make it easier for you to learn and grow at work?
3. How, if at all, does communication during handoffs connect with your overall sense of this company as a place to work?

Revised:

1. When have you felt that your clinical judgment was taken seriously in a way that stood out to you?
2. Where, if anywhere, do care planning discussions feel most open to your input while stretching your skills?
3. Which part of your workplace experience here matters most to your sense that this is a good place to work?

The revision centers employee voice, learning, and satisfaction rather than automatically suggesting workload, shifts, and handoffs.

### Nursing · 2026 · Unique Relationship · Q00/Q01

Baseline (`reference_guided/style_iterations/06-nursing-unique.json`):

1. When workload shifts during a busy period, how, if at all, does that relate to how clear your expectations feel?
2. Which parts of shift handoffs, if any, seem most connected with whether this feels like a good place to work for you?
3. How, if at all, do communication patterns on your unit connect for you with both overall satisfaction and clarity about expectations?

Revised:

1. How, if at all, does your sense of this company as a place to work connect with how clear your expectations feel in Nursing?
2. Where in your patient care work, if anywhere, do your expectations feel clearer than your overall workplace experience would suggest?
3. What would you want your leader to understand first about your experience of working here when your expectations at work feel unclear?

The new set asks about the measured themes and an exception. Its third question could be read as presuming unclear expectations; a future human review should decide whether to revise that phrasing.

### Nursing · 2026 · Score Difference · Q04

Baseline (`reference_guided/style_iterations/07-nursing-score.json`):

1. How, if at all, might workload during patient care make recognition of your good work easier to notice or easier to miss?
2. When, if ever, do handoffs or shift changes seem to leave your good work less visible for recognition?
3. Which communication moments, if any, feel like the best fit for recognition of your good work on the unit?

Revised:

1. What, if any, recognition or praise has felt meaningful to you in the last seven days?
2. Where in your nursing work does good work feel easier for others to notice, if anywhere?
3. How would you prefer good work to be acknowledged in your day-to-day nursing role?

The revision respects Q04's seven-day wording and avoids presuming workload or handoffs. Its third question now seeks a practical preference rather than another account of past recognition. Because this is a single-item finding, all three still discuss recognition, but ask about experience, visibility, and desired acknowledgment.

## Evaluation and limitations

A separate GPT-5.4 judge scored the anonymized baseline and revised three-question sets from 1 to 5 using the supplied statistical facts. This is a **screening rubric, not independent human approval**. It preferred the revised set in all four selected comparisons after the targeted Score Difference revision.

| Rubric dimension | Saved baseline mean | Revised mean |
|---|---:|---:|
| Statistical accuracy | 2.75 | 4.25 |
| Detection relevance | 3.25 | 4.75 |
| Diversity among questions | 3.50 | 3.75 |
| Healthcare context | 3.75 | 3.50 |
| Manager actionability | 3.50 | 4.25 |

The results support better evidence alignment and detection relevance in these four samples. Diversity improved only modestly; the judge still flagged theme overlap in Facilities and Score Difference. Healthcare-context scores fell slightly because the revised questions removed several speculative work scenarios. The judge found no unsupported factual claims or causal overstatements in the revised selected sets. A team member should review the questions for naturalness and managerial usefulness before treating the style as final. Four cases from two teams and one year cannot establish performance across all 55 team/year combinations. The same model generated and judged the outputs, which can bias the rubric.

A separate Saved Notes case under the preceding `19.11` version used a synthetic manager observation about recognition during equipment rollouts. Its generated questions referred to that topic as an open possibility, the application accepted the output, and it retained three existing RAG citations (`saved-note-current.json`). The final `19.12` edit addressed only Score Difference, not this Connected Weakness note path. This is evidence of note-context handling for one case, not proof that all notes will produce useful questions. One earlier note test was rejected by the existing Detection Details causal-language guard; no historical record was overwritten and no automatic retry occurred.

The four-type round used four embeddings, four generations, and four evaluation Responses calls. The subsequent Score Difference revision used one of each; the saved-note case used one embedding and one generation. Across all iterations in this task, GWU returned 18 embeddings, 18 generation responses, and 14 evaluation responses; one initial embedding attempt failed locally at DNS resolution before reaching GWU. No HTTP 429 or authentication error occurred. Earlier iterative results and the exact sanitized request/usage ledgers are in `analysis/ai_quality_validation/few_shot/`. The evaluation script is `scripts/manual_question_quality_eval.py`; it requires `--run`, bounds each request type, forbids overwriting result files, checks `gw-sb-05`, disables SDK retries, and uses temporary SQLite. Re-run only with a new `--output` name and explicit authorization for live usage.

Offline regression: full Python suite passed after the four-type revision; the targeted Score Difference edit and its live case passed afterward. Statistical code, datasets, RAG documents/index, frontend, IQNotes prompt/cache, chat, reports, and historical outputs were not modified.
