# Minimal synthesis candidate — Phase B results

## 1. Executive summary and recommendation

**One candidate was generated from the approved model, seed 20261109, and remains inactive.** The first primary draw passed structural validation; no parameter change, seed search, replacement draw or score postprocessing followed. Same-seed regeneration was used solely for mandatory reproducibility/independence tests, not candidate selection.

The candidate offers concrete advantages over V2 for review: a higher share of complete correlations in .40–.85 (**97.25% versus 90.54%**), no V3-like fall in average observed association, and Connected trios in all 11 teams. But it is **not an unqualified improvement**: observed spread is less than V2, selected-edge spread is narrower than Original, Unique and progress inventories increase, and many trios are overlapping combinations of the same small sets of questions.

**Recommendation: the candidate merits stakeholder review alongside V2, not automatic activation or replacement.** For an immediate choice emphasizing a smaller review inventory, V2 remains the more conservative candidate (1,256 versus 1,701 progress items). For a review emphasizing fresh synthesis and richer Connected examples without weakening mean association, Minimal adds value. Neither is proven more managerially useful by counts alone. The active Original remains untouched. Do not generate another version automatically.

## 2. Approved model, configuration and provenance

Authoritative references: `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx` §§3–5 and 4.1–4.9; `docs/DATA_SYNTHESIS_MINIMAL_MODEL_SPECIFICATION.md` §§3–8; the Phase B authorization; existing reassessment/statistical audits and V2/V3 reports. There is no hierarchy-mapping exception in this model.

The exact two-factor equations, normalized factor mixture, bounded Beta item prior, signed secondary direction, stable team/item logit departures, original location/offset/trend assumptions and upper-inclusive Gaussian cutpoints were implemented. μ and secondary scale were **derived by quadrature/formula**, not rounded to the approximate values in the authorization. Complete realized parameters are retained.

```json
{
  "seed": 20261109,
  "concentration": 6.0,
  "loading_low": 0.5,
  "loading_high": 0.98,
  "team_logit_sd": 0.1,
  "stable_factor": 0.82,
  "annual_factor": 0.38,
  "original_stable_item": 0.2,
  "original_annual_item": 0.48,
  "location": 0.35,
  "population_offset_sd": 0.16,
  "organization_offset_sd": 0.12,
  "team_offset_sd": 0.28,
  "annual_trend_mean": 0.015,
  "annual_trend_sd": 0.035,
  "annual_mean_sd": 0.1,
  "cutpoints": [
    -1.35,
    -0.45,
    0.35,
    1.2
  ]
}
```

Derived μ=0.8448012464352602; original secondary variance budget=0.0421598926398587; scale a=0.6725149363389464; χ=0.1479289940828403; factor normalization denominator=0.9037698822156002. Quadrature orders 40/80 agree within 1e−13. K=6 is the sole generated configuration. No K=4/K=12 candidate was generated.

Independent NumPy SeedSequence purpose codes: measurement 100, team parameters 200, stable employee factors 300, annual employee factors 400, stable item residuals 500, annual item residuals 600, annual mean effects 700; team ordinal is an additional coordinate. Canonical ordering is team ID, year, respondent ID, with Q00–Q12 fixed. The `default_rng` implementation and library versions are recorded in the manifests and `validation/SOFTWARE.json`. No process-randomized string hashes are used.

The generator reads old survey CSVs with identifier-only `usecols`; previous answers/frequencies/ranks and benchmark data are not inputs. Metadata CSVs are copied byte for byte. All 65,000 responses are newly sampled, though some necessarily coincide numerically with old five-category scores by chance. No condition requires cells to differ from old values.

## 3. Mandatory validation and tests

| Mandatory check | Result | Evidence |
| --- | --- | --- |
| Exact roster/counts | PASS | 1 organization; 11 original teams; 1,000 employees; five waves; 5,000 unique rows; 65,000 responses. |
| Schemas / keys | PASS | Four canonical CSVs; original metadata bytes, IDs, team assignments and column order preserved. |
| Integer 1–5 scores | PASS | All response cells integer and within 1–5. |
| All five categories | PASS | Every question has all categories across the full candidate. |
| Missing / duplicates | PASS | No missing fields or duplicate employee/year rows; one answer per Q00–Q12 column. |
| Same-seed reproduction | PASS | All four CSV byte strings and realized parameters reproduce; every saved latent array matches exactly. |
| Old-value independence | PASS | All-old-answers-1 versus all-5 temporary inputs produce identical new responses; answer columns rejected at generator boundary. |
| Positive residuals | PASS | Minimum realized residual variance .06474601079497083; no repairs. |
| Positive-definite covariance | PASS | 11 fixed team covariance matrices, valid in all 55 contexts; minimum eigenvalue .07557609398282396. |
| Factor normalization | PASS | Exact (.82 U+.38 V)/sqrt(.82²+.38²), unit theoretical variance; saved arrays reconstruct to 1e−14. |
| Longitudinal/residual equations | PASS | Stable identities reused; annual innovations fresh; exact residual mixture and every latent score reconstructed; MC behavior reported separately. |
| No benchmark in generation | PASS | Generator accepts only roster/metadata and approved fixed configuration; benchmark first loaded downstream after CSV freeze. |

