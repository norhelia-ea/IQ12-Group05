# Statistical Detection Audit — Original, V2 and V3

Analysis only. Current local source/data recomputed; no live GWU requests, generation, activation, application changes or migrations.

## 1. Executive summary

**Confirmed: Original Nursing 2026 has 41 displayed Unique Relationships, no Connected Strength/Weakness, and 41 distinct progress items.** The 41 are different question pairs, not independently validated managerial problems. All pass the current unadjusted Fisher rule; no display bug or accidental duplicate ID explains this count.

Within the full 78-pair Nursing family, **BH q=.05 retains 28 and Holm alpha=.05 retains 10**. These diagnostics do not change the official detector. The source explicitly forbids an additional pairwise correction (Goal Prompt v2 §4.6), so adoption would require an approved methodological change. A loss after correction does not prove a finding false, and survival does not establish practical importance.

The displayed |delta r| range is 0.078821–0.165449, median 0.108488. 18/41 are below .10; 41/41 below .20. 0/41 are weaker than the benchmark. The combination of many available pairs, model/population heterogeneity, pooled benchmark comparisons and no multiplicity correction contributes to volume. Multiplicity alone cannot be assigned a causal share from these data.

**Conclusion:** do not generate V4 or alter thresholds merely to reduce counts. The immediate review should distinguish the complete qualified evidence inventory from managerial review priority and completion semantics. No silent suppression or arbitrary maximum is warranted by this audit.

## 2. Authoritative requirements and implementation evidence

Primary source: `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx`. §4.2 fixes alpha=.05 and frames tests as exploratory evidence. §4.6 qualifies Unique by two-sided Fisher p≤.05, says **‘Do not apply an additional correction across the tested question pairs’**, permits stronger/weaker/reversed associations and forbids inventing a practical-difference gate. §§4.4–4.5 and §4.7 require same-direction significant score differences and every Connected edge strictly >.75, sizes two/three only. §4.8 separates qualification, presentation and progress. Later confirmed conversation decisions specify same-type contained-pair suppression, independent displayed trios/relationships and covered-Score progress exclusion.

| item | current_source |
| --- | --- |
| fisher | `backend/iq12/analytics.py:30` |
| candidates | `backend/iq12/analytics.py:60` |
| qualifies | `backend/iq12/analytics.py:98` |
| map | `backend/iq12/analytics.py:125` |
| connected | `backend/iq12/analytics.py:42` |
| analyze | `backend/iq12/analytics.py:166` |
| repo | `backend/iq12/data.py:8` |
| benchmark | `backend/iq12/data.py:29` |
| progress | `backend/iq12/main.py:89` |
| contract | `backend/iq12/contracts.py:121` |
| generator | `data_generation/generator.py:42` |
| loadings | `data_generation/generator.py:45` |
| v2 | `data_generation/varied_correlations.py:45` |
| v3 | `data_generation/ordinal_v3.py:61` |
| policy | `backend/iq12/contracts.py:63` |

The older complementary methodology is subordinate to v2 where it differs. No discrepancy identified here authorizes a change to the approved policy. The previously generated V3 report was used only as a reconciliation check; all counts/tests below were recalculated from current CSVs and source.

## 3. Complete Original Nursing 2026 relationship audit

Nursing sample N=220; same-year pooled benchmark N=20069, from 20 independent benchmark organizations/220 teams, Willowmere excluded. Separate respondent, team and organization IDs are checked in `backend/iq12/data.py:8`. Positive delta means stronger in Nursing. All 41 rows qualify and display at the official .75 Connected gate; that gate is **not** a Unique qualification requirement.

### 3.1 Ranked by absolute correlation difference (descending)

Fisher z is signed; raw p is two-sided. `significant_score` names the question(s) passing Welch p≤.05 regardless of direction; gaps and both p-values are in the companion CSV. Overlap counts other displayed findings sharing at least one question, including Score Differences; this is descriptive, not a suppression criterion.

