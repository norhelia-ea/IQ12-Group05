# V4 model specification — hierarchical, longitudinal, multidimensional ordinal responses

**Status: Phase A proposal, awaiting review. No V4 generator, response values, candidate directory or migration has been created.**

This document specifies a candidate experiment, not a replacement dataset or a validated psychometric instrument. The only authorized repository addition in this phase is this document. Phase B requires explicit approval.

## 1. Executive summary

Propose four correlated engagement dimensions, persistent employee profiles, modest hierarchical team differences, stationary individual fluctuations, organization/team changes with occasional signed shocks and partial recovery, and fresh ordinal-probit responses. Q00 has a separate satisfaction process and residual. None of the existing response values, benchmark statistics or detector outputs enters generation.

The model is more explicit than V3 about what persists, what changes and why questions covary. Shared item measurement parameters remain stable across teams/years; team differences arise mainly through factor means, scales, correlation perturbations and temporal processes. This reduces arbitrary measurement drift while retaining heterogeneity.

**This is a defensible simulation hypothesis, not established superiority.** Four distinguishable dimensions can produce many weaker between-dimension correlations than the unchanged pooled benchmark. V4 could therefore generate **more** Unique Relationships and few Connected trios. No finding count is a success criterion. The model must be reviewed and eventually evaluated for coherent distributions, temporal behavior and interpretable heterogeneity independently of detections.

### A necessary source clarification

Goal Prompt v2 §3, §5.3 and the hierarchy entry in §10 explicitly prohibit automatic hierarchy-to-factor mapping. The new V4 request §5.2 explicitly asks to evaluate factors aligned to Basic Needs, Individual Contribution, Teamwork and Growth. This proposal makes that change visible: **approve the four-factor mapping as a V4-specific generation assumption before Phase B**. It is not an already-approved, empirically established requirement. The new request supports proposing the exception; it does not authorize generating responses yet. Existing documents, data and production rules are not rewritten.

“Preserve existing display counts” in the new request §3.6 is interpreted as preserving the display/counting algorithms and every existing dataset's results. It cannot require identical V4 numbers while also requiring new responses and no detection targets. V4's actual counts must be recomputed and reported without constraints on their values.

## 2. Evidence reviewed and statistical audit findings

### Sources and exact locations

| Source | Relevant sections/functions | Finding used in this proposal |
| --- | --- | --- |
| `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx` | Entire document reviewed; especially §§3, 4.1–4.9, 5.1–5.4, 7–10 | Fixed roster/schema, Q00 treatment, independent benchmark, fixed .05, strict .75, no multiplicity or practical-difference gate; generation and detection separation |
| New V4 request, supplied attachment `be5e27d1-2610-4b7b-8d7f-cac13e5291b4/Pasted text.txt` | §§3, 5–11 | Proposed conceptual dimensions, hierarchical longitudinal design, unchanged detector, Phase A-only boundary |
| `Goal Prompting/DNSC Practicum Willowmere Health Data Generation.docx` | §§4–8, Q00/hierarchy, response generation, variability, reproducibility | Stable employees, exact schema, documented latent assumptions, all categories and separate generation notebook |
| `Goal Prompting/DNSC Practicum Benchmark Data Generation.docx` | Dataset/schema, response-generation and independence requirements | Reference remains unchanged and independent; no fitting V4 to benchmark outcomes |
| `docs/STATISTICAL_DETECTION_AUDIT.md` | §§3–8, especially §3.3 and §§4, 6–7 | Pair volume, practical differences, distinct tracking versus managerial issues, pooling/dependence |
| `data_generation/generator.py` | `generate`, `validate`; employee factors/loadings at lines 42–54 | Original team-specific measurement, persistent traits, ordinal thresholds; canonical structural validator |
| `data_generation/varied_correlations.py` | `SynthesisConfig`, `generate_candidate`, `export_candidate` | V2 reassigns existing category counts; does not generate fresh marginal distributions |
| `data_generation/willowmere/candidates/varied_correlations_v2/METHODOLOGY.json` | `config`, `method`, independence and hierarchy flags | Actual V2 uses shared item loadings, seed 20261106, marginal-preserving copula |
| `data_generation/ordinal_v3.py` | `OrdinalV3Config`, `load_structure`, `generate`, `export` | Fresh three-factor simulation, per-year loading perturbations, fixed thresholds, roster-only input pattern |
| `docs/SYNTHETIC_DATA_VARIATION_CANDIDATE.md` | §§1–5 and validation/history discussion | V2 comparison, broadened covariance, retained trio concentration and limitations |
| `docs/SYNTHETIC_DATA_VARIATION_V3.md` | §§3–10 and 11–14 | V3 parameters, covariance/distribution/persistence results, activation/history risks |
| `backend/iq12/analytics.py` | `welch_from_summary` :16; `fisher` :30; `connected_qualifies` :42; `candidates` :60; `map_issues` :125; `analyze` :166 | Production evidence, qualification and presentation remain separate and unchanged |
| `backend/iq12/data.py` | `DataRepository.__init__`, `benchmark_year`, `analysis`, `score_summary` | Active paths are fixed to original outputs; cache lifecycle; Q01–Q12 composite and same-year pooled reference |
| `backend/iq12/contracts.py` | `DetectionIdentity`, `V2QualificationPolicy`, `DetectionPresentationContract` | IDs have no dataset version; immutable .05/.75 policy; independent displayed relationship completion |
| Existing CSV metadata/roster and `analysis/statistical_detection_audit/` | Exact four-file schema, all-pair and context summaries | Baseline evidence only, not parameter-estimation inputs |

