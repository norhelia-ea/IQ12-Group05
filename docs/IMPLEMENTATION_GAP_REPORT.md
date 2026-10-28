# IQ12 2.0 — Implementation Gap Report

Review date: 2026-10-24. **Current-code review, documentation-only.** Read with [Decision Register](DECISION_REGISTER.md) and [Completion Roadmap](COMPLETION_ROADMAP.md). No fixes, migrations, datasets, existing documentation, GitHub or Render settings were changed.

## Verdict and counting method

**Goal Prompt Complete: No. Final Demo Ready: not yet signed off or currently verified.** A functioning local prototype and historical successful AI/browser checks exist. A controlled preview can be appropriate after preflight and disclosure, but it is not an unqualified final-demo or hosted-delivery acceptance. Production readiness is outside the Goal Prompt unless separately requested.

| Status | Checks |
| --- | --- |
| Complete | 105 |
| Partial | 26 |
| Missing | 5 |
| Deviates | 3 |
| Not Verified | 9 |
| Total | 148 |

These are **148 normalized acceptance checks**, not the number of imperative sentences in the source and not a statistical completion percentage. G001–G109 cover the primary Goal Prompt; F001–F026 preserve applicable complementary feature detail; X001–X013 cover later explicit user improvements and delivery verification. Related parent/detail checks are intentionally traceable and may overlap in scope. Each row has one status; repeated Definition of Done wording is mapped back to these same rows rather than recounted. Counts alone do not weight impact: an unresolved evidence policy can matter more than several completed visuals.

- **Complete:** required mechanism/artifact is present in current code with inspected evidence; where tests exist they are identified. This does not mean a fresh test/live deployment ran in this review.
- **Partial:** meaningful implementation exists but coverage, behavior or an acceptance policy is incomplete.
- **Missing:** no implementation of the specific applicable interaction was found.
- **Deviates:** current behavior directly differs from an operative written requirement; approval is not inferred.
- **Not Verified:** current runtime/quality/approval/delivery evidence is insufficient; this is not a fabricated failure.

Pending decisions are not automatically confirmed specification violations. A previously documented choice is not automatically approved. No requirement for production SSO, a vector database, a semantic-verification model, forecasts, real data, HRIS, or Action Manager is invented.

## Evidence actually checked in this review

1. Re-read current frontend selection/cache/save/chat/Home/Score Analysis paths, backend detector/data/storage/API/AI/RAG/configuration, relevant tests, deployment scripts, supplied primary/complementary requirements and existing decision/verification documents. CA was initially absent, then supplied by the user at `Codex Assumption.docx`; it has now been reviewed and its 68 distinct prior IDs reconciled below.
2. Read-only checks of all eight synthetic files passed manifest SHA-256 comparison and current structural loading validation: Willowmere 1,000 employees/5,000 rows; independent benchmark 20,069/100,345.
3. Packaged RAG metadata fingerprint matched the original curated PDFs; all 185 chunks matched fresh page-local text extraction exactly; numeric vector shape 185 x 1,536 and finite values passed. No index rebuild, embedding query or credential read occurred.
4. Existing detector evaluated in memory for all 55 team/year cases: 18 shortfalls; tiers .05:16/.10:13/.15:11/.20:15; maximum question count 38; nine runs differ under the explicitly illustrative all-question ceiling policy. No coverage-report-writing script was executed.
5. Inspected test definitions and historical records, **did not rerun pytest/Playwright/build/notebooks**, start a server, inspect credential values, make API requests or access GitHub/Render. Historical reports are evidence of prior runs, not new results. `docs/RENDER.md` §Verification performed reports 55 Python passes and production build/clean-copy checks; `docs/CHAT_BEHAVIOR.md` §Verification reports 14 browser passes with one cache-dependent skip and representative live chat. No skipped test was filled with fabricated output.

## Confirmed current gaps versus policies and older resolved issues

| Finding | Current evidence and classification | Required correction / acceptance |
| --- | --- | --- |
| F-01 — visible suggestions absent from chat | Code-confirmed functional gap: service.py context/facts includes no generated questions; ChatInput supplies message/question only; GP §6.6. | Provide the authorized displayed-generation context and verify second-question references; G087. Not solved merely by history tests. |
| F-02 — Home activity omits interactions | Code-confirmed functional gap: main.py:148 reads current issue_status only, not messages or generation/refresh events; FE Home. | Track the required interaction types with team/year scope and correct limits; F005. Apply authorized scope filters before LIMIT, not after it. |
| F-03 — stale feedback-derived display | Code-confirmed path, not fresh browser reproduction: main.tsx:242 deletes only active.id; cached lookup miss never clears old generation; Score Notes have no invalidation/refresh. | Invalidate/rekey all affected representations and notes against current feedback/context; G089/X012. Preserve old saved history rather than rewriting it. |
| F-04 — stale save response after switching scope | Code-confirmed race path: saveStatus() applies setAnalysis(result) unconditionally. Chat has a guard, status saves do not. | Snapshot/validate response scope before applying to UI; old authorized save can remain attached to its original scope; X012. |
| F-05 — Home does not resume exact work | Code-confirmed navigation gap: goProgress resets pattern to -1/Q00; handlers may set question but not original finding/chat. | Restore exact finding/thread for resume links without breaking ordinary question-first navigation; F006. |
| F-06 — incomplete evidence header | Newly rechecked gap: payload has team/year, evidence modal renders type, benchmark and alpha but no explicit team/year header. | Render existing scope metadata; G042. No new statistic needed. |
| F-07 — validation warning handling | Code-confirmed gap: assert-based input validation fails without structured manager-readable warnings; GP §4.1. | Reject bad data with safe actionable diagnostics; no imputation or formula changes; G013. |
| P-01 — evidence adequacy | Current reachable-only tier selection is a documented interpretation, not proven correct/incorrect intent. | Resolve DEC-01 before altering method; G015. |
| P-02 — distinctness and progress parents | Sign-only exception/first parent mapping are present and tested, but specific team approval not established. | Resolve DEC-02–DEC-04; G035–G037. Do not call an arbitrary new correlation cutoff a bug fix. |
| Already resolved/present | Natural greetings, Enter/Shift+Enter/IME, message wrapping, title/page citations, saved citation metadata, stale-chat reply guard and packaged index are in current files. | Retain and regression-test; X001–X008. Do not repeat earlier absent implementation as a new defect. |
| Scope/quality questions | Source exclusions, context window, thread sharing, retrieval adequacy and semantic question quality require acceptance. | Use DEC-10–DEC-16, not an assumption that every omitted source or absent production feature is a mandatory defect. |

## Full requirement matrix

Code references use paths relative to the repository root. Short names in decision rows resolve as follows: `analytics.py` = `backend/iq12/analytics.py`; `main.py` = `backend/iq12/main.py`; `data.py` = `backend/iq12/data.py`; `storage.py` = `backend/iq12/storage.py`; `ai/service.py` / `service.py` = `backend/iq12/ai/service.py`; `ai/rag.py` = `backend/iq12/ai/rag.py`; `generator.py` = `data_generation/generator.py`; `main.tsx` = `frontend/src/main.tsx`; `components.tsx` = `frontend/src/components.tsx`; `style.css` = `frontend/src/style.css`. Line numbers refer to this reviewed workspace snapshot; named functions remain the durable anchors.

### Primary Goal Prompt