| delta_rank | pair | team_r | benchmark_r | abs_delta_r | z | p_value | n_team/benchmark | r_gt_070 | r_gt_075 | significant_score | overlap_other_findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Q00–Q08 | 0.755061 | 0.589612 | 0.165449 | 4.506238 | 6.599e-06 | 220/20069 | True | True | Q00, Q08 | 16 |
| 2 | Q00–Q10 | 0.755040 | 0.592466 | 0.162574 | 4.441264 | 8.943e-06 | 220/20069 | True | True | Q00 | 12 |
| 3 | Q05–Q10 | 0.742418 | 0.586168 | 0.156250 | 4.161687 | 3.159e-05 | 220/20069 | True | False | Q05 | 11 |
| 4 | Q04–Q10 | 0.751598 | 0.596020 | 0.155579 | 4.244186 | 2.194e-05 | 220/20069 | True | True | Q04 | 13 |
| 5 | Q01–Q08 | 0.729058 | 0.578907 | 0.150151 | 3.895892 | 9.784e-05 | 220/20069 | True | False | Q01, Q08 | 19 |
| 6 | Q04–Q08 | 0.733505 | 0.588204 | 0.145302 | 3.829394 | 0.000128 | 220/20069 | True | False | Q04, Q08 | 17 |
| 7 | Q08–Q10 | 0.728699 | 0.594102 | 0.134597 | 3.545256 | 0.000392 | 220/20069 | True | False | Q08 | 16 |
| 8 | Q01–Q12 | 0.727327 | 0.594306 | 0.133020 | 3.497853 | 0.000469 | 220/20069 | True | False | Q01, Q12 | 13 |
| 9 | Q01–Q11 | 0.736596 | 0.604200 | 0.132396 | 3.564243 | 0.000365 | 220/20069 | True | False | Q01, Q11 | 13 |
| 10 | Q04–Q05 | 0.726848 | 0.597736 | 0.129112 | 3.405038 | 0.000662 | 220/20069 | True | False | Q04, Q05 | 12 |
| 11 | Q01–Q10 | 0.708086 | 0.581024 | 0.127062 | 3.213575 | 0.001311 | 220/20069 | True | False | Q01 | 15 |
| 12 | Q01–Q03 | 0.726103 | 0.601211 | 0.124892 | 3.302441 | 0.000958 | 220/20069 | True | False | Q01, Q03 | 15 |
| 13 | Q07–Q12 | 0.697055 | 0.575182 | 0.121872 | 3.022908 | 0.002504 | 220/20069 | False | False | Q07, Q12 | 11 |
| 14 | Q06–Q10 | 0.693259 | 0.572187 | 0.121072 | 2.980710 | 0.002876 | 220/20069 | False | False | Q06 | 12 |
| 15 | Q05–Q08 | 0.700222 | 0.579712 | 0.120510 | 3.013994 | 0.002578 | 220/20069 | True | False | Q05, Q08 | 15 |
| 16 | Q00–Q04 | 0.719087 | 0.602627 | 0.116459 | 3.054756 | 0.002252 | 220/20069 | True | False | Q00, Q04 | 13 |
| 17 | Q03–Q08 | 0.694460 | 0.580203 | 0.114257 | 2.838821 | 0.004528 | 220/20069 | False | False | Q03, Q08 | 16 |
| 18 | Q02–Q03 | 0.710288 | 0.597987 | 0.112301 | 2.897513 | 0.003761 | 220/20069 | True | False | Q02, Q03 | 10 |
| 19 | Q06–Q07 | 0.685864 | 0.575792 | 0.110072 | 2.695342 | 0.007032 | 220/20069 | False | False | Q06, Q07 | 13 |
| 20 | Q03–Q12 | 0.703285 | 0.594716 | 0.108569 | 2.766863 | 0.005660 | 220/20069 | True | False | Q03, Q12 | 10 |
| 21 | Q04–Q06 | 0.710235 | 0.601748 | 0.108488 | 2.809888 | 0.004956 | 220/20069 | True | False | Q04, Q06 | 13 |
| 22 | Q06–Q08 | 0.687553 | 0.582358 | 0.105194 | 2.597421 | 0.009393 | 220/20069 | False | False | Q06, Q08 | 16 |
| 23 | Q01–Q04 | 0.710924 | 0.607567 | 0.103357 | 2.695856 | 0.007021 | 220/20069 | True | False | Q01, Q04 | 16 |
| 24 | Q07–Q10 | 0.676589 | 0.577860 | 0.098729 | 2.396355 | 0.016559 | 220/20069 | False | False | Q07 | 13 |
| 25 | Q07–Q08 | 0.682991 | 0.584377 | 0.098614 | 2.426578 | 0.015242 | 220/20069 | False | False | Q07, Q08 | 17 |
| 26 | Q02–Q07 | 0.667488 | 0.570264 | 0.097224 | 2.319186 | 0.020385 | 220/20069 | False | False | Q02, Q07 | 11 |
| 27 | Q01–Q07 | 0.685131 | 0.588458 | 0.096673 | 2.394370 | 0.016649 | 220/20069 | False | False | Q01, Q07 | 16 |
| 28 | Q02–Q11 | 0.685843 | 0.589623 | 0.096220 | 2.387908 | 0.016945 | 220/20069 | False | False | Q02, Q11 | 8 |
| 29 | Q03–Q11 | 0.683852 | 0.589165 | 0.094687 | 2.343254 | 0.019116 | 220/20069 | False | False | Q03, Q11 | 10 |
| 30 | Q08–Q09 | 0.693929 | 0.600106 | 0.093823 | 2.376269 | 0.017489 | 220/20069 | False | False | Q08, Q09 | 17 |
| 31 | Q04–Q09 | 0.693183 | 0.601446 | 0.091737 | 2.324492 | 0.020099 | 220/20069 | False | False | Q04, Q09 | 14 |
| 32 | Q01–Q02 | 0.684451 | 0.594770 | 0.089681 | 2.233333 | 0.025527 | 220/20069 | False | False | Q01, Q02 | 13 |
| 33 | Q05–Q09 | 0.683526 | 0.593894 | 0.089632 | 2.227695 | 0.025901 | 220/20069 | False | False | Q05, Q09 | 12 |
| 34 | Q08–Q12 | 0.688061 | 0.599331 | 0.088730 | 2.229450 | 0.025784 | 220/20069 | False | False | Q08, Q12 | 14 |
| 35 | Q00–Q05 | 0.672649 | 0.584286 | 0.088363 | 2.148263 | 0.031693 | 220/20069 | False | False | Q00, Q05 | 11 |
| 36 | Q03–Q07 | 0.666348 | 0.579086 | 0.087262 | 2.096088 | 0.036074 | 220/20069 | False | False | Q03, Q07 | 13 |
| 37 | Q00–Q06 | 0.676568 | 0.590646 | 0.085922 | 2.111332 | 0.034744 | 220/20069 | False | False | Q00, Q06 | 12 |
| 38 | Q06–Q09 | 0.671740 | 0.589254 | 0.082486 | 2.012951 | 0.044120 | 220/20069 | False | False | Q06, Q09 | 13 |
| 39 | Q09–Q11 | 0.673532 | 0.591215 | 0.082317 | 2.016816 | 0.043715 | 220/20069 | False | False | Q09, Q11 | 11 |
| 40 | Q01–Q09 | 0.692608 | 0.610334 | 0.082274 | 2.102501 | 0.035509 | 220/20069 | False | False | Q01, Q09 | 16 |
| 41 | Q00–Q09 | 0.687019 | 0.608198 | 0.078821 | 1.996060 | 0.045927 | 220/20069 | False | False | Q00, Q09 | 13 |

### 3.2 Separate ranking by statistical significance (ascending raw p)