**69 focused/new and existing regression tests passed in 11.93 seconds.** This includes nine new tests (the threshold test is parameterized three ways), core statistical formulas, contracts, approved display/progress behavior and presentation. The two preflight tests were also run before the first response draw; they are included in the 69 count, not added again. No old synthetic-candidate test suite was used to generate other candidates.

The focused candidate tests independently compare all 55×3 analyses against SciPy Welch, independent Fisher calculations and exhaustive same-direction/all-edge pair/trio enumeration. All 660 comparison inventories pass independent display/progress invariants, and 495 old-context scenario counts match the existing reassessment.

A comparison-script issue was found and fixed: default pandas parsing of prior 17-digit CSV threshold strings changed .70/.725 by an ulp, breaking an exact join. Reading the existing CSV using `float_precision='round_trip'` restored the original threshold values. No p-value, production rule, candidate response or generator parameter changed; only analysis was rerun against the same frozen candidate. No structural validation failed.

Validation is local/data-based, not mocked AI evidence. No browser, live AI or hosted validation is claimed; no application behavior was changed.

## 4. Complete correlation distributions

Each dataset contributes **4,290 unordered pairs**: 78 Q00–Q12 pairs in 55 team/year contexts. Each coefficient has equal weight, not employee-size weighting. SD below is descriptive population SD across coefficients. Strict .40<r<.85 and inclusive endpoints give the same observed shares; no coefficient equals an endpoint.

| dataset | n | minimum | q05 | q25 | median | q75 | q95 | maximum | mean | std_population | negative_count | percent_040_to_085 | percent_070_to_080 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 4290 | 0.0028 | 0.5204 | 0.6216 | 0.6726 | 0.7161 | 0.7736 | 0.8761 | 0.6612 | 0.0844 | 0 | 98.7179 | 32.2611 |
| V2 | 4290 | 0.0585 | 0.3600 | 0.5077 | 0.5991 | 0.6835 | 0.7941 | 0.9059 | 0.5902 | 0.1311 | 0 | 90.5361 | 16.2238 |
| V3 | 4290 | -0.0826 | 0.2657 | 0.4106 | 0.5078 | 0.6002 | 0.7235 | 0.8809 | 0.5025 | 0.1389 | 3 | 77.4359 | 6.4103 |
| Minimal | 4290 | 0.3406 | 0.5290 | 0.6302 | 0.6985 | 0.7652 | 0.8337 | 0.9156 | 0.6932 | 0.0948 | 0 | 97.2494 | 34.8019 |

Full bins (counts and percentages, denominator 4,290 each):

| Interval | Original | V2 | V3 | Minimal |
| --- | --- | --- | --- | --- |
| r < 0.40 | 49 (1.14%) | 370 (8.62%) | 965 (22.49%) | 11 (0.26%) |
| 0.40 <= r < 0.50 | 113 (2.63%) | 635 (14.80%) | 1081 (25.20%) | 110 (2.56%) |
| 0.50 <= r < 0.60 | 645 (15.03%) | 1153 (26.88%) | 1169 (27.25%) | 604 (14.08%) |
| 0.60 <= r < 0.70 | 2027 (47.25%) | 1250 (29.14%) | 761 (17.74%) | 1452 (33.85%) |
| 0.70 <= r < 0.75 | 1011 (23.57%) | 435 (10.14%) | 184 (4.29%) | 802 (18.69%) |
| 0.75 <= r < 0.80 | 373 (8.69%) | 261 (6.08%) | 91 (2.12%) | 691 (16.11%) |
| 0.80 <= r <= 0.85 | 66 (1.54%) | 150 (3.50%) | 36 (0.84%) | 513 (11.96%) |
| r > 0.85 | 6 (0.14%) | 36 (0.84%) | 3 (0.07%) | 107 (2.49%) |