### Verified prior results, not simulation targets

All numbers below are displayed/retained at the official strict r > .75, aggregated over 55 separate team/year contexts.

| Metric | Original | V2 | V3 |
| --- | ---: | ---: | ---: |
| Score Difference | 382 | 382 | 452 |
| Unique Relationship | 1,016 | 1,166 | 1,540 |
| Connected Strength | 27 | 28 | 1 |
| Connected Weakness | 23 | 40 | 40 |
| Two-node relationships | 1,061 | 1,210 | 1,580 |
| Three-node relationships | 5 | 24 | 1 |
| Total retained findings | 1,448 | 1,616 | 2,033 |
| Distinct progress items | 1,126 | 1,256 | 1,593 |

Type and relationship-size rows overlap; do not add them together. Fewer Connected findings do not establish worse statistical realism.

Original Nursing 2026 has 41 displayed Unique pairs, 12 displayed Score Differences, no Connected findings and 41 progress items. All 41 team correlations are stronger than the pooled benchmark; |Δr| is .078821–.165449, median .108488. Eighteen differences are below .10. Diagnostic BH on the full 78-test family retains 28, Holm retains 10. These are sensitivity results, not changes to official qualification: v2 §4.6 expressly says no additional correction.

Only three Nursing edges exceed .75. Q00/Q08 has opposite score directions; Q00/Q10 also has opposite directions and nonsignificant Q10; Q04/Q10 has both below benchmark but Q10's Welch p=.608120. No display defect explains the absence of Connected patterns. A new generator cannot be assumed to fix the number of individually tracked pairs or the interpretation of progress.

## 3. Limitations of Original, V2 and V3

| Model | Verified properties | Limitation motivating a different hypothesis |
| --- | --- | --- |
| Original | Two employee factors, one strongly shared positive factor, separately drawn team loadings; stable factors plus annual noise; fixed ordinal thresholds | Different measurement patterns within teams and heterogeneous pooled reference can yield many pairwise contrasts. Annual effects are relatively simple. No validated engagement measurement model is claimed. |
| V2 | Shared measurement loadings with team/year deviations; ranks reassign original item frequencies | Means, variances and question trajectories remain inherited rather than regenerated. Shared-factor structure still dominates many pairs. Finance accounts for 15 of 24 displayed trios; this is evidence of concentration, not a generation failure by itself. |
| V3 | All responses newly sampled; general plus two exchangeable contextual factors; persistent traits and AR annual components | Contextual factors lack named conceptual interpretation; annual loadings and item-location noise can mix measurement changes with substantive change. Question-specific shared variance can approach .94. No explicit common organization shock/recovery process. Means and covariance are coherent but not empirically calibrated. |

V3 already contains substantial team and longitudinal structure. It is not an independent-per-year or purely single-factor generator. Its broader correlations, three weak negative sample coefficients and sparse Strength/trios are reported honestly. Its general-factor share is not dominant for every question. V4 proposes clearer conceptual and temporal structure; it does not correct an established algebraic defect in V3.

## 4. Proposed model and notation

Indices: employee i remains in team t; year y∈{0,…,4} denotes 2022–2026; engagement dimension d∈{1,…,4}; item q∈{1,…,12}. All stochastic components below are independent unless their dependence is explicitly specified. Team/person draws are fixed and reused as described.

Conceptual mapping proposed for V4:

| Dimension | Items | Status |
| --- | --- | --- |
| Basic Needs | Q01–Q02 | Conceptual working model, not a validated factor structure |
| Individual Contribution | Q03–Q06 | Same |
| Teamwork | Q07–Q10 | Same |
| Growth | Q11–Q12 | Same |
| Overall Satisfaction | Q00 only | Separate process; outside engagement composite |

