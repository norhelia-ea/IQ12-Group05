# Data Synthesis V3 — fresh-response experiment and review

## 1. Executive summary

**V3 is generated, analyzed and validated, but inactive.** It meets the new from-scratch requirement: the generator receives only the existing roster and metadata, then samples all 65,000 Q00–Q12 scores anew. It neither rearranges previous responses nor preserves their distributions. The existing application, original Willowmere data, healthcare benchmark, prior candidates, statistical rules, notes, progress, SQLite and AI/RAG workflows remain unchanged.

**The result is a trade-off, not an unqualified improvement over V2.** V3 has more varied organization-level correlations, naturally changed question means/classifications and reasonable longitudinal persistence. However, at the documented r > 0.75 it has only **one Connected Strength pair and one three-node Weakness finding**, compared with V2's 28 Strength findings and 24 trios. It does not provide a balanced demonstration of all relationship types across teams. More total findings are mostly more Unique Relationships, not more Connected diversity.

No seed search or model adjustment was performed. The sole model and seed were fixed before analysis. Repeated runs were solely reproducibility checks and produced identical results. The sparse trio/Strength outcomes did not trigger detector-driven tuning, a benchmark change, or threshold relaxation.

**Recommendation:** retain V3 as a transparent from-scratch candidate for review; do not activate it automatically or call it a better demonstration dataset than V2. Review the fresh-response realism and the loss of Connected diversity separately. Any further model experiment, activation, history/versioning implementation or official threshold change requires subsequent authorization.

## 2. Sources reviewed and unchanged methodology

Reviewed the original `data_generation/generator.py`, original Willowmere generation document (`Goal Prompting/DNSC Practicum Willowmere Health Data Generation.docx`, especially §§2–7), `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx` (§§4.2–4.8 and §5.1), the active dataset, V2's generator/manifest/results, and the actual calculation, display and persistence code.

Key implementation references:

- `backend/iq12/analytics.py`: `correlation_matrix`, `welch_from_summary`, `fisher`, `candidates`, `connected_qualifies`, `qualifies`, `map_issues`.
- `backend/iq12/contracts.py`: `V2QualificationPolicy`, `DetectionIdentity` and `DetectionPresentationContract`.
- `backend/iq12/data.py::DataRepository.score_summary`: employee mean of **Q01–Q12**, with ≥4 Engaged, ≥3 to <4 Not engaged, and <3 Actively disengaged. Q00 is excluded.
- `backend/iq12/storage.py`: finding-scoped notes, messages, completion and immutable snapshots; reviewed for switch risks only, not changed.

The actual detector still uses two-sided Welch p ≤ 0.05 for Score Difference; independent-correlation Fisher r-to-z p ≤ 0.05 for Unique; and per-item significant above/below means plus strictly positive r above the chosen gate for Connected. A trio must satisfy **all three edges**. Unique has no Connected-r qualification gate. Benchmark responses are the unchanged same-year pool from 20 independent benchmark organizations, excluding Willowmere.

Every qualifying result is retained internally. Same-type Connected pairs contained in qualifying trios are suppressed for display; the same pair cannot reappear as Unique. Connected takes display precedence over a Unique representing that pair. Distinct overlapping trios retain independent progress. Score Difference remains visible but creates independent progress only when no displayed relationship covers its question. No formula, alpha, identifier format, suppression rule or completion behavior was changed.

The three cutoffs below are analysis-only scenarios executed in private instances of the **same source code**. The official application's gate stays **r > 0.75**, alpha stays **0.05**, and no active configuration switch was introduced.

## 3. Fresh-response model, parameters and seed

### Inputs and independence from old responses

`data_generation/ordinal_v3.py::load_structure` selects only `organization_id`, `respondent_id`, `team_id`, `survey_year` from the old survey CSV and reads the three metadata CSVs. The generator explicitly rejects a roster containing response columns. It has no benchmark, correlation, detection, rank-permutation or old-category input.

A test replaced every old response first with 1 and then with 5 in temporary input files: V3 output stayed byte-identical. All 13 overall question means and all 715 team/year/question frequency distributions differ from Original/V2. Approximately 23.70% of V3 cells coincidentally match Original and 23.48% match V2; with five possible ordinal values, numeric coincidences are expected. Forcing every cell to differ would itself condition on old answers and was not done.

The retained structure is exactly one organization, 11 original teams, 1,000 original anonymous employee IDs and fixed team assignments, five years 2022–2026, 5,000 rows and four canonical CSVs with unchanged metadata bytes and column order. There is no turnover, missingness, extra demographic field or new employee.

### Model specification

For each employee i, question q, team t and year y, generate a fresh latent score:

`X = location(q,t,y) + team_scale(t) × item_scale(q) × [loadings(q,t,y) · employee_factors(i,y) + residual_loading(q,t,y) × item_noise(i,q,y)]`.

Map X to integer 1–5 with fixed cut points **[-1.25, -0.40, 0.40, 1.25]**. These are documented model assumptions, not empirical quantiles fitted to old responses. No generated answer is subsequently edited.