Minimal has **11 coefficients below .40, 107 above .85, and no negative coefficients**. Nothing was clipped or resampled to obtain these numbers. Its range is .340630–.915630; the approximate interval was not imposed on every pair. SD .094770 is about 12.34% above Original .084360, but below V2 .131059. Its .70–.80 share is **34.80%**, slightly higher than Original's complete-distribution 32.26%; wider SD does not mean lower concentration in every individual bin.

### Annual organization-pooled correlations

The following are 78 pooled individual-response correlations per year, 390 per dataset across annual scopes, **not** official pooled-organization detections or averages of team correlations:

| dataset | n | minimum | q05 | q25 | median | q75 | q95 | maximum | mean | std_population | negative_count | percent_040_to_085 | percent_070_to_080 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Minimal | 78 | 0.3617 | 0.5110 | 0.5824 | 0.6228 | 0.7000 | 0.7480 | 0.8017 | 0.6333 | 0.0809 | 0 | 98.7179 | 24.3590 |
| Minimal | 78 | 0.4246 | 0.5264 | 0.5863 | 0.6392 | 0.7046 | 0.7855 | 0.8160 | 0.6464 | 0.0812 | 0 | 100.0000 | 23.0769 |
| Minimal | 78 | 0.4548 | 0.5482 | 0.6134 | 0.6419 | 0.7137 | 0.7617 | 0.8078 | 0.6588 | 0.0701 | 0 | 100.0000 | 29.4872 |
| Minimal | 78 | 0.4533 | 0.5100 | 0.6071 | 0.6406 | 0.7034 | 0.7405 | 0.8166 | 0.6421 | 0.0735 | 0 | 100.0000 | 25.6410 |
| Minimal | 78 | 0.4001 | 0.5172 | 0.6099 | 0.6436 | 0.6945 | 0.7519 | 0.7750 | 0.6449 | 0.0735 | 0 | 100.0000 | 24.3590 |
| Original | 78 | 0.5175 | 0.5418 | 0.5810 | 0.6121 | 0.6412 | 0.6743 | 0.6809 | 0.6106 | 0.0402 | 0 | 100.0000 | 0.0000 |
| Original | 78 | 0.4923 | 0.5525 | 0.5983 | 0.6263 | 0.6540 | 0.6675 | 0.6910 | 0.6215 | 0.0390 | 0 | 100.0000 | 0.0000 |
| Original | 78 | 0.5142 | 0.5492 | 0.5987 | 0.6243 | 0.6489 | 0.6735 | 0.6904 | 0.6217 | 0.0375 | 0 | 100.0000 | 0.0000 |
| Original | 78 | 0.4899 | 0.5439 | 0.5920 | 0.6309 | 0.6546 | 0.6765 | 0.6970 | 0.6207 | 0.0449 | 0 | 100.0000 | 0.0000 |
| Original | 78 | 0.4890 | 0.5417 | 0.5942 | 0.6262 | 0.6549 | 0.6755 | 0.6969 | 0.6198 | 0.0438 | 0 | 100.0000 | 0.0000 |
| V2 | 78 | 0.3727 | 0.4214 | 0.4831 | 0.5475 | 0.5837 | 0.6617 | 0.7251 | 0.5397 | 0.0764 | 0 | 98.7179 | 3.8462 |
| V2 | 78 | 0.4062 | 0.4536 | 0.5109 | 0.5652 | 0.6093 | 0.6585 | 0.7424 | 0.5616 | 0.0678 | 0 | 100.0000 | 2.5641 |
| V2 | 78 | 0.3845 | 0.4530 | 0.5012 | 0.5628 | 0.5954 | 0.6444 | 0.6981 | 0.5528 | 0.0637 | 0 | 98.7179 | 0.0000 |
| V2 | 78 | 0.3508 | 0.4229 | 0.4835 | 0.5445 | 0.5853 | 0.6377 | 0.7075 | 0.5369 | 0.0696 | 0 | 97.4359 | 1.2821 |
| V2 | 78 | 0.3548 | 0.4226 | 0.4995 | 0.5516 | 0.5939 | 0.6505 | 0.7083 | 0.5441 | 0.0722 | 0 | 98.7179 | 1.2821 |
| V3 | 78 | 0.2952 | 0.3701 | 0.4588 | 0.5230 | 0.5954 | 0.7083 | 0.7463 | 0.5232 | 0.0985 | 0 | 87.1795 | 6.4103 |
| V3 | 78 | 0.2693 | 0.3606 | 0.4605 | 0.5177 | 0.5897 | 0.6869 | 0.7259 | 0.5216 | 0.0946 | 0 | 89.7436 | 2.5641 |
| V3 | 78 | 0.2509 | 0.3404 | 0.4600 | 0.5193 | 0.5898 | 0.6953 | 0.7549 | 0.5230 | 0.0992 | 0 | 89.7436 | 3.8462 |
| V3 | 78 | 0.2493 | 0.3667 | 0.4601 | 0.5263 | 0.5938 | 0.6874 | 0.7329 | 0.5265 | 0.0962 | 0 | 91.0256 | 5.1282 |
| V3 | 78 | 0.3048 | 0.3539 | 0.4555 | 0.5118 | 0.5889 | 0.6881 | 0.7672 | 0.5204 | 0.0994 | 0 | 88.4615 | 5.1282 |