Use **correlated first-order dimensions**, without an additional general factor loading on every item. This avoids automatically stacking a large universal common factor on top of already-correlated dimensions. It does not eliminate general engagement covariance: R below explicitly allows it.

No named pair/trio, team name, benchmark statistic, p-value or detection ID controls parameters. The item-to-dimension map does structurally favor same-dimension association; that is the substantive assumption being proposed and must not be described as “no imposed structure.” Exact observed correlations and detections remain stochastic consequences.

## 5. Hierarchical team structure and coherent covariance

Define the population-center factor correlation matrix

```text
R0 = (1 − ρ) I4 + ρ 1₄1₄ᵀ,     ρ = .35.
```

Its diagonal is 1; eigenvalues are 2.05 and .65 (multiplicity three), so it is positive definite. These are latent factor correlations, not target Pearson values for ordinal questions. The equicorrelation center is deliberately parsimonious rather than fitted to a fictional dataset.

Let L0=chol(R0). Each team's unnormalized lower-triangular matrix At is drawn once:

```text
(At)jj = (L0)jj exp(e_tjj),      e_tjj ~ N(0, .06²)
(At)jk = (L0)jk + e_tjk,         e_tjk ~ N(0, .05²), j>k
Ct = At Atᵀ
Rt = diag(Ct)^(−1/2) Ct diag(Ct)^(−1/2)
```

Positive diagonal guarantees positive definiteness in exact arithmetic. Do not edit eigenvalues or clip final correlations. If numerical factorization fails, stop and diagnose the implementation rather than alter answers or redraw until it works. Cholesky perturbations are order-dependent; the fixed order above is a computational convention, not evidence that Basic Needs causes Growth. The small perturbation scale limits, but does not remove, this convention's influence.

Team factor SDs: `s_td=exp(z_td)`, with `z_t ~ N4(0, .08² R0)` and `Dt=diag(s_t)`. Then `Vt=Dt Rt Dt` is the within-team factor covariance. Typical marginal SDs are near 1; an approximate 95% marginal interval is .855–1.170, not a truncation or acceptance condition.

Team baseline factor means: `b_t ~ N4(0, .18² R0)`. Small stable team/item tendencies `c_tq~N(0,.06²)` permit item-specific offsets without defining new groups or changing measurement loadings. Teams receive the same hyperparameters, with no department-specific good/bad assignments. The single organization's baseline factor mean is fixed at zero for identification; item intercepts set the location of the ordinal scale. There is no claim to estimate between-organization variability from one Willowmere realization.

## 6. Persistent employees and longitudinal factors

For each employee, draw a stable four-vector `u_i~N4(0,I)` once. Initialize `v_i0~N4(0,I)` independently and evolve

```text
v_iy = φt v_i,y−1 + sqrt(1−φt²) ε_iy,     ε_iy~N4(0,I).
w_iy = sqrt(κt) u_i + sqrt(1−κt) v_iy.
F_ity = m_ty + Dt chol(Rt) w_iy.
```

The stationary initialization avoids an artificial low-variance 2022 wave. Generate every employee's complete five-year trajectory without resetting identity or changing team membership.

Hierarchical stability parameters are fixed per team:

```text
logit(κt) ~ N(logit(.65), .20²)
logit(φt) ~ N(logit(.55), .20²).
```

κ is the **variance share** of the stable employee factor, not an amplitude coefficient. At central values the same factor's conditional lag-h correlation is `.65+.35(.55)^h`; lag one is .8425 and lag four .682027. This is latent persistence, not an asserted observed Likert correlation. Item residuals and discretization add changes, and mean shifts can affect observed pooled persistence.

### Organization/team changes, gradual drift and shocks

Let organization state O0=0 and team temporal state Tt0=0. For subsequent years:

```text
g ~ N4(0, .015² R0),              drawn once
O_y = .80 O_y−1 + g + ξ_y + J_org,y,      ξ_y~N4(0,.04² R0)
k_t ~ N4(0,.01² R0),              drawn once per team
T_ty = .65 T_t,y−1 + k_t + ν_ty + J_team,ty,  ν_ty~N4(0,.05² Rt)
a_td = exp(h_td),                  h_td~N(0,.10²), fixed team exposures
m_ty = b_t + a_t ⊙ O_y + T_ty.
```

The organization trajectory is shared across teams, with modest team sensitivity; team states add local variation. Drifts have zero expected sign: improvement is not guaranteed. Changes enter latent dimensions, never overwrite ordinal answers. The common organization state is a mean shift within a given wave; by itself it does not create within-team covariance after centering.

For each of the four post-baseline years, independently draw an organization event indicator Bernoulli(.20); for each team/year draw Bernoulli(.05). When an event occurs:

```text
J_org,y  = A_y d_y,     A_y~N(0,.22²)
J_team,ty = B_ty d_ty,   B_ty~N(0,.15²)
d = z / ||z||,          z~N4(0,I), fresh for each event.
```

Otherwise J=0. A zero-norm draw is numerically invalid and must be diagnosed, not used to tune outputs. These are signed, multidimensional events with no assigned pair/trio or department. The event norm scales are .22/.15 latent units, not per-item score changes. Subsequent AR persistence gives partial recovery, reinforced or offset by later changes. No event is forced: probability of no organization event is `.8^4=.4096`; no realized organization shock is a valid outcome. Team events have 44 opportunities. Label all events as synthetic latent perturbations, not factual layoffs, policy changes or causal explanations.

## 7. Separate Q00 satisfaction process

Let `h=(1,1,1,1)ᵀ/2`. Define the standardized centered engagement projection

```text
G_ity = hᵀ(F_ity−m_ty) / sqrt(hᵀ Vt h).
```

Draw an independent scalar satisfaction identity `u_iS~N(0,1)` and stationary annual `v_iyS` with the same team's φt. Define `ζ_iy=sqrt(κt)u_iS+sqrt(1−κt)v_iyS`. It is independent of all four engagement drivers. Then

```text
b_tS ~ N(0,.15²), fixed once
μS_ty = b_tS + .35 hᵀm_ty / sqrt(hᵀ Vt h)
S_ity = μS_ty + .35 G_ity + sqrt(1−.35²) ζ_iy.
```

The conditional satisfaction variance is one; most of its variance comes from its own independent process. The .35 link is a modeling assumption, not an estimated association. At Vt=R0, Corr(S,Fd centered/SD) is about .251, before item noise/ordinal conversion. Satisfaction shares some changes in latent engagement but is not a deterministic function of it. Generate Q00 using its own intercept, loading .75 and independent item residual as below. It never reads Q01–Q12 response values and is never included in their composite.

## 8. Fresh ordinal-probit responses and measurement invariance

Draw shared item intercepts `αq=.30+δq`, `δq~N(0,.12²)` independently for all 13 items. Draw each engagement item's primary loading **once**, independently from Uniform(.65,.95). Hold it fixed across teams and years. No cross-loadings in the primary specification; this is a deliberately simple measurement model, not a claim that real engagement items have exactly zero cross-loadings.

For each employee/item draw stable `r_iq~N(0,1)` once. For every wave draw fresh `e_iyq~N(0,1)`:

```text
E_iyq = sqrt(.25) r_iq + sqrt(.75) e_iyq
Z_ityq = αq + c_tq + λq F_ity,d(q) + sqrt(1−λq²) E_iyq,    q=1,…,12
Z_ity0 = α0 + c_t0 + .75 S_ity + sqrt(1−.75²) E_iy0.
```

The residuals are independent across items and from dimension/satisfaction processes. Shared team/item offsets are constant across years. There are no per-year loading changes, annual item-specific intercept shocks or category reassignments. This lets year changes predominantly reflect latent trajectories rather than moving measurement definitions. Partial scalar invariance is assumed: team/item offsets can differ; loadings and thresholds remain invariant. These offsets cannot empirically distinguish response style from substantive item differences here.

For fixed ordered cutpoints `τ=(−∞,−1.25,−.40,.40,1.25,+∞)`, set

```text
Y_ityq = k  iff  τ_(k−1) < Z_ityq ≤ τ_k,      k=1,…,5.
```

Implement the corresponding deterministic boundary convention consistently. Continuous latent draws have zero theoretical probability of a tie, but test exact cutpoint inputs. No rank sorting, old marginal counts, fitted empirical quantiles, score redistribution, clipping of Pearson r or post-generation edits are permitted.

Ordered probit is chosen for a transparent covariance construction and continuity with the existing Gaussian-threshold generators, not because it is empirically superior to ordered logit. At unit latent variance and intercept .30, these thresholds analytically give roughly 6%, 18%, 30%, 29%, 17% in categories 1–5. Team means/scales, item intercepts and sampled loadings change those proportions naturally. Reusing documented cutpoint constants does not reuse old responses or fit their marginals.

Conditional latent item covariance for different engagement items is

```text
Cov(Zq,Zp | team/year parameters) = λq λp (Vt)_(d(q),d(p)),  q≠p
Var(Zq | parameters) = λq² (Vt)_(d(q),d(q)) + (1−λq²).
```

Consequently the complete item covariance is positive definite: a valid factor covariance plus a strictly positive diagonal residual covariance, augmented by the separately constructed satisfaction factor. No independently specified pairwise coefficients can create an incoherent matrix. λ² is a nominal signal share at dimension variance one, not a fixed realized ordinal reliability or guaranteed observed correlation.