| p_rank | pair | p_value | local78_bh_p | local78_holm_p | abs_delta_r | delta_rank |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Q00–Q08 | 6.599e-06 | 0.000349 | 0.000515 | 0.165449 | 1 |
| 2 | Q00–Q10 | 8.943e-06 | 0.000349 | 0.000689 | 0.162574 | 2 |
| 3 | Q04–Q10 | 2.194e-05 | 0.000570 | 0.001667 | 0.155579 | 4 |
| 4 | Q05–Q10 | 3.159e-05 | 0.000616 | 0.002369 | 0.156250 | 3 |
| 5 | Q01–Q08 | 9.784e-05 | 0.001526 | 0.007240 | 0.150151 | 5 |
| 6 | Q04–Q08 | 0.000128 | 0.001670 | 0.009378 | 0.145302 | 6 |
| 7 | Q01–Q11 | 0.000365 | 0.003824 | 0.026273 | 0.132396 | 9 |
| 8 | Q08–Q10 | 0.000392 | 0.003824 | 0.027848 | 0.134597 | 7 |
| 9 | Q01–Q12 | 0.000469 | 0.004065 | 0.032831 | 0.133020 | 8 |
| 10 | Q04–Q05 | 0.000662 | 0.005160 | 0.045647 | 0.129112 | 10 |
| 11 | Q01–Q03 | 0.000958 | 0.006796 | 0.065176 | 0.124892 | 12 |
| 12 | Q01–Q10 | 0.001311 | 0.008521 | 0.087833 | 0.127062 | 11 |
| 13 | Q00–Q04 | 0.002252 | 0.013407 | 0.148661 | 0.116459 | 16 |
| 14 | Q07–Q12 | 0.002504 | 0.013407 | 0.162733 | 0.121872 | 13 |
| 15 | Q05–Q08 | 0.002578 | 0.013407 | 0.165013 | 0.120510 | 15 |
| 16 | Q06–Q10 | 0.002876 | 0.014020 | 0.181176 | 0.121072 | 14 |
| 17 | Q02–Q03 | 0.003761 | 0.017258 | 0.233203 | 0.112301 | 18 |
| 18 | Q03–Q08 | 0.004528 | 0.019622 | 0.276211 | 0.114257 | 17 |
| 19 | Q04–Q06 | 0.004956 | 0.020345 | 0.297352 | 0.108488 | 21 |
| 20 | Q03–Q12 | 0.005660 | 0.022073 | 0.333931 | 0.108569 | 20 |
| 21 | Q01–Q04 | 0.007021 | 0.024930 | 0.407207 | 0.103357 | 23 |
| 22 | Q06–Q07 | 0.007032 | 0.024930 | 0.407207 | 0.110072 | 19 |
| 23 | Q06–Q08 | 0.009393 | 0.031853 | 0.525990 | 0.105194 | 22 |
| 24 | Q07–Q08 | 0.015242 | 0.048719 | 0.838308 | 0.098614 | 25 |
| 25 | Q07–Q10 | 0.016559 | 0.048719 | 0.894188 | 0.098729 | 24 |
| 26 | Q01–Q07 | 0.016649 | 0.048719 | 0.894188 | 0.096673 | 27 |
| 27 | Q02–Q11 | 0.016945 | 0.048719 | 0.894188 | 0.096220 | 28 |
| 28 | Q08–Q09 | 0.017489 | 0.048719 | 0.894188 | 0.093823 | 30 |
| 29 | Q03–Q11 | 0.019116 | 0.051291 | 0.955818 | 0.094687 | 29 |
| 30 | Q04–Q09 | 0.020099 | 0.051291 | 0.984859 | 0.091737 | 31 |
| 31 | Q02–Q07 | 0.020385 | 0.051291 | 0.984859 | 0.097224 | 26 |
| 32 | Q01–Q02 | 0.025527 | 0.059420 | 1.000000 | 0.089681 | 32 |
| 33 | Q08–Q12 | 0.025784 | 0.059420 | 1.000000 | 0.088730 | 34 |
| 34 | Q05–Q09 | 0.025901 | 0.059420 | 1.000000 | 0.089632 | 33 |
| 35 | Q00–Q05 | 0.031693 | 0.070630 | 1.000000 | 0.088363 | 35 |
| 36 | Q00–Q06 | 0.034744 | 0.074047 | 1.000000 | 0.085922 | 37 |
| 37 | Q01–Q09 | 0.035509 | 0.074047 | 1.000000 | 0.082274 | 40 |
| 38 | Q03–Q07 | 0.036074 | 0.074047 | 1.000000 | 0.087262 | 36 |
| 39 | Q09–Q11 | 0.043715 | 0.086034 | 1.000000 | 0.082317 | 39 |
| 40 | Q06–Q09 | 0.044120 | 0.086034 | 1.000000 | 0.082486 | 38 |
| 41 | Q00–Q09 | 0.045927 | 0.087374 | 1.000000 | 0.078821 | 41 |

Largest observed difference: Q00–Q08, Nursing r=0.755061, benchmark r=0.589612, |delta|=0.165449, p=6.59871e-06. Smallest displayed difference: Q00–Q09, |delta|=0.078821, p=0.0459274. Statistical rank and effect-size rank need not agree because Fisher transformation is nonlinear.

18/41 team correlations exceed .70; 3/41 exceed .75. 41 pairs have at least one significant Welch result, 34 have both. Still no pair passes **all** same-direction Welch and r>.75 gates. High r and correlation-difference significance answer different questions.

### 3.3 Exact explanation for absence of Connected findings

Of all 78 Nursing pairs, only these three exceed .75. Every other pair fails the strict correlation gate. Each of these three fails another mandatory criterion:

| pair | team_r | a_gap | b_gap | a_welch_p | b_welch_p | why_not_connected |
| --- | --- | --- | --- | --- | --- | --- |
| Q00–Q08 | 0.755061 | 0.595418 | -0.207642 | 4.898e-15 | 0.014701 | Opposite score directions |
| Q00–Q10 | 0.755040 | 0.595418 | -0.040440 | 4.898e-15 | 0.608120 | Opposite score directions |
| Q04–Q10 | 0.751598 | -0.628571 | -0.040440 | 9.873e-12 | 0.608120 | Q10 fails Welch p<=.05 |

Q00–Q08 has significant scores in opposite directions. Q00–Q10 also has opposite directions and Q10 is nonsignificant. Q04–Q10 has both scores below benchmark but Q10 is nonsignificant. No Connected pair qualifies, so no trio can satisfy every pair/item gate either. This is a verified application of the required rules, not a missing display.

## 4. Multiple-comparison diagnostics

### Test accounting and correction families

Each team/year evaluates C(13,2)=**78 Fisher comparisons**, including Q00, and **13 two-sided Welch comparisons**. Across 55 contexts: **4,290 Fisher + 715 Welch = 5,005 scalar hypothesis tests** per dataset. This excludes descriptive correlations and reuses each question's Welch evidence within Connected candidates. The engine checks 78 pair + 286 trio subsets against Strength and Weakness predicates; these are composite gates, not 728 new Fisher tests. Repeated calculation of the same scalar result does not create a different hypothesis.

The correction diagnostics use **every one of the 78 Fisher p-values**, never only the 41 selected/displayed results. Welch and Connected qualification stay untouched. The family sizes are:

- **local78:** one dataset/team/year, the immediate selected analysis; primary diagnostic.
- **year858:** one dataset/year across 11 teams (11×78); relevant to exploring all teams in that survey wave.
- **all4290:** one dataset across all teams/years (55×78); relevant to searching the entire demo.

The broader families are alternative review scopes, not a uniquely mandated choice. Original/V2/V3 are separate families, because they are alternative response scenarios rather than three independent studies. Do not choose a family based on which result is preferred.

| dataset | family | family_size | Nursing_raw | BH_qualified | BH_displayed | Holm_qualified | Holm_displayed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Original | local78 | 78 | 41 | 28 | 28 | 10 | 10 |
| Original | year858 | 858 | 41 | 19 | 19 | 4 | 4 |
| Original | all4290 | 4290 | 41 | 17 | 17 | 2 | 2 |
| V2 | local78 | 78 | 33 | 25 | 25 | 9 | 9 |
| V2 | year858 | 858 | 33 | 20 | 20 | 3 | 3 |
| V2 | all4290 | 4290 | 33 | 20 | 20 | 1 | 1 |
| V3 | local78 | 78 | 46 | 42 | 41 | 26 | 25 |
| V3 | year858 | 858 | 46 | 35 | 34 | 19 | 18 |
| V3 | all4290 | 4290 | 46 | 35 | 34 | 17 | 16 |

BH adjusted p is min over higher ranks of m×p/rank, capped at 1. Holm adjusted p is the running maximum of (m−rank+1)×p, capped at 1. Both are restored to original pair order. Independent BH calculations agree with SciPy `false_discovery_control(method='bh')` for every family. Official scalar p-values are independently reconstructed from atanh(r), SE and the normal tail.

BH controls expected false discovery proportion under independence or appropriate positive dependence; the required dependence property is **not established here**. Shared questions, shared benchmark and repeated waves make tests dependent, so these are sensitivity diagnostics, not a certified FDR procedure for this design. Holm controls familywise error under arbitrary dependence **if the input p-values are valid**; it does not repair clustering/model misspecification. Corrections cannot reveal which individual observations are ‘false positives.’

Under the illustrative global null with valid size-.05 tests, the expected raw false rejections would be 78×.05=3.9 per context, or 214.5 across 4,290 tests. This expectation does not require independent tests, but the probability of at least one rejection does. It is not an estimate of false findings in this non-null synthetic dataset. Do not call all 41 false positives or attribute their number solely to multiplicity.

### Benchmark reuse, dependence and sample sizes

| year | benchmark_n |
| --- | --- |
| 2022 | 20069 |
| 2023 | 20069 |
| 2024 | 20069 |
| 2025 | 20069 |
| 2026 | 20069 |

Within each year the exact same pooled benchmark respondents are reused for all teams and all pairs. A participant contributes to multiple item pairs; pairs sharing a question are dependent. Stable anonymous employees are observed again across years in both Willowmere and benchmark. The implementation analyzes each year separately, so it does **not** count five repeated rows as five independent employees within a single year's Fisher test; however, the 55 contexts and global family are not independent.

| team | team_n |
| --- | --- |
| Human Resources | 45 |
| Finance | 55 |
| Information Technology | 60 |
| Facilities and Operations | 60 |
| Diagnostic Imaging | 65 |
| Laboratory | 75 |
| Administration | 80 |
| Pharmacy | 85 |
| Clinical Operations | 125 |
| Emergency Services | 130 |
| Nursing | 220 |

Fisher SE = sqrt(1/(N_team−3)+1/(N_benchmark−3)). For Nursing 2026 it is 0.068250; the team term is 98.930% of its variance. The large benchmark does not eliminate team uncertainty, and smaller teams generally need a larger transformed difference. No subject-cluster, team-cluster, organization-cluster or repeated-measures adjustment occurs in `backend/iq12/analytics.py:30`; pooling treats rows as the independent sampling units.

## 5. Practical-significance diagnostics

| scope | delta_lt_010 | delta_010_020 | delta_020_030 | delta_ge_030 |
| --- | --- | --- | --- | --- |
| Original Nursing displayed | 18 | 23 | 0 | 0 |
| Original Nursing all 78 | 55 | 23 | 0 | 0 |
| V2 Nursing displayed | 4 | 28 | 1 | 0 |
| V3 Nursing displayed | 4 | 24 | 11 | 6 |

