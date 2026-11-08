# Data Synthesis — More Varied Correlations: inactive candidate review

## Executive result and approval boundary

**A separate, reproducible candidate has been generated and analyzed locally. The running application still uses its original Willowmere dataset and its strict Pearson r > 0.75 rule. The healthcare benchmark is unchanged.** No API calls, Git operations, deployment, AI/RAG changes or history migrations were performed.

Use **varied_correlations_v2** as the primary candidate for review. It broadens within-team correlations, retains all four detection types, and increases displayed trios at the official threshold from 5 to 24 without changing any significance rule. This is not a recommendation to activate it automatically.

Important qualifications:

- The baseline did **not** have a majority of its coefficients in 0.70–0.80: its actual share was 32.26%. The candidate reduces that share to 16.22%.
- The candidate increases some kinds of overlap as well as useful diversity. Finance 2024 alone has ten overlapping qualifying trios. More findings are not automatically better.
- The pooled-organization distribution becomes wider, but does **not** reach 0.85: pooled annual coefficients range from 0.351 to 0.742. The requested approximate span is achieved broadly within teams, not literally at every aggregation level. No further tuning was used to force a pooled upper endpoint or a desired demonstration.
- No negative correlations occurred in either candidate or the baseline. Negative values were not clipped; this realization reflects the model's generally positive common engagement factor.

## 1. Existing generation and unchanged statistical methodology

`data_generation/generator.py::generate` uses Willowmere seed 12022026, shared employee factors, random exchangeable item loadings, persistent employee/item variation, team/question effects, modest yearly changes and independent residual noise. Latent values are discretized at fixed cut points into integer 1–5 answers. Q00 is a separately generated satisfaction item, never the engagement composite. The benchmark was independently generated with seed 22022026; this experiment does not regenerate it.

Existing implementation and authoritative sources:

- `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx`, §§4.2–4.8 and §5, together with the confirmed overlap/progress decisions.
- `Goal Prompting/DNSC Practicum Willowmere Health Data Generation.docx`, §§2–7: exact schema/roster, Q00 independence, exchangeable non-hierarchy factors and no detector-driven targets. The current request expressly authorizes a separate candidate and subsequent analysis; the original notebooks remain untouched.
- `backend/iq12/analytics.py::correlation_matrix`: Pearson correlation from employee-level Q00–Q12 responses using `numpy.corrcoef`.
- `welch_from_summary`, `fisher`, `connected_qualifies`, `candidates`, `qualifies`, `map_issues`: unchanged qualification and display functions.
- `backend/iq12/contracts.py::V2QualificationPolicy`: fixed two-sided alpha 0.05 and strict Connected r > 0.75 in the active application.

Unchanged criteria:

1. **Score Difference:** each question's two-sided Welch p ≤ 0.05 against the same-year pooled benchmark. It does not depend on Pearson r.
2. **Unique Relationship:** independent-sample Fisher r-to-z comparing a team pair's Pearson correlation with the same-year pooled benchmark; p ≤ 0.05. There is no Connected-r gate for Unique qualification.
3. **Connected Strength/Weakness:** every item is respectively above/below benchmark, every item passes Welch p ≤ 0.05, and every within-team edge is positive and strictly above the scenario threshold. A trio requires **all three** edges; connected chains are insufficient. Fisher is not a Connected qualification criterion.
4. Every qualifying pair/trio remains internally. A same-type Connected pair contained in a qualifying displayed trio is hidden. Connected takes precedence over the same Unique pair, including a pair suppressed beneath a trio. Overlapping distinct trios remain independent. Displayed Score Difference stays visible, but counts toward progress only if no displayed relationship covers its question. Completion is never transferred by shared nodes.

Official counts below are sums of **55 separately calculated team/year analyses**, not pooled-organization detections or 55 statistically independent studies. Employees recur over years; benchmark data are shared by teams in the same year. Each year's reference contains 20,069 synthetic benchmark employees from 20 independently generated organizations. Willowmere never enters it.

## 2. Synthesis design and two preserved model versions

### Primary candidate v2: marginal-preserving ordinal Gaussian copula