Minimal's annual pooled SD is .0701–.0812 and pooled means .6333–.6588, with all but one of the 390 coefficients in .40–.85. The one lower value is .361675 in 2022. Its annual pooled maximum does not have to reach .85. Separate all-wave diagnostics are included but repeat the same employees; they are not 5,000 independent employees.

All 55 individual-context distributions, quantiles and coefficient records for every dataset are in the CSVs and complete appendix. Team/year differences are not hidden by aggregate averages.

### Expected latent versus this realized draw

The approved prior's expected latent pair mean remains **.71368914598** by construction. The 13 realized global primary loadings have mean **0.878217745**, above μ_ref .844801, and SD **0.060440626**, below their prior SD .081606. Their implied global off-diagonal covariance/correlation mean is **0.770281493**, SD **0.075905229**. Average realized team latent mean is about .770150. Those are model covariances; the observed ordinal mean is .693190.

This distinction is important: one finite, relatively high-loading realization supports the feasibility of the experiment but does **not** prove that every draw will retain this observed mean or favorable interval share. The result was not selected after viewing it. Prior moments, realized latent moments and ordinal/sample moments are three different quantities. No recentering or rerolling forced a match.

## 5. Selected relationships versus all correlations

Official .75 displayed-edge statistics:

| dataset | scope | n | minimum | median | mean | maximum | std_population | percent_040_to_085 | percent_070_to_080 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | edge_appearances | 1076 | 0.0028 | 0.7424 | 0.7195 | 0.8761 | 0.1111 | 94.8885 | 79.0892 |
| Original | distinct_pair_context | 1074 | 0.0028 | 0.7424 | 0.7193 | 0.8761 | 0.1111 | 94.8790 | 79.0503 |
| V2 | edge_appearances | 1282 | 0.0585 | 0.7120 | 0.5942 | 0.9059 | 0.2088 | 69.6568 | 36.6615 |
| V2 | distinct_pair_context | 1254 | 0.0585 | 0.7076 | 0.5891 | 0.9059 | 0.2082 | 69.6970 | 36.8421 |
| V3 | edge_appearances | 1583 | -0.0826 | 0.3805 | 0.4064 | 0.8809 | 0.1633 | 40.5559 | 10.1706 |
| V3 | distinct_pair_context | 1583 | -0.0826 | 0.3805 | 0.4064 | 0.8809 | 0.1633 | 40.5559 | 10.1706 |
| Minimal | edge_appearances | 1856 | 0.3406 | 0.7834 | 0.7786 | 0.9156 | 0.0627 | 92.8879 | 58.4591 |
| Minimal | distinct_pair_context | 1731 | 0.3406 | 0.7805 | 0.7763 | 0.9156 | 0.0638 | 93.1831 | 59.9076 |

A distinct pair/context is counted once in the corresponding scope; edge appearances can repeat across overlapping trios. Minimal reduces distinct selected .70–.80 concentration from Original's 79.05% to **59.91%** and retains **93.18%** of selected edges in .40–.85, versus V2's 69.70%. However, selected-edge SD **.0638 is lower than Original .1111 and V2 .2082**. Its selected findings are shifted toward strong positive associations, not uniformly spread across the whole requested interval. Thus selected magnitude diversity is a mixed result, even though more detection types/examples are available.

## 6. Detection counts and threshold sensitivity

**Official policy remains strict r>.75, alpha=.05.** .70/.725 are private downstream counterfactuals only. Welch, Fisher, score direction, every trio edge, pair suppression, Connected precedence, identities and progress rules are unchanged.

All four datasets at all three thresholds, after current display deduplication:

| dataset | Connected r > | Score | Unique | Strength | Weakness | 2-node | 3-node | Retained | Progress |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Minimal | 0.7000 | 412 | 1402 | 97 | 187 | 1484 | 202 | 2098 | 1716 |
| Minimal | 0.7250 | 412 | 1434 | 79 | 158 | 1528 | 143 | 2083 | 1708 |
| Minimal | 0.7500 | 412 | 1483 | 66 | 111 | 1562 | 98 | 2072 | 1701 |
| Original | 0.7000 | 382 | 938 | 64 | 88 | 1027 | 63 | 1472 | 1131 |
| Original | 0.7250 | 382 | 977 | 39 | 48 | 1046 | 18 | 1446 | 1118 |
| Original | 0.7500 | 382 | 1016 | 27 | 23 | 1061 | 5 | 1448 | 1126 |
| V2 | 0.7000 | 382 | 1118 | 58 | 71 | 1192 | 55 | 1629 | 1265 |
| V2 | 0.7250 | 382 | 1138 | 44 | 46 | 1191 | 37 | 1610 | 1250 |
| V2 | 0.7500 | 382 | 1166 | 28 | 40 | 1210 | 24 | 1616 | 1256 |
| V3 | 0.7000 | 452 | 1517 | 6 | 79 | 1593 | 9 | 2054 | 1611 |
| V3 | 0.7250 | 452 | 1526 | 2 | 60 | 1585 | 3 | 2040 | 1597 |
| V3 | 0.7500 | 452 | 1540 | 1 | 40 | 1580 | 1 | 2033 | 1593 |

Type and size counts overlap. Total retained = Score+Unique+Strength+Weakness = Score+2-node+3-node. Do not add both type and size classifications. Every qualifying finding remains in `qualifying_findings.jsonl`, including suppressed ones.

### Minimal raw versus displayed pairs/trios

| threshold_exclusive | raw_connected_strength_pairs | raw_connected_strength_trios | displayed_connected_strength_pairs | displayed_connected_strength_trios | raw_connected_weakness_pairs | raw_connected_weakness_trios | displayed_connected_weakness_pairs | displayed_connected_weakness_trios |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.7000 | 126 | 61 | 36 | 61 | 255 | 141 | 46 | 141 |
| 0.7250 | 104 | 50 | 29 | 50 | 210 | 93 | 65 | 93 |
| 0.7500 | 88 | 37 | 29 | 37 | 160 | 61 | 50 | 61 |

Minimal's raw Score count is **412** and raw Unique count **1,731** at every threshold. At .75, **248 Unique pairs are suppressed** for Connected precedence, leaving 1,483. Strength raw pairs/trios are 88/37, displayed 29/37; Weakness raw pairs/trios are 160/61, displayed 50/61. Hidden Connected pairs are represented by same-type trios; they never reappear as Unique. Distinct overlapping trios remain independently displayed/progress-eligible.

There are **2,072 retained findings** at .75 but **1,701 progress items**. The difference is 371 covered Score Differences; 41 Scores remain independently progress-eligible. Each of the 1,660 displayed relationships owns its progress ID. Progress is an inventory denominator, not a claim of 1,701 independent managerial problems or actual manager completion. No existing addressed value was transferred to the candidate.

More Connected findings do not prevent Unique growth: Minimal's raw 1,731 Unique exceeds Original 1,072, V2 1,251 and V3 1,582. Greater suppression brings its displayed count below V3, but still above V2. No correction or practical Δr gate was introduced to reduce it.

## 7. Team/year concentration, coverage and redundancy

Official .75 context coverage (denominator 55):

| dataset | Connected_contexts | Strength_contexts | Weakness_contexts | Trio_contexts |
| --- | --- | --- | --- | --- |
| Minimal | 52 | 35 | 48 | 29 |
| Original | 32 | 17 | 16 | 3 |
| V2 | 29 | 21 | 17 | 9 |
| V3 | 25 | 1 | 24 | 1 |

Minimal's Connected findings occur in 52/55 contexts, trios in 29/55; Strength in 35 and Weakness in 48. All **11 teams** have at least one trio somewhere over five years, but not every team/year is guaranteed one.

Minimal team totals at .75:

| team | displayed_score_difference | displayed_unique_relationship | displayed_connected_strength | displayed_connected_weakness | two_node_detections | three_node_detections | retained_total | distinct_progress_items |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Administration | 36 | 144 | 2 | 6 | 150 | 2 | 188 | 157 |
| Clinical Operations | 44 | 160 | 32 | 5 | 168 | 29 | 241 | 197 |
| Diagnostic Imaging | 36 | 93 | 4 | 9 | 104 | 2 | 142 | 112 |
| Emergency Services | 39 | 146 | 0 | 12 | 157 | 1 | 197 | 159 |
| Facilities and Operations | 44 | 70 | 4 | 7 | 77 | 4 | 125 | 92 |
| Finance | 35 | 96 | 6 | 5 | 104 | 3 | 142 | 114 |
| Human Resources | 21 | 136 | 3 | 3 | 141 | 1 | 163 | 143 |
| Information Technology | 27 | 227 | 5 | 3 | 233 | 2 | 262 | 237 |
| Laboratory | 40 | 124 | 5 | 14 | 131 | 12 | 183 | 146 |
| Nursing | 55 | 172 | 5 | 38 | 177 | 38 | 270 | 216 |
| Pharmacy | 35 | 115 | 0 | 9 | 120 | 4 | 159 | 128 |

Minimal year totals at .75:

| year | displayed_score_difference | displayed_unique_relationship | displayed_connected_strength | displayed_connected_weakness | two_node_detections | three_node_detections | distinct_progress_items |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | 85 | 267 | 8 | 26 | 282 | 19 | 313 |
| 2023 | 84 | 274 | 12 | 24 | 290 | 20 | 318 |
| 2024 | 78 | 294 | 13 | 23 | 311 | 19 | 339 |
| 2025 | 83 | 305 | 17 | 16 | 316 | 22 | 345 |
| 2026 | 82 | 343 | 16 | 22 | 363 | 18 | 386 |

Trio concentration, official .75:

| dataset | threshold_exclusive | displayed_trios | teams_with_trios | top_team | top_team_trios | top_team_percent | top_two_teams_percent | trio_share_hhi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Minimal | 0.7500 | 98 | 11 | Nursing | 38 | 38.7755 | 68.3673 | 0.2586 |
| Original | 0.7500 | 5 | 3 | Emergency Services | 3 | 60.0000 | 80.0000 | 0.4400 |
| V2 | 0.7500 | 24 | 3 | Finance | 15 | 62.5000 | 87.5000 | 0.4688 |
| V3 | 0.7500 | 1 | 1 | Pharmacy | 1 | 100.0000 | 100.0000 | 1.0000 |

Nursing has **38/98 trios (38.78%)**, Clinical Operations **29/98 (29.59%)**; together **68.37%**. This is less concentrated than V2's top-two 87.5%, but many trios remain combinations of closely related edges. Nursing 2022 Weakness has a complete five-question set **Q00/Q02/Q07/Q11/Q12**, producing all ten three-node combinations. Clinical Operations 2025 Strength has **Q00/Q03/Q04/Q11/Q12**, also ten combinations. Those sets were found downstream, not supplied to generation. They must not be interpreted as ten independent organizational causes.

The `trio_overlap.csv` appendix records shared-one/shared-two-question trio pairs and complete groups. The UI would still show individual two-/three-question findings under current rules, not a new five-node detection. No navigation or progress grouping was altered to handle the larger inventory.

## 8. Ordinal-response and longitudinal diagnostics

Comparative response and temporal summaries:

| dataset | item_mean_min | item_mean_max | team_composite_min | team_composite_max | max_single_category_percent | floor_percent | ceiling_percent | max_adjacent_team_composite_change | adjacent_composite_r | same_item_response_percent | change_ge_3_percent | identical_all5_employee_surveys |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 2.2318 | 4.2706 | 3.2308 | 3.6938 | 56.4706 | 6.6338 | 23.8738 | 0.2431 | 0.7881 | 42.2212 | 1.3115 | 2 |
| V2 | 2.2318 | 4.2706 | 3.2308 | 3.6938 | 56.4706 | 6.6338 | 23.8738 | 0.2431 | 0.6617 | 37.3808 | 3.1769 | 0 |
| V3 | 2.3333 | 4.3692 | 2.6889 | 3.7897 | 60.0000 | 6.3815 | 17.0846 | 0.2514 | 0.7608 | 39.5154 | 2.0635 | 0 |
| Minimal | 2.1462 | 4.4960 | 3.1737 | 3.6967 | 65.6000 | 5.4323 | 21.5000 | 0.1803 | 0.7988 | 45.1404 | 0.6827 | 2 |

Minimal category counts across 65,000 cells: **1: 3,531; 2: 10,683; 3: 17,684; 4: 19,127; 5: 13,975**. Floor 5.43%, ceiling 21.50%. The maximum single-category share in any team/item/year is **65.6%**, higher than V2's 56.47%; it needs substantive review but is neither a structural failure nor a reason to reroll. Item means range **2.1462–4.4960**, item SDs .7376–1.3163; no item is constant.

Organization engagement (Q01–Q12 only), all datasets:

| dataset | year | q01_q12_mean | engaged | not_engaged | actively_disengaged |
| --- | --- | --- | --- | --- | --- |
| Original | 2022 | 3.4038 | 314 | 372 | 314 |
| Original | 2023 | 3.4167 | 337 | 331 | 332 |
| Original | 2024 | 3.4327 | 345 | 325 | 330 |
| Original | 2025 | 3.4515 | 342 | 351 | 307 |
| Original | 2026 | 3.4686 | 358 | 351 | 291 |
| V2 | 2022 | 3.4038 | 314 | 374 | 312 |
| V2 | 2023 | 3.4167 | 327 | 364 | 309 |
| V2 | 2024 | 3.4327 | 324 | 375 | 301 |
| V2 | 2025 | 3.4515 | 326 | 371 | 303 |
| V2 | 2026 | 3.4686 | 328 | 386 | 286 |
| V3 | 2022 | 3.2414 | 220 | 399 | 381 |
| V3 | 2023 | 3.2475 | 227 | 390 | 383 |
| V3 | 2024 | 3.2814 | 241 | 382 | 377 |
| V3 | 2025 | 3.3146 | 243 | 417 | 340 |
| V3 | 2026 | 3.3218 | 250 | 432 | 318 |
| Minimal | 2022 | 3.4396 | 312 | 386 | 302 |
| Minimal | 2023 | 3.4317 | 313 | 386 | 301 |
| Minimal | 2024 | 3.4501 | 321 | 377 | 302 |
| Minimal | 2025 | 3.4910 | 357 | 358 | 285 |
| Minimal | 2026 | 3.4817 | 335 | 378 | 287 |

Minimal organization means are 3.4396,3.4317,3.4501,3.4910,3.4817. Annual changes can be negative despite a positive expected drift. The largest team-level adjacent composite change is **.1803**. Two employees have identical entire surveys across all five waves (2/1,000), versus Original two, V2 zero and V3 zero. This is a stochastic high-persistence outcome, not copied old answers.

Same-item adjacent response agreement averages **45.14%**, above Original 42.22% and V2 37.38%; changes of three or more categories average **.683%**, below Original 1.312%. Adjacent composite persistence averages **.79885**, compared with Original .78811, V2 .66173 and V3 .76080. There is a trade-off toward somewhat more stability, not a guarantee of superior realism.

### Exact process formulas and observed latent behavior

Saved factor/residual arrays and every latent score reconstruct exactly to tolerance 1e−14. Factor theoretical cross-year correlation is .823213, residual correlation .147929, without lag decay. Measured latent factor correlations across all wave pairs/components range **.8094–.8359**, mean .8216; item-residual correlations range **.0669–.2104**, mean .1475. These are finite-sample diagnostics across 1,000 repeated employees, not independent replications or thresholds used to accept a preferred draw.

Factor component sample means range −.0353–.0386 and variances .9260–1.0147. Residual component means range −.0707–.0800 and variances .8748–1.1522 across 65 component/year combinations. Finite samples need not have exactly unit variance; the construction has unit population variance. Exact algebra, sampling summaries and empirical healthcare realism are distinct claims.

No obvious invalid/degenerate marginals or extreme composite jumps were found in these diagnostics. **Empirical realism is still unverified**: the source priors, no-turnover roster and Gaussian-threshold mechanism are simulation assumptions, and some individual items are quite high/low.

## 9. Explicit answers to the stakeholder questions

| Question | Evidence-based answer |
| --- | --- |
| 1. Broader observed correlations than Original? | Yes, modestly within teams: SD .09477 versus .08436. Annual pooled SD .0701–.0812 versus Original roughly .0375–.0449. This does not mean every individual team's distribution widened. |
| 2. More share in .40–.85 than V2? | Yes: 97.25% versus 90.54% of all team/year pairs; 93.18% versus 69.70% of distinct selected edges. Still below Original's 98.72% complete share. |
| 3. Avoid V3's mean reduction? | Yes in this fixed draw: observed mean .69319, compared with Original .66118 and V3 .50254. The realized latent anchors are higher than their prior mean, so this is not an exact observed-mean guarantee. |
| 4. Improve displayed relationship diversity? | Mixed: more Connected types/trios and less .70–.80 concentration than Original, but narrower selected-edge SD and many strong overlapping patterns. Not more variety by every metric. |
| 5. Official detection categories? | 412 displayed Score, 1,483 Unique, 66 Strength, 111 Weakness; raw/suppressed inventory preserved. |
| 6. Two-/three-node counts by threshold? | >.70: 1,484/202; >.725: 1,528/143; official >.75: 1,562/98. Type counts overlap these sizes. |
| 7. Concentration? | Trios occur across all 11 teams, but Nursing+Clinical Operations account for 68.37%. Several complete four-/five-question groups create overlapping triples. |
| 8. Undesirable scores/time behavior? | No structural defect found; some higher category concentration and greater persistence than V2 merit review. No empirical calibration or real-world validity is claimed. |
| 9. Meaningful advantage over retaining V2? | Yes for fresh synthesis, interval retention and availability of Connected examples across teams. Not a demonstrated overall product advantage: V2 has wider full coefficient dispersion and 445 fewer progress items. |
| 10. Unresolved limitations? | Finite 13-item realization, uncalibrated priors, ordinal/clustering/Fisher assumptions, pooled benchmark contrast, shared/overlapping findings and manager workload remain unresolved. |