The bins are descriptive only. No accepted managerial minimum important correlation difference is defined by the Goal Prompt, and .10/.20/.30 are not new rules. At a high baseline correlation even a fairly small raw difference can have a sizable atanh difference; sample size and baseline r both affect p. Conversely a large noisy difference may not qualify. No causal or managerial benefit follows from a p-value alone. Pair-specific scatterplots/context, uncertainty, manager judgment and research support would be needed to assess actionability.

## 6. Redundancy, overlap and actual progress meaning

| question | displayed_unique_occurrences | partners | welch_p |
| --- | --- | --- | --- |
| Q00 | 6 | Q04, Q05, Q06, Q08, Q09, Q10 | 4.898e-15 |
| Q01 | 9 | Q02, Q03, Q04, Q07, Q08, Q09, Q10, Q11, Q12 | 1.283e-07 |
| Q02 | 4 | Q01, Q03, Q07, Q11 | 0.000585 |
| Q03 | 6 | Q01, Q02, Q07, Q08, Q11, Q12 | 2.654e-06 |
| Q04 | 7 | Q00, Q01, Q05, Q06, Q08, Q09, Q10 | 9.873e-12 |
| Q05 | 5 | Q00, Q04, Q08, Q09, Q10 | 0.001505 |
| Q06 | 6 | Q00, Q04, Q07, Q08, Q09, Q10 | 1.137e-06 |
| Q07 | 7 | Q01, Q02, Q03, Q06, Q08, Q10, Q12 | 7.440e-17 |
| Q08 | 10 | Q00, Q01, Q03, Q04, Q05, Q06, Q07, Q09, Q10, Q12 | 0.014701 |
| Q09 | 7 | Q00, Q01, Q04, Q05, Q06, Q08, Q11 | 0.002754 |
| Q10 | 7 | Q00, Q01, Q04, Q05, Q06, Q07, Q08 | 0.608120 |
| Q11 | 4 | Q01, Q02, Q03, Q09 | 3.154e-45 |
| Q12 | 4 | Q01, Q03, Q07, Q08 | 8.635e-20 |

The 41 edges have **82 question appearances** across 13 questions. Among C(41,2)=820 edge-pairs, **238 share one question**. The graph has 1 connected component(s): [['Q00', 'Q01', 'Q02', 'Q03', 'Q04', 'Q05', 'Q06', 'Q07', 'Q08', 'Q09', 'Q10', 'Q11', 'Q12']]. It contains **51 complete three-question cycles** of Unique edges. These are network-overlap diagnostics, **not** qualified Connected trios and must not be displayed as such.

Several pairs can reflect one broad shift in a shared response factor; overlap does not establish that they are one actionable cause. Conversely two relationships sharing a question may represent different meaningful dynamics. Neither the pair test nor the graph can identify a definitive number of managerial issues.

`map_issues` (`backend/iq12/analytics.py:125`) works as documented: same-type Connected pairs contained in a qualifying trio are hidden; Unique covering the same Connected edge is hidden even if its Connected pair is itself suppressed; overlapping displayed trios remain separate. Score Differences remain visible but do not add progress where a displayed relationship covers that question. Nursing has no Connected findings, so none of its qualifying Unique pairs is suppressed for Connected precedence. No rule merges two Unique pairs solely because they share a question, and this is intentional under confirmed independent-completion decisions.

Progress uses `backend/iq12/contracts.py:121` and `backend/iq12/main.py:89`: each eligible displayed relationship ID, plus any uncovered qualifying Score Difference, contributes one item. Nursing 2026 has **12 displayed Score Differences + 41 Unique pairs = 53 retained findings**, but **41 progress items**. This is an inventory of distinct tracked statistical findings, **not** a verified count of distinct underlying organizational problems. It is the denominator, not the manager's actual completed count; this audit does not inspect or alter completion values. A relationship can appear under both questions but has one ID; per-question denominators overlap and must not be summed for team total. Saving notes never completes another relationship.

## 7. Original / V2 / V3 comparison

### Nursing 2026, current .75 Connected gate

| dataset | raw_unique_relationship | displayed_unique_relationship | displayed_score_difference | displayed_connected_strength | displayed_connected_weakness | two_node_detections | three_node_detections | retained_total | distinct_progress_items | displayed_delta_min | displayed_delta_median | displayed_delta_max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 41 | 41 | 12 | 0 | 0 | 41 | 0 | 53 | 41 | 0.078821 | 0.108488 | 0.165449 |
| V2 | 33 | 33 | 12 | 0 | 0 | 33 | 0 | 45 | 33 | 0.092234 | 0.123987 | 0.249666 |
| V3 | 46 | 45 | 12 | 0 | 1 | 46 | 0 | 58 | 46 | 0.092047 | 0.177893 | 0.408805 |

Connected counts combine pairs and trios. Type counts and relationship-size counts overlap; do not add both sets. Nursing classification in each candidate is recalculated from that candidate's own responses against the unchanged benchmark. Adjusted raw/displayed counts for Nursing are in §4 and effect-size bins in §5.

### Across all 55 contexts per dataset

| dataset | raw_unique | displayed_unique | local_BH | local_Holm | global_BH | global_Holm | median_displayed_delta | contexts_UR_ge_30 | contexts_UR_ge_40 | min_displayed_UR | median_displayed_UR | max_displayed_UR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 1072 | 1016 | 469 | 143 | 328 | 19 | 0.147121 | 13 | 4 | 5 | 14.000000 | 45 |
| V2 | 1251 | 1166 | 674 | 316 | 632 | 84 | 0.188657 | 10 | 1 | 8 | 22.000000 | 43 |
| V3 | 1582 | 1540 | 1030 | 438 | 1001 | 160 | 0.228134 | 24 | 11 | 8 | 27.000000 | 46 |

### Overall displayed findings and progress, official threshold