The candidate keeps exactly the original category frequencies for each of the 715 question/team/year cells. It sorts those existing synthetic 1–5 responses and assigns them to employees according to newly sampled latent ranks. This is a reproducible empirical ordinal-copula synthesis, not coefficient editing.

- Fixed seed **20261106**; no seed search, fitted target matrix or minimum-detection rule.
- Shared question measurement loadings are drawn once, exchangeably, from a scaled Beta(0.9, 0.9) on [0.62, 0.99], using a documented independent RNG stream. Team/item deviations have SD 0.045 and team-wide loading deviation SD 0.025. Annual loading deviations follow persistence 0.6 with innovation SD 0.025; realized general loadings are bounded to [0.55, 0.99]. These are latent model parameters, **not reported Pearson coefficients**.
- A second, signed factor uses at most 0.55 of the remaining residual-loading scale. Independent residual variance is calculated so each latent item has unit model variance. No hierarchy-to-factor map or named question-pair list is used.
- Stable employee factors persist with coefficient 0.82; item-specific employee effects persist with coefficient 0.45. Independent annual noise allows responses to change. These are modeling assumptions, not empirically estimated healthcare parameters.
- Each question, including Q00, has its own latent score and residual. Q00 is neither derived from Q01–Q12 nor included in engagement composites.
- The original 1,000 employees, 11 team assignments, five complete years, all 5,000 row identities, column order and metadata bytes remain identical. Every ordinal response remains an integer from 1 to 5.
- No benchmark response, parameter, correlation or detection enters synthesis. Generation and inferential evaluation are separate modules.

**What is preserved exactly:** every per-item/team/year mean, variance up to floating summation precision, category count and the existing yearly mean trajectories. This keeps Score Difference qualification and score/percentile means constant while letting correlations vary. Individual answer combinations, employee composite scores and engagement-category counts can change; those are legitimate consequences of the new joint distribution, not silently preserved statistics.

### Why two candidates exist

`varied_correlations_v1` draws its base item loadings independently by team. It broadened within-team r (SD 0.139), but pooling different team-level measurement patterns narrowed organization-level correlations to about 0.42–0.66. It remains preserved with its original outputs and complete analysis.

`varied_correlations_v2` introduces common item measurement properties with team deviations to address this **descriptive pooling attenuation**. The seed was not searched or changed, and the revision was not selected to increase detections or plant particular pairs/trios. Within-team SD is 0.131 and pooled annual SD rises to 0.071 versus baseline 0.041. The design revision and its outcome are both reported rather than discarding the first experiment.

This explicitly models common positive associations; it does not claim that exact correlations arose from real-world observations. Exact qualified pairs/trios are results of the sampled responses plus the unchanged detector, not hardcoded targets.

## 3. Table A — Baseline versus v2 candidate at the current r > 0.75

All figures are retained/displayed after the current deduplication rules.

| Detection | Baseline | Candidate v2 | Change |
| --- | --- | --- | --- |
| Score Difference | 382 | 382 | 0 |
| Unique Relationship | 1016 | 1166 | 150 |
| Connected Strength | 27 | 28 | 1 |
| Connected Weakness | 23 | 40 | 17 |
| Two-node detections | 1061 | 1210 | 149 |
| Three-node detections | 5 | 24 | 19 |
| Total retained detections | 1448 | 1616 | 168 |
| Distinct progress items | 1126 | 1256 | 130 |

Two-node/three-node rows classify the same relationships counted in the type rows; do not add these rows together. Total retained includes the visible one-node Score Differences. Distinct progress totals include displayed relationships and only uncovered qualifying Score Differences.

## 4. Table B — Candidate v2 sensitivity comparison

The request's table uses ≥, but its preservation requirement takes precedence: these are **strict r > 0.70, > 0.725 and > 0.75** comparisons. There were zero coefficients exactly equal to any boundary, so ≥ would not change these empirical counts. Alpha, directions, all-three-edge requirements, Fisher comparisons, prioritization and progress rules remain unchanged. Private analysis modules vary only the Connected edge gate; production globals are never patched.