| ID | Requirement / original source | Status | Current implementation / test evidence | Missing, inconsistent or unverified work; recommended correction |
| --- | --- | --- | --- | --- |
| G001 | GP §§1–2 — Exploratory manager support; fictional healthcare pilot; no automated managerial decisions. | Complete | backend/iq12/ai/service.py:31 SYSTEM; frontend/src/main.tsx:51 App | Keep boundaries; live wording quality is assessed separately. |
| G002 | GP §2; §10 — Use the primary Goal Prompt over conflicting older methods, constraints and mockups. | Complete | backend/iq12/analytics.py:25 fisher, :37 connected_qualifies; docs/ASSUMPTIONS.md, Statistical methodology | No correction: old multiplicity/bootstrap requirements are superseded. |
| G003 | GP §2 AI Integration — Use real GWU Azure OpenAI for required AI functions; no production mock fallback. | Complete | backend/iq12/ai/client.py:7 azure_client; backend/iq12/ai/service.py:151 generate, :185 chat | Keep real integration; current live verification is G103. |
| G004 | GP §2 AI Integration — Report missing configuration/API errors explicitly rather than simulate output. | Complete | backend/iq12/ai/client.py:7, :26 safe_error; backend/iq12/main.py:40 ai_error; tests/test_api.py::test_ai_unavailable_is_explicit_not_mocked | Retain sanitized failure handling. |
| G005 | GP §2 Source-of-truth rules; §9 — Record assumptions and obtain decisions on consequential ambiguities. | Partial | docs/ASSUMPTIONS.md opening and sections; Codex Assumption.docx §§3–9 | Existing narrative does not prove approval; resolve DEC-01–DEC-25. |
| G006 | GP §3 — Exactly one Willowmere organization, eleven named teams, 1,000 stable employees, five annual waves. | Complete | data_generation/generator.py:14 generate, :71 validate; backend/iq12/config.py; tests/test_data.py | Read-only validation passed: 5,000 rows; preserve assets. |
| G007 | GP §3 Q00–Q12 table — Preserve all thirteen question wordings, hierarchy labels and Q00 separation. | Complete | backend/iq12/config.py WORDING/HIERARCHY; data_generation/generator.py:66; Goal Prompt table | Canonical metadata used across data/API; visual label Individual Contribution maps from Individual. |
| G008 | GP §3; §5.3 — Generate Q00 as its own item, not an average of Q01–Q12 or a hierarchy-derived item. | Complete | data_generation/generator.py:42–54; docs/ASSUMPTIONS.md, Data generation | Own item is implemented; interpretation of shared latent influences is DEC-07. |
| G009 | GP §4 opening — Deterministic analysis layer separate from frontend, AI and RAG; shared calculation functions. | Complete | backend/iq12/analytics.py; backend/iq12/data.py:33 analysis; tests/test_statistics.py | Do not replace formulas or let the LLM qualify detections. |
| G010 | GP §4.1 — Benchmark means and Pearson correlations use pooled individual responses from the separate twenty organizations, excluding Willowmere. | Complete | backend/iq12/data.py:17–34; backend/iq12/analytics.py:41 candidates | Do not substitute role-matched percentile units for the detection benchmark. |
| G011 | GP §4.1 — Use the selected team/year and equivalent benchmark year; do not pool survey years. | Complete | backend/iq12/data.py:24 selected, :29 benchmark_year, :33 analysis | Year-specific selections are implemented. |
| G012 | GP §4.1 — Expose sample sizes, selected scope and benchmark population in analysis/evidence outputs. | Complete | backend/iq12/analytics.py:12, :26, :153; backend/iq12/main.py:133 evidence | API supplies scope; modal presentation gap is G042. |
| G013 | GP §4.1 missingness — Validate invalid/missing responses explicitly and issue useful validation warnings; never silently impute. | Partial | data_generation/generator.py:71 validate uses assert; backend/iq12/data.py:9 loader; frontend/src/api.ts error handling | Convert bare assertions into safe structured diagnostic errors; preserve rejection/no imputation. |
| G014 | GP §4.2 — Use only alpha .05, .10, .15, .20, evaluated in order; never lower r>.70 or exceed .20. | Complete | backend/iq12/analytics.py:8 TIERS, :84 choose_tier; tests/test_statistics.py | Numeric ladder is correct; adequacy policy is separate. |
| G015 | GP §4.2 versus §8 — Select the strictest team/year tier providing adequate useful coverage. | Partial | backend/iq12/analytics.py:98 reachable; tests/test_statistics.py::test_unreachable_zero_coverage_does_not_force_relaxation | DEC-01 must confirm the reachable-questions-only interpretation; a passing implementation test is not approval. |
| G016 | GP §4.2 — Retain raw p-values, active tier and first qualifying tier internally. | Complete | backend/iq12/analytics.py:148–154; backend/iq12/main.py:133 evidence | Fields are returned; no statistical correction proposed. |
| G017 | GP §§4.2, 4.9; §8 — Manager-facing detection labels/summaries omit p-values, confidence tiers and significance labels. | Complete | backend/iq12/main.py:72 public_finding; backend/iq12/ai/service.py:88 facts_for; frontend/src/components.tsx:191 typeDescriptions | Internal diagnostics remain separate; generated wording evaluation is G081. |
| G018 | GP §§4.2, 4.7 — Report coverage by question, team, year and detection type. | Partial | scripts/coverage_report.py reports question totals plus run-level type totals, not the joint question-by-type table | Add joint breakdown without changing inventory or data. |
| G019 | GP §§4.2, 4.7; §8 — Retain/report shortfalls and uneven counts rather than plant or trim findings to a fixed count. | Complete | backend/iq12/analytics.py:153 coverage_shortfall; scripts/coverage_report.py; docs/VALIDATION.md, Statistical and application tests | Read-only recomputation confirms 18/55 shortfall runs and maximum 38 findings for a question; not a hard upper-cap failure. |
| G020 | GP §4.2 — Apply one chosen evidence tier consistently within the team/year run. | Complete | backend/iq12/analytics.py:146–152 | Common active tier implemented; connected qualification remains direction/r threshold only. |
| G021 | GP §4.3 — Calculate two-sided Welch statistic, sample variances/sizes, degrees of freedom, means, gaps and p-value. | Complete | backend/iq12/analytics.py:11 welch_from_summary; tests/test_statistics.py::test_welch_matches_independent_reference | Preserve formula and edge handling. |
| G022 | GP §4.3 — Qualify Score Difference against the selected active alpha. | Complete | backend/iq12/analytics.py:76 qualifies; :147 selected inventory | Formula application is present; DEC-01 concerns tier selection, not Welch. |
| G023 | GP §4.3; §6.3 — Show descriptive gap/direction even when no score detection qualifies. | Complete | frontend/src/main.tsx:654–730; backend/iq12/data.py:49–54 | Descriptive-only score comparison remains available. |
| G024 | GP §4.4 — Connected Weakness: every question below benchmark and every pairwise team r strictly > .70. | Complete | backend/iq12/analytics.py:37, :63–72; tests/test_statistics.py::test_connected_requires_strict_positive_edges_and_every_score_direction | No t-test/Fisher qualification gate. |
| G025 | GP §4.5 — Connected Strength: every question above benchmark and every pairwise team r strictly > .70. | Complete | backend/iq12/analytics.py:37, :63–72; tests/test_statistics.py | Preserve positive strict boundary and all trio edges. |
| G026 | GP §§4.4–4.5 — Retain Welch evidence per connected question without requiring its p-value to pass. | Complete | backend/iq12/analytics.py:46, :51–52, :151; tests/test_statistics.py::test_real_pipeline_retains_connected_candidates_without_score_test_gate | No added score threshold. |
| G027 | GP §4.6 — Compare independent team/benchmark correlations using two-sided Fisher r-to-z and sample-size standard error. | Complete | backend/iq12/analytics.py:25 fisher; tests/test_statistics.py::test_fisher_uses_independent_correlation_standard_error | Preserve formula. |
| G028 | GP §4.6 — Retain team/benchmark r, difference, n, z, standard error and p-value; handle undefined cases explicitly. | Complete | backend/iq12/analytics.py:25–34; tests/test_statistics.py::test_fisher_undefined_results_are_explicit | No silent clipping of perfect correlations. |
| G029 | GP §4.6 — Do not bootstrap, correct across pairs, or invent a separate practical-difference cutoff. | Complete | backend/iq12/analytics.py:25, :57–62 | Current implementation follows the primary override; older sources do not mandate a change. |
| G030 | GP §4.6; §6.5 — Unique Relationship can be stronger, weaker or reversed; it is not inherently good/bad. | Complete | backend/iq12/ai/service.py:36; frontend/src/components.tsx:198 | Keep neutral descriptions. |
| G031 | GP §4.7 — Systematically consider all thirteen scores, all pairs and eligible trios. | Complete | backend/iq12/analytics.py:54–72 itertools.combinations | No named pair targeting. |
| G032 | GP §4.7 — Connected findings contain two/three questions; Unique Relationship is pairwise. | Complete | backend/iq12/analytics.py:57, :63 | Current constraints are explicit in candidate generation. |
| G033 | GP §4.7 — Count each qualifying detection toward every involved question before progress deduplication. | Complete | backend/iq12/analytics.py:80 coverage | Question chip finding counts and issue progress are deliberately different metrics. |
| G034 | GP §§4.7–4.8 — Retain every qualifying result internally before applying display/progress policy. | Complete | backend/iq12/analytics.py:147–154; backend/iq12/main.py:129 | All qualified records remain; not all are navigable (G037). |
| G035 | GP §4.8 distinct issues — Deduplicate progress while preserving separate overlapping patterns. | Partial | backend/iq12/analytics.py:105 map_issues; tests/test_statistics.py::test_duplicate_representations_share_issue_without_deleting_inventory | DEC-03: confirm contained-pair/trio mapping and first-parent ordering; do not silently redefine issue meaning. |
| G036 | GP §4.8 meaningful additional context — Retain a Unique Relationship when it adds a genuinely distinct dynamic. | Partial | backend/iq12/analytics.py:120 distinct_reversal | DEC-02: sign reversal is the only implemented exception under a connected parent; same-sign distinctness needs an agreed policy. |
| G037 | GP §4.8 qualification/display/progress separation — Connected display priority must not erase meaningful additional relationship access. | Partial | frontend/src/main.tsx:153 relationshipPatterns excludes non-primary Unique Relationship | DEC-02/DEC-04: distinguish selectable findings from issue accounting; keep all internal records. |
| G038 | GP §4.8; §6.3 — Score Difference appears in the selected question overview rather than a relationship network. | Complete | frontend/src/main.tsx:158 scoreFinding, :160 active | Score-first flow is implemented. |
| G039 | GP §4.8; §6.6 — Compute overall/question progress from distinct issues; mark/reopen without duplicate increments. | Complete | backend/iq12/main.py:77 progress_payload; frontend/src/components.tsx:7; tests/test_api.py::test_end_to_end_results_evidence_and_persisted_progress | Counting mechanics exist; parent policy remains DEC-03. |
| G040 | GP §4.8; §9 — Test overlap deduplication, separate trios, sign reversals and candidate preservation. | Complete | tests/test_statistics.py::test_overlapping_trios_remain_separate_and_reversed_relationship_is_distinct | Tests exist; extend to the approved meaningful-context policy, not just current policy. |
| G041 | GP §4.9 — Provide dimmed compact internal-evidence modal. | Complete | frontend/src/main.tsx:1543 evidence Modal; :1712 Modal | Presentation exists; header scope detail is G042. |
| G042 | GP §4.9 scope fields — Show explicit team, survey year, detection type and question IDs in the evidence modal. | Partial | backend/iq12/main.py:139 payload contains scope; frontend/src/main.tsx:1550 evidence-intro renders type/benchmark/alpha but no explicit team/year | Add a clear team/year header using existing payload; this is not a formula change. |
| G043 | GP §4.9 — Show score means/gap, n, variances, Welch t, df, p and active tier in diagnostics. | Complete | frontend/src/main.tsx:1550–1594; backend/iq12/main.py:139 | Traceable fields are implemented. |
| G044 | GP §4.9 — Show all connected edges, strict r threshold, benchmark r and question-level score evidence. | Complete | frontend/src/main.tsx:1598–1623; backend/iq12/analytics.py:65–69 | Existing modal renders edge evidence and rule caption. |
| G045 | GP §4.9 — Show Fisher comparison evidence and keep descriptive gaps separate from detections. | Complete | frontend/src/main.tsx:1598; backend/iq12/analytics.py:25; frontend score overview | Implemented; role access policy is DEC-09. |
| G046 | GP §5 opening; §5.4 — Separate standalone Willowmere and benchmark notebooks/output folders. | Complete | data_generation/willowmere/generate.ipynb; data_generation/benchmark/generate.ipynb; tests/test_data.py::test_generation_notebook_is_standalone_and_exports_exactly_four_csvs | Artifacts exist; execution reproducibility is G064. |
| G047 | GP §5.1 — Willowmere has one organization, eleven teams, 1,000 employees and 5,000 rows. | Complete | data_generation/generator.py:71 validate; authoritative CSVs; read-only DataRepository validation | Counts independently checked in this review. |
| G048 | GP §5.1 — Use exactly the named eleven teams with varied staffing and no subteams. | Complete | backend/iq12/config.py TEAMS; data_generation/generator.py:10, :37–39 | Exact chosen allocation needs rationale/signoff (DEC-06), not automatic regeneration. |
| G049 | GP §5.1 — Export exactly four Willowmere CSVs with exact column names/order and no duplicated descriptive metadata. | Complete | data_generation/generator.py:63–67, :74–79; data_generation/MANIFEST.json | Eight total CSV checksums matched; preserve files. |
| G050 | GP §5.2 — Benchmark contains twenty other organizations, eleven teams each, 800–1,200 employees each, approximately 20,000 total. | Complete | data_generation/generator.py:29–33, :100–103; read-only validation | 20,069 employees and 100,345 employee-year rows checked. |
| G051 | GP §5.2 — Benchmark four-file schema includes age and no extra columns; question metadata matches Willowmere. | Complete | data_generation/generator.py:60–67, :74–79 | Age distribution choice is DEC-08. |
| G052 | GP §§5.1–5.2 — Preserve exact canonical question wordings/hierarchy and stable anonymous identifiers. | Complete | backend/iq12/config.py; data_generation/generator.py:40, :66, :97–99 | Implemented in both datasets. |
| G053 | GP §5.2 — Globally separate organization/team/respondent IDs and valid foreign keys. | Complete | backend/iq12/data.py:19–21; data_generation/generator.py:85–96 | Read-only validation confirms separation. |
| G054 | GP §§5.1–5.2 — Stable roster/team assignments, exactly one response per employee/year, no missing waves/turnover/transfers/nonresponse. | Complete | data_generation/generator.py:48, :84–89 | Read-only validation passed. |
| G055 | GP §5.3 — Integer 1–5 values and all five categories represented for each item; varied team/org/year responses. | Complete | data_generation/generator.py:54, :89–92; current CSVs | Structural variability checked; human plausibility is G060. |
| G056 | GP §5.3 documented assumptions — Document the response process, thresholds, generation parameters and limitations with justification. | Partial | data_generation/generator.py:24–54; docs/ASSUMPTIONS.md, Data generation; notebook configuration cells | Parameters are visible in code, but substantive reasons for numeric values are incomplete; DEC-05–DEC-08. |
| G057 | GP §5.3 temporal variation — Generate changing annual responses with persistent employees and modest year effects. | Complete | data_generation/generator.py:47–54; notebook Descriptive summaries | Mechanism exists; do not infer real intervention effects. |
| G058 | GP §5.3 — Do not impose hierarchy factors, derive items from each other, or copy Willowmere outcomes into benchmark. | Complete | data_generation/generator.py:19, :24, :42–54 | Independent draws, exchangeable loadings and no detector import are visible; no claim to prove all historical experimentation. |
| G059 | GP §5.3; §8 — Do not force higher benchmark scores, tune with detector output or plant predetermined demo findings. | Complete | data_generation/generator.py imports/generate; scripts/coverage_report.py is separate and does not regenerate | Primary Goal Prompt overrides BC/PS desire for designed findings; no retuning authorized here. |
| G060 | GP §5.3 plausible generation — Establish that the chosen latent/ordinal distributions are plausible enough for the intended demonstration. | Not Verified | docs/ASSUMPTIONS.md, Data generation; generator.py:24–54; prior audit D02–D05 | DEC-05–DEC-08: review model rationale/distributions; no domain plausibility signoff found. |
| G061 | GP §5.4 — Notebooks contain the eleven required configuration/creation/validation/summary/export sections. | Complete | Both generate.ipynb markdown sections 1–11; generator.py:139–162 | Sections exist; stages inspect a population generated once, a documented technical organization. |
| G062 | GP §5.4 — Generation notebooks contain no correlations, inference, percentiles or detector evaluation. | Complete | Standalone embedded generation code; tests/test_data.py; generator.py:130 write_notebooks | Detector remains only in downstream analysis/QA. |
| G063 | GP §5.4 — Validate schemas, counts, identifiers, stable assignments, no missingness, integer values and categories. | Complete | data_generation/generator.py:71 validate; tests/test_data.py | Current authoritative dataset validation passed; future-input diagnostics remain G013. |
| G064 | GP §5.4; §8 — Fresh independent notebook execution reproduces exactly the authoritative eight CSVs. | Not Verified | tests/test_data.py::test_generation_notebook_is_standalone_and_exports_exactly_four_csvs; docs/VALIDATION.md, Completed foundations | Historically reported successful; not re-executed in documentation-only review. Re-run in isolated temporary outputs after approval. |
| G065 | GP §5.4; §7 — Refuse unintended overwrite of existing data/notebooks. | Complete | data_generation/generator.py:119 export; notebook section 11; scripts/generate_data.py | Preservation guards exist; none invoked to write data here. |
| G066 | GP §5.4; §9 preimplementation gate — Establish specific prior approval of the data-generation design, not merely approval to start development. | Not Verified | docs/ASSUMPTIONS.md opening; Codex Assumption.docx §11; user's broad implementation authorization | No design-specific approval ledger found. Record historical evidence if available; do not invent retroactive approval or call broad authorization absent. |
| G067 | GP §6.1 — Use warm off-white, muted olive/forest/sage, editorial headings, compact restrained charts and panels. | Complete | frontend/src/style.css:1 :root; frontend/src/components.tsx | Core visual direction implemented; detailed branding/label-color departures are F022–F023. |
| G068 | GP §6.1; later sizing instruction — Maintain compact responsive interface and consistent layout after user requested original scale restored. | Complete | frontend/src/style.css; frontend/e2e/layout.spec.ts; docs/LAYOUT_READABILITY.md opening Current status | Do not reintroduce superseded enlargement as a missing 16px requirement. |
| G069 | GP §6.2 — Provide page title, team/year filters, team-results route, overall/question progress and Q00–Q12 selector. | Complete | frontend/src/main.tsx:431–645 | Required dashboard structure present. |
| G070 | GP §6.3 — Selecting a question opens full wording, score/benchmark/gap/percentile and historical overview first. | Complete | frontend/src/main.tsx:569 selection sets pattern=-1; :654 comparison | Question-first implementation present; workflow.spec.ts exercises navigation. |
| G071 | GP §6.3 — Qualifying score findings get active context; nonqualifying questions remain descriptive without invented detection. | Complete | frontend/src/main.tsx:158 scoreFinding; :725 descriptive text | No fabricated score detections. |
| G072 | GP §6.3 — Previous/Next/Return controls browse one selected question's relationship detections. | Complete | frontend/src/main.tsx:750–774 | Navigation implemented; hidden Unique Relationship policy is G037. |
| G073 | GP §§6.2–6.3 — Retain top filters/progress/question selector while moving between detection states. | Complete | frontend/src/main.tsx:517–645; pattern changes do not replace upper sections | This does not establish a requirement for sticky-on-scroll controls. |
| G074 | GP §6.4 — At most three network nodes, all required trio edges; no 13-node relationship graphic. | Complete | frontend/src/components.tsx:208 Network; backend/iq12/analytics.py:65 | Home correlation heatmap is a separate permitted feature, not a forbidden relationship graphic. |
| G075 | GP §6.4 — Node IDs, concise labels and full wording accessible nearby/on hover. | Complete | frontend/src/components.tsx:299–325 Network | Rendered labels and SVG titles exist. |
| G076 | GP §6.4 — Show team/benchmark correlations and direction/score context without labeling Unique Relationship inherently weak. | Complete | frontend/src/components.tsx:253–324; :191 typeDescriptions | Core numeric comparison present; exact strength-label colors are F022. |
| G077 | GP §6.4 — Keep overlapping patterns separate rather than merge shared questions into large graphs. | Complete | frontend/src/main.tsx:153, :739; analytics.py map_issues preserves records | Individual connected patterns remain selectable. |
| G078 | GP §6.5 — Label every displayed finding with one of four types and concise plain-language explanation. | Complete | frontend/src/components.tsx:191 typeDescriptions, :201 TypeBadge; main.tsx:640 | No additional significance labels in normal view. |
| G079 | GP §6.5 — Provide What This Means, Why It Matters and Potential Impact using selected analytical facts. | Complete | backend/iq12/ai/service.py:10 GeneratedDetails; frontend/src/main.tsx:799–829 | Impact is qualitative; no invented numerical uplift. |
| G080 | GP §6.5 — Use actual engagement/healthcare RAG passages for contextual explanations. | Complete | backend/iq12/ai/rag.py CORPUS/retrieve; service.py:115 context | Pipeline present; corpus and relevance acceptance are DEC-14/DEC-15. |
| G081 | GP §6.5; SC Practical metrics — Establish claim-to-source grounding, appropriate noncausal wording and question quality across all four detection types. | Not Verified | service.py:31 SYSTEM and schema validation; docs/VALIDATION.md, Real AI verification | Representative historical successes are not a full quality evaluation. Approve a bounded human-reviewed matrix; no extra classifier is mandated. |
| G082 | GP §6.5 — Exactly three distinct question strings per successful displayed generation. | Complete | service.py:15, :173; tests/test_ai.py::test_exactly_three_suggestions_contract | Structure/within-set distinctness is enforced; cross-finding novelty is G084. |
| G083 | GP §6.5 — Pass type, question wordings, directional means and correlations; instruct direct single-idea exploratory questions, strengths to sustain and neutral unique dynamics. | Complete | service.py:31 SYSTEM, :88 facts_for, :163 generation input | Prompt/data mechanism present; actual quality acceptance is G081, not a guarantee. |
| G084 | GP §6.5; SC Nonredundancy — Avoid repeated generic questions across overlapping detections. | Partial | service.py:115 context, :163 generation, :173 checks only current three strings | No prior/neighbor suggestion comparison or context; DEC-16 defines acceptance without introducing statistical thresholds. |
| G085 | GP §6.5 — Allow refresh and clearly show which detection suggestions relate to. | Complete | frontend/src/main.tsx:909–945; generate(true) | Control implemented; coupled regeneration policy is DEC-13. |
| G086 | GP §6.6 — Chat receives authorized selected team/year/question/detection, analysis facts and available research. | Complete | backend/iq12/main.py:197 chat; service.py:126 chat_context | Selected-question membership and team name validated by backend. |
| G087 | GP §6.6 explore suggestions — Chat can discuss the three suggestions currently visible, including a reference to the second one. | Partial | service.py:115–139, :190–194; schemas.py ChatInput contains message/question only | Displayed suggestions are not supplied/read into chat context. Add trusted generation context; test before any live call. |
| G088 | GP §6.6 qualitative feedback — Allow saved conversation feedback to influence later grounded questions without treating it as causal evidence. | Complete | backend/iq12/main.py:179, :206, :220; service.py:123 | Saved notes flow exists; automatic transfer from chat remains DEC-11. |
| G089 | GP §6.6 contextual correctness — Do not present stale generated explanations after the shared feedback changes. | Partial | frontend/src/main.tsx:175–199, :242–247, :1237 | Defect F-03: only active generation is cleared; related cached views and Score Notes can remain stale. |
| G090 | GP §6.6 historical status — Save/reopen addressed status and retain timestamped status history; completion is managerial review, not proof of improvement. | Complete | backend/iq12/storage.py:38 update_status; frontend/src/main.tsx:871–900 | History is stored, not a full revision-browser UI; broader collaboration policy is DEC-22. |
| G091 | GP §6.6 traceability — Persist successful chat turns and source/page metadata associated with the finding. | Complete | backend/iq12/storage.py:53–63; service.py:100 history, :210 save_messages | History mechanisms present; thread ownership/window policy is DEC-10. |
| G092 | GP §6.6 — Do not introduce Text2SQL or allow AI to recalculate/overrule qualification. | Complete | service.py:31 SYSTEM, :55 CHAT_SYSTEM; no tool/SQL generation path | Keep deterministic backend authority. |
| G093 | GP §6.7 Score Analysis — Provide current/overall/question scores, distributions, healthcare percentiles, history and team performance. | Complete | backend/iq12/data.py:39 score_summary; frontend/src/main.tsx:1045–1335 | Core exists; detailed FE gaps are separately counted in F010–F021. |
| G094 | GP §6.7 Home — Implement written Home progress/results/resume/assistant-entry workflow. | Partial | frontend/src/main.tsx:1336–1535; backend/iq12/main.py:148 activity | Core page exists, but F001–F008 detail incomplete requirements. |
| G095 | GP §6.7 — Do not implement Action Manager even when screenshots mention it. | Complete | frontend/src/main.tsx Page union; no Action Manager API | No additional action-management project should be added to completion scope. |
| G096 | GP §6.7 — Do not invent forecasts or numeric intervention gains from screenshot/persona aspirations. | Complete | service.py:34; navigation/score summaries contain no forecast engine | No forecast is required by operative written feature behavior here. |
| G097 | GP §7 — Use synthetic data and aggregated team outputs; do not expose raw respondent answer tables to ordinary managers. | Complete | main.py API routes/public_finding; data_generation/MANIFEST.json | The older screenshot raw-table button is superseded by GP privacy; not a missing feature. |
| G098 | GP §7 grants — Cross-team manager can grant/revoke team access; backend restricts granted managers to their team. | Complete | main.py:53 ensure_team, :157 grants; tests/test_api.py access/revocation tests | Authorization rules within demo profiles exist; production identity is not claimed. |
| G099 | GP §7 scope exclusions — No HRIS integration, individual prediction, real-time monitoring or automated HR action. | Complete | Current API, generator and AI tool boundaries | Production-scale infrastructure is optional, not a Goal Prompt completion gate. |
| G100 | GP §2; §7 credentials — Keep GWU credentials server-side, outside source/frontend/logging; use safe errors. | Complete | backend/iq12/ai/credentials.py; client.py; .gitignore; scripts/render-build.sh removes key from npm environment | Control review only; no credential values read or current full secret-scan claimed. |
| G101 | GP §6.7; BC Reporting Requirements — Support historical relationship/pattern interpretation, not only a line of historical scores. | Partial | Per-year detector exists; frontend trend plots only score/benchmark histories | Manual year switching exists; explicit relationship-change workflow/AI historical context is not specified in detail. Resolve DEC-19 before adding analytics. |
| G102 | GP §8; §9 tests — Freshly run relevant statistical/API/browser regression and current production build successfully. | Not Verified | tests/; frontend/e2e/; docs/RENDER.md Verification performed reports 55 Python passes historically | No test suite/build run in this documentation-only review; add new gap-focused tests before rerun. |
| G103 | GP §2; §8 real AI — Verify current end-to-end live GWU behavior for all required AI features after corrections. | Not Verified | docs/VALIDATION.md Real AI verification; docs/CHAT_BEHAVIOR.md Verification | Historical live evidence exists; no current API call or credential inspection authorized/performed. |
| G104 | GP §9 reporting; §10 source use — Keep limitations, assumptions and setup instructions consistent with current code. | Partial | docs/ASSUMPTIONS.md says all qualifying findings browseable; ENVIRONMENT.md Scope says Render not configured; README Data and knowledge retains old fresh-index wording | After approval, reconcile existing documents. Only new reports may be written now. |
| G105 | GP §§2, 9–10; later independence instruction — Keep IQ12 Old separate and build from current project's requirements and components. | Complete | Imports/paths in backend, frontend and data_generation reference only this workspace | Current dependency inspection found no IQ12 Old reference; not a forensic claim about every historical action. |
| G106 | GP §2; §§5.4, 9 — Material decisions need explicit resolution; independent technical authority is not approval of methodological changes. | Partial | docs/ASSUMPTIONS.md opening; current choose_tier/map_issues; DECISION_REGISTER.md pending items | Obtain team dispositions; do not infer approval from deployed/implemented code or tests. |
| G107 | GP §9; §10 — Keep planted known-outcome test fixtures separate from independently generated demo data. | Complete | tests/test_statistics.py fixture_item and synthetic fixtures; data_generation/generator.py | Fixtures are not production/mock AI behavior. |
| G108 | GP §§1, 6.6; §7 — Do not imply feedback/addressed status proves causal improvement or changes survey evidence. | Complete | frontend/src/main.tsx:871 explanatory copy; service.py:34; immutable input CSVs | Preserve exploratory meaning. |
| G109 | GP §7; current instruction — Do not commit/push/change datasets without authorization; current work limited to four new documents. | Complete | Current review write allowlist; scripts/export preservation; user authorization history | No Git, Render, code, existing-document or data changes made in this review. |