- **New fixed seed: 20261107.** Independent SeedSequence streams use codes 10 (global measurement parameters), 20 (team parameters), 30 (stable employees) and 40 (annual changes), with team ordinal as an additional substream coordinate.
- **Three latent factors:** general engagement plus two exchangeable contextual components. Question shared variance is drawn on [0.45, 0.95] using Beta(0.75, 0.75). The general factor's fraction of that shared variance is drawn on [0.30, 0.80] using Beta(1.2, 1.2); contextual directions have random angles in [-0.80, 0.80] radians. No survey hierarchy, named question pair or trio determines a loading.
- In this draw the general factor's share of shared variance varies **0.358–0.734** across questions; contextual factors dominate some items. A single general factor does not dominate every item.
- Team loading deviations have SD 0.045. Annual loading perturbations use AR coefficient 0.65 and innovation SD 0.020. Latent shared variance is capped at 0.94 to leave independent item noise; this does not cap observed Pearson coefficients. All 55 model covariance matrices are positive definite; the smallest observed model eigenvalue is about 0.060079.
- Persistent employee factors have weight 0.80, with a complementary annual factor process of AR(0.45). Item-specific stable residuals have weight 0.30. New annual residuals allow changed responses while preserving plausible individual persistence.
- Team response scales are lognormal with log-SD 0.12; item scales have log-SD 0.06. These allow team/item response variability to differ.
- Location = global 0.30 + question effect (SD 0.20) + team effect (SD 0.22) + team/question effect (SD 0.16) + year trend. Global annual trend is 0.015, with team trend SD 0.025 and question trend SD 0.015. A team-time AR(0.60) process has innovation SD 0.070; item/year location noise has SD 0.040.
- **Q00:** its own location, loadings and independent residual are generated through the same exchangeable model. It can share latent influences with other items but is never computed from their observed scores and is excluded from engagement composites.

All parameters are in `METHODOLOGY.json`; every realized team's annual loading matrix, residual loading, location and scale is in `REALIZED_MODEL.json`. No item-loading groups were chosen to produce a detection, and no data-driven model adjustment was needed to obtain meaningful correlation spread.

## 4. Statistical scope and counting conventions

Official findings sum **55 separately calculated team/year contexts**: 11 teams × five years. These are not pooled organizational detections, and repeated employees/shared benchmark samples mean they are not 55 independent studies.

All Tables A/B counts are **retained after the existing prioritization/deduplication**. Type totals and relationship-size totals overlap: a Unique is also a two-node relationship, and a Connected trio is also a three-node relationship. **Do not add these rows together.** Total retained includes visible single-item Score Differences; distinct progress excludes covered Scores and hidden pairs/Unique findings.

## 5. Required Table A — V3 retained detections by threshold

| Detection | r > 0.70 | r > 0.725 | r > 0.75 |
| --- | --- | --- | --- |
| Score Difference | 452 | 452 | 452 |
| Unique Relationship | 1517 | 1526 | 1540 |
| Connected Strength | 6 | 2 | 1 |
| Connected Weakness | 79 | 60 | 40 |
| Two-node relationships | 1593 | 1585 | 1580 |
| Three-node relationships | 9 | 3 | 1 |
| Total retained detections | 2054 | 2040 | 2033 |
| Distinct progress items | 1611 | 1597 | 1593 |

### Raw versus displayed Connected pairs/trios

| Threshold | Strength raw pairs/trios | Strength displayed pairs/trios | Weakness raw pairs/trios | Weakness displayed pairs/trios |
| --- | --- | --- | --- | --- |
| 0.7 | 6/0 | 6/0 | 95/9 | 70/9 |
| 0.725 | 2/0 | 2/0 | 65/3 | 57/3 |
| 0.75 | 1/0 | 1/0 | 42/1 | 39/1 |

The **452 qualifying Score Differences and 1,582 qualifying Unique Relationships** do not change across these thresholds. Unique visibility changes indirectly when new Connected findings take precedence. Progress eligibility also changes through the existing coverage mapping; no statistical Score qualification changes with r.

## 6. Required Table B — Original versus V2 versus V3 at r > 0.75

| Indicator | Original | V2 | V3 |
| --- | --- | --- | --- |
| Score Difference | 382 | 382 | 452 |
| Unique Relationship | 1016 | 1166 | 1540 |
| Connected Strength | 27 | 28 | 1 |
| Connected Weakness | 23 | 40 | 40 |
| Two-node relationships | 1061 | 1210 | 1580 |
| Three-node relationships | 5 | 24 | 1 |
| Total retained detections | 1448 | 1616 | 2033 |
| Distinct progress items | 1126 | 1256 | 1593 |

### Number of contexts containing each kind of finding

| Dataset | Threshold | Connected contexts /55 | Strength contexts /55 | Weakness contexts /55 | Trio contexts /55 | Question/context cells without relationships /715 |
| --- | --- | --- | --- | --- | --- | --- |
| Original | 0.75 | 32 | 17 | 16 | 3 | 120 |
| V2 | 0.75 | 29 | 21 | 17 | 9 | 54 |
| V3 | 0.7 | 40 | 5 | 35 | 7 | 19 |
| V3 | 0.725 | 34 | 2 | 32 | 2 | 19 |
| V3 | 0.75 | 25 | 1 | 24 | 1 | 22 |

### Why Strength/trios become rare

V3 has **130/4,290** team/year correlations above 0.75, compared with 447 in V2 and 445 in Original. Of these V3 edges, only one has both items significantly above benchmark; 42 have both significantly below. Other high-r edges fail the same-direction or item-level Welch conditions. Qualifying Score directions are 173 above and 279 below, versus Original/V2's 174 above and 208 below. Thus rarity is the **intersection of the new association structure with score direction/significance**, not a display defect or just a shortage of above-benchmark scores.

The only default Strength is **Human Resources 2026 Q00/Q12**, r = 0.752174; item Welch p-values are 0.006030 and 0.016480. The only default trio is **Pharmacy 2026 Q01/Q02/Q08**, with minimum edge r = 0.750964 and maximum item Welch p = 0.000428. Classification uses full precision, not rounded visualization labels.

The probability of all three trio edges passing is more restrictive than one pair passing. The broader lower-correlation population does not guarantee Connected findings. No minimum was imposed and no rare category was forced into a team.

## 7. Correlation distributions — all three datasets

Denominators are explicitly distinct:

1. **Within teams:** 4,290 coefficients = 55 contexts × 78 unordered Q00–Q12 pairs, excluding diagonal/symmetric duplicates. Every context/pair has equal weight, not employee-size weighting.
2. **Pooled organization by year:** 78 pairs per year, each using 1,000 employee responses. Five annual scopes contain 390 coefficients in total. These are descriptive correlations, not additional IQ12 detections.
3. **All years pooled:** 78 pairs from 5,000 employee/year rows involving the same 1,000 employees. They are descriptive only; the rows are not independent employees.