| Detection | r > 0.70 | r > 0.725 | r > 0.75 |
| --- | --- | --- | --- |
| Score Difference | 382 | 382 | 382 |
| Unique Relationship | 1118 | 1138 | 1166 |
| Connected Strength | 58 | 44 | 28 |
| Connected Weakness | 71 | 46 | 40 |
| Two-node detections | 1192 | 1191 | 1210 |
| Three-node detections | 55 | 37 | 24 |
| Total retained detections | 1629 | 1610 | 1616 |
| Distinct progress items | 1265 | 1250 | 1256 |

### Qualifying versus displayed Connected pairs/trios

| Threshold | Strength raw pairs/trios | Strength displayed pairs/trios | Weakness raw pairs/trios | Weakness displayed pairs/trios |
| --- | --- | --- | --- | --- |
| 0.7 | 79 / 21 | 37 / 21 | 93 / 34 | 37 / 34 |
| 0.725 | 63 / 14 | 30 / 14 | 64 / 23 | 23 / 23 |
| 0.75 | 39 / 6 | 22 / 6 | 49 / 18 | 22 / 18 |

### Coverage and indirect effects

| Threshold | Contexts with Connected /55 | Contexts with trios /55 | Contexts with Strength /55 | Contexts with Weakness /55 | Question/context cells without relationships /715 |
| --- | --- | --- | --- | --- | --- |
| 0.7 | 46 | 17 | 37 | 29 | 50 |
| 0.725 | 41 | 15 | 31 | 23 | 54 |
| 0.75 | 29 | 9 | 21 | 17 | 54 |

The 382 qualifying Score Differences and **1,251 qualifying Unique Relationships** are identical across the three candidate thresholds. Only Unique **visibility** changes (1,118 / 1,138 / 1,166) when Connected findings take display precedence. Independent Score progress items also change as more/fewer questions become covered. At the default threshold, baseline has 60 independent Score progress items and candidate has 22; neither loses any of its 382 visible Score findings.

Lowering the threshold does not guarantee a larger retained total at every step: r > 0.725 yields 1,610 retained versus 1,616 at r > 0.75, because additional trios suppress contained pairs and some Unique findings. This is the existing display behavior, not missing statistical qualification.

## 5. Table C — Correlation distributions

Primary denominator: **4,290 finite Pearson coefficients per dataset**, comprising 78 unordered Q00–Q12 pairs in each of 55 team/year contexts. Teams receive equal weight per coefficient; there is no employee-size weighting. Diagonal and symmetric duplicates are excluded. Negative values belong to r < 0.40 and are separately reported, not added again.

| Interval | Baseline count (%) | Candidate v2 count (%) |
| --- | --- | --- |
| r < 0.40 | 49 (1.14%) | 370 (8.62%) |
| 0.40 <= r < 0.50 | 113 (2.63%) | 635 (14.80%) |
| 0.50 <= r < 0.60 | 645 (15.03%) | 1153 (26.88%) |
| 0.60 <= r < 0.70 | 2027 (47.25%) | 1250 (29.14%) |
| 0.70 <= r < 0.75 | 1011 (23.57%) | 435 (10.14%) |
| 0.75 <= r < 0.80 | 373 (8.69%) | 261 (6.08%) |
| 0.80 <= r <= 0.85 | 66 (1.54%) | 150 (3.50%) |
| r > 0.85 | 6 (0.14%) | 36 (0.84%) |

| Summary | Baseline | Candidate v2 |
| --- | --- | --- |
| minimum | 0.002768 | 0.058496 |
| median | 0.672646 | 0.599050 |
| mean | 0.661175 | 0.590176 |
| maximum | 0.876109 | 0.905950 |
| std_population | 0.084360 | 0.131059 |
| negative_count | 0.000000 | 0.000000 |
| percent_070_to_080 | 32.261072 | 16.223776 |
| percent_040_to_085 | 98.717949 | 90.536131 |

There are no non-evaluable correlations. The candidate has 370 coefficients below 0.40 and 36 above 0.85; these are retained rather than forced into range. Within individual team/year contexts, candidate medians range 0.507–0.792 and SDs range 0.075–0.166. The complete 110 baseline/candidate context distributions are in `correlation_distributions.csv`.