| dataset | displayed_score_difference | displayed_unique_relationship | displayed_connected_strength | displayed_connected_weakness | two_node_detections | three_node_detections | retained_total | distinct_progress_items |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 382 | 1016 | 27 | 23 | 1061 | 5 | 1448 | 1126 |
| V2 | 382 | 1166 | 28 | 40 | 1210 | 24 | 1616 | 1256 |
| V3 | 452 | 1540 | 1 | 40 | 1580 | 1 | 2033 | 1593 |

### Correlation-difference distributions across all contexts

| dataset | scope | n | minimum | q25 | median | q75 | maximum | delta_lt_010 | delta_010_020 | delta_020_030 | delta_ge_030 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | all 4290 pairs | 4290 | 1.862e-05 | 0.042252 | 0.081166 | 0.122380 | 0.582622 | 2684 | 1483 | 96 | 27 |
| Original | displayed Unique | 1016 | 0.074788 | 0.125421 | 0.147121 | 0.175541 | 0.582622 | 73 | 825 | 91 | 27 |
| V2 | all 4290 pairs | 4290 | 6.886e-05 | 0.042965 | 0.087336 | 0.150940 | 0.522528 | 2382 | 1331 | 491 | 86 |
| V2 | displayed Unique | 1166 | 0.077953 | 0.150082 | 0.188657 | 0.234649 | 0.522528 | 33 | 619 | 429 | 85 |
| V3 | all 4290 pairs | 4290 | 1.448e-05 | 0.053856 | 0.115012 | 0.195401 | 0.678909 | 1895 | 1377 | 682 | 336 |
| V3 | displayed Unique | 1540 | 0.080819 | 0.179195 | 0.228134 | 0.288471 | 0.678909 | 17 | 531 | 656 | 336 |

The ≥30/≥40 columns are descriptive volume flags, not recommended caps or detection criteria. `local_BH` is the sum of separate 78-test families; it does not promise joint FDR control across all 55. `global_BH` uses one 4,290-test family. All adjusted counts in this table are statistical qualifications before display precedence.

### Full 55-context comparison

| team | year | UR_displayed_Original | UR_displayed_V2 | UR_displayed_V3 | BH_qualified_Original | BH_qualified_V2 | BH_qualified_V3 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Administration | 2022 | 13 | 17 | 41 | 5 | 3 | 29 |
| Administration | 2023 | 13 | 14 | 38 | 1 | 0 | 33 |
| Administration | 2024 | 18 | 29 | 38 | 1 | 13 | 28 |
| Administration | 2025 | 31 | 12 | 32 | 22 | 0 | 19 |
| Administration | 2026 | 39 | 22 | 37 | 32 | 4 | 28 |
| Clinical Operations | 2022 | 41 | 23 | 30 | 23 | 16 | 22 |
| Clinical Operations | 2023 | 37 | 39 | 44 | 37 | 31 | 37 |
| Clinical Operations | 2024 | 20 | 32 | 35 | 7 | 27 | 28 |
| Clinical Operations | 2025 | 34 | 33 | 29 | 20 | 26 | 25 |
| Clinical Operations | 2026 | 28 | 29 | 32 | 21 | 27 | 22 |
| Diagnostic Imaging | 2022 | 9 | 23 | 24 | 0 | 10 | 12 |
| Diagnostic Imaging | 2023 | 13 | 12 | 19 | 0 | 0 | 0 |
| Diagnostic Imaging | 2024 | 5 | 12 | 22 | 0 | 2 | 7 |
| Diagnostic Imaging | 2025 | 11 | 10 | 16 | 0 | 2 | 4 |
| Diagnostic Imaging | 2026 | 21 | 11 | 18 | 4 | 3 | 7 |
| Emergency Services | 2022 | 13 | 30 | 41 | 1 | 26 | 35 |
| Emergency Services | 2023 | 15 | 25 | 37 | 1 | 16 | 27 |
| Emergency Services | 2024 | 31 | 26 | 43 | 14 | 16 | 35 |
| Emergency Services | 2025 | 22 | 25 | 34 | 23 | 13 | 17 |
| Emergency Services | 2026 | 30 | 16 | 32 | 21 | 7 | 22 |
| Facilities and Operations | 2022 | 7 | 10 | 22 | 0 | 6 | 12 |
| Facilities and Operations | 2023 | 16 | 21 | 22 | 2 | 4 | 16 |
| Facilities and Operations | 2024 | 6 | 29 | 8 | 0 | 15 | 1 |
| Facilities and Operations | 2025 | 6 | 15 | 31 | 2 | 12 | 25 |
| Facilities and Operations | 2026 | 7 | 28 | 27 | 0 | 22 | 20 |
| Finance | 2022 | 5 | 19 | 29 | 0 | 10 | 23 |
| Finance | 2023 | 14 | 43 | 33 | 1 | 46 | 15 |
| Finance | 2024 | 7 | 23 | 11 | 0 | 24 | 3 |
| Finance | 2025 | 19 | 27 | 23 | 10 | 23 | 11 |
| Finance | 2026 | 12 | 36 | 13 | 2 | 39 | 0 |
| Human Resources | 2022 | 13 | 11 | 16 | 4 | 3 | 0 |
| Human Resources | 2023 | 19 | 8 | 11 | 1 | 0 | 0 |
| Human Resources | 2024 | 9 | 16 | 18 | 1 | 5 | 6 |
| Human Resources | 2025 | 10 | 22 | 16 | 0 | 9 | 3 |
| Human Resources | 2026 | 16 | 18 | 14 | 4 | 6 | 6 |
| Information Technology | 2022 | 10 | 14 | 22 | 3 | 6 | 3 |
| Information Technology | 2023 | 11 | 10 | 19 | 5 | 4 | 6 |
| Information Technology | 2024 | 9 | 10 | 34 | 3 | 1 | 28 |
| Information Technology | 2025 | 10 | 18 | 42 | 9 | 2 | 38 |
| Information Technology | 2026 | 14 | 8 | 43 | 3 | 0 | 35 |
| Laboratory | 2022 | 7 | 24 | 18 | 0 | 13 | 10 |
| Laboratory | 2023 | 9 | 25 | 26 | 1 | 1 | 17 |
| Laboratory | 2024 | 8 | 19 | 20 | 0 | 4 | 0 |
| Laboratory | 2025 | 19 | 24 | 27 | 6 | 16 | 16 |
| Laboratory | 2026 | 13 | 10 | 22 | 0 | 1 | 12 |
| Nursing | 2022 | 34 | 32 | 41 | 20 | 29 | 39 |
| Nursing | 2023 | 17 | 29 | 46 | 7 | 29 | 47 |
| Nursing | 2024 | 45 | 33 | 44 | 37 | 27 | 42 |
| Nursing | 2025 | 43 | 30 | 45 | 38 | 26 | 43 |
| Nursing | 2026 | 41 | 33 | 45 | 28 | 25 | 42 |
| Pharmacy | 2022 | 19 | 26 | 16 | 9 | 13 | 6 |
| Pharmacy | 2023 | 33 | 12 | 24 | 23 | 2 | 18 |
| Pharmacy | 2024 | 20 | 15 | 27 | 8 | 2 | 13 |
| Pharmacy | 2025 | 14 | 13 | 19 | 3 | 3 | 15 |
| Pharmacy | 2026 | 30 | 15 | 24 | 6 | 4 | 22 |