Negative r belongs to the r < 0.40 bin; its separately reported count is not added a second time. Standard deviation uses ddof=0. Strict 0.40 < r < 0.85 percentages equal the inclusive-bin interval percentages here because no coefficient is exactly 0.40 or 0.85.

### Within-team distribution across all 55 contexts

| Interval | Original count (%) | V2 count (%) | V3 count (%) |
| --- | --- | --- | --- |
| r < 0.40 | 49 (1.14%) | 370 (8.62%) | 965 (22.49%) |
| 0.40 <= r < 0.50 | 113 (2.63%) | 635 (14.80%) | 1081 (25.20%) |
| 0.50 <= r < 0.60 | 645 (15.03%) | 1153 (26.88%) | 1169 (27.25%) |
| 0.60 <= r < 0.70 | 2027 (47.25%) | 1250 (29.14%) | 761 (17.74%) |
| 0.70 <= r < 0.75 | 1011 (23.57%) | 435 (10.14%) | 184 (4.29%) |
| 0.75 <= r < 0.80 | 373 (8.69%) | 261 (6.08%) | 91 (2.12%) |
| 0.80 <= r <= 0.85 | 66 (1.54%) | 150 (3.50%) | 36 (0.84%) |
| r > 0.85 | 6 (0.14%) | 36 (0.84%) | 3 (0.07%) |

| Summary | Original | V2 | V3 |
| --- | --- | --- | --- |
| minimum | 0.002768 | 0.058496 | -0.082628 |
| maximum | 0.876109 | 0.905950 | 0.880941 |
| mean | 0.661175 | 0.590176 | 0.502540 |
| median | 0.672646 | 0.599050 | 0.507823 |
| std_population | 0.084360 | 0.131059 | 0.138900 |
| negative_count | 0.000000 | 0.000000 | 3.000000 |
| negative_percent | 0.000000 | 0.000000 | 0.069930 |
| percent_strict_040_to_085 | 98.717949 | 90.536131 | 77.435897 |
| percent_070_to_080 | 32.261072 | 16.223776 | 6.410256 |

V3 has three weak negative sample correlations: Information Technology 2026 Q00/Q07 (-0.011228) and Q01/Q05 (-0.020365), and Facilities and Operations 2025 Q00/Q03 (-0.082628), each with 60 respondents. These are not imposed negative pairs. V3 has 965 coefficients below 0.40 and three above 0.85, retained rather than clipped or redrawn.

### Organization-pooled summary, separately for every year and all years

| Dataset | Scope/year | n | Min | Max | Mean | Median | SD | % 0.40–0.85 | % 0.70–0.80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | All 5 years | 78 | 0.5114 | 0.6781 | 0.6181 | 0.6245 | 0.0373 | 100.0000 | 0.0000 |
| V2 | All 5 years | 78 | 0.3740 | 0.7080 | 0.5463 | 0.5591 | 0.0666 | 98.7179 | 2.5641 |
| V3 | All 5 years | 78 | 0.2767 | 0.7358 | 0.5227 | 0.5181 | 0.0959 | 89.7436 | 5.1282 |
| Original | 2022 | 78 | 0.5175 | 0.6809 | 0.6106 | 0.6121 | 0.0402 | 100.0000 | 0.0000 |
| Original | 2023 | 78 | 0.4923 | 0.6910 | 0.6215 | 0.6263 | 0.0390 | 100.0000 | 0.0000 |
| Original | 2024 | 78 | 0.5142 | 0.6904 | 0.6217 | 0.6243 | 0.0375 | 100.0000 | 0.0000 |
| Original | 2025 | 78 | 0.4899 | 0.6970 | 0.6207 | 0.6309 | 0.0449 | 100.0000 | 0.0000 |
| Original | 2026 | 78 | 0.4890 | 0.6969 | 0.6198 | 0.6262 | 0.0438 | 100.0000 | 0.0000 |
| V2 | 2022 | 78 | 0.3727 | 0.7251 | 0.5397 | 0.5475 | 0.0764 | 98.7179 | 3.8462 |
| V2 | 2023 | 78 | 0.4062 | 0.7424 | 0.5616 | 0.5652 | 0.0678 | 100.0000 | 2.5641 |
| V2 | 2024 | 78 | 0.3845 | 0.6981 | 0.5528 | 0.5628 | 0.0637 | 98.7179 | 0.0000 |
| V2 | 2025 | 78 | 0.3508 | 0.7075 | 0.5369 | 0.5445 | 0.0696 | 97.4359 | 1.2821 |
| V2 | 2026 | 78 | 0.3548 | 0.7083 | 0.5441 | 0.5516 | 0.0722 | 98.7179 | 1.2821 |
| V3 | 2022 | 78 | 0.2952 | 0.7463 | 0.5232 | 0.5230 | 0.0985 | 87.1795 | 6.4103 |
| V3 | 2023 | 78 | 0.2693 | 0.7259 | 0.5216 | 0.5177 | 0.0946 | 89.7436 | 2.5641 |
| V3 | 2024 | 78 | 0.2509 | 0.7549 | 0.5230 | 0.5193 | 0.0992 | 89.7436 | 3.8462 |
| V3 | 2025 | 78 | 0.2493 | 0.7329 | 0.5265 | 0.5263 | 0.0962 | 91.0256 | 5.1282 |
| V3 | 2026 | 78 | 0.3048 | 0.7672 | 0.5204 | 0.5118 | 0.0994 | 88.4615 | 5.1282 |

### Pooled bin counts, by individual year and all-year scope


**pooled_organization_year_diagnostic, 2022; denominator 78 per dataset:**