## 9. Proposed parameters, justification and expected properties

All values are **simulation assumptions**, not healthcare estimates or validated Gallup parameters. Small deviations are expressed in latent SD units. The following defaults are frozen for the proposed primary run, not ranges to search after seeing detections.

| Component | Proposed primary value/distribution | Reason / expected behavior |
| --- | --- | --- |
| New fixed seed | **20261108**, proposed now, before any V4 response draw | New reproducible identity; no seed selection from results |
| Factor center | Four dimensions, off-diagonal .35 | Distinguishable dimensions with moderate positive shared engagement |
| Team correlation perturbations | Cholesky diagonal log-SD .06; lower off-diagonal SD .05 | Small hierarchical departures; PSD by construction |
| Team factor SD | log-SD .08 | Modest variability differences without independent extreme team scales |
| Team dimension means | SD .18, correlation R0 | Some coherent team differences, not predetermined strengths/weaknesses |
| Team/item intercept deviations | SD .06 | Small stable item-specific differences |
| Item intercept center / SD | .30 / .12 | Broad moderate-positive ratings without fitting baseline frequencies |
| Engagement loadings | Uniform(.65,.95), once per question | Variable signal/noise; no named-pair loadings or guarantees of .75 edges |
| Stable employee variance share κ | logit center .65, logit SD .20 across teams | Persistent employee profiles with annual variation |
| Individual annual AR φ | logit center .55, logit SD .20 | Moderate persistence of deviations around stable identity |
| Stable item residual variance share | .25 | Item-specific response persistence independent of engagement factors |
| Organization AR / innovation SD | .80 / .04 | Shared annual changes and persistence |
| Team AR / innovation SD | .65 / .05 | Local changes and partial recovery |
| Organization/team drift SD | .015 / .01 per latent dimension | Gradual signed trends, no guaranteed improvement |
| Team organization-exposure log-SD | .10 | Small differences in sensitivity |
| Event probability per post-baseline wave | organization .20; team .05 | Occasional stochastic events, including the possibility of none |
| Event norm scale | organization .22; team .15 | Modest multi-dimensional perturbations, not direct score shocks |
| Satisfaction engagement link / item loading | .35 / .75 | Separate Q00 with moderate contextual association and independent noise |
| Separate team satisfaction offset SD | .15 | Satisfaction can differ beyond engagement means |
| Ordinal cutpoints | −1.25, −.40, .40, 1.25 | Fixed broad five-category scale, no old-response quantile matching |

At central unit factor variances, same-dimension latent item correlations range from .65²=.4225 to .95²=.9025 according to loading draws; different-dimension correlations at R0 are .35 times the corresponding loading products, about .148–.316. These are analytic possible ranges at the **central parameter configuration**, not observed Pearson targets, confidence intervals, or guarantees for finite samples. Ordinal conversion and heterogeneous means/scales alter them.

There are 14 within-dimension engagement pairs and 52 between-dimension engagement pairs, plus 12 Q00 pairs, among 78 total. Thus most pairs can be relatively weak even with coherent within-dimension associations. This may produce many contrasts against the benchmark's more strongly common-factor structure. V4 cannot be presented as a strategy guaranteed to reduce Unique findings.

At central λ=.80, unit factor variance and stationary means, the conditional latent same-item lag-one correlation is `.80²×.8425+(1−.80²)×.25=.6292`; lag four is about .5265. This demonstrates room for employee stability and change before discretization. Finite-sample ordinal persistence is to be measured, not asserted. Team mean shifts do not imply all individuals move in the same observed direction.

Negative sample correlations remain permissible. The positive center and simple structure favor positive population associations, so pervasive population negatives are not expected; they are neither planted nor deleted. A signed event mean shift does not imply negative within-team correlation. No required coefficient interval or minimum proportion of high correlations is imposed.

## 10. Inputs, reproducibility and separation from the detector

After approval, accept only these four roster columns: `organization_id, respondent_id, team_id, survey_year`, plus the existing three metadata tables. Enforce an exact roster-only generation interface. Reading the old response CSV must use identifier-only `usecols`; Original/V2/V3 values and benchmark data must never become generation inputs.

Retain exactly the 1,000 anonymous IDs, their 11 assignments and five waves; no turnover, missingness, new demographics or changed metadata. Preserve canonical CSV names and order from v2 §5.1:

```text
organizations.csv: organization_id, organization_name, industry
teams.csv: team_id, team_name, organization_id
questions.csv: question_id, question_text, hierarchy_level
synthetic_engagement.csv: organization_id, respondent_id, team_id, survey_year, Q00,…,Q12
```