### Largest Original Unique inventories

| team | year | team_n | raw_unique_relationship | displayed_unique_relationship | local78_bh_raw_unique | local78_holm_raw_unique | displayed_connected_strength | displayed_connected_weakness | distinct_progress_items |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Nursing | 2024 | 220 | 45 | 45 | 37 | 9 | 0 | 0 | 45 |
| Nursing | 2025 | 220 | 44 | 43 | 38 | 16 | 0 | 1 | 45 |
| Clinical Operations | 2022 | 125 | 41 | 41 | 23 | 3 | 0 | 0 | 41 |
| Nursing | 2026 | 220 | 41 | 41 | 28 | 10 | 0 | 0 | 41 |
| Administration | 2026 | 80 | 40 | 39 | 32 | 2 | 1 | 0 | 40 |
| Clinical Operations | 2023 | 125 | 38 | 37 | 37 | 8 | 0 | 1 | 38 |
| Nursing | 2022 | 220 | 34 | 34 | 20 | 3 | 0 | 0 | 34 |
| Clinical Operations | 2025 | 125 | 35 | 34 | 20 | 3 | 1 | 0 | 35 |
| Pharmacy | 2023 | 85 | 34 | 33 | 23 | 7 | 0 | 1 | 35 |
| Administration | 2025 | 80 | 34 | 31 | 22 | 4 | 3 | 0 | 34 |

### Data-generation versus detector-design mechanisms

**Verified generator facts:** Original `data_generation/generator.py:42` and `data_generation/generator.py:45` sample strong common employee factors and question loadings separately for each team/organization, then discretize noisy latent responses. The benchmark pools 20 organizations and 220 teams with different offsets/loadings; Willowmere tests one team against that heterogeneous pooled reference. Thus within-team covariance and pooled covariance describe different mixtures. This can create legitimate correlation differences under the specified estimand even with no intentionally planted Unique targets. Pooled covariance combines within-group covariance and between-group mean covariance; it is not the average team correlation.

V2 (`data_generation/varied_correlations.py:45`) preserves each question's team/year frequencies but changes joint associations via a copula/rank reassignment; V3 (`data_generation/ordinal_v3.py:61`) newly simulates responses with shared measurement structure and team/year variation, changing both joint and marginal distributions. Their benchmark is identical. The volume comparisons show that varying covariance alone and fresh synthesis do not automatically resolve Unique prevalence. **Reasonable inference:** broad latent shifts can generate clusters of pairwise contrasts, while a pairwise detector enumerates each contrast separately. This is not proof that any exact cluster is one issue or that the generator was tuned for findings.

**Detector/product design:** 78 eligible pair comparisons, unadjusted Fisher qualification without an effect-size gate, a much stricter independent Connected gate, and one progress ID per displayed relationship naturally permit many Unique-only findings. Unique means ‘different from benchmark,’ not ‘high correlation’ or ‘weakness.’ Lowering Connected r can relabel/suppress some Unique edges but does not reduce raw Fisher qualifications or solve the multiplicity/model-estimand questions.

## 8. Statistical assumptions and limitations

| Topic | Verified implementation / limitation | Interpretation |
| --- | --- | --- |
| Fisher approximation | atanh(r) difference with SE sqrt(1/(n1−3)+1/(n2−3)); normal two-sided tail; no ordinal/distribution correction | Classical approximation assumes independent observations and approximately appropriate bivariate sampling distributions. Five-category bounded items, mixtures and modest team N can affect calibration. |
| Independent samples | Willowmere and benchmark IDs do not overlap; separately seeded generation | No direct sample overlap. Disjoint IDs alone cannot establish empirical independence; shared model assumptions/population structure still matter. |
| Benchmark estimand | Same-year pooled individual responses across organizations/teams | Compares team correlation to the pooled population correlation, not to the distribution of comparable team correlations or a role-matched reference. This matches the current specified scope; a different estimand needs approval. |
| Clustering | n is number of rows, not effective cluster sample size | No cluster-robust or hierarchical uncertainty. Employees share organization/team effects; unconditional inference can be more uncertain than the scalar formula suggests. Synthetic conditional independence is not validation for real healthcare sampling. |
| Repeated waves | Each year separately, same employees across years | No within-year fivefold N inflation, but findings across waves are correlated; persistence is not independent replication. |
| Multiple pairs | 78 Fisher tests without correction, expressly required by v2 §4.6 | Exploratory output can be large. Diagnostic correction is not approval to alter the detector. |
| Practical significance | No delta-r gate | A qualified contrast need not merit a different action. Descriptive bins cannot decide this. |
| Direction / causation | Positive/negative delta only compares association strength | Weaker/stronger is not bad/good; correlation and between-correlation differences do not show causation. |
| Sample size | Larger n reduces Fisher SE | Significant does not mean large. Benchmark is large, but team sample uncertainty remains material. |
| Connected logic | Every score must pass Welch with consistent direction and all edges strictly >.75 | High Unique volume with few Connected findings is possible and is not itself a classification defect. |