| Interval | Original count (%) | V2 count (%) | V3 count (%) |
| --- | --- | --- | --- |
| r < 0.40 | 0 (0.00%) | 1 (1.28%) | 10 (12.82%) |
| 0.40 <= r < 0.50 | 0 (0.00%) | 22 (28.21%) | 24 (30.77%) |
| 0.50 <= r < 0.60 | 29 (37.18%) | 42 (53.85%) | 28 (35.90%) |
| 0.60 <= r < 0.70 | 49 (62.82%) | 10 (12.82%) | 11 (14.10%) |
| 0.70 <= r < 0.75 | 0 (0.00%) | 3 (3.85%) | 5 (6.41%) |
| 0.75 <= r < 0.80 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| 0.80 <= r <= 0.85 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| r > 0.85 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

**pooled_organization_year_diagnostic, 2023; denominator 78 per dataset:**

| Interval | Original count (%) | V2 count (%) | V3 count (%) |
| --- | --- | --- | --- |
| r < 0.40 | 0 (0.00%) | 0 (0.00%) | 8 (10.26%) |
| 0.40 <= r < 0.50 | 1 (1.28%) | 16 (20.51%) | 25 (32.05%) |
| 0.50 <= r < 0.60 | 19 (24.36%) | 38 (48.72%) | 29 (37.18%) |
| 0.60 <= r < 0.70 | 58 (74.36%) | 22 (28.21%) | 14 (17.95%) |
| 0.70 <= r < 0.75 | 0 (0.00%) | 2 (2.56%) | 2 (2.56%) |
| 0.75 <= r < 0.80 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| 0.80 <= r <= 0.85 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| r > 0.85 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

**pooled_organization_year_diagnostic, 2024; denominator 78 per dataset:**

| Interval | Original count (%) | V2 count (%) | V3 count (%) |
| --- | --- | --- | --- |
| r < 0.40 | 0 (0.00%) | 1 (1.28%) | 8 (10.26%) |
| 0.40 <= r < 0.50 | 0 (0.00%) | 18 (23.08%) | 25 (32.05%) |
| 0.50 <= r < 0.60 | 21 (26.92%) | 43 (55.13%) | 28 (35.90%) |
| 0.60 <= r < 0.70 | 57 (73.08%) | 16 (20.51%) | 14 (17.95%) |
| 0.70 <= r < 0.75 | 0 (0.00%) | 0 (0.00%) | 2 (2.56%) |
| 0.75 <= r < 0.80 | 0 (0.00%) | 0 (0.00%) | 1 (1.28%) |
| 0.80 <= r <= 0.85 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| r > 0.85 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

**pooled_organization_year_diagnostic, 2025; denominator 78 per dataset:**

| Interval | Original count (%) | V2 count (%) | V3 count (%) |
| --- | --- | --- | --- |
| r < 0.40 | 0 (0.00%) | 2 (2.56%) | 7 (8.97%) |
| 0.40 <= r < 0.50 | 1 (1.28%) | 23 (29.49%) | 25 (32.05%) |
| 0.50 <= r < 0.60 | 22 (28.21%) | 41 (52.56%) | 30 (38.46%) |
| 0.60 <= r < 0.70 | 55 (70.51%) | 11 (14.10%) | 12 (15.38%) |
| 0.70 <= r < 0.75 | 0 (0.00%) | 1 (1.28%) | 4 (5.13%) |
| 0.75 <= r < 0.80 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| 0.80 <= r <= 0.85 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| r > 0.85 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

**pooled_organization_year_diagnostic, 2026; denominator 78 per dataset:**

| Interval | Original count (%) | V2 count (%) | V3 count (%) |
| --- | --- | --- | --- |
| r < 0.40 | 0 (0.00%) | 1 (1.28%) | 9 (11.54%) |
| 0.40 <= r < 0.50 | 1 (1.28%) | 20 (25.64%) | 28 (35.90%) |
| 0.50 <= r < 0.60 | 23 (29.49%) | 42 (53.85%) | 24 (30.77%) |
| 0.60 <= r < 0.70 | 54 (69.23%) | 14 (17.95%) | 13 (16.67%) |
| 0.70 <= r < 0.75 | 0 (0.00%) | 1 (1.28%) | 3 (3.85%) |
| 0.75 <= r < 0.80 | 0 (0.00%) | 0 (0.00%) | 1 (1.28%) |
| 0.80 <= r <= 0.85 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| r > 0.85 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |

**pooled_all_waves_diagnostic, 2022-2026; denominator 78 per dataset:**

| Interval | Original count (%) | V2 count (%) | V3 count (%) |
| --- | --- | --- | --- |
| r < 0.40 | 0 (0.00%) | 1 (1.28%) | 8 (10.26%) |
| 0.40 <= r < 0.50 | 0 (0.00%) | 20 (25.64%) | 27 (34.62%) |
| 0.50 <= r < 0.60 | 23 (29.49%) | 43 (55.13%) | 28 (35.90%) |
| 0.60 <= r < 0.70 | 55 (70.51%) | 12 (15.38%) | 11 (14.10%) |
| 0.70 <= r < 0.75 | 0 (0.00%) | 2 (2.56%) | 4 (5.13%) |
| 0.75 <= r < 0.80 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| 0.80 <= r <= 0.85 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| r > 0.85 | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |


There are zero negative or non-evaluable pooled coefficients. The organization-level spread improves over V2 (all-wave SD 0.09595 versus 0.06657), but annual pooled maxima are 0.726–0.767 rather than 0.85. An exact endpoint was not forced. Compared with V2, the within-team share in the target interval falls from 90.54% to 77.44%; reduced concentration at 0.70–0.80 should not be confused with improvement on every distribution measure.

## 8. Detection diversity by team and year

Every table below sums separately calculated team/year detections. Full results for all 55 contexts and every requested scenario are in `analysis/team_year_counts.csv` and the complete generated `analysis/RESULTS.md`: **275 rows**, comprising Original and V2 at 0.75 and V3 at all three cutoffs. No team/year is omitted. The per-team CSV contains 55 aggregate rows across those same five dataset/scenario combinations.