Use NumPy SeedSequence child streams with fixed integer purpose codes, canonical metadata team order and sorted respondent IDs. Never use Python's process-randomized string hash. Proposed stream names/codes: measurement 100; team parameters 200; organization trajectory/events 300; stable employees 400; annual employees 500; team trajectories/events 600; stable item residuals 700; annual item residuals 800; satisfaction 900. Distinguish team/year coordinates explicitly; use separate satisfaction subcoordinates for stable/annual states. Generation order must be documented and fixed. Record RNG implementation, NumPy/pandas/Python versions and all realized parameters/events.

Four response/metadata CSVs live only under a new inactive `data_generation/willowmere/candidates/varied_correlations_v4/outputs/`. Manifests and latent diagnostics belong in separate candidate metadata/analysis paths, never extra columns in the application CSV. Refuse an existing destination. No such directory is created in Phase A.

The fresh generator must not import `analytics`, call the detector, read a benchmark statistic, sort old scores or implement a rejection loop. A new standalone V4 notebook, if Phase B approves generation, should follow v2 §5.4 with generation, structural checks and allowed descriptive summaries only; do not modify existing notebooks. Correlation, persistence and detector QA belong in a separate downstream script. This preserves the Goal Prompt's generation/analysis separation.

## 11. Validation strategy independent of detection counts

### Hard integrity and mathematical checks

| Check | Acceptance criterion / response to failure |
| --- | --- |
| Canonical structure | Exactly one organization, 11 original teams, 1,000 original IDs, 5,000 unique employee/year rows, five years, fixed assignments and exact schemas/order |
| Response validity | All 65,000 values are integers 1–5, finite and nonmissing; all five categories represented per question across the full dataset, as v2 requires |
| Fresh generation | Replacing old response values in a temporary input fixture with all 1s versus all 5s leaves V4 identical; extra answer columns at generator boundary are rejected |
| Metadata / source protection | Metadata bytes and roster identity preserved; benchmark, all prior candidates, production source and historical records unchanged |
| Covariance | Rt symmetric, unit diagonal, positive definite; Vt and implied latent item covariance valid; no repairs to force a correlation pattern |
| Longitudinal construction | Stationary individual initialization, stable identities reused, independent innovations; no accidental annual reset or reused annual residual arrays |
| Q00 | Own satisfaction identity and item residual; never computed from observed Q01–Q12; production composite remains their 12-item mean |
| Reproducibility | Two runs of the same approved model/seed produce byte-identical canonical CSVs and realized parameter/event artifacts; compare in a disposable isolated destination |
| Statistical preservation | Current fixed .05/.75 policy, formulas, inventory/display/progress contracts and original dataset counts unchanged |

If a hard check fails, retain evidence, distinguish a code defect from a rare stochastic/category-support outcome and stop for diagnosis. Do not silently edit cells or reroll seeds. A mathematically valid constant item in a small context would make some tests not evaluable; report it and review usability rather than silently impute or redraw.

### Descriptive realism diagnostics — review flags, not optimization targets

1. **Marginals:** all question/team/year means, SDs, response frequencies, floor/ceiling proportions and engagement classifications. Flag overall item floor/ceiling >40%, any single category >70% within a team/item/year, exact cloned team distributions or waves and nonvarying items for explanation. These are deliberately broad proposed review triggers, not empirical healthcare limits or grounds for automatic rejection/regeneration.
2. **Covariance diversity:** all 4,290 within-team/year Pearson coefficients, broken into the 14 within-dimension, 52 between-dimension and 12 Q00 pairs per context. Report min/median/mean/SD/quantiles, negatives, prior diagnostic bins and all 55 distributions. Compare within/between association, factor eigenvalues and concentration in one component. Do not require a preset range, a dominant-factor percentage or a minimum of .75 edges.
3. **Longitudinal behavior:** same-item and composite lag-one through lag-four persistence, adjacent response-change distributions, unchanged surveys, mean absolute changes, class transitions, latent factor autocorrelations after subtracting known means, and team-year changes. Compare measured latent persistence with its model formula; sampling uncertainty is material, especially N=45. Large shifts are explained against recorded event/trajectory values, not retroactively labeled as real events.
4. **Team heterogeneity:** distributions of latent means/scales/Rt, team item/composite means and annual changes; within-team versus between-team variance. Report any outlier and whether it arises from a documented parameter, sampling variability or an error. Do not force equal detection or classification shares.
5. **Shock coherence:** show realized organization and team event indicators/directions/amplitudes, predicted AR decay and actual latent changes. If no event occurs, report that outcome; never insert one to make the demo more interesting.
6. **Comparison:** evaluate Original, V2, V3 and V4 on the same diagnostics. More spread is not automatically better. New conceptual clustering should be disclosed, not counted as independent empirical validation of the dimensions.