The audit establishes deterministic numerical behavior under existing rules. It does not establish real-world predictive validity, causal effects, clinical benchmarks, formal calibration or whether each finding is actionable. These require external evidence/design choices.

## 9. Managerial workflow and separated recommendations

| Area | Evidence-based recommendation for review only | Approval implications |
| --- | --- | --- |
| Statistical methodology | Keep the current published detector while the professor/team reviews multiplicity, the correction family and the pooled-benchmark estimand. If considering adjustment, compare sensitivity and lost effects, not count reduction alone; evaluate calibration under the intended ordinal/clustered design. | Any correction, new practical gate, uncertainty model or benchmark estimand changes v2 methodology and needs explicit approval. |
| Synthetic generation | Do not generate V4 to hide a high-output detector. First agree what population/covariance heterogeneity is credible. Distinguish structural realism from demonstration coverage; never tune seeds or benchmark to force count targets. | Further generation/activation needs authorization. No seed or dataset changed here. |
| Detection prioritization | Conceptually separate all qualified evidence from a transparent review ordering using effect/context/uncertainty and already-reviewed information. Keep the complete inventory accessible and explain why an item is prioritized. Avoid arbitrary caps, automatic merging or undisclosed suppression. | Ranking/prioritization that changes the intended manager experience requires approval; no ranking policy is implemented. |
| UI and progress | Clearly distinguish tracked pair findings from genuinely independent business issues. Explore a separate question/theme investigation layer that links to, rather than erases, underlying finding IDs; preserve independent completion and history unless explicitly changed. | Changing progress denominators or auto-completing overlapping relationships would conflict with confirmed decisions without approval. |

Conceptually IQ12 can preserve (1) every statistical qualification, (2) a justified, explainable managerial review order, and (3) questions/themes already investigated. These are different records. A reviewed question must not silently mark every relationship addressed. An optional theme layer cannot be inferred automatically as ground truth from shared nodes alone. No UI, grouping or progress change was made.

## 10. Recommended next steps, ranked

1. **Review this evidence with the professor before changing data.** Confirm that 41 pair findings do not mean 41 independent managerial problems; agree the intended pooled-benchmark comparison and exploratory role.
2. **Decide whether the statistical policy itself needs review.** v2 explicitly says no correction, so any adjusted production detector needs a deliberate methodological amendment, a defined family and calibration/uncertainty validation. Keep the diagnostic outputs separate.
3. **Agree transparent prioritization and investigation semantics.** Preserve the complete evidence inventory and historical IDs; decide whether review order or a linked theme layer improves cognitive burden without hiding valid findings or transferring completion.
4. **Only then review generation assumptions.** Assess plausible within-team versus pooled covariance and engagement distributions independently of desired counts. No V4 or benchmark tuning until approved.
5. **Test any subsequently approved change end to end.** Validate numerical qualification separately from visibility/progress, and test historical record isolation before activating any different dataset.

## 11. Reproducibility, outputs and validation

Run from the project root:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B scripts/audit_statistical_detection.py
```

The script refuses to overwrite an existing report/output folder. It never initializes an application Store, writes SQLite, generates survey data, calls Azure, patches an application global, or changes an official rule. It loads CSVs directly through the existing repository, calculates with current production formulas, and uses separate in-memory remapping only for explicitly hypothetical corrected displays. Existing files are fingerprinted and history tables checked via read-only SQLite before/after; raw notes or credentials are never exported.

Validation: **165 current dataset/team/year contexts** recalculated and reconciled with all 165 prior .75 scenario counts; **12,870 Fisher pairs** independently reconstructed; BH checked against SciPy in all 183 local/year/global families (165+15+3); full-family nonmissing p-values and adjusted-p monotonic bounds checked. Independent display/progress invariants were checked across all 165 inventories (contained pairs, Connected precedence, Score coverage, unique IDs and independent progress). Known-value, tied/zero/one/single-p and permutation checks passed for corrections. The audit does not claim new browser/live integration tests: frontend and AI are unchanged. Preservation counts and output SHA256 values are recorded in `verification.json`.

Supporting files under `analysis/statistical_detection_audit/`:

- [All pair tests and every adjusted p](../analysis/statistical_detection_audit/all_pair_tests.csv) — 12,870 rows, full precision.
- [All 165 context summaries](../analysis/statistical_detection_audit/all_contexts.csv) — raw/displayed counts, deltas, correction scenarios and progress.
- [All correction families](../analysis/statistical_detection_audit/correction_families.csv).
- [Original Nursing all 78 tests](../analysis/statistical_detection_audit/nursing_2026_all78.csv).
- [Complete Nursing 41, effect-size order](../analysis/statistical_detection_audit/nursing_2026_by_delta.csv).
- [Complete Nursing 41, significance order](../analysis/statistical_detection_audit/nursing_2026_by_significance.csv).
- [Question overlaps](../analysis/statistical_detection_audit/nursing_2026_question_overlap.csv).
- [Preservation and verification evidence](../analysis/statistical_detection_audit/verification.json).
- Reproducible source: `scripts/audit_statistical_detection.py`.

**Stopped after analysis. No existing data, statistical rule, application behavior, notes/progress, SQLite history, GWU/RAG configuration, GitHub or Render state was changed.**