### Supporting written feature requirements

| ID | Requirement / original source | Status | Current implementation / test evidence | Missing, inconsistent or unverified work; recommended correction |
| --- | --- | --- | --- | --- |
| F001 | FE Home team/year filters — Clarify and consistently apply Home filters to progress, recommendations, activity and results. | Partial | frontend/src/main.tsx:128–147 loads all authorized teams; main.py:148 activity lacks year filter | DEC-17: explicit scope for every panel; do not silently invent global-versus-filtered behavior. |
| F002 | FE Home subtitle — Show organization/year and a manager-oriented greeting/subtitle. | Partial | frontend/src/main.tsx:450 page subtitle is generic; role/organization/year appear elsewhere | Specified manager greeting is absent; decide demo profile label versus real identity without adding production auth. |
| F003 | FE Home Your Current Progress — Show each authorized team's progress and open its Engagement Progress. | Complete | frontend/src/main.tsx:1378–1400 overview.map/goProgress | Team progress list is implemented. |
| F004 | FE Home Your Next Actions — Prioritize appropriate unaddressed work following engagement hierarchy. | Partial | frontend/src/main.tsx:324–348 chooses three primary relationship findings, excludes score-only issues | DEC-18: confirm ranking and include appropriate score-only work; no detector requalification. |
| F005 | FE Home Continue Where You Left Off — Include saved-status, chat and suggestion-refresh interactions in recent activity. | Partial | main.py:148 reads issue_status only; storage.py generations/messages never feed activity | Confirmed gap F-02: add an approved event model and team/year filtering. |
| F006 | FE Home resume; Chat with IQ12 — Open the actual previous detection/chat rather than a generic question overview. | Partial | frontend/src/main.tsx:296 goProgress; :1419, :1443, :1490 handlers | Confirmed gap F-05: route to stored finding/thread while retaining question-first entry for ordinary question selection. |
| F007 | FE Home Chat with IQ12 — Home is an entry point with explicit controls, not an inline automatic AI conversation. | Complete | frontend/src/main.tsx:1478–1505 home-assistant | No automatic Home Azure generation. |
| F008 | FE Home About the Assistant — Provide the specified About the Assistant accordion under the entry button. | Missing | frontend/src/main.tsx home-assistant contains description/button only | Add concise accordion with existing provider/history/safety/request-control information. |
| F009 | FE Home Your Results — Toggle between question correlation heatmap and team-score chart. | Complete | frontend/src/main.tsx:1506–1534 viewMode; DotPlot/Heatmap | Current selected-scope views exist. |
| F010 | FE Score Analysis Team Filter — All teams is the default Score Analysis scope for the coordinator. | Deviates | frontend/src/main.tsx:54 Nursing initial state; :92 loadProfile chooses first team; shared team state persists across pages | DEC-21: implement written default or explicitly approve an alternative; do not change granted-manager restrictions. |
| F011 | FE Overall engagement results Lookback — Allow selecting which prior survey year to compare against. | Missing | frontend/src/main.tsx:317 previous always year-1; no lookback control/state | DEC-19: written selectable-lookback requirement remains unmet; add after semantic decision or obtain explicit scope amendment. |
| F012 | FE Overall engagement results, conflicting scope clauses — Resolve organization-wide change instruction versus filter-following score instruction. | Partial | FE preceding panel description says organization-wide changes; panel description says selected filters; implementation uses selected scope | DEC-19 must settle the conflict; not a proven calculation error. |
| F013 | FE Overall engagement and Employee Engagement Level — Compute overall from Q01–Q12; classify mean >=4 engaged, >=3 and <4 not engaged, <3 actively disengaged; show counts/percentages/ratio. | Complete | backend/iq12/data.py:55–71; frontend/src/main.tsx:1094–1138 | These are prototype rules, not Gallup's proprietary classification. |
| F014 | FE gauge intervals versus explicit level definitions — Render valid red/amber/green intervals through 5 despite typographical contradictions in gauge prose. | Complete | frontend/src/components.tsx:53 Gauge; docs/ASSUMPTIONS.md Manager workflow and issue accounting | Reasonable documented interpretation; do not reproduce impossible written inequality. |
| F015 | FE Score Analysis summary-card information icons — Provide calculation explanations on the specified information-icon hover/callouts. | Missing | frontend/src/main.tsx:1045–1140 has metrics and small text but no corresponding card info-callout controls | Add accessible calculation help without surfacing inferential labels in ordinary detection summaries. |
| F016 | FE Healthcare Industry Percentile — Show previous-year percentile and change, not only current rank. | Missing | data.py score_summary lacks percentile history; main.tsx:1070 current percentile card | Calculate with unchanged equal-reference weighting for each equivalent year; test ties/scope. |
| F017 | FE Employee Engagement Level — Show previous-wave category reference values alongside current categories. | Missing | data.py history has means but not category counts; main.tsx:1094–1138 | Add per-wave descriptive category references; no employee forecasting. |
| F018 | FE Additional Information; question score history — Show full wording, mean, sample SD, n, 1–5 count/percentage distribution and question trend. | Complete | frontend/src/main.tsx:1626–1670; backend/iq12/data.py:49–63 | Question-detail modal is implemented. |
| F019 | FE IQ12 Notes expandable grouped boxes — Group expandable/collapsible notes alongside the relevant survey rows rather than a separate always-expanded grid. | Deviates | frontend/src/main.tsx:1220–1275 notes-grid | DEC-20: fulfill specified interaction or obtain explicit layout simplification approval. |
| F020 | FE Team Performance Score visualization — Show team-colored question dots on 1–5 scale and organization-mean triangles for coordinator. | Complete | frontend/src/main.tsx:1752 DotPlot; backend/iq12/main.py:117 removes cross-team data for team managers | Role-specific restriction is intentional; maintain statistical values/colors. |
| F021 | FE Team Performance Details; FIGMA — Allow practical inspection of each team's gauge, grounded notes and link to Engagement Progress. | Partial | main.tsx:318 performanceTeam defaults to first in all-team scope; :1299–1335 detail panel | Details exist through global selection, not a dedicated all-team detail interaction; confirm acceptance under DEC-21. |
| F022 | FE Relationship label strength/color guidance — Use absolute-r categories with bold weak red/moderate amber/strong green labels and signed coefficients. | Deviates | components.tsx:258–286 computes correct categories; style.css:919 single muted-green edge-label | Correct label styling only; keep detection's positive r>.70 rule unchanged. |
| F023 | FE Design Direction branding and superscripts — Match logo/globe/twelve-node direction and superscript IQ12/Q12 references consistently, subject to later user visual preferences. | Partial | components.tsx:9 simplified six-outer-node logo; dynamic question IDs render plain text; later user requested old sizing restored | DEC-25: approve visual acceptance list; do not treat every old screenshot detail as mandatory. |
| F024 | BC Reporting Requirements; PS Data Environment — Explain changes in relationships across survey waves without claiming intervention caused them. | Partial | Per-year analyses are accessible but current chat facts and plotted history describe one finding/year and scores | DEC-19: define acceptable manual comparison versus a dedicated relationship-history feature. |
| F025 | FE change/history and first survey wave — Handle first available wave with no prior reference rather than fabricate a change. | Complete | frontend/src/main.tsx:317, :1056, :1161 | 2022 has no previous wave; explicit missing-reference display exists. |
| F026 | FE Healthcare Percentile calculation; GP §6.7 — Compute midrank percentile from unrounded scores using twenty equally weighted organization means, or twenty exact-role team means. | Complete | backend/iq12/analytics.py:159 percentile; backend/iq12/data.py:42–47, :53, :70; tests/test_data.py::test_overall_excludes_q00_and_reference_has_twenty_equal_units | Preserve percentile weighting and exact tie rule; it intentionally differs from pooled-person detection means. |