### Organization-level pooled correlations — diagnostic, not official detections

Annual organization pooling uses 1,000 employees each year: 78 pairs × 5 years = 390 coefficients. All-wave pooling uses 5,000 records from the **same** 1,000 employees and yields 78 coefficients; it is descriptive only and must not be treated as 5,000 independent employees for a new inferential test. Pooling can change associations through between-team mean/covariance differences.

| Dataset | Diagnostic scope | n coefficients | Minimum | Median | Mean | Maximum | SD (ddof=0) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | pooled_all_waves_diagnostic | 78 | 0.5114 | 0.6245 | 0.6181 | 0.6781 | 0.0373 |
| baseline | pooled_organization_year_diagnostic | 390 | 0.4890 | 0.6240 | 0.6189 | 0.6970 | 0.0414 |
| candidate | pooled_all_waves_diagnostic | 78 | 0.3740 | 0.5591 | 0.5463 | 0.7080 | 0.0666 |
| candidate | pooled_organization_year_diagnostic | 390 | 0.3508 | 0.5563 | 0.5470 | 0.7424 | 0.0707 |

**pooled_organization_year_diagnostic bins:**

| Interval | Baseline count (%) | Candidate v2 count (%) |
| --- | --- | --- |
| r < 0.40 | 0 (0.00%) | 5 (1.28%) |
| 0.40 <= r < 0.50 | 3 (0.77%) | 99 (25.38%) |
| 0.50 <= r < 0.60 | 114 (29.23%) | 206 (52.82%) |
| 0.60 <= r < 0.70 | 273 (70.00%) | 73 (18.72%) |
| 0.70 <= r < 0.75 | 0 (0.00%) | 7 (1.79%) |
| 0.75 <= r < 0.80 | 0 (0.00%) | 0 (0.00%) |
| 0.80 <= r <= 0.85 | 0 (0.00%) | 0 (0.00%) |
| r > 0.85 | 0 (0.00%) | 0 (0.00%) |

**pooled_all_waves_diagnostic bins:**

| Interval | Baseline count (%) | Candidate v2 count (%) |
| --- | --- | --- |
| r < 0.40 | 0 (0.00%) | 1 (1.28%) |
| 0.40 <= r < 0.50 | 0 (0.00%) | 20 (25.64%) |
| 0.50 <= r < 0.60 | 23 (29.49%) | 43 (55.13%) |
| 0.60 <= r < 0.70 | 55 (70.51%) | 12 (15.38%) |
| 0.70 <= r < 0.75 | 0 (0.00%) | 2 (2.56%) |
| 0.75 <= r < 0.80 | 0 (0.00%) | 0 (0.00%) |
| 0.80 <= r <= 0.85 | 0 (0.00%) | 0 (0.00%) |
| r > 0.85 | 0 (0.00%) | 0 (0.00%) |

## 6. Every team and survey year

The following table aggregates five separately analyzed years per team at the unchanged default r > 0.75. Exact per-team results at **all three thresholds**, and all **55 team/year contexts per scenario**, including baseline comparisons, are in the linked complete report and CSVs below. They contain 330 dataset/threshold/team/year rows and 66 per-team aggregate rows; no team/year is omitted.

| Team | Baseline retained | Candidate Score | Unique | Strength pairs/trios | Weakness pairs/trios | 2-node | 3-node | Candidate retained | Progress |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Nursing | 232 | 51 | 157 | 4/3 | 2/0 | 163 | 3 | 217 | 166 |
| Emergency Services | 156 | 39 | 122 | 3/0 | 0/0 | 125 | 0 | 164 | 125 |
| Clinical Operations | 205 | 41 | 156 | 0/0 | 4/0 | 160 | 0 | 201 | 160 |
| Pharmacy | 150 | 31 | 81 | 0/0 | 0/0 | 81 | 0 | 112 | 86 |
| Laboratory | 96 | 35 | 102 | 1/0 | 0/0 | 103 | 0 | 138 | 105 |
| Diagnostic Imaging | 90 | 28 | 68 | 2/0 | 0/0 | 70 | 0 | 98 | 74 |
| Administration | 154 | 29 | 94 | 0/0 | 0/0 | 94 | 0 | 123 | 96 |
| Finance | 102 | 38 | 148 | 4/3 | 5/12 | 157 | 15 | 210 | 172 |
| Human Resources | 88 | 18 | 75 | 3/0 | 0/0 | 78 | 0 | 96 | 80 |
| Information Technology | 96 | 39 | 60 | 3/0 | 3/0 | 66 | 0 | 105 | 70 |
| Facilities and Operations | 79 | 33 | 103 | 2/0 | 8/6 | 113 | 6 | 152 | 122 |