Proposed review criteria are registered before response generation so adverse results cannot be hidden by changing the criteria afterward. No numerical “realism score” is claimed. Empirical realism ultimately requires credible external engagement evidence, which the repository does not supply as fitted covariance/longitudinal parameters.

## 12. Benchmark and detection diagnostics after approval

The official detector continues to compare each team/year against **all same-year individual benchmark responses**, not role-matched teams or average correlations. The benchmark remains byte-identical. No synthetic organization is regenerated or adjusted.

Separately, downstream diagnostics should calculate all 78 correlations for each of the 220 benchmark teams within each year: 17,160 coefficients per year, 85,800 team/year/pair coefficients over five years. For each pair/year show its 220-team distribution, unweighted quantiles and sample sizes alongside its pooled benchmark correlation and V4's 11 within-team values. Optional role-matched descriptive comparisons must be explicitly labeled and never supplied to official qualification.

Use the law of total covariance to explain scope differences:

```text
Cov(X,Y) = E[Cov(X,Y | group)] + Cov(E[X | group], E[Y | group]).
```

Use actual group sizes for this decomposition of the pooled reference; averaging correlations is not the identity. Record within- and between-group variance terms as well when discussing the pooled correlation. Team quantiles describe heterogeneous teams; they are not confidence limits for the pooled correlation or a replacement Fisher test. Shared benchmark observations, repeated employees, small teams, ordinal responses and clustering remain limitations of the current detector; generation does not repair its inferential assumptions.

Only after the primary V4 responses/model are frozen, run the untouched production analysis over all 55 contexts. Report raw qualifications, suppression reasons, retained types, pairs/trios, progress eligibility, question coverage, concentration/overlap and |Δr| distributions; compare all four datasets. Connected trios require all three edges; no chains or four-node detections. Any optional BH/Holm table is diagnostic only, with a fully defined family, never written back into qualification.

Predeclare sensitivity as **analytical** variation of factor-center ρ (.20/.35/.50), loading range and persistence in the covariance/temporal equations. This can reveal structural implications without generating additional selected candidates. The initial Phase B proposal is one primary response draw. If simulated alternative parameter scenarios are later useful, define and authorize the finite scenario set in advance, retain all outcomes and do not select by detection counts. No seed search or iterative detector-driven calibration is permitted.

## 13. Risks, unresolved evidence and history protection

| Risk / limitation | Treatment |
| --- | --- |
| Four-factor map conflicts with prior no-mapping guidance | Explicit proposed V4-only exception requiring specification approval; do not modify Goal Prompt or claim prior approval |
| Conceptual dimensions are not validated latent constructs here | Do not label the simulated factor structure a psychometric discovery; Basic Needs/Growth each have only two indicators, limiting empirical factor validation |
| Block covariance may increase Unique volume | Report it; do not raise/lower correlations or benchmark values to meet a managerial inventory target |
| Excess within-dimension similarity / under-modeled cross-loadings | Variable loadings and positive item residuals prevent perfect population copies; evaluate, retain and disclose results; cross-loadings are a possible later model hypothesis, not an automatic corrective tuning step |
| Fixed thresholds and normal latent variables may miss real response behavior | Treat as transparent assumptions; evaluate marginals and ordinal attenuation, avoid claims of healthcare calibration |
| Shared-item invariance is stronger than V3 | It simplifies interpretation but may understate real measurement change; stable small team/item offsets provide limited departures |
| Team correlation parametrization depends on fixed factor order | Document order and small perturbations; do not infer substantive ordering or causality |
| Shocks may be absent or produce sampling-noisy changes | Record all draws and report absence; do not force a visual narrative |
| Stable workforce with no missingness/turnover | Required prototype constraint, not realistic staffing simulation |
| One organization and five waves cannot identify all hyperparameters empirically | Parameters are chosen assumptions; no fitted/random-effect estimation claim |
| Many correlated pair tests and repeated benchmarks/waves | Preserve current methodology and disclose limits; no claim that V4 solves multiplicity or actionability |
| Detection IDs have no dataset-version namespace | Keep V4 inactive. Existing IDs must not automatically transfer old notes, chat, snapshots or addressed states to newly generated facts |

The version-isolation recommendation in `docs/SYNTHETIC_DATA_VARIATION_V3.md` §11 still applies: immutable dataset manifest/hash, a separately approved version-scoped store/runtime, explicit historical archive access and fresh analytical caches before any future activation. `DataRepository` loads active CSVs at initialization and caches analysis. Never overwrite files in-place or point the running application to V4. No isolation/migration is implemented in this phase or required for an inactive offline candidate.