### Per-team default detections across five years

| Dataset | Team | Score | Unique | Strength | Weakness | 2-node | 3-node | Retained |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | Nursing | 51 | 180 | 0 | 1 | 181 | 0 | 232 |
| Original | Emergency Services | 39 | 111 | 0 | 6 | 114 | 3 | 156 |
| Original | Clinical Operations | 41 | 160 | 2 | 2 | 164 | 0 | 205 |
| Original | Pharmacy | 31 | 116 | 2 | 1 | 119 | 0 | 150 |
| Original | Laboratory | 35 | 56 | 0 | 5 | 61 | 0 | 96 |
| Original | Diagnostic Imaging | 28 | 59 | 1 | 2 | 62 | 0 | 90 |
| Original | Administration | 29 | 114 | 11 | 0 | 124 | 1 | 154 |
| Original | Finance | 38 | 57 | 6 | 1 | 63 | 1 | 102 |
| Original | Human Resources | 18 | 67 | 3 | 0 | 70 | 0 | 88 |
| Original | Information Technology | 39 | 54 | 2 | 1 | 57 | 0 | 96 |
| Original | Facilities and Operations | 33 | 42 | 0 | 4 | 46 | 0 | 79 |
| V2 | Nursing | 51 | 157 | 7 | 2 | 163 | 3 | 217 |
| V2 | Emergency Services | 39 | 122 | 3 | 0 | 125 | 0 | 164 |
| V2 | Clinical Operations | 41 | 156 | 0 | 4 | 160 | 0 | 201 |
| V2 | Pharmacy | 31 | 81 | 0 | 0 | 81 | 0 | 112 |
| V2 | Laboratory | 35 | 102 | 1 | 0 | 103 | 0 | 138 |
| V2 | Diagnostic Imaging | 28 | 68 | 2 | 0 | 70 | 0 | 98 |
| V2 | Administration | 29 | 94 | 0 | 0 | 94 | 0 | 123 |
| V2 | Finance | 38 | 148 | 7 | 17 | 157 | 15 | 210 |
| V2 | Human Resources | 18 | 75 | 3 | 0 | 78 | 0 | 96 |
| V2 | Information Technology | 39 | 60 | 3 | 3 | 66 | 0 | 105 |
| V2 | Facilities and Operations | 33 | 103 | 2 | 14 | 113 | 6 | 152 |
| V3 | Nursing | 56 | 221 | 0 | 8 | 229 | 0 | 285 |
| V3 | Emergency Services | 44 | 187 | 0 | 3 | 190 | 0 | 234 |
| V3 | Clinical Operations | 43 | 170 | 0 | 0 | 170 | 0 | 213 |
| V3 | Pharmacy | 38 | 110 | 0 | 8 | 117 | 1 | 156 |
| V3 | Laboratory | 40 | 113 | 0 | 3 | 116 | 0 | 156 |
| V3 | Diagnostic Imaging | 33 | 99 | 0 | 0 | 99 | 0 | 132 |
| V3 | Administration | 34 | 186 | 0 | 1 | 187 | 0 | 221 |
| V3 | Finance | 39 | 109 | 0 | 4 | 113 | 0 | 152 |
| V3 | Human Resources | 27 | 75 | 1 | 0 | 76 | 0 | 103 |
| V3 | Information Technology | 47 | 160 | 0 | 0 | 160 | 0 | 207 |
| V3 | Facilities and Operations | 51 | 110 | 0 | 13 | 123 | 0 | 174 |

All 11 teams have findings, but the mixes are not evenly distributed. At the default, 25 contexts have Connected findings; only one has Strength. Clinical Operations, Diagnostic Imaging and Information Technology have no default Connected finding across their five years. Most retained V3 findings are Unique Relationships. There remain 22 question/context cells with no additional relationships; none was artificially filled.

## 9. Overlapping and concentrated trios

| Dataset | Threshold | Displayed trios | Teams with trios | Largest team | Its trios | Its share (%) | Top-two share (%) | HHI |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 0.75 | 5 | 3 | Emergency Services | 3 | 60.00 | 80.00 | 0.4400 |
| V2 | 0.75 | 24 | 3 | Finance | 15 | 62.50 | 87.50 | 0.4688 |
| V3 | 0.7 | 9 | 4 | Finance | 3 | 33.33 | 66.67 | 0.2840 |
| V3 | 0.725 | 3 | 2 | Pharmacy | 2 | 66.67 | 100.00 | 0.5556 |
| V3 | 0.75 | 1 | 1 | Pharmacy | 1 | 100.00 | 100.00 | 1.0000 |

At 0.75, V2's Finance share was 15/24 = 62.5%; V3's Pharmacy share is 1/1 = 100%. V3 removes the dense default clique behavior mainly by having almost no trios; this is **not** evidence of better balanced detection coverage. V2 Finance 2024 had ten Weakness trios formed by the five-question complete group Q00/Q04/Q07/Q08/Q11. V3 has no complete four-question group in the retained-trio graph at any evaluated cutoff.

At 0.70, V3 has nine trios across four teams. Pharmacy 2026 has two sharing Q01/Q08, and Finance 2024 has two sharing Q04/Q08. Those are separate findings under the approved rules. At 0.725, Pharmacy retains two overlapping trios; at 0.75 only Q01/Q02/Q08 survives. No trio was merged or dropped to change the presentation outcome.

### Every V3 displayed trio