### Later explicit user instructions and delivery verification

| ID | Requirement / original source | Status | Current implementation / test evidence | Missing, inconsistent or unverified work; recommended correction |
| --- | --- | --- | --- | --- |
| X001 | User Chat improvements; GP §6.6 — Use natural concise greetings and relevant follow-ups, not a forced repeated statistical summary. | Complete | service.py:41 CHAT_SYSTEM; tests/test_chat.py; docs/CHAT_BEHAVIOR.md Verification | Already implemented; do not re-list old greeting defect as unresolved. Quality sampling remains G081. |
| X002 | User keyboard instruction — Enter sends once, Shift+Enter inserts a newline, composition does not submit and a new pending draft is retained. | Complete | main.tsx:253 send, textarea onKeyDown near :1005; frontend/e2e/chat.spec.ts | Already implemented; not a new required fix. |
| X003 | User source-display instruction — Show readable document metadata titles/pages and preserve old history/citations without new requests. | Complete | service.py:76 chat_presentation, :100 history; components.tsx:171 Sources; tests/test_ai.py | Already implemented; physical versus printed page convention is described in this report. |
| X004 | User clipped-response instruction — Keep full messages readable with wrapping at desktop/mobile widths and preserve paragraph breaks. | Complete | style.css:1159–1179 chat-message; frontend/e2e/chat.spec.ts | Already implemented; Markdown rendering is optional, not a missing requirement. |
| X005 | User history/context instruction — Use prior role-ordered chat turns and prevent a pending reply from appearing in a newly selected scope. | Complete | service.py:190–194; main.tsx:261–278; frontend/e2e/chat.spec.ts pending-team test | Already implemented for chat; this does not fix status-save race X012. |
| X006 | FE explicit request controls; user AI restrictions — Navigation/cache reads must not automatically generate live AI output. | Complete | main.py:182 cached_details; frontend/e2e/workflow.spec.ts; service.py:146 | Cache-only route exists; a missing credential/index does not justify fake responses. |
| X007 | User Render preparation — Build frontend/backend for one service and bind 0.0.0.0 to assigned PORT with exact origin checks and secure cookies. | Complete | scripts/render-build.sh; scripts/render-start.sh; config.py allowed_origins/secure_cookies; tests/test_deployment.py | Configuration is present; current deployed operation is X009. |
| X008 | User Render assets requirement — Make synthetic files, curated PDFs and validated packaged vectors/passages available without startup API reindexing. | Complete | scripts/check_deployment.py; knowledge/index/MANIFEST.json; current read-only hashes/fingerprint/extraction checks | 8 synthetic hashes and 185 x 1536 index passed this review; shipping original app data/state is not required. |
| X009 | User Render delivery verification — Verify actual Render build/start, HTTPS/browser routes, source PDFs, memory, external GWU access and cold-start/reset behavior. | Not Verified | docs/RENDER.md Verification performed explicitly reserves hosted verification | No Render access/deploy authorized here. Run a separate approved hosted acceptance check; don't infer deployment from configuration. |
| X010 | User GitHub delivery verification — Establish current local/remote main identity and published contents after future approved completion work. | Not Verified | Earlier conversation reports commit d82e1baf6d21caa31549a8a2c54a23d3caab219f; docs/RENDER.md | Historical push was confirmed then; no Git operation or current remote lookup performed now. Fresh verification is a later delivery task. |
| X011 | User local/demo run expectation — Confirm present launch environment and current credentials permit the complete local demonstration. | Not Verified | start.sh; ENVIRONMENT.md; historical AI verification records | No current server launch, Keychain/env credential inspection or API call. Separate approved pre-demo smoke test required. |
| X012 | User preserve filtering/functionality; GP §6.6 — A delayed save must not replace a newly selected team/year view or leave stale feedback-derived content. | Partial | main.tsx:233 saveStatus lacks scope guard; :242 only active cached ID cleared; notes-grid not invalidated | Code-confirmed race paths F-03/F-04; add isolated delayed-response tests and scope-aware invalidation. |
| X013 | User Render persistence explanation — Disclose that Free-plan SQLite changes are temporary; packaged inputs remain available. | Complete | docs/RENDER.md Free-plan persistence and access limits; storage.py uses runtime/iq12.sqlite3 | Disclosure exists. Demo persistence acceptance is DEC-24; no database migration is mandatory for Goal Prompt completion. |