### Detection diversity and demonstration limitations

At the default threshold, 29/55 contexts have displayed Connected detections, and 9/55 have trios. Connected Strength appears in 21 contexts and Weakness in 17. Unique findings remain common; 54 of 715 question/context cells have no additional relationship findings. Pharmacy and Administration have no default Connected findings across their five years; there is no rule that artificially fills categories.

The 24 default trios are concentrated: Finance has 15, Facilities and Operations 6, and Nursing 3. Finance 2024 has all ten qualifying Weakness trios among **Q00, Q04, Q07, Q08 and Q11**, with each trio's weakest r at least 0.792078. All are valid under the existing rule, but overlap heavily. The candidate does not solve combinatorial overlap by itself.

For 2026, default trios appear in Finance (1) and Facilities and Operations (4), all Weakness. Under r > 0.70, Nursing gains two Strength trios; r > 0.725 does not introduce a 2026 Strength trio. These are observed results, not a reason to change methodology solely for a demonstration.

| 2026 threshold | Team | Type | Exact trio | Weakest Pearson r | Largest item Welch p |
| --- | --- | --- | --- | --- | --- |
| 0.7 | Nursing | Connected Strength | Q00 / Q03 / Q07 | 0.720059 | 2.65409e-06 |
| 0.7 | Nursing | Connected Strength | Q00 / Q07 / Q12 | 0.714266 | 4.89814e-15 |
| 0.7 | Finance | Connected Weakness | Q00 / Q04 / Q11 | 0.720151 | 0.0359873 |
| 0.7 | Finance | Connected Weakness | Q00 / Q07 / Q11 | 0.807272 | 0.0174484 |
| 0.7 | Facilities and Operations | Connected Weakness | Q00 / Q04 / Q05 | 0.713952 | 0.00557247 |
| 0.7 | Facilities and Operations | Connected Weakness | Q00 / Q04 / Q06 | 0.756549 | 0.0215458 |
| 0.7 | Facilities and Operations | Connected Weakness | Q00 / Q04 / Q08 | 0.747399 | 0.0191423 |
| 0.7 | Facilities and Operations | Connected Weakness | Q00 / Q04 / Q11 | 0.761144 | 0.00262268 |
| 0.7 | Facilities and Operations | Connected Weakness | Q00 / Q06 / Q11 | 0.755097 | 0.0215458 |
| 0.7 | Facilities and Operations | Connected Weakness | Q00 / Q08 / Q11 | 0.711563 | 0.0191423 |
| 0.7 | Facilities and Operations | Connected Weakness | Q04 / Q06 / Q11 | 0.755097 | 0.0215458 |
| 0.7 | Facilities and Operations | Connected Weakness | Q04 / Q08 / Q11 | 0.711563 | 0.0191423 |
| 0.725 | Finance | Connected Weakness | Q00 / Q07 / Q11 | 0.807272 | 0.0174484 |
| 0.725 | Facilities and Operations | Connected Weakness | Q00 / Q04 / Q06 | 0.756549 | 0.0215458 |
| 0.725 | Facilities and Operations | Connected Weakness | Q00 / Q04 / Q08 | 0.747399 | 0.0191423 |
| 0.725 | Facilities and Operations | Connected Weakness | Q00 / Q04 / Q11 | 0.761144 | 0.00262268 |
| 0.725 | Facilities and Operations | Connected Weakness | Q00 / Q06 / Q11 | 0.755097 | 0.0215458 |
| 0.725 | Facilities and Operations | Connected Weakness | Q04 / Q06 / Q11 | 0.755097 | 0.0215458 |
| 0.75 | Finance | Connected Weakness | Q00 / Q07 / Q11 | 0.807272 | 0.0174484 |
| 0.75 | Facilities and Operations | Connected Weakness | Q00 / Q04 / Q06 | 0.756549 | 0.0215458 |
| 0.75 | Facilities and Operations | Connected Weakness | Q00 / Q04 / Q11 | 0.761144 | 0.00262268 |
| 0.75 | Facilities and Operations | Connected Weakness | Q00 / Q06 / Q11 | 0.755097 | 0.0215458 |
| 0.75 | Facilities and Operations | Connected Weakness | Q04 / Q06 / Q11 | 0.755097 | 0.0215458 |