| Threshold | Team | Year | Type | Questions | Minimum r | Largest Welch p |
| --- | --- | --- | --- | --- | --- | --- |
| 0.7 | Pharmacy | 2025 | Connected Weakness | Q01 / Q02 / Q08 | 0.704681 | 0.00453267 |
| 0.7 | Pharmacy | 2026 | Connected Weakness | Q01 / Q02 / Q08 | 0.750964 | 0.000428013 |
| 0.7 | Pharmacy | 2026 | Connected Weakness | Q01 / Q04 / Q08 | 0.725835 | 0.000428013 |
| 0.7 | Laboratory | 2023 | Connected Weakness | Q04 / Q08 / Q10 | 0.706478 | 2.06034e-05 |
| 0.7 | Laboratory | 2024 | Connected Weakness | Q04 / Q08 / Q10 | 0.710309 | 0.00369271 |
| 0.7 | Finance | 2024 | Connected Weakness | Q04 / Q07 / Q08 | 0.727864 | 0.00267075 |
| 0.7 | Finance | 2024 | Connected Weakness | Q04 / Q08 / Q10 | 0.718242 | 0.00161521 |
| 0.7 | Finance | 2025 | Connected Weakness | Q01 / Q04 / Q07 | 0.700610 | 0.0355412 |
| 0.7 | Facilities and Operations | 2022 | Connected Weakness | Q02 / Q04 / Q08 | 0.712628 | 4.99226e-09 |
| 0.725 | Pharmacy | 2026 | Connected Weakness | Q01 / Q02 / Q08 | 0.750964 | 0.000428013 |
| 0.725 | Pharmacy | 2026 | Connected Weakness | Q01 / Q04 / Q08 | 0.725835 | 0.000428013 |
| 0.725 | Finance | 2024 | Connected Weakness | Q04 / Q07 / Q08 | 0.727864 | 0.00267075 |
| 0.75 | Pharmacy | 2026 | Connected Weakness | Q01 / Q02 / Q08 | 0.750964 | 0.000428013 |

## 10. Engagement realism and year-to-year change

These are descriptive evaluations, not validated empirical norms for a real healthcare workforce. No plausibility result was used to alter the generated observations.

### Question means across all employees/years

| Question | Original | V2 | V3 |
| --- | --- | --- | --- |
| Q00 | 3.6708 | 3.6708 | 3.7612 |
| Q01 | 3.6192 | 3.6192 | 3.4888 |
| Q02 | 3.4432 | 3.4432 | 3.2354 |
| Q03 | 3.6226 | 3.6226 | 3.6210 |
| Q04 | 2.9070 | 2.9070 | 2.8186 |
| Q05 | 3.4332 | 3.4332 | 3.2758 |
| Q06 | 3.2336 | 3.2336 | 3.1282 |
| Q07 | 3.4910 | 3.4910 | 3.6772 |
| Q08 | 3.4732 | 3.4732 | 2.9514 |
| Q09 | 3.2740 | 3.2740 | 3.3362 |
| Q10 | 3.7062 | 3.7062 | 3.3242 |
| Q11 | 3.1984 | 3.1984 | 3.1334 |
| Q12 | 3.8140 | 3.8140 | 3.3860 |

### Organization composites and classifications: Q01–Q12 only

| Dataset | Year | Mean | Engaged n (%) | Not engaged n (%) | Actively disengaged n (%) |
| --- | --- | --- | --- | --- | --- |
| Original | 2022 | 3.403750 | 314 (31.4%) | 372 (37.2%) | 314 (31.4%) |
| Original | 2023 | 3.416667 | 337 (33.7%) | 331 (33.1%) | 332 (33.2%) |
| Original | 2024 | 3.432667 | 345 (34.5%) | 325 (32.5%) | 330 (33.0%) |
| Original | 2025 | 3.451500 | 342 (34.2%) | 351 (35.1%) | 307 (30.7%) |
| Original | 2026 | 3.468583 | 358 (35.8%) | 351 (35.1%) | 291 (29.1%) |
| V2 | 2022 | 3.403750 | 314 (31.4%) | 374 (37.4%) | 312 (31.2%) |
| V2 | 2023 | 3.416667 | 327 (32.7%) | 364 (36.4%) | 309 (30.9%) |
| V2 | 2024 | 3.432667 | 324 (32.4%) | 375 (37.5%) | 301 (30.1%) |
| V2 | 2025 | 3.451500 | 326 (32.6%) | 371 (37.1%) | 303 (30.3%) |
| V2 | 2026 | 3.468583 | 328 (32.8%) | 386 (38.6%) | 286 (28.6%) |
| V3 | 2022 | 3.241417 | 220 (22.0%) | 399 (39.9%) | 381 (38.1%) |
| V3 | 2023 | 3.247500 | 227 (22.7%) | 390 (39.0%) | 383 (38.3%) |
| V3 | 2024 | 3.281417 | 241 (24.1%) | 382 (38.2%) | 377 (37.7%) |
| V3 | 2025 | 3.314583 | 243 (24.3%) | 417 (41.7%) | 340 (34.0%) |
| V3 | 2026 | 3.321833 | 250 (25.0%) | 432 (43.2%) | 318 (31.8%) |

V3's lower organization average (3.241–3.322 versus Original/V2 3.404–3.469) and 22.0–25.0% engaged are outcomes of its newly sampled locations and distribution. They were not matched to prior means or the benchmark. The active IQ12 classifications themselves remain unchanged.

### Team variability, floor/ceiling and employee persistence

| Dataset | Team/year item mean range | Team composite range | Largest annual team-mean change | Max single category share in any item/context | Floor 1 | Ceiling 5 | Mean adjacent-wave composite r | Same adjacent item response |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 2.232–4.271 | 3.231–3.694 | 0.243 | 56.47% | 6.63% | 23.87% | 0.788 | 42.22% |
| V2 | 2.232–4.271 | 3.231–3.694 | 0.243 | 56.47% | 6.63% | 23.87% | 0.662 | 37.38% |
| V3 | 2.333–4.369 | 2.689–3.790 | 0.251 | 60.00% | 6.38% | 17.08% | 0.761 | 39.52% |

### Response-category frequencies across all 65,000 cells

