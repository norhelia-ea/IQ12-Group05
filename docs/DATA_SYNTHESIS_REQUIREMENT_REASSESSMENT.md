# Reassessing synthetic data against the original correlation-diversity requirement

Analysis only. Original and inactive V2/V3 were recalculated from existing CSVs using the current unchanged detector. V4 was not generated or implemented.

## 1. Direct assessment

**The request has been partially met, not wholly missed.** V2 and V3 genuinely broaden correlation distributions within teams and in pooled organization data. V2 also improves absolute Connected counts and trio availability. Neither candidate achieves a balanced detection mix; V3 moves further toward Unique findings. A more elaborate four-factor model is not necessary to satisfy the original correlation-diversity request, and is not supported as the simplest next step.

| Aspect of original request | Verified assessment |
| --- | --- |
| More varied within-team correlations | Met descriptively by V2/V3 relative to Original: SD rises .0844 → .1311/.1389; full bins and all 55 contexts below. This is not proof of greater realism. |
| More varied organization correlations | Met descriptively: annual pooled spreads widen, with varying results by year. Neither candidate is required to hit exact .40/.85 extrema. |
| More correlations inside .40–.85 | Not a literal improvement: Original already has 98.72% in that interval; V2 90.54%, V3 77.44%. Wider spread adds weak edges below .40. A high interval share and broad spread are different goals. |
| More variety beyond Unique | V2 makes a measurable improvement: displayed Connected Strength+Weakness rise 50 → 68 and trios 5 → 24 at .75. Unique still dominates and trios concentrate in a few teams. V3 has 41 Connected and one trio; not an improvement on this aspect. |
| Three-threshold results | Met by current read-only recalculation of all 495 dataset/team/year/scenario analyses. Alternative thresholds are counterfactuals only. |
| Guarantee every team has a balanced demo | Neither the original request nor valid stochastic synthesis justifies forcing such an outcome. No numerical detection target is introduced. |

The original request specifies no acceptable Connected share, equal mix or per-team minimum. Thus V2 cannot fairly be called a complete failure: Connected volume improves 36%, while Unique volume rises about 14.8%, and the Connected share of displayed relationships improves slightly. Whether that is sufficient for the intended demonstration is a stakeholder judgment, not a numerical acceptance rule already in the requirements.

However, merely escaping .70–.80 is not enough: only **69.70% of V2’s distinct displayed edges** and **40.56% of V3’s** lie inside .40–.85, versus **94.88% in Original**. Much of the new selected variation is weaker than the intended interval. This is a concrete shortfall relative to the requested emphasis, even though wider dispersion itself was achieved. It argues against repeating an indiscriminate reduction of common dependence.

**Recommendation:** pause the proposed four-factor V4. If a fresh candidate is approved, prefer a minimal hierarchy-free measurement revision of the original generator, using the original longitudinal framework and a transparent item-level signal/noise design. Do not promise fewer Unique findings; preserve the benchmark and statistical methodology. A dataset-only change cannot guarantee both wider correlations and a balanced detector mix.

## 2. Scope, evidence and counting definitions

Primary requirement is the original “Data Synthesis — More Varied Correlations” text reproduced in the current reassessment request. `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx` §§3, 4.1–4.8 and 5 remains authoritative for schema and statistics. Read alongside `docs/STATISTICAL_DETECTION_AUDIT.md` §§3–8; `docs/SYNTHETIC_DATA_VARIATION_CANDIDATE.md` §§1–5; `docs/SYNTHETIC_DATA_VARIATION_V3.md` §§3–14; and `docs/DATA_SYNTHESIS_V4_MODEL_SPECIFICATION.md` §§1, 4–9 and 12–15. Prior documents are not edited by this reassessment.

Current code inspected: `data_generation/generator.py::generate` (especially factors/loadings/noise lines 42–54), `varied_correlations.py::generate_candidate`, `ordinal_v3.py::OrdinalV3Config` and `generate`; `backend/iq12/analytics.py::correlation_matrix`, `fisher`, `welch_from_summary`, `connected_qualifies`, `candidates`, `map_issues`; `data.py::benchmark_year`; `contracts.py::V2QualificationPolicy` and `DetectionPresentationContract`. The separate analysis helper `candidate_analysis.py::scenario_engine` privately loads the same analytics source for counterfactual thresholds. It never patches production globals.

There are 78 unordered Q00–Q12 pairs per team/year and **4,290 per dataset** across 55 contexts, each weighted equally as a coefficient, not by team size. Annual organization pooling gives **78 coefficients per year** from 1,000 employees, or 390 per dataset over five annual scopes. Pooling all five waves is an optional descriptive output only, not five times as many independent people or additional official detections. Team sample sizes are 45–220; each benchmark wave has 20,069 respondents.

Bins used throughout: **B1** r<.40; **B2** [.40,.50); **B3** [.50,.60); **B4** [.60,.70); **B5** [.70,.75); **B6** [.75,.80); **B7** [.80,.85]; **B8** r>.85. Negatives are included in B1 and separately counted, not added twice. Target share is strict .40<r<.85; no measured coefficient equals .40 or .85, so inclusive endpoints give the same results. SD is descriptive population SD across the selected coefficients, not a standard error.

## 3. Full correlation distributions, not only detected relationships

### All 55 team/year contexts, aggregate

| dataset | N pairs | B1 | B2 | B3 | B4 | B5 | B6 | B7 | B8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 4290 | 49 (1.14%) | 113 (2.63%) | 645 (15.03%) | 2027 (47.25%) | 1011 (23.57%) | 373 (8.69%) | 66 (1.54%) | 6 (0.14%) |
| V2 | 4290 | 370 (8.62%) | 635 (14.80%) | 1153 (26.88%) | 1250 (29.14%) | 435 (10.14%) | 261 (6.08%) | 150 (3.50%) | 36 (0.84%) |
| V3 | 4290 | 965 (22.49%) | 1081 (25.20%) | 1169 (27.25%) | 761 (17.74%) | 184 (4.29%) | 91 (2.12%) | 36 (0.84%) | 3 (0.07%) |

| dataset | scope | year | n | minimum | median | mean | maximum | SD | negative_count | % .40<r<.85 | % .70<=r<.80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | all_55_contexts | 2022-2026 | 4290 | 0.0028 | 0.6726 | 0.6612 | 0.8761 | 0.0844 | 0 | 98.7179 | 32.2611 |
| V2 | all_55_contexts | 2022-2026 | 4290 | 0.0585 | 0.5991 | 0.5902 | 0.9059 | 0.1311 | 0 | 90.5361 | 16.2238 |
| V3 | all_55_contexts | 2022-2026 | 4290 | -0.0826 | 0.5078 | 0.5025 | 0.8809 | 0.1389 | 3 | 77.4359 | 6.4103 |

The initial premise referred to **detected relationships**, not every pair. We therefore separately inspected displayed-edge appearances (an edge can recur in overlapping trios) and distinct visible pair/context keys. Neither denominator should be substituted for the complete 4,290-pair distribution.

| dataset | scope | year | n | minimum | median | mean | maximum | SD | negative_count | % .40<r<.85 | % .70<=r<.80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | displayed_edge_appearances | 2022-2026 | 1076 | 0.0028 | 0.7424 | 0.7195 | 0.8761 | 0.1111 | 0 | 94.8885 | 79.0892 |
| Original | distinct_displayed_pair_context | 2022-2026 | 1074 | 0.0028 | 0.7424 | 0.7193 | 0.8761 | 0.1111 | 0 | 94.8790 | 79.0503 |
| V2 | displayed_edge_appearances | 2022-2026 | 1282 | 0.0585 | 0.7120 | 0.5942 | 0.9059 | 0.2088 | 0 | 69.6568 | 36.6615 |
| V2 | distinct_displayed_pair_context | 2022-2026 | 1254 | 0.0585 | 0.7076 | 0.5891 | 0.9059 | 0.2082 | 0 | 69.6970 | 36.8421 |
| V3 | displayed_edge_appearances | 2022-2026 | 1583 | -0.0826 | 0.3805 | 0.4064 | 0.8809 | 0.1633 | 3 | 40.5559 | 10.1706 |
| V3 | distinct_displayed_pair_context | 2022-2026 | 1583 | -0.0826 | 0.3805 | 0.4064 | 0.8809 | 0.1633 | 3 | 40.5559 | 10.1706 |

| dataset | scope | n | percent_070_to_080 | percent_strict_040_085 |
| --- | --- | --- | --- | --- |
| Original | displayed_edge_appearances | 1076 | 79.0892 | 94.8885 |
| Original | distinct_displayed_pair_context | 1074 | 79.0503 | 94.8790 |
| V2 | displayed_edge_appearances | 1282 | 36.6615 | 69.6568 |
| V2 | distinct_displayed_pair_context | 1254 | 36.8421 | 69.6970 |
| V3 | displayed_edge_appearances | 1583 | 10.1706 | 40.5559 |
| V3 | distinct_displayed_pair_context | 1583 | 10.1706 | 40.5559 |

**The stakeholder observation was correct for the displayed subset:** Original has 79.05% of distinct displayed pair/context edges in .70–.80 (79.09% when counting repeated edge appearances). That is very different from 32.26% of **all** team/year correlations. V2 lowers the distinct displayed-edge concentration to 36.84%, V3 to 10.17%. Thus the correlation-diversity improvement is real even in the selected relationships; it must not be confused with producing more Connected classifications. The detected subset is selected by the rules, so it cannot describe the full survey covariance distribution.

### Every annual pooled organization distribution