Some previous examples disappear rather than being forced back in: Pharmacy 2023 changes from one displayed Connected Weakness pair to none at the default threshold. Nursing 2022 changes from no Connected findings to one Strength and one Weakness pair. See the full evidence before selecting demonstration contexts.

### Means versus employee engagement categories

Every original per-question score distribution is preserved, so yearly organization averages remain 3.403750, 3.416667, 3.432667, 3.451500 and 3.468583 (Q01–Q12 only). Nevertheless, changing which answers coexist within employees changes the distribution of their composite scores. For example, 2026 organization categories change as follows:

| Dataset | Engaged | Not engaged | Actively disengaged |
| --- | --- | --- | --- |
| baseline | 358 | 351 | 291 |
| candidate | 328 | 386 | 286 |

These changes are expected and should be reviewed before activation. They do not change the application's cutoffs (4–5, 3 to below 4, below 3). Full category counts by team/year are in `engagement_levels.csv`, and exact unchanged per-item frequencies/means in `question_summaries.csv`.

## 7. Recommendation: retain the official threshold pending review

**Prefer retaining r > 0.75 for the primary candidate review.** It already produces 68 displayed Connected findings and 24 trios while preserving the documented high-correlation criterion. r > 0.725 is a defensible *exploratory alternative to discuss*, producing 90 Connected findings and 37 trios; r > 0.70 yields 129 and 55, with more overlapping combinations.

The cutoff is an association/effect-size screen, not a significance level. Lowering it does not change alpha or prove better inferential quality. For a single bivariate linear relationship, the three cutoffs correspond to r² above 0.4900, 0.525625 and 0.5625 respectively; that is not a causal interpretation. Ordinal discretization, differing team sample sizes, repeated yearly employees, unadjusted multiple tests, organization/team clustering in the benchmark, and benchmark-model differences remain limitations of the existing exploratory method. No correction or formula change was introduced here.

The increase in qualifying Unique findings from 1,072 to 1,251 reflects changed associations against an unchanged benchmark. Since the candidate uses a different joint-distribution model, some additional Unique findings can reflect the synthesis assumptions rather than an intrinsically more realistic workplace. The model is plausible synthetic data, not an empirically validated healthcare population.

Approve or reject the **candidate and threshold separately**. Neither has been activated. Future activation would also need an explicit data-version/history/cache review: stable question-pair IDs must not silently reinterpret earlier notes and completion against different statistical evidence. That is outside this experiment; existing records are untouched.

## 8. Files, reproduction and complete results

Primary candidate's canonical four CSVs:

`data_generation/willowmere/candidates/varied_correlations_v2/outputs/{organizations,teams,questions,synthetic_engagement}.csv`