## Primary Goal Prompt coverage and source precedence

| Primary source section | Matrix coverage / interpretation |
| --- | --- |
| §1 Objective; §2 context and precedence | G001–G005, G097–G100, G104–G106; real AI, exploratory meaning, source authority and consequential approval. |
| §3 pilot and question table | G006–G008, G047–G055; one canonical metadata contract covers all thirteen exact rows rather than counting each word as a requirement. |
| §4 opening and §4.1 | G009–G013; deterministic layer, pooled individual benchmark, equivalent years, scope and missingness. |
| §4.2 | G014–G020; permitted ladder, disputed adequacy rule, diagnostics, no external significance, coverage/shortfalls. |
| §4.3 | G021–G023; Welch and descriptive comparison. |
| §4.4–§4.5 | G024–G026; direction, strict positive correlations, every trio edge and score evidence. |
| §4.6 | G027–G030; independent Fisher, retained evidence, no added correction/bootstrap, neutral interpretation. |
| §4.7–§4.8 | G031–G040; candidates/counts/inventory and separate qualification/display/progress policies. |
| §4.9 | G041–G045 and DEC-09; evidence modal and traceable metrics/access. |
| §5 opening and §§5.1–5.2 | G046–G055; independent deliverables, exact schemas/counts/IDs/waves/ages. |
| §5.3 | G056–G060, G008; parameter documentation, natural variation, no hierarchy/tuning and plausibility acceptance. |
| §5.4 | G061–G066; eleven sections, no analysis in generation, validation/reproducibility/overwrite and design-approval evidence. |
| §6.1–§6.4 | G067–G077; compact style, dashboard/question-first controls, networks; F022/F023 identify detailed visual differences. |
| §6.5 | G078–G085; typed captions, grounded detail, exactly three questions, novelty, refresh. |
| §6.6 | G086–G092, G108, X001–X006/X012; scoped conversation, displayed suggestions, feedback, traceability, saved status and no Text2SQL. |
| §6.7 | G093–G096, G101; F001–F026 supplies written Home/Score Analysis details; older screenshot-only forecast/Action Manager/raw tables do not override exclusions. |
| §7 | G097–G100, G105/G109; synthetic aggregated privacy, grants, scope, credentials and authorization. |
| §8 Definition of Done | Reuses G006–G103 and F/X details; not additional duplicate count. G015/G035–G037/G081/G087/G089 and missing FE controls prevent completion. |
| §9 execution; §10 supplied-source directory/usage rules | G002/G005/G064/G066/G102/G104–G109; method/fixture/review/approval/reporting constraints. The directory is guidance, not a substitute source or approval. |