## 14. Protected-file verification and Phase A status

Before creating this specification, a read-only SHA256 snapshot was captured for **216 existing files** covering production backend/frontend, original and candidate data, generation/analysis scripts, tests, project/reference documents, RAG index/resources, key build/start files and existing SQLite files. Credentials and environment-variable values were not inspected. The final check compares those same paths byte-for-byte; it must show no changes and only this new V4-specific Markdown addition within those project areas.

**Final preservation check: PASS.** All 216 pre-existing file hashes matched, including the existing SQLite database and checked SQLite sidecar files. The only added file in the inspected areas is `docs/DATA_SYNTHESIS_V4_MODEL_SPECIFICATION.md`. Original, V1, V2, V3 and benchmark CSVs remain byte-identical. No protected file was missing or changed.

Recorded unchanged response-file SHA256 evidence:

| Dataset | SHA256 of existing `outputs/synthetic_engagement.csv` |
| --- | --- |
| Original Willowmere | `e5bda07f1a710e5cc01f217cad4d233c32daf7c6e70724e0f0751d01517fc02c` |
| V2 | `c3e8fe506c16059fcabb10900224c6015cc63fa01764a4f5dc637cd7f165b149` |
| V3 | `740563ddae11f13879f4559801d5f2960c1e883394c3359c0a880e2b35659c15` |
| Healthcare benchmark | `1b24bc7b653c8264c556c9e8c58d119bf81fdf8452a7294c83232cc8cade8613` |

Deterministic specification checks passed: R0 eigenvalues (.65,.65,.65,2.05); stationary lag-one/lag-four factor correlations (.8425/.6820271875); illustrative same-item correlations (.6292/.5264974); positive category probabilities summing to one (6.0571%,18.1393%,29.7864%,28.9116%,17.1056%); satisfaction/dimension correlation .250562; 14 within-dimension plus 52 between-dimension engagement pairs. These checks used **zero random draws**. They verify algebra, not V4's realized data quality.

No V4 generation, random employee/factor/response draws, application tests that write historical state, API requests, configuration changes, Git operations or deployment are authorized or performed in Phase A. Deterministic algebra checks are specification checks, not simulated V4 data or evidence of realized realism. Browser, live API, synthetic-data integrity and realized longitudinal validation were not run because no V4 implementation/data exists yet.

## 15. Proposed Phase B implementation plan — not authorized yet

1. **Approve this specification and the narrow hierarchy-mapping exception.** Confirm parameters/seed, one primary draw and acceptance/reporting rules. Approval does not authorize application activation or changes to the official detector.
2. **Add isolated V4 generation components and a new standalone notebook.** Use existing roster/metadata schema without copying response values; retain all current generators and notebooks. Keep the generator independent of statistical analysis and benchmark inputs.
3. **Generate one immutable inactive candidate** using seed 20261108 and frozen streams/parameters. Save manifest, source/config hash, software versions, full realized team/measurement parameters and organization/team trajectories/events outside canonical response CSVs.
4. **Validate integrity and reproducibility first.** Test roster-only independence, covariance, threshold boundaries, stable identities, stationary states, metadata equality and two-run byte identity. Retain first-run outcomes rather than rerolling for category counts or findings.
5. **Run independent descriptive realism QA.** Analyze the specified marginal, multidimensional and longitudinal diagnostics; report failures/review flags before interpreting detector output. Describe what improves, worsens or remains unknown versus V3.
6. **Run the unchanged official detector and downstream diagnostics.** Evaluate all 55 contexts; compare Original/V2/V3/V4 and benchmark-team versus pooled-reference behavior. Use isolated repositories and temporary state only, never the application's SQLite. Preserve IDs and apply existing dedup/progress invariants without sharing historical completion.
7. **Produce the complete validation report and preservation evidence.** Include all raw/displayed counts, relationships, coverage, quality flags, uncertainty and limitations. Stop after reporting. Any model revision must have a scientific rationale independent of detector counts, an explicit version and authorization; preserve the original realization.

### Final recommendation

**V4 is statistically justified as a transparent, testable alternative model of synthetic engagement—not yet demonstrated to improve realism over V3.** It offers clearer multidimensional meaning, hierarchical measurement structure and explicit shock/recovery dynamics. Those are design advantages, not evidence that real employees follow this model. Required evidence is the approved Phase B realization's distributional, covariance and longitudinal validation, followed by credible external calibration if empirical realism is to be claimed.

**Do not claim that V4 will reduce Unique Relationships, increase Connected Strengths or generate more trios. Stop after Phase A and wait for explicit approval before writing a V4 generator or generating any V4 data.**