- [Primary candidate methodology/configuration](../data_generation/willowmere/candidates/varied_correlations_v2/METHODOLOGY.json)
- [Complete baseline/candidate report: all teams, years and thresholds](../data_generation/willowmere/candidates/varied_correlations_v2/analysis/REPORT.md)
- [All 330 team/year count rows, raw and retained](../data_generation/willowmere/candidates/varied_correlations_v2/analysis/team_year_counts.csv)
- [All 66 team aggregate rows](../data_generation/willowmere/candidates/varied_correlations_v2/analysis/team_counts.csv)
- [Organization totals across separately analyzed teams](../data_generation/willowmere/candidates/varied_correlations_v2/analysis/organization_counts.csv)
- [Year aggregates](../data_generation/willowmere/candidates/varied_correlations_v2/analysis/year_counts.csv)
- [Every displayed trio and weakest edge](../data_generation/willowmere/candidates/varied_correlations_v2/analysis/displayed_trios.csv)
- [Every Pearson coefficient, with scope](../data_generation/willowmere/candidates/varied_correlations_v2/analysis/correlations.csv)
- [Per-context correlation distributions](../data_generation/willowmere/candidates/varied_correlations_v2/analysis/correlation_distributions.csv)
- [Question descriptive summaries](../data_generation/willowmere/candidates/varied_correlations_v2/analysis/question_summaries.csv)
- [Employee engagement category counts](../data_generation/willowmere/candidates/varied_correlations_v2/analysis/engagement_levels.csv)
- [Evidence/configuration and protected source hashes](../data_generation/willowmere/candidates/varied_correlations_v2/analysis/SUMMARY.json)

`qualifying_findings.jsonl` in the same analysis folder preserves every raw qualifying finding, its scores/edges, visibility, suppression reasons and progress metadata. The first experiment and equivalent results remain under `varied_correlations_v1/`; its original candidate CSVs were not overwritten.

New source files:

- `data_generation/varied_correlations.py`: synthesis only, no detector or benchmark imports.
- `data_generation/candidate_analysis.py`: isolated candidate repository, private threshold modules, counts and descriptions.
- `scripts/analyze_synthetic_candidate.py`: offline generation/evaluation/reporting CLI; refuses existing destinations.
- `tests/test_synthetic_candidate.py`: focused tests for both models, strict boundaries, formula/display equivalence and isolated real application routes.
- This report. No existing application module, notebook, active dataset, metadata manifest, AI prompt/configuration or RAG resource was edited.

Reproduce the primary candidate into a **new** directory (existing outputs are deliberately protected):

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B scripts/analyze_synthetic_candidate.py \
  --model shared \
  --destination data_generation/willowmere/candidates/varied_correlations_v2_reproduction
```

Use `--model team` to reproduce the preserved v1 design. Do not run the old `scripts/generate_data.py` for this experiment; it is the original baseline-generation workflow, not the candidate workflow. No application configuration change is needed or authorized to reproduce the analysis.

## 9. Validation and remaining limits

- Structural contracts: exactly four canonical CSVs, 1,000 stable anonymous employees, 11 teams, 5,000 complete employee/year records, 2022–2026, valid keys/column order/metadata, no duplicates/missingness and integer 1–5 answers passed.
- Both saved candidate versions reproduced **byte for byte** from their recorded configurations. Original metadata bytes match exactly. All 715 marginal frequency distributions per candidate match baseline.
- Independent qualification checks preserve Welch/Fisher results, consistent directions, strict r boundaries, all three trio edges, raw inventory retention and current suppression/progress rules. Raw Score/Unique qualification is invariant across thresholds; displayed counts reconcile exactly.
- Candidate loading was tested through actual FastAPI analysis/score routes with a temporary SQLite store, including every team in 2022 and 2026. The full evaluator analyzes all 55 contexts at every threshold. No candidate was installed in the running application's repository.
- Protected hashes confirm all eight active data CSVs, two original notebooks, original generator/manifest and statistical/repository/configuration files unchanged (16 files). Read-only history comparison also confirms the 11 pre-existing non-session history tables still match their preceding live-validation fingerprints. These checks expose no note contents or credentials.
- **Final full test suite: 164 passed in 20.94 seconds**, including 14 candidate-specific cases across both designs and the existing 150 regression tests. Both saved datasets also reproduced byte for byte outside the test fixtures. No frontend build was necessary because no UI code changed. No live GWU request or deployment check was part of this experiment.

Remaining limitations are substantive rather than hidden: pooled organization coefficients do not span to 0.85; negative r did not arise; many trios are concentrated/overlapping; engagement-category membership changes despite unchanged item means; and a fixed-seed synthetic model is not a validated representation of real employee covariance. These are disclosed for review rather than solved by threshold relaxation, benchmark calibration or detection-targeted regeneration.