## 10. Statistical and managerial interpretation

The benchmark remains exactly the same pooled same-year population; it is never an input to synthesis. Team/benchmark Fisher differences can be substantial even when both correlations are high. No minimum practical correlation difference or correction was added, as Goal Prompt v2 requires. Many shared-factor contrasts can qualify separately; 98 trios or 1,483 Unique pairs do not establish that many distinct actionable causes.

The candidate's favorable complete-distribution interval share is evidence about this experiment, not a reason to optimize the seed or declare superiority. Its higher raw Unique count and 1,701 progress items may increase cognitive burden. The current prototype's statistical inventory and manager prioritization needs remain separate decisions. Any priority/grouping/methodology change needs approval and is not implemented here.

**The appropriate next step is stakeholder review of the preserved comparison, not another generation cycle or activation.** V2 remains an available lower-inventory option. There is no statistically mandated winner without agreed manager-experience criteria or external calibration.

## 11. Protection, files and reproducibility

Before implementation, **242 protected files** were fingerprinted in the candidate's `PROTECTED_BEFORE.json`. They include production source/configuration, active/benchmark/prior candidates, original notebooks, existing documentation/analysis and SQLite files. Protection checks passed before generation, before and after analysis. Final evidence is recorded in `validation/FINAL_VERIFICATION.json`; existing SQLite bytes and historical records must remain unchanged.

Created code: `data_generation/minimal_model.py`, `scripts/analyze_minimal_candidate.py`, `tests/test_minimal_candidate.py`. All new data/parameters/manifests/analysis/validation artifacts are under the isolated candidate directory. This is the sole new comparison document. Existing specifications and reports are preserved, including the abandoned four-factor proposal.

- [Candidate survey CSV](../data_generation/willowmere/candidates/minimal_correlation_diversity/outputs/synthetic_engagement.csv)
- [Exact model/configuration manifest](../data_generation/willowmere/candidates/minimal_correlation_diversity/METHODOLOGY.json)
- [Realized parameters](../data_generation/willowmere/candidates/minimal_correlation_diversity/REALIZED_MODEL.json)
- [Validation report](../data_generation/willowmere/candidates/minimal_correlation_diversity/validation/VALIDATION_REPORT.md)
- [Complete analysis appendix](../data_generation/willowmere/candidates/minimal_correlation_diversity/analysis/RESULTS.md)
- [All 660 context/scenario counts](../data_generation/willowmere/candidates/minimal_correlation_diversity/analysis/team_year_counts.csv)
- [All correlation distributions and quantiles](../data_generation/willowmere/candidates/minimal_correlation_diversity/analysis/correlation_distributions.csv)
- [All raw qualifying findings and suppression evidence](../data_generation/willowmere/candidates/minimal_correlation_diversity/analysis/qualifying_findings.jsonl)
- [Final protected-file verification](../data_generation/willowmere/candidates/minimal_correlation_diversity/validation/FINAL_VERIFICATION.json)

Safe non-generating verification:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B scripts/analyze_minimal_candidate.py --verify
```

The generator's `export` refuses existing outputs/manifests. The analysis script refuses existing analysis outputs; it never regenerates the candidate. The focused tests reconstruct the same seed/configuration in memory and compare byte strings/arrays; input-variant fixtures and temporary test databases live inside the candidate's validation scratch directory. Do not use a new seed or output destination to select another candidate.

## 12. Stop condition

**Stopped after the single primary candidate, comparison and validation.** Active paths, Original/V2/V3/benchmark, statistical methodology, frontend/backend, IDs, SQLite history, notes/progress, GWU/RAG, GitHub and Render remain unchanged. No API call, activation, migration, commit, push or deployment occurred. Wait for explicit approval before any further action.