| Dataset | Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| --- | --- | --- | --- | --- | --- |
| Original | 4312 (6.63%) | 10791 (16.60%) | 16568 (25.49%) | 17811 (27.40%) | 15518 (23.87%) |
| V2 | 4312 (6.63%) | 10791 (16.60%) | 16568 (25.49%) | 17811 (27.40%) | 15518 (23.87%) |
| V3 | 4148 (6.38%) | 11704 (18.01%) | 19566 (30.10%) | 18477 (28.43%) | 11105 (17.08%) |

V3's largest single category share in an item/team/year is 60%, not nearly everyone. Its organization-wide largest category is score 3 (30.10% of answers); floor and ceiling rates are 6.38% and 17.08%. This reduces the prior ceiling rate of 23.87% without forcing a match to any external target. No employee has an identical entire survey in all five V3 years.

Across adjacent waves, V3 item persistence correlations range 0.348–0.689 and organization composite persistence averages 0.761 (Original 0.788; V2 0.662). Mean absolute item change is 0.775 scale points; 2.06% of adjacent item changes are at least three points. Only 0.15% of adjacent complete survey vectors happen to be identical. These observations are consistent with persistent traits plus independent response noise, not perfect stability or unstructured annual resampling.

Team/year engaged percentages range 6.67–51.11%, not-engaged 30–55%, and actively disengaged 15–63.33%. This is substantially more between-team spread than Original/V2 and should be reviewed as a modeling consequence rather than declared empirically realistic without real reference data. The largest annual team composite change is 0.251 on the 1–5 scale (Original/V2 0.243), consistent with the documented moderate trend/AR variation; no unexplained abrupt regime change was inserted.

`question_summaries.csv` gives every question/team/year mean, SD and category count, including pooled organization summaries. `engagement_levels.csv` gives all 180 dataset/team-or-organization/year classifications. `employee_engagement_scores.csv` gives all 15,000 synthetic employee/year composites and classes across the three datasets. `employee_persistence.csv` gives each adjacent interval, question and team rather than only the summary above.

## 11. Dataset identity and future history protection — recommendation only

`DetectionIdentity` encodes team, year, type and questions, **not dataset version**. Identical strings therefore do not establish unchanged evidence after a switch. All V3 responses are freshly simulated even where an ID still qualifies.

| comparison | same_qualifying_ids | no_longer_qualifying_ids | newly_qualifying_ids | shared_ids_with_display_state_changed | shared_ids_with_progress_eligibility_changed |
| --- | --- | --- | --- | --- | --- |
| Original to V3 | 705 | 812 | 1373 | 41 | 83 |
| V2 to V3 | 747 | 998 | 1331 | 45 | 64 |

For Original→V3, 705 qualifying IDs persist but 812 disappear and 1,373 appear; 83 shared IDs change progress eligibility and 41 change visibility. These are all qualifying inventory IDs, including hidden findings, not counts of actual saved user records or completed items. They are not a migration mapping. The experiment never reassigns or deletes history.

### Concrete risks in current code

| Area | Existing implementation | Future-switch risk |
| --- | --- | --- |
| Saved Notes / preserved feedback | `Store.notes`, `note_context`, `feedback_v2`: team/year/finding ID scope | Old employee context could be presented or sent to AI as if it described new evidence |
| Conversation Notes / chat | `saved_notes_v2`, `messages`, `Store.history`, `team_note_context` | Old conversations can attach to new synthetic facts through the same IDs |
| Completion | `progress_v2` keyed by finding ID | An old addressed flag could mark a new finding reviewed without review |
| Question progress | `main.progress_payload` recomputes covered relationships from inventory and ID-scoped states | Counts and completion eligibility change even if an item's ID survives |
| Statistical caches | `DataRepository` reads data at initialization; `analysis` and `benchmark_year` use lru_cache | Replacing CSVs alone leaves old in-memory tables/results until an explicit lifecycle change |
| AI generation cache | `AIService.cache_key` hashes analytical facts, feedback, corpus, model and policy | Fact hashing helps avoid exact generation-cache reuse, but is not complete dataset isolation |
| Historical snapshots / fallbacks | `Store.snapshot` and `main.cached_details` use team/year/finding ID, policy/prompt/corpus compatibility | Old snapshots can remain visible through historical/previous-output paths without explicit dataset provenance |
| Frontend scope | `useDetectionAI` and chat/view state scope team/year/finding | An in-place switch could leave visible/pending old content in an apparently unchanged selection |

### Safe version-isolation proposal (not implemented)

1. Identify each immutable dataset version using a manifest/content hash covering response and metadata files, with the benchmark version recorded separately. Keep existing detection IDs unchanged **within** each version, but scope runtime state by dataset version as well.
2. The simplest academic-project option is a new, explicitly selected **version-specific SQLite store/runtime namespace** for V3, while retaining the entire baseline store as an accessible read-only archive. No old notes, feedback, chat or addressed flags should become V3 records by default. A versioned schema is an alternative, but would require a separately approved migration.
3. Preserve historical notes and exact AI snapshots with their original evidence/data version. Offer explicit historical browsing; do not automatically map them through identical question-pair strings. If a manager wants to carry context forward, make it an intentional new note attributed to its old version, not an automatic completion or inferred equivalence.
4. Recompute V3 qualification, display and question-progress denominators from scratch; start V3 completion unaddressed. Review access/session handling separately from analytical history.
5. Construct a fresh repository, reset version-dependent memory/frontend state, and include version identity in cache/snapshot requests and background-response guards. Existing fact-hashed AI caches are useful but not sufficient on their own. The global research-only daily tip can remain dataset-independent; it must not become a source of cross-version statistical state.
6. Back up and verify the original store before any future switch and test rollback/explicit archive access. Approval must precede every actual switch or migration. None of these changes was made during this task.

## 12. Validation results