GP expressly overrides BC/PS detector-calibrated/higher benchmarks, old SM/SC multiplicity correction or alternative score tests, older screenshot raw-answer tables/Action Manager, and hierarchy-forced generation. Figma is visual direction; current written features remain applicable where not superseded. MP aspirations about demographics/forecasting do not supply a defined mandatory analytical feature. GH supports grouping/context, not latent factors or deterministic causal priorities.

## Every prior CA finding reconciled against current code

CA contains 68 distinct IDs; repeated IDs in its conclusion are not extra findings. The following crosswalk covers each once. Some entries are completed requirements/technical choices, not unresolved bugs. Evidence in the linked matrix and register is current-code evidence; prior record text alone does not confirm present behavior.

| Prior CA ID | Current requirement / decision | Current disposition |
| --- | --- | --- |
| S01 | G021–G022 | Required Welch method present; not a new pending decision. |
| S02 | G024–G026 | Required connected criteria present; no Fisher or t-test gate added. |
| S03 | G027–G029 | Required unadjusted Fisher method present; old correction requests superseded. |
| S04 | G015; DEC-01 | Reachable-only policy still present; team decision pending. |
| S05 | G010; F026 | Pooled detection benchmark and equal-reference percentiles both present. |
| S06 | G019; DEC-04 | Qualified results retained; high volume remains an experience/coverage review, not permission to cap. |
| S07 | G028; G013 | Undefined-statistic handling present; useful validation-warning handling incomplete. |
| S08 | G035; DEC-03 | Contained pairs and deterministic first parents remain policy choices. |
| S09 | G036; DEC-02 | Sign-only exception still present; broader distinctness not implemented. |
| S10 | G037; DEC-04 | Non-primary unique findings still hidden from ordinary navigation. |
| S11 | G039 | Distinct issue counting/zero handling implemented; no new counting formula proposed. |
| S12 | G045; DEC-09 | Evidence fields present; coordinator-only permission remains a decision. |
| S13 | G018 | Joint question/type coverage table still absent. |
| D01 | G047–G055 | Required synthetic contracts currently validate. |
| D02 | DEC-06; G048 | Seeds/staffing assumptions still present, no specific team acceptance found. |
| D03 | DEC-05; G056 | Model parameters remain visible in code, not fully justified in narrative. |
| D04 | DEC-07; G008 | Own-item/shared-factor Q00 interpretation unchanged; not a proven contradiction. |
| D05 | DEC-08; G051 | Age construction unchanged; no demographic application requirement invented. |
| D06 | G013 | Bare assertions remain; structured validation diagnostics incomplete. |
| D07 | G046; G061–G064 | Standalone notebook structure present; fresh execution not rerun here. |
| A01 | G003–G004 | Real GWU path and explicit failures present; no current live call made. |
| A02 | G003; technical appendix | Responses/model/budget settings unchanged; not a missing feature. |
| A03 | G085; DEC-13 | Explicit coupled generation/refresh remains. |
| A04 | G082 | Three-string/schema/citation identity contracts present. |
| A05 | G084; DEC-16 | No across-overlap question novelty mechanism/evaluation established. |
| A06 | G089; technical appendix | Backend facts/feedback/corpus cache key present; frontend invalidation is separate. |
| A07 | G089; X012; F-03 | Stale related-generation display path remains; code-confirmed, not freshly browser-reproduced. |
| A08 | G089; F019; DEC-13 | Score Notes still reuse schema and lack feedback refresh/invalidation flow. |
| A09 | technical appendix | Global AI lock/retry/timeout remain technical choices; no new concurrency feature mandated. |
| A10 | G088; DEC-11 | Explicit saved-note feedback works; chat transfer policy unresolved. |
| R01 | G080; DEC-14 | Selective corpus remains allowed; current artifacts verified. |
| R02 | DEC-14 | Exact inclusion/page exclusions still need rationale/acceptance. |
| R03 | technical appendix | Page-local chunking parameters unchanged; not a prescribed-method violation. |
| R04 | DEC-15; technical appendix | Ranker/limit unchanged; quality acceptance unresolved. |
| R05 | DEC-15; G081 | No relevance/abstention acceptance established; not automatically a failed API integration. |
| R06 | technical appendix | Text-only extraction remains; OCR is optional unless a needed source fails extraction. |
| R07 | X003 | Readable title/page links implemented; physical PDF-page convention noted. |
| R08 | G081; DEC-15 | Citation identity validation exists; semantic quality acceptance is not verified. |
| R09 | X008 | Packaged 185-passage index exists and passes hashes/fingerprint/extraction; missing-index startup is not a current general blocker. |
| C01 | X001 | Greeting/intent prompt fix present; historical success recorded, not a new live result. |
| C02 | DEC-10; G091 | Shared finding threads/latest-20 context unchanged; ownership decision pending. |
| C03 | technical appendix; X001 | Courtesy/recent-query retrieval mechanism present. |
| C04 | G087; F-01 | Visible suggestions still absent from chat context. |
| C05 | G086; G092; DEC-12 | Selected-finding analytical scope remains; wider query ability is not silently added. |
| C06 | DEC-12 | No chat in descriptive-only active view; availability needs decision. |
| C07 | X002; X005 | Keyboard, pending draft and stale-chat-reply protections already implemented. |
| C08 | DEC-10; DEC-22; technical appendix | Successful turns retained; size/failure/retention policies not all explicitly accepted. |
| U01 | F010; DEC-21 | First-team startup still differs from Score Analysis All teams instruction. |
| U02 | F005; F-02 | Activity still excludes chats/refreshes. |
| U03 | F004; DEC-18 | Three relationship-first recommendations and score-only exclusion unchanged. |
| U04 | F006; F-05 | Home still opens generic question view rather than exact prior finding/thread. |
| U05 | F001; DEC-17 | Home panel filtering still mixed/global. |
| U06 | F011; DEC-19 | Selectable lookback still missing; adjacent-only behavior is documented, not approved by implication. |
| U07 | F016–F017 | Previous percentile/category references still missing. |
| U08 | F019; DEC-20 | Separate notes grid still differs from expandable grouped-row design. |
| U09 | F021; DEC-21 | Team-detail first-team fallback remains a UX acceptance question. |
| U10 | F022–F023; DEC-25 | Label color/branding differences still present; core correlation categories correct. |
| U11 | G068 | Original compact layout restoration is the latest explicit user direction; enlargement is not required. |
| U12 | G095–G096; optional roadmap | Action Manager excluded; demographic/roadmap/forecast additions not mandatory new scope. |
| T01 | G009; technical appendix | Authorized architecture/separation present. |
| T02 | G098; DEC-23 | Granted-team checks exist within demo roles; real identity is not established. |
| T03 | G090; DEC-22 | Status history stored; overwrite/attribution/revision expectations not fully resolved. |
| T04 | G100; technical appendix | Configured-key guard is not generic PII/secret redaction; no such guarantee is claimed. |
| T05 | G004; technical appendix | Environment/Keychain resolver remains; no credential value inspected now. |
| T06 | X012; F-04 | Status-save scope guard still absent; chat guard does not cover this path. |
| T07 | DEC-23; optional roadmap | Browser cookie lifetime is not server TTL; production session hardening optional for current controlled prototype. |
| T08 | X007–X009; X013; DEC-24 | Single-service configuration/assets present; hosted operation unverified and SQLite reset risk disclosed. |
| T09 | technical appendix | Fixed-data memory caches remain technical implementation choices. |