| dataset | year | N pairs | B1 | B2 | B3 | B4 | B5 | B6 | B7 | B8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 2022 | 78 | 0 (0.00%) | 0 (0.00%) | 29 (37.18%) | 49 (62.82%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Original | 2023 | 78 | 0 (0.00%) | 1 (1.28%) | 19 (24.36%) | 58 (74.36%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Original | 2024 | 78 | 0 (0.00%) | 0 (0.00%) | 21 (26.92%) | 57 (73.08%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Original | 2025 | 78 | 0 (0.00%) | 1 (1.28%) | 22 (28.21%) | 55 (70.51%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| Original | 2026 | 78 | 0 (0.00%) | 1 (1.28%) | 23 (29.49%) | 54 (69.23%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| V2 | 2022 | 78 | 1 (1.28%) | 22 (28.21%) | 42 (53.85%) | 10 (12.82%) | 3 (3.85%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| V2 | 2023 | 78 | 0 (0.00%) | 16 (20.51%) | 38 (48.72%) | 22 (28.21%) | 2 (2.56%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| V2 | 2024 | 78 | 1 (1.28%) | 18 (23.08%) | 43 (55.13%) | 16 (20.51%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| V2 | 2025 | 78 | 2 (2.56%) | 23 (29.49%) | 41 (52.56%) | 11 (14.10%) | 1 (1.28%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| V2 | 2026 | 78 | 1 (1.28%) | 20 (25.64%) | 42 (53.85%) | 14 (17.95%) | 1 (1.28%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| V3 | 2022 | 78 | 10 (12.82%) | 24 (30.77%) | 28 (35.90%) | 11 (14.10%) | 5 (6.41%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| V3 | 2023 | 78 | 8 (10.26%) | 25 (32.05%) | 29 (37.18%) | 14 (17.95%) | 2 (2.56%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| V3 | 2024 | 78 | 8 (10.26%) | 25 (32.05%) | 28 (35.90%) | 14 (17.95%) | 2 (2.56%) | 1 (1.28%) | 0 (0.00%) | 0 (0.00%) |
| V3 | 2025 | 78 | 7 (8.97%) | 25 (32.05%) | 30 (38.46%) | 12 (15.38%) | 4 (5.13%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) |
| V3 | 2026 | 78 | 9 (11.54%) | 28 (35.90%) | 24 (30.77%) | 13 (16.67%) | 3 (3.85%) | 1 (1.28%) | 0 (0.00%) | 0 (0.00%) |

| dataset | scope | year | n | minimum | median | mean | maximum | SD | negative_count | % .40<r<.85 | % .70<=r<.80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | organization_year_pooled | 2022 | 78 | 0.5175 | 0.6121 | 0.6106 | 0.6809 | 0.0402 | 0 | 100.0000 | 0.0000 |
| Original | organization_year_pooled | 2023 | 78 | 0.4923 | 0.6263 | 0.6215 | 0.6910 | 0.0390 | 0 | 100.0000 | 0.0000 |
| Original | organization_year_pooled | 2024 | 78 | 0.5142 | 0.6243 | 0.6217 | 0.6904 | 0.0375 | 0 | 100.0000 | 0.0000 |
| Original | organization_year_pooled | 2025 | 78 | 0.4899 | 0.6309 | 0.6207 | 0.6970 | 0.0449 | 0 | 100.0000 | 0.0000 |
| Original | organization_year_pooled | 2026 | 78 | 0.4890 | 0.6262 | 0.6198 | 0.6969 | 0.0438 | 0 | 100.0000 | 0.0000 |
| V2 | organization_year_pooled | 2022 | 78 | 0.3727 | 0.5475 | 0.5397 | 0.7251 | 0.0764 | 0 | 98.7179 | 3.8462 |
| V2 | organization_year_pooled | 2023 | 78 | 0.4062 | 0.5652 | 0.5616 | 0.7424 | 0.0678 | 0 | 100.0000 | 2.5641 |
| V2 | organization_year_pooled | 2024 | 78 | 0.3845 | 0.5628 | 0.5528 | 0.6981 | 0.0637 | 0 | 98.7179 | 0.0000 |
| V2 | organization_year_pooled | 2025 | 78 | 0.3508 | 0.5445 | 0.5369 | 0.7075 | 0.0696 | 0 | 97.4359 | 1.2821 |
| V2 | organization_year_pooled | 2026 | 78 | 0.3548 | 0.5516 | 0.5441 | 0.7083 | 0.0722 | 0 | 98.7179 | 1.2821 |
| V3 | organization_year_pooled | 2022 | 78 | 0.2952 | 0.5230 | 0.5232 | 0.7463 | 0.0985 | 0 | 87.1795 | 6.4103 |
| V3 | organization_year_pooled | 2023 | 78 | 0.2693 | 0.5177 | 0.5216 | 0.7259 | 0.0946 | 0 | 89.7436 | 2.5641 |
| V3 | organization_year_pooled | 2024 | 78 | 0.2509 | 0.5193 | 0.5230 | 0.7549 | 0.0992 | 0 | 89.7436 | 3.8462 |
| V3 | organization_year_pooled | 2025 | 78 | 0.2493 | 0.5263 | 0.5265 | 0.7329 | 0.0962 | 0 | 91.0256 | 5.1282 |
| V3 | organization_year_pooled | 2026 | 78 | 0.3048 | 0.5118 | 0.5204 | 0.7672 | 0.0994 | 0 | 88.4615 | 5.1282 |

These are correlations calculated from pooled individual Willowmere responses within each year, not means of team correlations and not official team detections. Differences in team means and covariance structures contribute to them.

### Distribution differences between teams

Each row aggregates 390 team/year coefficients (78×5), without pooling different waves into a single employee correlation.

| dataset | team | n | minimum | median | maximum | std_population | percent_strict_040_085 | percent_070_to_080 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | Nursing | 390 | 0.4960 | 0.6737 | 0.7890 | 0.0483 | 100.0000 | 28.2051 |
| Original | Emergency Services | 390 | 0.4080 | 0.6738 | 0.8046 | 0.0603 | 100.0000 | 30.5128 |
| Original | Clinical Operations | 390 | 0.2293 | 0.6841 | 0.8033 | 0.0838 | 98.4615 | 39.2308 |
| Original | Pharmacy | 390 | 0.5086 | 0.6894 | 0.8302 | 0.0613 | 100.0000 | 42.5641 |
| Original | Laboratory | 390 | 0.3576 | 0.6649 | 0.8191 | 0.0721 | 99.7436 | 27.6923 |
| Original | Diagnostic Imaging | 390 | 0.4277 | 0.6755 | 0.8451 | 0.0723 | 100.0000 | 35.8974 |
| Original | Administration | 390 | 0.2624 | 0.6866 | 0.8402 | 0.0862 | 99.7436 | 41.5385 |
| Original | Finance | 390 | 0.4611 | 0.6862 | 0.8761 | 0.0709 | 99.7436 | 37.4359 |
| Original | Human Resources | 390 | 0.4155 | 0.6898 | 0.8712 | 0.0826 | 98.9744 | 36.6667 |
| Original | Information Technology | 390 | 0.0028 | 0.6263 | 0.8273 | 0.1304 | 90.5128 | 13.8462 |
| Original | Facilities and Operations | 390 | 0.2835 | 0.6431 | 0.8651 | 0.0886 | 98.7179 | 21.2821 |
| V2 | Nursing | 390 | 0.3406 | 0.6172 | 0.8971 | 0.0982 | 98.4615 | 20.7692 |
| V2 | Emergency Services | 390 | 0.2364 | 0.5758 | 0.8657 | 0.1122 | 93.0769 | 11.2821 |
| V2 | Clinical Operations | 390 | 0.0821 | 0.5493 | 0.8278 | 0.1368 | 83.0769 | 8.7179 |
| V2 | Pharmacy | 390 | 0.2375 | 0.5865 | 0.8467 | 0.1080 | 93.8462 | 10.0000 |
| V2 | Laboratory | 390 | 0.1239 | 0.5486 | 0.8294 | 0.1268 | 84.8718 | 8.4615 |
| V2 | Diagnostic Imaging | 390 | 0.2358 | 0.6061 | 0.8286 | 0.1161 | 93.0769 | 17.9487 |
| V2 | Administration | 390 | 0.1468 | 0.5783 | 0.7833 | 0.1174 | 89.2308 | 13.0769 |
| V2 | Finance | 390 | 0.3427 | 0.7377 | 0.9059 | 0.1052 | 92.5641 | 34.8718 |
| V2 | Human Resources | 390 | 0.0585 | 0.5531 | 0.8479 | 0.1516 | 79.2308 | 9.4872 |
| V2 | Information Technology | 390 | 0.1484 | 0.5673 | 0.8775 | 0.1185 | 90.5128 | 10.2564 |
| V2 | Facilities and Operations | 390 | 0.3345 | 0.6789 | 0.8896 | 0.1061 | 97.9487 | 33.5897 |
| V3 | Nursing | 390 | 0.1641 | 0.5199 | 0.8366 | 0.1309 | 82.0513 | 6.4103 |
| V3 | Emergency Services | 390 | 0.1438 | 0.4950 | 0.8474 | 0.1183 | 79.4872 | 2.8205 |
| V3 | Clinical Operations | 390 | 0.1079 | 0.5294 | 0.8809 | 0.1298 | 82.0513 | 8.2051 |
| V3 | Pharmacy | 390 | 0.1792 | 0.5247 | 0.8544 | 0.1251 | 83.5897 | 8.4615 |
| V3 | Laboratory | 390 | 0.1399 | 0.5108 | 0.8083 | 0.1210 | 83.3333 | 5.8974 |
| V3 | Diagnostic Imaging | 390 | 0.1496 | 0.5357 | 0.8289 | 0.1279 | 82.8205 | 7.6923 |
| V3 | Administration | 390 | 0.1157 | 0.4754 | 0.8352 | 0.1443 | 67.6923 | 5.3846 |
| V3 | Finance | 390 | 0.0520 | 0.4938 | 0.8177 | 0.1382 | 75.3846 | 5.3846 |
| V3 | Human Resources | 390 | 0.1409 | 0.5523 | 0.8581 | 0.1453 | 81.7949 | 13.5897 |
| V3 | Information Technology | 390 | -0.0204 | 0.4383 | 0.7292 | 0.1485 | 59.4872 | 0.7692 |
| V3 | Facilities and Operations | 390 | -0.0826 | 0.5019 | 0.8480 | 0.1555 | 74.1026 | 5.8974 |

### Distribution differences between years across all teams

Each row contains 858 separate team/year coefficients (11×78). This is distinct from the 78 organization-pooled coefficients above.

| dataset | year | N pairs | B1 | B2 | B3 | B4 | B5 | B6 | B7 | B8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 2022 | 858 | 13 (1.52%) | 27 (3.15%) | 163 (19.00%) | 413 (48.14%) | 178 (20.75%) | 54 (6.29%) | 8 (0.93%) | 2 (0.23%) |
| Original | 2023 | 858 | 9 (1.05%) | 22 (2.56%) | 125 (14.57%) | 392 (45.69%) | 192 (22.38%) | 101 (11.77%) | 17 (1.98%) | 0 (0.00%) |
| Original | 2024 | 858 | 7 (0.82%) | 22 (2.56%) | 146 (17.02%) | 412 (48.02%) | 209 (24.36%) | 52 (6.06%) | 9 (1.05%) | 1 (0.12%) |
| Original | 2025 | 858 | 12 (1.40%) | 24 (2.80%) | 101 (11.77%) | 395 (46.04%) | 230 (26.81%) | 77 (8.97%) | 17 (1.98%) | 2 (0.23%) |
| Original | 2026 | 858 | 8 (0.93%) | 18 (2.10%) | 110 (12.82%) | 415 (48.37%) | 202 (23.54%) | 89 (10.37%) | 15 (1.75%) | 1 (0.12%) |
| V2 | 2022 | 858 | 81 (9.44%) | 146 (17.02%) | 229 (26.69%) | 247 (28.79%) | 78 (9.09%) | 52 (6.06%) | 23 (2.68%) | 2 (0.23%) |
| V2 | 2023 | 858 | 58 (6.76%) | 115 (13.40%) | 246 (28.67%) | 250 (29.14%) | 84 (9.79%) | 50 (5.83%) | 46 (5.36%) | 9 (1.05%) |
| V2 | 2024 | 858 | 73 (8.51%) | 132 (15.38%) | 208 (24.24%) | 259 (30.19%) | 98 (11.42%) | 52 (6.06%) | 29 (3.38%) | 7 (0.82%) |
| V2 | 2025 | 858 | 86 (10.02%) | 123 (14.34%) | 241 (28.09%) | 247 (28.79%) | 86 (10.02%) | 48 (5.59%) | 23 (2.68%) | 4 (0.47%) |
| V2 | 2026 | 858 | 72 (8.39%) | 119 (13.87%) | 229 (26.69%) | 247 (28.79%) | 89 (10.37%) | 59 (6.88%) | 29 (3.38%) | 14 (1.63%) |
| V3 | 2022 | 858 | 183 (21.33%) | 226 (26.34%) | 253 (29.49%) | 135 (15.73%) | 34 (3.96%) | 19 (2.21%) | 8 (0.93%) | 0 (0.00%) |
| V3 | 2023 | 858 | 186 (21.68%) | 218 (25.41%) | 229 (26.69%) | 166 (19.35%) | 38 (4.43%) | 15 (1.75%) | 6 (0.70%) | 0 (0.00%) |
| V3 | 2024 | 858 | 176 (20.51%) | 230 (26.81%) | 242 (28.21%) | 145 (16.90%) | 43 (5.01%) | 16 (1.86%) | 6 (0.70%) | 0 (0.00%) |
| V3 | 2025 | 858 | 204 (23.78%) | 203 (23.66%) | 228 (26.57%) | 160 (18.65%) | 36 (4.20%) | 20 (2.33%) | 5 (0.58%) | 2 (0.23%) |
| V3 | 2026 | 858 | 216 (25.17%) | 204 (23.78%) | 217 (25.29%) | 155 (18.07%) | 33 (3.85%) | 21 (2.45%) | 11 (1.28%) | 1 (0.12%) |

| dataset | scope | year | n | minimum | median | mean | maximum | SD | negative_count | % .40<r<.85 | % .70<=r<.80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | all_teams_one_year | 2022 | 858 | 0.1489 | 0.6606 | 0.6484 | 0.8556 | 0.0859 | 0 | 98.2517 | 27.0396 |
| Original | all_teams_one_year | 2023 | 858 | 0.1663 | 0.6716 | 0.6646 | 0.8450 | 0.0850 | 0 | 98.9510 | 34.1492 |
| Original | all_teams_one_year | 2024 | 858 | 0.1853 | 0.6715 | 0.6582 | 0.8712 | 0.0792 | 0 | 99.0676 | 30.4196 |
| Original | all_teams_one_year | 2025 | 858 | 0.0028 | 0.6793 | 0.6659 | 0.8761 | 0.0894 | 0 | 98.3683 | 35.7809 |
| Original | all_teams_one_year | 2026 | 858 | 0.1922 | 0.6791 | 0.6687 | 0.8674 | 0.0804 | 0 | 98.9510 | 33.9161 |
| V2 | all_teams_one_year | 2022 | 858 | 0.1724 | 0.5894 | 0.5797 | 0.8775 | 0.1293 | 0 | 90.3263 | 15.1515 |
| V2 | all_teams_one_year | 2023 | 858 | 0.1484 | 0.6067 | 0.6018 | 0.8971 | 0.1263 | 0 | 92.1911 | 15.6177 |
| V2 | all_teams_one_year | 2024 | 858 | 0.0821 | 0.6053 | 0.5928 | 0.8741 | 0.1305 | 0 | 90.6760 | 17.4825 |
| V2 | all_teams_one_year | 2025 | 858 | 0.0912 | 0.5884 | 0.5791 | 0.9059 | 0.1352 | 0 | 89.5105 | 15.6177 |
| V2 | all_teams_one_year | 2026 | 858 | 0.0585 | 0.6034 | 0.5974 | 0.8942 | 0.1321 | 0 | 89.9767 | 17.2494 |
| V3 | all_teams_one_year | 2022 | 858 | 0.1022 | 0.5059 | 0.5029 | 0.8451 | 0.1306 | 0 | 78.6713 | 6.1772 |
| V3 | all_teams_one_year | 2023 | 858 | 0.0492 | 0.5093 | 0.5070 | 0.8366 | 0.1329 | 0 | 78.3217 | 6.1772 |
| V3 | all_teams_one_year | 2024 | 858 | 0.0406 | 0.5099 | 0.5048 | 0.8474 | 0.1352 | 0 | 79.4872 | 6.8765 |
| V3 | all_teams_one_year | 2025 | 858 | -0.0826 | 0.5077 | 0.4992 | 0.8809 | 0.1456 | 1 | 75.9907 | 6.5268 |
| V3 | all_teams_one_year | 2026 | 858 | -0.0204 | 0.5051 | 0.4988 | 0.8581 | 0.1491 | 2 | 74.7086 | 6.2937 |

Largest observed ranges in a team’s annual median r (descriptive, not independent-wave inference):

| dataset | team | min_annual_median | max_annual_median | median_range | min_percent_in_range | max_percent_in_range |
| --- | --- | --- | --- | --- | --- | --- |
| V3 | Information Technology | 0.3803 | 0.5301 | 0.1499 | 41.0256 | 78.2051 |
| V2 | Finance | 0.6627 | 0.7918 | 0.1291 | 88.4615 | 96.1538 |
| V3 | Human Resources | 0.4960 | 0.6216 | 0.1256 | 75.6410 | 89.7436 |
| V2 | Diagnostic Imaging | 0.5259 | 0.6475 | 0.1216 | 78.2051 | 97.4359 |
| V2 | Human Resources | 0.5069 | 0.6158 | 0.1090 | 67.9487 | 94.8718 |
| V2 | Emergency Services | 0.5392 | 0.6339 | 0.0947 | 87.1795 | 97.4359 |
| V2 | Administration | 0.5475 | 0.6352 | 0.0877 | 79.4872 | 97.4359 |
| V2 | Clinical Operations | 0.5065 | 0.5905 | 0.0840 | 75.6410 | 92.3077 |
| V3 | Clinical Operations | 0.4907 | 0.5720 | 0.0813 | 78.2051 | 85.8974 |

### Every one of the 55 team/year distributions, for each dataset

The bin vector is [B1,…,B8], denominator 78 per row. Full-precision coefficients and bin percentages are available in the supporting CSVs. No zero/weak/negative pairs were omitted.


#### Original

| team | year | minimum | median | maximum | std_population | negative_count | percent_strict_040_085 | [B1..B8] |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Nursing | 2022 | 0.5369 | 0.6691 | 0.7568 | 0.0471 | 0 | 100.0000 | 0, 0, 9, 48, 20, 1, 0, 0 |
| Nursing | 2023 | 0.5355 | 0.6518 | 0.7535 | 0.0444 | 0 | 100.0000 | 0, 0, 9, 58, 10, 1, 0, 0 |
| Nursing | 2024 | 0.4960 | 0.6901 | 0.7890 | 0.0539 | 0 | 100.0000 | 0, 1, 5, 40, 29, 3, 0, 0 |
| Nursing | 2025 | 0.5635 | 0.6858 | 0.7543 | 0.0423 | 0 | 100.0000 | 0, 0, 3, 47, 26, 2, 0, 0 |
| Nursing | 2026 | 0.5503 | 0.6722 | 0.7551 | 0.0462 | 0 | 100.0000 | 0, 0, 5, 55, 15, 3, 0, 0 |
| Emergency Services | 2022 | 0.4983 | 0.6691 | 0.7751 | 0.0539 | 0 | 100.0000 | 0, 1, 8, 54, 14, 1, 0, 0 |
| Emergency Services | 2023 | 0.4361 | 0.6448 | 0.7521 | 0.0631 | 0 | 100.0000 | 0, 1, 17, 44, 15, 1, 0, 0 |
| Emergency Services | 2024 | 0.5529 | 0.6919 | 0.7677 | 0.0458 | 0 | 100.0000 | 0, 0, 4, 42, 27, 5, 0, 0 |
| Emergency Services | 2025 | 0.4080 | 0.6773 | 0.7906 | 0.0702 | 0 | 100.0000 | 0, 2, 8, 37, 20, 11, 0, 0 |
| Emergency Services | 2026 | 0.4756 | 0.6774 | 0.8046 | 0.0549 | 0 | 100.0000 | 0, 1, 5, 46, 21, 4, 1, 0 |
| Clinical Operations | 2022 | 0.2975 | 0.7025 | 0.7847 | 0.0771 | 0 | 98.7179 | 1, 0, 11, 25, 35, 6, 0, 0 |
| Clinical Operations | 2023 | 0.3404 | 0.7075 | 0.8033 | 0.0809 | 0 | 98.7179 | 1, 1, 10, 25, 27, 13, 1, 0 |
| Clinical Operations | 2024 | 0.3237 | 0.6614 | 0.8030 | 0.0811 | 0 | 98.7179 | 1, 3, 13, 41, 17, 2, 1, 0 |
| Clinical Operations | 2025 | 0.3188 | 0.6856 | 0.7890 | 0.0884 | 0 | 97.4359 | 2, 6, 6, 34, 28, 2, 0, 0 |
| Clinical Operations | 2026 | 0.2293 | 0.6774 | 0.8001 | 0.0849 | 0 | 98.7179 | 1, 2, 12, 39, 18, 5, 1, 0 |
| Pharmacy | 2022 | 0.5247 | 0.6833 | 0.8171 | 0.0656 | 0 | 100.0000 | 0, 0, 12, 34, 23, 6, 3, 0 |
| Pharmacy | 2023 | 0.5087 | 0.7118 | 0.8131 | 0.0660 | 0 | 100.0000 | 0, 0, 8, 26, 23, 18, 3, 0 |
| Pharmacy | 2024 | 0.5305 | 0.6887 | 0.8302 | 0.0648 | 0 | 100.0000 | 0, 0, 12, 32, 25, 7, 2, 0 |
| Pharmacy | 2025 | 0.5086 | 0.6669 | 0.7894 | 0.0571 | 0 | 100.0000 | 0, 0, 11, 41, 18, 8, 0, 0 |
| Pharmacy | 2026 | 0.5929 | 0.7005 | 0.8043 | 0.0433 | 0 | 100.0000 | 0, 0, 2, 37, 31, 7, 1, 0 |
| Laboratory | 2022 | 0.3576 | 0.6281 | 0.7780 | 0.0797 | 0 | 98.7179 | 1, 3, 22, 38, 11, 3, 0, 0 |
| Laboratory | 2023 | 0.4821 | 0.6742 | 0.8169 | 0.0573 | 0 | 100.0000 | 0, 1, 6, 45, 20, 5, 1, 0 |
| Laboratory | 2024 | 0.5007 | 0.6630 | 0.7831 | 0.0583 | 0 | 100.0000 | 0, 0, 13, 45, 17, 3, 0, 0 |
| Laboratory | 2025 | 0.4070 | 0.6863 | 0.8191 | 0.0808 | 0 | 100.0000 | 0, 3, 12, 32, 20, 9, 2, 0 |
| Laboratory | 2026 | 0.4573 | 0.6628 | 0.7836 | 0.0714 | 0 | 100.0000 | 0, 3, 13, 42, 13, 7, 0, 0 |
| Diagnostic Imaging | 2022 | 0.4666 | 0.6584 | 0.7755 | 0.0670 | 0 | 100.0000 | 0, 1, 12, 42, 17, 6, 0, 0 |
| Diagnostic Imaging | 2023 | 0.5701 | 0.6830 | 0.7896 | 0.0624 | 0 | 100.0000 | 0, 0, 12, 35, 21, 10, 0, 0 |
| Diagnostic Imaging | 2024 | 0.4277 | 0.6556 | 0.7730 | 0.0806 | 0 | 100.0000 | 0, 4, 24, 32, 15, 3, 0, 0 |
| Diagnostic Imaging | 2025 | 0.4314 | 0.6839 | 0.7901 | 0.0717 | 0 | 100.0000 | 0, 2, 12, 32, 25, 7, 0, 0 |
| Diagnostic Imaging | 2026 | 0.5412 | 0.6964 | 0.8451 | 0.0667 | 0 | 100.0000 | 0, 0, 8, 32, 24, 12, 2, 0 |
| Administration | 2022 | 0.2624 | 0.6584 | 0.8347 | 0.0973 | 0 | 98.7179 | 1, 6, 12, 34, 15, 8, 2, 0 |
| Administration | 2023 | 0.4190 | 0.6420 | 0.8000 | 0.0910 | 0 | 100.0000 | 0, 8, 17, 34, 12, 6, 1, 0 |
| Administration | 2024 | 0.4888 | 0.6907 | 0.8055 | 0.0804 | 0 | 100.0000 | 0, 4, 10, 29, 23, 11, 1, 0 |
| Administration | 2025 | 0.4875 | 0.7197 | 0.8402 | 0.0706 | 0 | 100.0000 | 0, 1, 7, 25, 28, 15, 2, 0 |
| Administration | 2026 | 0.5346 | 0.7195 | 0.8171 | 0.0586 | 0 | 100.0000 | 0, 0, 3, 30, 26, 18, 1, 0 |
| Finance | 2022 | 0.4986 | 0.6597 | 0.7869 | 0.0610 | 0 | 100.0000 | 0, 1, 13, 42, 17, 5, 0, 0 |
| Finance | 2023 | 0.5390 | 0.7075 | 0.8365 | 0.0597 | 0 | 100.0000 | 0, 0, 4, 30, 27, 14, 3, 0 |
| Finance | 2024 | 0.4611 | 0.6513 | 0.8102 | 0.0753 | 0 | 100.0000 | 0, 2, 19, 34, 17, 4, 2, 0 |
| Finance | 2025 | 0.5509 | 0.7073 | 0.8761 | 0.0595 | 0 | 98.7179 | 0, 0, 1, 32, 25, 12, 7, 1 |
| Finance | 2026 | 0.4655 | 0.6782 | 0.8290 | 0.0748 | 0 | 100.0000 | 0, 1, 15, 35, 14, 11, 2, 0 |
| Human Resources | 2022 | 0.4155 | 0.6892 | 0.8556 | 0.0948 | 0 | 97.4359 | 0, 3, 14, 29, 16, 11, 3, 2 |
| Human Resources | 2023 | 0.4351 | 0.7167 | 0.8450 | 0.0824 | 0 | 100.0000 | 0, 2, 6, 27, 19, 19, 5, 0 |
| Human Resources | 2024 | 0.4686 | 0.6693 | 0.8712 | 0.0766 | 0 | 98.7179 | 0, 1, 11, 41, 13, 8, 3, 1 |
| Human Resources | 2025 | 0.4759 | 0.6763 | 0.8377 | 0.0746 | 0 | 100.0000 | 0, 1, 11, 35, 19, 8, 4, 0 |
| Human Resources | 2026 | 0.4462 | 0.6996 | 0.8674 | 0.0789 | 0 | 98.7179 | 0, 1, 8, 32, 18, 12, 6, 1 |
| Information Technology | 2022 | 0.1489 | 0.6143 | 0.7552 | 0.1212 | 0 | 88.4615 | 9, 6, 19, 38, 5, 1, 0, 0 |
| Information Technology | 2023 | 0.1663 | 0.6244 | 0.8054 | 0.1255 | 0 | 91.0256 | 7, 4, 24, 34, 5, 3, 1, 0 |
| Information Technology | 2024 | 0.1853 | 0.6593 | 0.7783 | 0.1179 | 0 | 93.5897 | 5, 3, 15, 40, 12, 3, 0, 0 |
| Information Technology | 2025 | 0.0028 | 0.6121 | 0.7437 | 0.1485 | 0 | 87.1795 | 10, 5, 18, 38, 7, 0, 0, 0 |
| Information Technology | 2026 | 0.1922 | 0.6437 | 0.8273 | 0.1273 | 0 | 92.3077 | 6, 5, 19, 29, 12, 6, 1, 0 |
| Facilities and Operations | 2022 | 0.3178 | 0.6010 | 0.7911 | 0.0891 | 0 | 98.7179 | 1, 6, 31, 29, 5, 6, 0, 0 |
| Facilities and Operations | 2023 | 0.3395 | 0.6598 | 0.8282 | 0.0960 | 0 | 98.7179 | 1, 5, 12, 34, 13, 11, 2, 0 |
| Facilities and Operations | 2024 | 0.3901 | 0.6612 | 0.7709 | 0.0813 | 0 | 98.7179 | 1, 4, 20, 36, 14, 3, 0, 0 |
| Facilities and Operations | 2025 | 0.4121 | 0.6593 | 0.8651 | 0.0834 | 0 | 98.7179 | 0, 4, 12, 42, 14, 3, 2, 1 |
| Facilities and Operations | 2026 | 0.2835 | 0.6332 | 0.7771 | 0.0832 | 0 | 98.7179 | 1, 5, 20, 38, 10, 4, 0, 0 |

#### V2

| team | year | minimum | median | maximum | std_population | negative_count | percent_strict_040_085 | [B1..B8] |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Nursing | 2022 | 0.3463 | 0.6212 | 0.8250 | 0.1000 | 0 | 98.7179 | 1, 9, 21, 27, 15, 4, 1, 0 |
| Nursing | 2023 | 0.4232 | 0.6443 | 0.8971 | 0.0954 | 0 | 98.7179 | 0, 6, 19, 28, 16, 5, 3, 1 |
| Nursing | 2024 | 0.4228 | 0.6367 | 0.8595 | 0.0892 | 0 | 98.7179 | 0, 5, 20, 34, 14, 3, 1, 1 |
| Nursing | 2025 | 0.3735 | 0.6111 | 0.8134 | 0.0944 | 0 | 98.7179 | 1, 11, 25, 24, 10, 6, 1, 0 |
| Nursing | 2026 | 0.3406 | 0.5672 | 0.7434 | 0.0940 | 0 | 97.4359 | 2, 18, 29, 21, 8, 0, 0, 0 |
| Emergency Services | 2022 | 0.2364 | 0.5626 | 0.7849 | 0.1233 | 0 | 87.1795 | 10, 14, 25, 21, 4, 4, 0, 0 |
| Emergency Services | 2023 | 0.3300 | 0.6339 | 0.8657 | 0.1133 | 0 | 93.5897 | 4, 4, 23, 28, 8, 4, 6, 1 |
| Emergency Services | 2024 | 0.3141 | 0.5392 | 0.7664 | 0.1036 | 0 | 92.3077 | 6, 17, 31, 17, 6, 1, 0, 0 |
| Emergency Services | 2025 | 0.3441 | 0.5868 | 0.8144 | 0.1060 | 0 | 94.8718 | 4, 11, 29, 23, 6, 4, 1, 0 |
| Emergency Services | 2026 | 0.3945 | 0.5805 | 0.8110 | 0.0952 | 0 | 97.4359 | 2, 13, 28, 27, 4, 3, 1, 0 |
| Clinical Operations | 2022 | 0.3018 | 0.5655 | 0.8278 | 0.1155 | 0 | 92.3077 | 6, 14, 30, 18, 4, 3, 3, 0 |
| Clinical Operations | 2023 | 0.2053 | 0.5065 | 0.7975 | 0.1307 | 0 | 75.6410 | 19, 16, 25, 13, 2, 3, 0, 0 |
| Clinical Operations | 2024 | 0.0821 | 0.5761 | 0.8141 | 0.1385 | 0 | 87.1795 | 10, 19, 21, 18, 4, 5, 1, 0 |
| Clinical Operations | 2025 | 0.0912 | 0.5100 | 0.8066 | 0.1414 | 0 | 76.9231 | 18, 17, 20, 18, 3, 1, 1, 0 |
| Clinical Operations | 2026 | 0.2337 | 0.5905 | 0.8055 | 0.1387 | 0 | 83.3333 | 13, 7, 20, 26, 6, 3, 3, 0 |
| Pharmacy | 2022 | 0.2375 | 0.5602 | 0.7751 | 0.1273 | 0 | 83.3333 | 13, 17, 23, 18, 4, 3, 0, 0 |
| Pharmacy | 2023 | 0.3481 | 0.6003 | 0.7815 | 0.0985 | 0 | 97.4359 | 2, 14, 23, 30, 7, 2, 0, 0 |
| Pharmacy | 2024 | 0.3729 | 0.6028 | 0.8467 | 0.0994 | 0 | 97.4359 | 2, 16, 20, 33, 5, 1, 1, 0 |
| Pharmacy | 2025 | 0.3419 | 0.5638 | 0.8139 | 0.0957 | 0 | 94.8718 | 4, 14, 32, 21, 5, 1, 1, 0 |
| Pharmacy | 2026 | 0.3431 | 0.6066 | 0.8207 | 0.1038 | 0 | 96.1538 | 3, 11, 22, 30, 7, 4, 1, 0 |
| Laboratory | 2022 | 0.2106 | 0.5802 | 0.7913 | 0.1385 | 0 | 82.0513 | 14, 12, 17, 25, 8, 2, 0, 0 |
| Laboratory | 2023 | 0.2534 | 0.5295 | 0.7494 | 0.1169 | 0 | 84.6154 | 12, 23, 21, 15, 7, 0, 0, 0 |
| Laboratory | 2024 | 0.2695 | 0.5601 | 0.7394 | 0.1121 | 0 | 84.6154 | 12, 14, 22, 25, 5, 0, 0, 0 |
| Laboratory | 2025 | 0.1239 | 0.5150 | 0.8059 | 0.1454 | 0 | 78.2051 | 17, 18, 22, 16, 3, 1, 1, 0 |
| Laboratory | 2026 | 0.3668 | 0.5614 | 0.8294 | 0.1039 | 0 | 94.8718 | 4, 18, 27, 21, 5, 2, 1, 0 |
| Diagnostic Imaging | 2022 | 0.2358 | 0.5259 | 0.7829 | 0.1318 | 0 | 78.2051 | 17, 16, 25, 11, 7, 2, 0, 0 |
| Diagnostic Imaging | 2023 | 0.3834 | 0.6249 | 0.8005 | 0.0888 | 0 | 97.4359 | 2, 2, 27, 31, 9, 6, 1, 0 |
| Diagnostic Imaging | 2024 | 0.3662 | 0.6311 | 0.8134 | 0.1063 | 0 | 97.4359 | 2, 11, 17, 26, 14, 7, 1, 0 |
| Diagnostic Imaging | 2025 | 0.3224 | 0.6093 | 0.8286 | 0.1091 | 0 | 96.1538 | 3, 13, 22, 28, 9, 1, 2, 0 |
| Diagnostic Imaging | 2026 | 0.3363 | 0.6475 | 0.8036 | 0.1035 | 0 | 96.1538 | 3, 6, 23, 29, 12, 3, 2, 0 |
| Administration | 2022 | 0.2661 | 0.5621 | 0.7595 | 0.1110 | 0 | 93.5897 | 5, 17, 24, 25, 4, 3, 0, 0 |
| Administration | 2023 | 0.3256 | 0.5849 | 0.7588 | 0.1062 | 0 | 94.8718 | 4, 15, 24, 23, 10, 2, 0, 0 |
| Administration | 2024 | 0.1933 | 0.5475 | 0.7427 | 0.1267 | 0 | 80.7692 | 15, 16, 19, 20, 8, 0, 0, 0 |
| Administration | 2025 | 0.3479 | 0.6352 | 0.7633 | 0.0885 | 0 | 97.4359 | 2, 5, 22, 34, 14, 1, 0, 0 |
| Administration | 2026 | 0.1468 | 0.5521 | 0.7833 | 0.1280 | 0 | 79.4872 | 16, 10, 24, 19, 7, 2, 0, 0 |
| Finance | 2022 | 0.3427 | 0.6627 | 0.8710 | 0.1289 | 0 | 96.1538 | 2, 11, 11, 24, 7, 14, 8, 1 |
| Finance | 2023 | 0.3932 | 0.7918 | 0.8938 | 0.1107 | 0 | 89.7436 | 1, 0, 10, 14, 5, 12, 29, 7 |
| Finance | 2024 | 0.5227 | 0.7399 | 0.8741 | 0.0805 | 0 | 93.5897 | 0, 0, 5, 23, 17, 15, 13, 5 |
| Finance | 2025 | 0.5144 | 0.7202 | 0.9059 | 0.0893 | 0 | 94.8718 | 0, 0, 8, 26, 13, 18, 9, 4 |
| Finance | 2026 | 0.5315 | 0.7500 | 0.8942 | 0.0748 | 0 | 88.4615 | 0, 0, 3, 19, 17, 18, 12, 9 |
| Human Resources | 2022 | 0.2813 | 0.6158 | 0.8479 | 0.1297 | 0 | 94.8718 | 4, 17, 15, 26, 4, 9, 3, 0 |
| Human Resources | 2023 | 0.2728 | 0.5613 | 0.8177 | 0.1118 | 0 | 88.4615 | 9, 11, 30, 23, 3, 1, 1, 0 |
| Human Resources | 2024 | 0.1026 | 0.5549 | 0.8464 | 0.1582 | 0 | 76.9231 | 18, 16, 14, 17, 7, 4, 2, 0 |
| Human Resources | 2025 | 0.1418 | 0.5069 | 0.7445 | 0.1494 | 0 | 67.9487 | 25, 12, 25, 14, 2, 0, 0, 0 |
| Human Resources | 2026 | 0.0585 | 0.5497 | 0.8129 | 0.1660 | 0 | 67.9487 | 25, 12, 18, 15, 4, 3, 1, 0 |
| Information Technology | 2022 | 0.1724 | 0.5729 | 0.8775 | 0.1307 | 0 | 88.4615 | 8, 16, 23, 20, 4, 4, 2, 1 |
| Information Technology | 2023 | 0.1484 | 0.5562 | 0.8268 | 0.1159 | 0 | 93.5897 | 5, 16, 26, 22, 5, 2, 2, 0 |
| Information Technology | 2024 | 0.3146 | 0.5542 | 0.8260 | 0.1078 | 0 | 89.7436 | 8, 17, 30, 18, 3, 1, 1, 0 |
| Information Technology | 2025 | 0.1506 | 0.5278 | 0.8313 | 0.1257 | 0 | 84.6154 | 12, 18, 23, 15, 7, 2, 1, 0 |
| Information Technology | 2026 | 0.3285 | 0.6011 | 0.7834 | 0.1011 | 0 | 96.1538 | 3, 13, 23, 27, 7, 5, 0, 0 |
| Facilities and Operations | 2022 | 0.3345 | 0.6737 | 0.8447 | 0.0937 | 0 | 98.7179 | 1, 3, 15, 32, 17, 4, 6, 0 |
| Facilities and Operations | 2023 | 0.4163 | 0.6705 | 0.8294 | 0.1075 | 0 | 100.0000 | 0, 8, 18, 23, 12, 13, 4, 0 |
| Facilities and Operations | 2024 | 0.4860 | 0.7041 | 0.8525 | 0.0841 | 0 | 98.7179 | 0, 1, 9, 28, 15, 15, 9, 1 |
| Facilities and Operations | 2025 | 0.4730 | 0.6587 | 0.8469 | 0.0955 | 0 | 100.0000 | 0, 4, 13, 28, 14, 13, 6, 0 |
| Facilities and Operations | 2026 | 0.3587 | 0.7120 | 0.8896 | 0.1352 | 0 | 92.3077 | 1, 11, 12, 13, 12, 16, 8, 5 |

#### V3

| team | year | minimum | median | maximum | std_population | negative_count | percent_strict_040_085 | [B1..B8] |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Nursing | 2022 | 0.2343 | 0.5325 | 0.8054 | 0.1212 | 0 | 87.1795 | 10, 23, 23, 16, 2, 3, 1, 0 |
| Nursing | 2023 | 0.2413 | 0.4940 | 0.8366 | 0.1268 | 0 | 80.7692 | 15, 25, 19, 12, 4, 1, 2, 0 |
| Nursing | 2024 | 0.2199 | 0.5267 | 0.8331 | 0.1308 | 0 | 83.3333 | 13, 21, 21, 17, 3, 2, 1, 0 |
| Nursing | 2025 | 0.1641 | 0.5285 | 0.8106 | 0.1363 | 0 | 82.0513 | 14, 19, 25, 12, 3, 4, 1, 0 |
| Nursing | 2026 | 0.1810 | 0.4984 | 0.8013 | 0.1369 | 0 | 76.9231 | 18, 21, 21, 14, 1, 2, 1, 0 |
| Emergency Services | 2022 | 0.2052 | 0.4950 | 0.8134 | 0.1246 | 0 | 73.0769 | 21, 19, 23, 11, 3, 0, 1, 0 |
| Emergency Services | 2023 | 0.2648 | 0.5014 | 0.8224 | 0.1117 | 0 | 82.0513 | 14, 24, 23, 14, 2, 0, 1, 0 |
| Emergency Services | 2024 | 0.1438 | 0.4787 | 0.8474 | 0.1371 | 0 | 73.0769 | 21, 22, 16, 15, 3, 0, 1, 0 |
| Emergency Services | 2025 | 0.2611 | 0.5029 | 0.8132 | 0.1021 | 0 | 91.0256 | 7, 30, 23, 15, 2, 0, 1, 0 |
| Emergency Services | 2026 | 0.2838 | 0.4947 | 0.8256 | 0.1092 | 0 | 78.2051 | 17, 24, 23, 12, 0, 1, 1, 0 |
| Clinical Operations | 2022 | 0.2557 | 0.5251 | 0.7750 | 0.1185 | 0 | 80.7692 | 15, 17, 29, 11, 5, 1, 0, 0 |
| Clinical Operations | 2023 | 0.1079 | 0.4907 | 0.8244 | 0.1375 | 0 | 78.2051 | 17, 25, 20, 9, 6, 0, 1, 0 |
| Clinical Operations | 2024 | 0.2080 | 0.5271 | 0.8424 | 0.1324 | 0 | 82.0513 | 14, 20, 21, 15, 6, 1, 1, 0 |
| Clinical Operations | 2025 | 0.3113 | 0.5342 | 0.8809 | 0.1209 | 0 | 85.8974 | 10, 16, 22, 21, 6, 2, 0, 1 |
| Clinical Operations | 2026 | 0.2612 | 0.5720 | 0.8494 | 0.1312 | 0 | 83.3333 | 13, 13, 26, 20, 5, 0, 1, 0 |
| Pharmacy | 2022 | 0.2928 | 0.5268 | 0.8385 | 0.1146 | 0 | 88.4615 | 9, 24, 19, 18, 5, 2, 1, 0 |
| Pharmacy | 2023 | 0.2662 | 0.5215 | 0.7835 | 0.1177 | 0 | 79.4872 | 16, 15, 23, 20, 2, 2, 0, 0 |
| Pharmacy | 2024 | 0.2243 | 0.5181 | 0.8355 | 0.1197 | 0 | 85.8974 | 11, 21, 29, 11, 3, 2, 1, 0 |
| Pharmacy | 2025 | 0.2929 | 0.5327 | 0.8544 | 0.1240 | 0 | 83.3333 | 12, 16, 24, 17, 4, 4, 0, 1 |
| Pharmacy | 2026 | 0.1792 | 0.5443 | 0.8236 | 0.1450 | 0 | 80.7692 | 15, 20, 15, 17, 5, 4, 2, 0 |
| Laboratory | 2022 | 0.2721 | 0.5271 | 0.8083 | 0.1136 | 0 | 88.4615 | 9, 22, 27, 14, 3, 2, 1, 0 |
| Laboratory | 2023 | 0.1399 | 0.5134 | 0.7683 | 0.1351 | 0 | 82.0513 | 14, 20, 24, 13, 3, 4, 0, 0 |
| Laboratory | 2024 | 0.3333 | 0.5298 | 0.7777 | 0.1060 | 0 | 93.5897 | 5, 26, 24, 17, 4, 2, 0, 0 |
| Laboratory | 2025 | 0.1910 | 0.4830 | 0.7205 | 0.1181 | 0 | 73.0769 | 21, 24, 22, 9, 2, 0, 0, 0 |
| Laboratory | 2026 | 0.1402 | 0.5096 | 0.7769 | 0.1205 | 0 | 79.4872 | 16, 21, 28, 10, 1, 2, 0, 0 |
| Diagnostic Imaging | 2022 | 0.1826 | 0.5157 | 0.7880 | 0.1304 | 0 | 78.2051 | 17, 18, 26, 11, 5, 1, 0, 0 |
| Diagnostic Imaging | 2023 | 0.3297 | 0.5478 | 0.7564 | 0.1138 | 0 | 83.3333 | 13, 18, 21, 22, 3, 1, 0, 0 |
| Diagnostic Imaging | 2024 | 0.1600 | 0.5394 | 0.7789 | 0.1379 | 0 | 82.0513 | 14, 17, 25, 12, 9, 1, 0, 0 |
| Diagnostic Imaging | 2025 | 0.1496 | 0.5586 | 0.8086 | 0.1209 | 0 | 87.1795 | 10, 14, 26, 23, 3, 1, 1, 0 |
| Diagnostic Imaging | 2026 | 0.2369 | 0.5242 | 0.8289 | 0.1307 | 0 | 83.3333 | 13, 21, 23, 14, 3, 3, 1, 0 |
| Administration | 2022 | 0.1310 | 0.4722 | 0.8352 | 0.1458 | 0 | 66.6667 | 26, 15, 23, 9, 2, 1, 2, 0 |
| Administration | 2023 | 0.1847 | 0.4757 | 0.7781 | 0.1440 | 0 | 69.2308 | 24, 22, 17, 9, 5, 1, 0, 0 |
| Administration | 2024 | 0.1157 | 0.4551 | 0.7968 | 0.1397 | 0 | 66.6667 | 26, 21, 20, 7, 3, 1, 0, 0 |
| Administration | 2025 | 0.1605 | 0.5187 | 0.7828 | 0.1455 | 0 | 74.3590 | 20, 16, 21, 16, 3, 2, 0, 0 |
| Administration | 2026 | 0.1884 | 0.4615 | 0.8146 | 0.1433 | 0 | 61.5385 | 30, 13, 19, 12, 2, 1, 1, 0 |
| Finance | 2022 | 0.1022 | 0.4755 | 0.8063 | 0.1615 | 0 | 71.7949 | 22, 21, 18, 9, 1, 6, 1, 0 |
| Finance | 2023 | 0.0928 | 0.4467 | 0.8177 | 0.1387 | 0 | 61.5385 | 30, 16, 16, 15, 0, 0, 1, 0 |
| Finance | 2024 | 0.2109 | 0.5213 | 0.7841 | 0.1223 | 0 | 85.8974 | 11, 21, 26, 13, 4, 3, 0, 0 |
| Finance | 2025 | 0.0520 | 0.4702 | 0.7317 | 0.1370 | 0 | 71.7949 | 22, 23, 21, 8, 4, 0, 0, 0 |
| Finance | 2026 | 0.2757 | 0.5171 | 0.7660 | 0.1104 | 0 | 85.8974 | 11, 23, 25, 16, 2, 1, 0, 0 |
| Human Resources | 2022 | 0.2325 | 0.4960 | 0.7869 | 0.1370 | 0 | 75.6410 | 19, 21, 17, 14, 6, 1, 0, 0 |
| Human Resources | 2023 | 0.2959 | 0.5545 | 0.7918 | 0.1214 | 0 | 89.7436 | 8, 20, 20, 19, 7, 4, 0, 0 |
| Human Resources | 2024 | 0.1554 | 0.5068 | 0.8209 | 0.1466 | 0 | 75.6410 | 19, 18, 22, 11, 5, 2, 1, 0 |
| Human Resources | 2025 | 0.1707 | 0.6027 | 0.8281 | 0.1490 | 0 | 82.0513 | 14, 14, 11, 25, 8, 4, 2, 0 |
| Human Resources | 2026 | 0.1409 | 0.6216 | 0.8581 | 0.1476 | 0 | 85.8974 | 10, 11, 14, 23, 11, 5, 3, 1 |
| Information Technology | 2022 | 0.1480 | 0.4696 | 0.6786 | 0.1058 | 0 | 76.9231 | 18, 26, 23, 11, 0, 0, 0, 0 |
| Information Technology | 2023 | 0.2464 | 0.5301 | 0.7292 | 0.1194 | 0 | 78.2051 | 17, 16, 24, 19, 2, 0, 0, 0 |
| Information Technology | 2024 | 0.0406 | 0.4307 | 0.6848 | 0.1409 | 0 | 56.4103 | 34, 22, 13, 9, 0, 0, 0, 0 |
| Information Technology | 2025 | 0.0798 | 0.3803 | 0.6904 | 0.1456 | 0 | 44.8718 | 43, 15, 13, 7, 0, 0, 0, 0 |
| Information Technology | 2026 | -0.0204 | 0.3816 | 0.7131 | 0.1650 | 2 | 41.0256 | 46, 21, 6, 4, 1, 0, 0, 0 |
| Facilities and Operations | 2022 | 0.1503 | 0.5035 | 0.8451 | 0.1321 | 0 | 78.2051 | 17, 20, 25, 11, 2, 2, 1, 0 |
| Facilities and Operations | 2023 | 0.0492 | 0.5147 | 0.8200 | 0.1599 | 0 | 76.9231 | 18, 17, 22, 14, 4, 2, 1, 0 |
| Facilities and Operations | 2024 | 0.2870 | 0.5364 | 0.8224 | 0.1121 | 0 | 89.7436 | 8, 21, 25, 18, 3, 2, 1, 0 |
| Facilities and Operations | 2025 | -0.0826 | 0.4641 | 0.7943 | 0.1787 | 1 | 60.2564 | 31, 16, 20, 7, 1, 3, 0, 0 |
| Facilities and Operations | 2026 | 0.1261 | 0.4611 | 0.8480 | 0.1625 | 0 | 65.3846 | 27, 16, 17, 13, 2, 2, 1, 0 |

## 4. Why Unique Relationships dominate

### Statistical qualification, before display

| dataset | raw_Unique | displayed_Unique | suppressed_Unique | stronger | weaker | median_abs_delta_all | median_abs_delta_qualified | abs_delta_lt_010 | abs_delta_010_020 | abs_delta_ge_020 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 1072 | 1016 | 56 | 1002 | 70 | 0.0812 | 0.1492 | 73 | 876 | 123 |
| V2 | 1251 | 1166 | 85 | 675 | 576 | 0.0873 | 0.1882 | 33 | 666 | 552 |
| V3 | 1582 | 1540 | 42 | 212 | 1370 | 0.1150 | 0.2254 | 17 | 565 | 1000 |

All rows sum 4,290 pair tests per dataset. “Stronger/weaker” compares team r with benchmark r and does not mean good/bad. Practical-difference bins describe qualifying raw pairs, not new automatic gates. No correction is applied in production, as expressly required by v2 §4.6. Prior BH/Holm calculations remain diagnostic, not an approved remedy.

### What changed between datasets

- **V2:** raw Fisher-qualified Unique rises 1,072 → 1,251 (+179). Suppressed Unique rises 56 → 85 (+29), giving a displayed increase of 150. V2’s item/team/year category frequencies and score tests are unchanged; the changed joint response structure alone changes Fisher comparisons. More Connected suppression partly offsets, rather than causes, the Unique increase.
- **V3:** raw Unique rises 1,072 → 1,582 (+510). Suppressed Unique falls 56 → 42, giving a displayed increase of 524. Its newly generated means/correlations and weaker average team associations change both score qualification and correlation contrasts. No threshold was applied to Unique r.

These arithmetic facts identify qualification versus presentation effects. They do not quantify the separate causal contribution of loading changes, ordinal attenuation, mean shifts and sampling error; those would require prespecified controlled simulations, not available in this read-only comparison.

### Connected qualification is a different intersection of requirements

| dataset | all_pairs | r_gt_075 | both_Welch | same_direction_Welch | qualifying_Strength_pairs | qualifying_Weakness_pairs |
| --- | --- | --- | --- | --- | --- | --- |
| Original | 4290 | 445 | 1241 | 606 | 31 | 27 |
| V2 | 4290 | 447 | 1241 | 606 | 39 | 49 |
| V3 | 4290 | 130 | 1728 | 1214 | 1 | 42 |

Both participating scores must pass two-sided Welch p≤.05 in the **same direction**, and team r must be strictly >.75. Every trio must pass all three edges and all three score gates. Many modest-to-strong or below-threshold correlations therefore cannot become Connected. A significant Fisher difference needs neither significant score differences nor high team r; a team r=.45 can be Unique versus a benchmark r=.65, but never Connected under .75. Spreading associations below .75 can improve covariance diversity while reducing Connected opportunities.

Original Nursing 2026 illustrates the distinction: 41 Unique pairs, with modest differences (.078821–.165449), but only three team pairs >.75. Their score-direction/Welch failures prevent any Connected finding. That is not a deduplication error.

### Pooled benchmark heterogeneity: measured decomposition

Benchmark covariance was decomposed using all 220 teams in each year, with employee-size weights and population (ddof=0) covariances:

```text
Cov_total = sum_g w_g Cov_g + sum_g w_g (mean_g−mean)(mean_g−mean)ᵀ
r_pooled = (within covariance + between covariance) / total marginal SD product
```

Both matrix identities were numerically verified in all five years. Average team correlations are diagnostic summaries, not the official reference and not interchangeable with pooled correlation. “Between component” below is covariance divided by pooled marginal SDs; it is not a standalone correlation.

| year | pooled_r_min | pooled_r_median | pooled_r_max | median_within_team_r | median_pooled_minus_mean_team_r | median_between_component_on_r_scale |
| --- | --- | --- | --- | --- | --- | --- |
| 2022 | 0.5837 | 0.6041 | 0.6239 | 0.6635 | -0.0472 | 0.0095 |
| 2023 | 0.5830 | 0.6080 | 0.6302 | 0.6655 | -0.0474 | 0.0080 |
| 2024 | 0.5837 | 0.6033 | 0.6263 | 0.6628 | -0.0491 | 0.0091 |
| 2025 | 0.5751 | 0.5993 | 0.6268 | 0.6595 | -0.0496 | 0.0095 |
| 2026 | 0.5690 | 0.5896 | 0.6126 | 0.6573 | -0.0549 | 0.0087 |

Examples: the five largest Original Nursing 2026 qualifying differences compared with the benchmark’s actual team distribution (220 teams per pair):

| a | b | team_r | benchmark_r | difference | p_value | team_n | benchmark_n | median_team_r | q25_team_r | q75_team_r | within_component_on_pooled_r_scale | between_component_on_pooled_r_scale |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q00 | Q08 | 0.7551 | 0.5896 | 0.1654 | 6.599e-06 | 220 | 20069 | 0.6539 | 0.5898 | 0.7101 | 0.5781 | 0.0115 |
| Q00 | Q10 | 0.7550 | 0.5925 | 0.1626 | 8.943e-06 | 220 | 20069 | 0.6562 | 0.5893 | 0.7093 | 0.5783 | 0.0141 |
| Q05 | Q10 | 0.7424 | 0.5862 | 0.1562 | 3.159e-05 | 220 | 20069 | 0.6540 | 0.5997 | 0.6991 | 0.5716 | 0.0146 |
| Q04 | Q10 | 0.7516 | 0.5960 | 0.1556 | 2.194e-05 | 220 | 20069 | 0.6617 | 0.6048 | 0.7091 | 0.5926 | 0.0034 |
| Q01 | Q08 | 0.7291 | 0.5789 | 0.1502 | 9.784e-05 | 220 | 20069 | 0.6546 | 0.5974 | 0.7117 | 0.5784 | 0.0005 |

**Confirmed:** within-team and pooled reference covariance describe different mixtures; the decomposition exposes nonzero between-team contributions. **Reasonable inference:** separately drawn measurement/mean parameters and the pooled population comparison can make many pairs differ together. **Not established:** pooling always reduces correlations, that one mechanism caused all Unique findings, or that a different benchmark would remove them. Between-group covariance and marginal variance changes can raise or lower pooled r. No alternative benchmark is substituted or fitted.

### Fisher significance and sample size

Current Fisher z = [atanh(rt)−atanh(rb)] / sqrt[1/(nt−3)+1/(nb−3)]. Each year uses disjoint team/benchmark respondents, but the benchmark is reused across teams/pairs and employees repeat across years. The normal approximation treats individual rows as independent and has no cluster adjustment. Five-category items and heterogeneous populations limit its idealized assumptions. Large benchmark N does not remove the team’s sampling uncertainty; smaller teams need larger transformed differences.

Magnitude r, difference Δr, Fisher p, benchmark-relative means and manager actionability are five different quantities. Unadjusted tests across many dependent pairs can produce a large exploratory inventory; none of these numbers alone counts independently verified business problems. More complex synthesis cannot cure an estimand, multiplicity or progress-semantics concern while leaving the detector unchanged.

## 5. Three-threshold detection comparison

**Only >.75 is production. >.70 and >.725 are diagnostic counterfactuals.** The same analytical source was loaded into private instances with only the Connected edge gate varied. All score/Fisher formulas, two-sided alpha=.05, score direction, trio all-edge rules, identities, pair/trio suppression and progress eligibility were retained and recomputed consistently.

These are **displayed** categories after current prioritization/deduplication, summed over 55 contexts:

| dataset | Connected r > | Score | Unique | Strength | Weakness | 2-node | 3-node | Total displayed | Progress |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 0.7000 | 382 | 938 | 64 | 88 | 1027 | 63 | 1472 | 1131 |
| Original | 0.7250 | 382 | 977 | 39 | 48 | 1046 | 18 | 1446 | 1118 |
| Original | 0.7500 | 382 | 1016 | 27 | 23 | 1061 | 5 | 1448 | 1126 |
| V2 | 0.7000 | 382 | 1118 | 58 | 71 | 1192 | 55 | 1629 | 1265 |
| V2 | 0.7250 | 382 | 1138 | 44 | 46 | 1191 | 37 | 1610 | 1250 |
| V2 | 0.7500 | 382 | 1166 | 28 | 40 | 1210 | 24 | 1616 | 1256 |
| V3 | 0.7000 | 452 | 1517 | 6 | 79 | 1593 | 9 | 2054 | 1611 |
| V3 | 0.7250 | 452 | 1526 | 2 | 60 | 1585 | 3 | 2040 | 1597 |
| V3 | 0.7500 | 452 | 1540 | 1 | 40 | 1580 | 1 | 2033 | 1593 |

Type counts and 2-/3-node counts overlap. Total displayed = Score + Unique + Strength + Weakness, or equivalently Score + 2-node + 3-node. Never add both classifications. Progress excludes covered Scores and hidden findings; it counts tracked findings, not independently proven managerial causes.

Raw versus displayed Connected pairs/trios:

| dataset | threshold_exclusive | raw_connected_strength_pairs | raw_connected_strength_trios | displayed_connected_strength_pairs | displayed_connected_strength_trios | raw_connected_weakness_pairs | raw_connected_weakness_trios | displayed_connected_weakness_pairs | displayed_connected_weakness_trios |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 0.7000 | 91 | 27 | 37 | 27 | 109 | 36 | 52 | 36 |
| Original | 0.7250 | 50 | 6 | 33 | 6 | 61 | 12 | 36 | 12 |
| Original | 0.7500 | 31 | 2 | 25 | 2 | 27 | 3 | 20 | 3 |
| V2 | 0.7000 | 79 | 21 | 37 | 21 | 93 | 34 | 37 | 34 |
| V2 | 0.7250 | 63 | 14 | 30 | 14 | 64 | 23 | 23 | 23 |
| V2 | 0.7500 | 39 | 6 | 22 | 6 | 49 | 18 | 22 | 18 |
| V3 | 0.7000 | 6 | 0 | 6 | 0 | 95 | 9 | 70 | 9 |
| V3 | 0.7250 | 2 | 0 | 2 | 0 | 65 | 3 | 57 | 3 |
| V3 | 0.7500 | 1 | 0 | 1 | 0 | 42 | 1 | 39 | 1 |

Raw Unique and Score qualification are invariant across the thresholds for each dataset. Unique **display** changes through Connected precedence; additional trios can suppress pairs, so retained totals need not increase monotonically. Each alternative changes only a counterfactual gate, not an official policy or dataset. All 495 context-level counts are provided in `team_year_detection_counts.csv`.

## 6. Critical reassessment of four-factor V4

**Not necessary for the original request.** More varied item signal/noise and exchangeable secondary loadings can broaden correlations without introducing hierarchy-based groups, new shock machinery, log-Cholesky team matrices or a satisfaction-factor hierarchy. Those may be useful research models, but require their own substantive justification.

The existing V4 specification assumes four dimensions centered at latent factor correlation .35, primary item loadings .65–.95, mostly simple structure and a separate weakly coupled Q00. At unit factor variances, λ=.80 gives same-dimension **latent item** r=.64, but different-dimension r=.224 at .35, or .32 at .50. These are central-case latent algebra illustrations, **not observed ordinal correlations** or tested alternatives. Fifty-two of 66 engagement-item pairs are between dimensions; adding Q00 gives 78 total pairs. Many could contrast strongly with the existing benchmark’s approximately .5–.7 pooled r values.

**Therefore .35 can increase Unique prevalence; .50 is not established as the correct replacement either.** No empirical covariance/psychometric evidence in this repository identifies an optimal factor correlation. Increasing it to match the reference or reduce detections would be calibration against the outcome, not justification. The block model also structurally favors same-dimension groups; this must not be described as completely unstructured synthesis.

Goal Prompt v2 §3 and §5.3 prohibit automatic hierarchy-to-factor mapping. The later V4 request allowed proposing such an exception, but Phase B was never approved. This reassessment recommends not pursuing that exception for the original task. The V4 proposal remains preserved and unimplemented; it is not deleted or rewritten. No empirical improvement or detector outcome can be claimed for it.

## 7. Comparing the simplest defensible strategies

| Criterion | A — minimal original-generator revision | B — improved V3 | C — proposed four-factor V4 |
| --- | --- | --- | --- |
| Correlation diversity | Vary item signal/noise and the existing exchangeable second factor; use common item anchors plus small team deviations. Can widen covariance without new dimensions; exact ordinal results unverified. | Already broad observed distribution; can simplify its loading/time assumptions. Wider spread alone has not improved Connected mix. | Block structure creates distinct within/between associations; may create too many weak cross-block edges for the stated objective. No generated evidence. |
| Plausible ordinal responses | Retain fixed-threshold fresh ordinal generation, roster and documented noise; validate category support and tails. Not automatically empirically realistic. | Fresh responses already supported; new parameters still need justification and validation. | Coherent ordinal mechanism but no stronger empirical calibration; more assumptions. |
| Teams / organization | Shared item anchors limit arbitrary measurement differences, small team departures retain heterogeneity. Pooling still matters; no benchmark matching. | Existing team scales/locations/loadings allow heterogeneity; can conflate measurement drift and substantive changes. | Rich hierarchical means/scales/correlations; complexity not necessary just for more spread. |
| Longitudinal coherence | Preserve stable identities and existing original year effects; no need to add event/recovery machinery for a covariance request. Document current limitations. | Already models persistent traits plus AR changes; refinements possible without hierarchy groups. | Most explicit event/persistence model, but events and hyperparameters are unvalidated assumptions. |
| Unique-volume risk | Unresolved. Any covariance change against a fixed reference can increase differences; cannot promise improvement. | Observed high risk: V3 has 1,540 displayed Unique versus 1,016 baseline. Improvement is not demonstrated. | Potentially higher: many between-factor contrasts against a stronger pooled benchmark. Unverified. |
| Complexity / interpretability | Lowest: existing two-factor mechanism, bounded scope, identifiable parameter roles. | Moderate: three-factor angles/shared variance and annual perturbations. | Highest: four dimensions, covariance hierarchy, shocks, satisfaction coupling and extra stability parameters. |
| Goal Prompt v2 | Compatible if hierarchy-free, fresh, independent, no targets and no official rule changes. Requires approval for generation. | Compatible while retaining hierarchy-free factors and preserving data. Requires approval for revisions. | Requires an explicit hierarchy-mapping exception; not needed for the original request. |

**Recommend A as the simplest future experiment, not as an implemented or proven winner.** It should be a small independent revision of the original fresh-response model, not V2-style rearrangement and not benchmark calibration. B remains a viable alternative if the team prefers its existing explicit AR structure, but an additional factor/shock hierarchy is not demanded by the evidence.

## 8. What to change conceptually — and what not to claim

The original latent model already has two exchangeable employee factors. For a stationary context a generic form is:

```text
Z_iq = location_q + lambda_qᵀ F_i + epsilon_iq
Cov(Zq,Zp) = lambda_qᵀ Sigma_F lambda_p
Var(Zq) = lambda_qᵀ Sigma_F lambda_q + psi_q
Corr(Zq,Zp) = Cov(Zq,Zp) / sqrt(Var(Zq) Var(Zp))
```

This shows which parameters directly affect spread:

| Parameter | Main effect | Guardrail |
| --- | --- | --- |
| Across-item loading variability / direction | Creates different shared signal strengths and secondary-factor associations | Exchangeable draws; no named pairs or hierarchy groups; document population-level assumptions |
| Item residual variances relative to shared variance | Controls signal/noise; heterogeneous residuals can broaden associations | More noise often lowers correlations; do not simply increase noise globally and call it a balanced solution |
| Relative common versus secondary variance | Determines how universal positive dependence is | Do not fix an arbitrary .35/.50 factor correlation or force endpoints |
| Shared measurement anchors with small team perturbations | Makes items comparable across teams while allowing covariance differences | Not guaranteed to align with the unchanged benchmark; do not fit anchors to detector output |
| Thresholds, item locations and team mixtures | Affect ordinal Pearson r through discretization and pooling as well as marginal ratings | Do not use means/intercepts as hidden correlation knobs or force desired benchmark directions |
| Employee/year persistence | Mainly controls longitudinal dependence; pooling different years can alter descriptive covariance | Preserve appropriate persistent identity; do not treat annual responses as independent replication |

A minimal design would retain the original roster, two-factor employee structure, separate Q00 residual, team/mean/time effects and ordinal mechanism; introduce stable exchangeable item measurement anchors with modest team deviations; and specify a transparent heterogeneous loading/residual variance budget. Original first-factor loadings on .8–1.2 with common residual SD .48 can yield similar signal/noise across items. Broadening item-level signal/noise, rather than uniformly shrinking every correlation, addresses spread more directly. Exact parameter values require a scientific rationale and preregistration; this audit does **not** identify a numerical optimum or authorize a new draw.

Sharing item anchors is already explored in V2, but A would generate new scores with fixed thresholds rather than preserve old empirical marginals. It is a simpler fresh-synthesis design, not an assertion that V2’s realization should be activated. It cannot guarantee the original mean trajectories or Score Differences either.

Parameter review should examine implied covariance, marginal probabilities and persistent versus annual variance **before** any response draw, independently of benchmark/detection targets. If population evidence is unavailable, label priors as simulation assumptions and acknowledge uncertainty. Freeze one justified configuration and seed before a future approved primary draw; retain the outcome even if findings are inconvenient. No optimization, post-hoc score adjustment or seed hunting.

For A, treat **average shared-signal strength and between-item dispersion as separate design parameters**. Use the original model’s documented population assumptions as a reference for a defensible signal/noise budget, rather than lowering the signal center merely to obtain more low correlations. Broaden the item-to-item variation around the justified budget; examine the implied latent covariance analytically. This does not preserve old observed distributions, match the benchmark, guarantee an ordinal interval or predetermine findings. Numerical priors still need an explicit rationale before implementation.

## 9. Correlation diversity is not detection diversity

| dataset | displayed_unique_relationship | displayed_connected_strength | displayed_connected_weakness | Connected | Unique_share_of_displayed_relationships_percent |
| --- | --- | --- | --- | --- | --- |
| Original | 1016 | 27 | 23 | 50 | 95.3096 |
| V2 | 1166 | 28 | 40 | 68 | 94.4895 |
| V3 | 1540 | 1 | 40 | 41 | 97.4067 |

Broad spread concerns the full distribution of pairwise coefficients. Connected diversity concerns the intersection of high positive r, significant score direction, all-three-edge cliques and display suppression. Unique diversity concerns correlation contrasts to a different population. These cannot be made equivalent by a more complicated latent model.

There is a genuine tension in the original aim: more weak/moderate correlations can broaden the .40–.85 distribution while moving pairs below the official Connected gate. A large between-team range can also increase contrasts against the fixed pooled reference. V2 already demonstrates some improvement in non-Unique availability, but it does not establish an even manager workload. No scientifically valid generator guarantees an attractive mixture without making extra assumptions or conditioning on outcomes.

If the real unmet need is manageable review volume and meaningful priorities, that is a separate product/statistical-policy decision. Preserve all qualified evidence and existing progress decisions until the team approves any different prioritization or methodology. Do not covertly use a dataset to change that policy.

## 10. Recommended next steps and approval boundary

1. Accept the factual distinction: the covariance-diversity part is substantially achieved; the balanced non-Unique demonstration part is only partially achieved by V2 and not improved by V3. Do not label all prior work a failure.
2. Set aside the four-factor V4 for this original task. It introduces unvalidated block structure and requires an unnecessary hierarchy exception. Keep its document for traceability.
3. If a new fresh candidate remains useful, approve a narrowly scoped A specification: existing two-factor framework, hierarchy-free shared measurement with small team deviations, documented loading/noise variance budget and no targets. Select parameter assumptions before generation, not from preferred detections.
4. Evaluate any approved candidate on marginals, full team/organization distributions and longitudinal plausibility first; run the unchanged detector only after freezing the data. Report every finding type, overlap and progress consequence honestly.
5. Separately discuss whether managerial prioritization or the statistical estimand needs review. Such changes are not authorized here and must not be smuggled into synthesis.

**No unique optimal generator or factor correlation is established by the available evidence.** A is recommended for scope and parsimony, not empirically certified superiority or predicted detection counts. Stop here for review; do not generate V4 or any replacement dataset.

## 11. Reproducibility and preservation

Reproducible downstream source: `scripts/reassess_synthetic_requirement.py`. Run from the project root:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B scripts/reassess_synthetic_requirement.py --check-only
```

The default run creates the report/CSVs once and refuses existing destinations. The shown --check-only command recalculates every result, verifies saved CSVs byte-for-byte and checks preservation without writing files. It reads existing CSVs and privately loads counterfactual statistical modules; no generation function is executed, no production global is changed, no SQLite Store is initialized and no API is called. Existing protected files and SQLite history are verified before/after; the SQLite database bytes are also checked. Prior Original/V2/V3 correlations and all 165 official .75 context counts are reconciled with fresh calculations. Independent pair-gate checks cover all 495 scenarios and raw Unique invariance. The covariance decomposition is verified numerically for every benchmark year. No browser, AI or deployment validation is claimed for an analysis-only task.

Supporting outputs under `analysis/data_synthesis_reassessment/`:

- [All coefficients, including each context and annual organization](../analysis/data_synthesis_reassessment/correlations.csv).
- [Every bin distribution and scope](../analysis/data_synthesis_reassessment/correlation_distributions.csv).
- [Detected-edge selection diagnostics](../analysis/data_synthesis_reassessment/displayed_edge_distributions.csv).
- [All 495 scenario/context detection counts](../analysis/data_synthesis_reassessment/team_year_detection_counts.csv).
- [Nine overall dataset/threshold comparisons](../analysis/data_synthesis_reassessment/overall_detection_counts.csv).
- [All 12,870 pair evidence/gate records](../analysis/data_synthesis_reassessment/pair_gates.csv).
- [Benchmark pooling decomposition and 220-team distributions](../analysis/data_synthesis_reassessment/benchmark_pooling_diagnostics.csv).
- [Verification and preservation evidence](../analysis/data_synthesis_reassessment/verification.json).

**Only new analysis/report artifacts were created. All existing datasets, benchmark, statistical logic, frontend/backend behavior, history, AI/RAG configuration, previous documents and V4 proposal remain unchanged. No generation, activation, migration, Git operation, API call or deployment occurred.**