- **172 tests passed** in the full existing-plus-V3 suite (47.84 seconds), including eight new V3 tests using actual generated data. The original 164 tests remain passing.
- Exact structure, fixed roster/year coverage, stable assignments, four canonical CSVs, complete integer 1–5 answers, valid metadata/keys and no duplicate employee/year records passed the existing structural validator.
- Fresh-source independence passed the old-answers-all-1 versus all-5 test. Generation still produces identical V3 responses. All 715 empirical marginal frequency distributions are newly different, and all 13 question averages change.
- Every team's V3 analysis was independently checked across all five years and all three thresholds against current direction/Welch/all-edge qualification. Welch p-values match `scipy.stats.ttest_ind(equal_var=False)` on the actual candidate. Duplicate IDs, Score visibility, suppression links and independent progress semantics were checked.
- All 55 latent covariance matrices passed symmetry/unit-variance/positive-definiteness checks. No final Pearson coefficient or ordinal answer was adjusted to pass a detector.
- The existing FastAPI analysis/score routes were exercised against the real V3 CSVs through an isolated CandidateRepository and temporary SQLite, for all 55 contexts. These were real data/calculation checks, not mocked synthetic responses. No candidate was installed in the running app.
- Two complete command-line executions produced **21 byte-identical data/model/analysis artifacts**, including all four CSVs, realized model parameters, the 14 analytical CSVs, full qualifying JSONL and results appendix. A temporary reproduction directory was removed only after comparison; the primary V3 and all prior candidates remain intact.
- Final reproducibility/preservation evidence records **190 unchanged pre-existing project files**, including the active eight data CSVs, benchmark, previous candidates, original notebooks, statistical code, frontend, AI/RAG code and documents; all **12 existing non-session SQLite tables** retain their hashes. Sessions are excluded as non-analytical local access state. Evidence contains hashes, not note contents or keys.
- No existing application code, configuration, data, prompt, document, dependency or history was modified. Only new V3 experiment modules/tests/artifacts and this report were created. No frontend build, hosted check, live GWU call, Git operation, production migration or deployment was necessary.

The generation and analysis remain separate modules. The sole seed/configuration was not chosen through detection-count optimization. Reproduction reruns used exactly that configuration and are not additional candidate searches.

## 13. Locations and reproducibility

- **Candidate CSV:** `data_generation/willowmere/candidates/varied_correlations_v3/outputs/synthetic_engagement.csv`.
- **Other canonical CSVs:** `organizations.csv`, `teams.csv`, `questions.csv` in the same outputs folder; metadata matches baseline byte for byte.
- **Fresh generator:** `data_generation/ordinal_v3.py`.
- **Reproducible generation/analysis CLI:** `scripts/analyze_synthetic_v3.py`.
- **Supporting analysis:** `data_generation/v3_analysis.py`, reusing unchanged `data_generation/candidate_analysis.py` for the existing detector/scenarios.
- **New tests:** `tests/test_ordinal_v3.py`.
- **Model/seed/validation:** `METHODOLOGY.json` and `REALIZED_MODEL.json` under the V3 directory.
- **All analysis outputs:** `data_generation/willowmere/candidates/varied_correlations_v3/analysis/`.
- **This final report:** `docs/SYNTHETIC_DATA_VARIATION_V3.md`.

Important output links:

- [Complete results appendix, all team/year rows](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/RESULTS.md)
- [Counts for every context/scenario](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/team_year_counts.csv)
- [Team totals](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/team_counts.csv)
- [Year totals](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/year_counts.csv)
- [Overall official-scope totals](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/organization_counts.csv)
- [Every correlation with its scope](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/correlations.csv)
- [All correlation distributions](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/correlation_distributions.csv)
- [Trio identities and evidence](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/displayed_trios.csv)
- [Overlap/clique diagnostics](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/trio_overlap.csv)
- [Concentration diagnostics](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/trio_concentration.csv)
- [Question means/distributions](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/question_summaries.csv)
- [Employee engagement scores](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/employee_engagement_scores.csv)
- [Team/year engagement classifications](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/engagement_levels.csv)
- [Within-employee persistence](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/employee_persistence.csv)
- [ID/version risk counts](../data_generation/willowmere/candidates/varied_correlations_v3/analysis/detection_identity_comparison.csv)

`qualifying_findings.jsonl` contains every qualifying raw finding, full score/edge evidence, visibility and progress metadata, not just retained counts. `SUMMARY.json` records the initial analysis preservation snapshot. `runtime/v3-reproduction-verification.json` records the later complete CLI reproduction, current source hashes and test totals after a nonnumerical cleanup of the new CLI. Existing production code did not change.

To reproduce safely, choose a **new** directory. Existing destinations are refused:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B scripts/analyze_synthetic_v3.py \
  --destination data_generation/willowmere/candidates/varied_correlations_v3_reproduction

PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest \
  -p no:cacheprovider -o addopts='' tests -q
```

## 14. Final recommendation and stop point

V3 succeeds as **fresh, reproducible response synthesis** and offers broader pooled/within-team spread, no artificial marginal preservation, nonuniform team averages and plausible modeled response persistence. It does **not** improve V2's default Connected mix or trio availability/concentration. Having 2,033 retained findings instead of 1,616 largely means more Unique findings, not a richer balance of managerial detection types.

Retain the official 0.75 criterion and the active baseline while reviewing this result. Lowering V3 to 0.70 gives nine trios but still no Strength trio and is not a justified methodological decision merely because it creates more examples. The synthesis assumptions and the product's desired demonstration coverage should be reviewed separately; no additional model or threshold change is proposed as an automatic fix.

Remaining limits: no empirical healthcare covariance/engagement calibration was claimed; lower V3 mean ratings and greater team spread require team review; pooled correlations do not extend to exactly 0.85; most V3 relationships are weaker than V2 and Unique findings remain numerous; repeated employees, ordinal measurement and existing unadjusted testing retain their documented limitations. These are disclosed rather than hidden by seed selection or detector changes.

**Stopped after generation, analysis and validation. V3 is not active. No history migration, data switch, configuration change, Git operation or deployment has been performed.**