## Existing-record inconsistencies — no existing files changed

- `docs/ASSUMPTIONS.md` §Manager workflow and issue accounting says all qualified findings are browseable; normal navigation suppresses non-primary Unique Relationships. Inventory retention is true, complete browseability is not.
- `ENVIRONMENT.md` §Scope says Render is not configured; Render scripts/configuration/docs now exist. This does not establish that a service is currently deployed.
- `README.md` §Configure AI securely describes the packaged-index option; §Data and knowledge still says a fresh clone needs its own index. `docs/REPOSITORY_UPLOAD.md` describes the initial upload's exclusions and should be read as historical, not a claim packaged assets are absent now.
- `docs/VALIDATION.md` contains historical 35/39/51-pass records and a historical no-Git statement. `docs/RENDER.md` records the later 55-pass stage. Reconcile chronology after approval, rather than rewriting old results as fresh passes.
- `docs/ASSUMPTIONS.md` opening interprets broad implementation authorization too expansively if read as permission to change material statistical policy. Specific dispositions for DEC rows remain pending. Existing code and tests do not supply those approvals.

## RAG-source evidence

Current `backend/iq12/ai/rag.py:11–21` indexes GH; Gallup interpreting-results/effective-conversation documents and the project-written Q12 background; selected AACN Healthy Work Environments PDF pages 13–38, NIOSH 18–43, TeamSTEPPS 4–28; AHA seven tactics; patient-safety meta-analysis pages 1–7 and review pages 1–6. Friendly metadata titles and physical PDF pages are the citation convention. Current packaged passages matched these curated documents exactly in this review.

Potentially relevant unindexed references include `RAG Model Documents/Gallup Context Materials/Guide for Managers to Enhance their Employees_ Level of Engagement.pdf` and `RAG Model Documents/Leadership Materials/How Can Leaders Improve Employee Engagement.pdf`. Their omission is a curation decision for DEC-14, not automatically a requirement violation. Consulting-course/prompt material, link lists, broad AI-adoption content and clinical infection procedures need not enter the manager-facing corpus merely because supplied. Exact extraction and whitelist correctness do not prove each generated research claim is supported; G081 remains Not Verified.

## Source catalogue

| Code | Exact workspace-relative source |
| --- | --- |
| GP | `Goal Prompting/IQ12_Codex_Goal_Prompt.docx` |
| FE | `Goal Prompting/DNSC Practicum_ Defining Features + Figma Descriptions.docx` |
| SM | `Goal Prompting/Detection Types Statistical Methodology - Engagement Progress.docx` |
| WD | `Goal Prompting/DNSC Practicum Willowmere Health Data Generation.docx` |
| BD | `Goal Prompting/DNSC Practicum Benchmark Data Generation.docx` |
| BC | `Goal Prompting/DNSC Practicum_ Defining Business Constraints.docx` |
| SC | `Goal Prompting/DNSC Practicum_ Defining Success Measures.docx` |
| MP | `Goal Prompting/DNSC Practicum_ Defining the Manager_User Persona.docx` |
| PS | `Goal Prompting/DNSC Practicum_ Define Pilot Scenario.docx` |
| ST | `Goal Prompting/DNSC Practicum_ Stakeholders.docx` |
| VP | `Goal Prompting/DNSC Practicum_ Define IQ12 Value Proposition.docx` |
| GH | `Goal Prompting/01_Gallup_Employee_Engagement_Hierarchy.pdf` |
| FIGMA | `Goal Prompting/FIGMA PDF Score Analysis.pdf; Goal Prompting/Engagement Progress Initial Mockup 1.png; Goal Prompting/Engagement Progress Initial Mockup 2.png; Goal Prompting/Engagement Progress Initial Mockup 3.png; Goal Prompting/Engagement Progress What You See When Question is Selected Under Survey Questions.png` |
| CA | `Codex Assumption.docx` |

## Release gates

Goal Prompt completion requires closing mandatory G/F gaps and material decisions, and producing applicable fresh validation evidence. Demo signoff additionally requires approved boundaries (local versus resettable hosted state, access, known limitations) and a successful rehearsal with authorized GWU connectivity. GitHub/Render X checks are separately requested delivery gates, not a demand for production features. No final signoff or implementation authorization is recorded by these documents.

