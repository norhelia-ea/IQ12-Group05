# Minimal correlation-diversity synthesis — specification only

**Phase A. No generator or dataset implemented. Only this new document is authorized.**

## 1. Executive recommendation: retain V2 for review

**Another synthesis is not presently necessary to demonstrate measurable progress against Nicholas's original request. Retain the existing inactive V2 as the candidate for stakeholder review. Do not activate it or replace the active Original dataset.** V2 already broadens both within-team and annual organization-pooled correlations and increases Connected findings and trios. There is no agreed numerical threshold of “enough diversity” that establishes a requirement to produce another version.

V2's limitations are real: many displayed relationships fall below the intended approximate .40–.85 interval, Unique still dominates, and trios concentrate in a few teams. Its marginal-preserving copula also inherits the old item distributions. These limitations warrant discussion, but do not establish that a new generator will yield a better managerial demonstration.

If fresh response generation is separately approved, the optional model below answers a specific simulation question: **can broader item signal/noise variation be introduced while retaining the original model's expected average latent association, rather than weakening all associations?** It keeps two exchangeable factors, the original longitudinal ingredients and ordinal mechanism. It uses no engagement-hierarchy mapping, no four-factor architecture, no benchmark inputs and no detection targets.

This is a testable alternative, not a proven improvement, implementation recommendation or predicted detection mix. Expected latent moments can be separated mathematically; observed ordinal moments, finite item realizations, team effects and pooled correlations cannot be made independent by declaration.

## 2. Sources, precedence and assessment of V2

### Sources reviewed

| Resource | Relevant sections / current functions |
| --- | --- |
| `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx` | §§3, 4.1–4.9, 5.1–5.4, 7–10: schema/roster, separate Q00, same-year pooled benchmark, fixed rules, no hierarchy-factor mapping, approval before generation |
| `docs/STATISTICAL_DETECTION_AUDIT.md` | §§3–8: Nursing example, multiplicity, pooled-reference scope, independent pair counts versus managerial issues |
| `docs/DATA_SYNTHESIS_REQUIREMENT_REASSESSMENT.md` | §§1, 3–9: all versus selected correlations, complete distributions, threshold diagnostics, generator comparison |
| `docs/SYNTHETIC_DATA_VARIATION_CANDIDATE.md` | §§1–5 and validation: actual V2 marginal-preserving method, shared measurement and concentration |
| `docs/SYNTHETIC_DATA_VARIATION_V3.md` | §§3–14: fresh generation, parameters, dispersion/mean changes, realism and history risks |
| `docs/DATA_SYNTHESIS_V4_MODEL_SPECIFICATION.md` | §§1, 4–9, 12–15: proposed four-factor structure, unsupported empirical calibration, exception to hierarchy guidance; not implemented |
| `data_generation/generator.py` | `generate` :15, especially lines 42–54; `validate` :71: two-factor response process and exact schemas |
| `data_generation/varied_correlations.py` | `SynthesisConfig`, `generate_candidate`, actual V2 manifest: shared item anchors, rank reassignment of old counts |
| `data_generation/ordinal_v3.py` | `OrdinalV3Config`, `load_structure`, `generate`: fresh three-factor model, roster-only interface and annual measurement changes |
| `backend/iq12/analytics.py` | `welch_from_summary` :16, `fisher` :30, `connected_qualifies` :42, `candidates` :60, `map_issues` :125, `analyze` :166 |
| `backend/iq12/contracts.py`, `backend/iq12/data.py` | `V2QualificationPolicy`, `DetectionIdentity`, `DetectionPresentationContract`, `benchmark_year`, `score_summary`: fixed policy, IDs, progress, composite and reference scope |
| Existing data/analysis CSVs and manifests | Reassessment and V3 distribution/count tables; exact metadata, stable 1,000-person roster, 11 teams, five waves and 5,000 rows |

The new request defines this design-only scope. Goal Prompt v2 remains authoritative for application/statistical requirements. Its no-hierarchy-mapping rule is followed; no exception is requested. The previous V4 document is preserved for traceability, not adopted. Existing audit results are evidence, not generation objectives.

### What V2 already achieves

| Diagnostic | Original | V2 | V3 |
| --- | ---: | ---: | ---: |
| Mean of all 4,290 within-team/year r values | .6612 | .5902 | .5025 |
| SD of those r values | .0844 | .1311 | .1389 |
| Share in .40–.85 | 98.72% | 90.54% | 77.44% |
| Distinct displayed pair/context edges in .70–.80 | 79.05% | 36.84% | 10.17% |
| Distinct displayed edges in .40–.85 | 94.88% | 69.70% | 40.56% |
| Displayed Connected Strength at official .75 | 27 | 28 | 1 |
| Displayed Connected Weakness at official .75 | 23 | 40 | 40 |
| Displayed three-node findings at official .75 | 5 | 24 | 1 |
| Displayed Unique at official .75 | 1,016 | 1,166 | 1,540 |

Every detection row aggregates 55 separate contexts. Trio counts overlap the Connected type rows and must not be added to them. Coefficient bins are descriptive, not qualification criteria. The original concentration observation was correct for **displayed** relationships, not the complete set of pairs.

V2 increases Connected volume 50→68 (+36%) and trios 5→24, although Finance contains 15 of the 24 trios. Unique volume increases about 14.8%; its share of displayed relationships actually decreases slightly, from 95.31% to 94.49%. V2 is not a complete failure, nor evidence that every team now has an adequate manager experience. It also broadens annual pooled organization correlations without reaching a guaranteed upper endpoint of .85.

**Remaining limitation addressed by this optional model:** V2 obtains wider covariance with a lower mean association and preserves old empirical marginals. The proposal separates population-level mean and dispersion parameters and generates fresh responses. It does not solve benchmark estimand differences, dependent testing, progress workload or the need for stakeholder judgment. Retaining V2 is more defensible than automatically pursuing another candidate solely because a specification was requested.

## 3. Minimal mathematical model and identifying conventions

Let employee i remain in team t, year y=0,…,4 represent 2022–2026, and item q=0,…,12 represent Q00–Q12. The roster and metadata are unchanged. All primitive variables below are independent unless explicitly shared. Symbols identify hypothetical model components; no random draw has been made in Phase A.

Keep the original **two exchangeable employee factors**, not four hierarchy factors. Factor 1 provides shared positive association; factor 2 allows smaller signed contextual associations without assigning questions to named groups. Normalize conditional item variance to one before ordinal conversion, a standard identifying convention for this proposed ordinal-probit construction. This is a new latent variance budget, not a claim that the original latent variance was one.

### 3.1 Stable and annual employee factors

For each employee draw U_i∼N₂(0,I) once, and independent annual V_iy∼N₂(0,I):

```text
F_iy = (.82 U_i + .38 V_iy) / sqrt(.82² + .38²).
```

Thus Var(F_iy)=I and, conditional on fixed team/year mean parameters, Corr(F_iy,d,F_iz,d)=.82²/(.82²+.38²)=.82321254 for any distinct years. This retains the original stable-identity plus annual-noise ingredients and their variance ratio. It does **not** add an AR process or an organizational shock hierarchy. The flat positive correlation at all nonzero lags is a limitation, not a realistic decay curve inferred from data.

Keep item-specific persistent variation through

```text
χ = .20² / (.20² + .48²) = .14792899
E_iyq = sqrt(χ) R_iq + sqrt(1−χ) ε_iyq,
R_iq∼N(0,1) fixed across years; ε_iyq∼N(0,1) fresh per wave.
```

This retains the original .20/.48 persistent-item versus annual-residual variance ratio while scaling the remaining item residual budget to fit each loading. E has unit variance, no cross-item covariance, and cross-year correlation χ. Employee and item identities are not regenerated each year.

### 3.2 Global item loading distribution

Use bounded primary loadings with independently specified **mean μ** and **concentration K**:

```text
L = .50, H = .98
m = (μ−L)/(H−L)
X_q ∼ Beta(m K, (1−m) K)
λ_q = L + (H−L) X_q.
```

Then

```text
E[λ] = μ
v = Var(λ) = (μ−L)(H−μ)/(K+1).
```

Draw each item once, independently/exchangeably, and reuse its global anchor across teams/years. Q00 receives its own draw and residual, not a composite or preassigned pair. These are latent loading bounds, not bounds on final Pearson r. L permits moderate signal; H leaves positive independent noise even for high-loading items. Neither endpoint is chosen from a particular question pair or a desired detection.

Use a bounded signed secondary direction ξ_q∼Uniform(−1,1), independent of λ_q. For global items:

```text
β_q = a sqrt(1−λ_q²) ξ_q
ψ_q = 1 − λ_q² − β_q².
```

The scale a is derived below from the original model's **generative assumptions**, not observations. It is about .6725 for the proposed K=6 and satisfies 0<a<1. The signed factor can strengthen or partly offset common association; there are no named groups or hierarchy assignments.

### 3.3 Modest team departures; no annual measurement drift

For each team/item draw d_tq∼N(0,.10²) once. Set

```text
λ_tq = L + (H−L) logistic(logit(X_q) + d_tq)
β_tq = a sqrt(1−λ_tq²) ξ_q
ψ_tq = 1−λ_tq²−β_tq².
```

Stable item anchors are shared, while team departures are small and exchangeable. The logistic transformation retains the loading support without clipping answers or Pearson values. Its derivative is at most (H−L)/4=.12; a .10 logit perturbation therefore has a local loading-SD scale at most about .012. This is a modest modeling scale, not a hard bound on realized Gaussian deviations. Do not redraw extreme but valid parameter values to improve a result.

Loadings are fixed across five waves. Temporal score changes arise through original mean effects and fresh annual employee/item noise, rather than changing what an item measures every year. Team means and ordinal discretization also create team/year correlation differences. Sharing measurement parameters can improve internal comparability but cannot make Willowmere equivalent to its unchanged benchmark.

### 3.4 Original mean/time ingredients and fresh latent scores

Retain the original distributional structure, with newly sampled effects if a future experiment is approved:

```text
P_q ∼ N(0,.16²)                      population item offset
O_q ∼ N(0,.12²)                      one-organization item offset
B_tq ∼ N(0,.28²)                     stable team/item offset
D_tq ∼ N(.015,.035²)                 stable team/item annual trend
C_tyq ∼ N(0,.10²)                    annual team/item mean perturbation
M_tyq = .35 + P_q + O_q + B_tq + y D_tq + C_tyq
Z_ityq = M_tyq + λ_tq F_iy,1 + β_tq F_iy,2 + sqrt(ψ_tq) E_iyq.
```

Offsets/trends are constant at their specified level, independent of factor/noise drivers and old data. The single organization has no empirically estimated between-organization distribution. There is no assumption of causal intervention or guaranteed improvement; .015 is the retained original expected drift, with substantial signed variation. Retaining original model assumptions is parsimonious, not proof those assumptions are true for real healthcare employees.

### 3.5 Ordinal responses, Q00 and engagement

Use the original cutpoints −1.35, −.45, .35, 1.20. Assign Y=k when τ_(k−1)<Z≤τ_k, k=1,…,5, including infinite exterior cutpoints. Fix and test the exact boundary convention. No old category counts, ranks, empirical quantiles, row permutations or answer values are inputs.

Q00 is generated as its **own ordinal item with its own loading, mean effects, stable residual and annual residual**. Shared employee factors permit correlation, just as in the original generator. It is not statistically independent of all engagement items and must not be described that way. It is never calculated from observed Q01–Q12. The application's engagement composite remains the individual mean of Q01–Q12 only, with current classification thresholds unchanged.

This design fixes Var(Z|team/year parameters)=1, so

```text
P(Y≤k | M, parameters) = Φ(τ_k−M).
```

Therefore primary loading dispersion does not change the **conditional population marginal probabilities** when M is held fixed. Actual sampled frequencies still vary, shared traits affect repeated responses, and future fresh mean-effect draws differ from old effects. This does not preserve empirical marginal counts, observed means or old Score Differences.

At the illustrative central M=.35, the category probabilities are about 4.46%,16.73%,28.81%,30.23%,19.77%. These are analytic normal probabilities, not generated data. Normalization can change marginals relative to Original's variable latent item variances, even though its intercept/threshold constants are retained. That consequence must be evaluated rather than hidden.

## 4. Parameter justification from the original model, not detector output

### 4.1 Retaining a defensible average association reference

Original `generator.py` draws primary loading A∼Uniform(.8,1.2), secondary loading B∼N(0,.25²), factor variance vF=.82²+.38²=.8168 and independent within-year item variance vE=.20²+.48²=.2704. Conditional on team/year means, its standardized loading coordinates are

```text
T(A,B) = sqrt(vF) A / sqrt[vF(A²+B²)+vE]
S(A,B) = sqrt(vF) B / sqrt[vF(A²+B²)+vE].
```

Define **μ_ref=E[T]** and **B_ref=E[S²]** from these documented input distributions. Deterministic quadrature gives:

```text
μ_ref = .8448012464352603
Var(T) = .00138462521656
B_ref = .0421598926398587.
```

Propose μ=μ_ref for the optional primary experiment. This keeps the original model's ensemble expected average **latent** correlation, μ_ref²≈.71368915, rather than dropping its common-association center. This is not the observed Original Pearson mean .6612, an estimated healthcare parameter, a fitted benchmark statistic or an exact constraint on 13 realized item loadings. The source is the original model's distributions, not response values.

Set the secondary budget by

```text
a² = 3 B_ref / [1 − (μ²+v)].
```

Since E[ξ²]=1/3, this gives E[β²]=B_ref in the global item prior. It retains the original expected secondary signal budget while changing primary-loading dispersion. It is a derived scalar, not another fitted covariance matrix. If the denominator is nonpositive or a≥1 under a proposed parameter change, that specification is inadmissible: stop rather than clip/repair it. Team perturbations make these global-prior moment identities approximate at team level; do not recalibrate a per team to force them back.

### 4.2 Proposed values and roles

| Component | Proposed value / scope | Primary influence | Justification, ordinal/time implication and limitation |
| --- | --- | --- | --- |
| μ, global mean primary loading | μ_ref≈.844801; retain in the primary proposal | Average association | Continuation of original standardized loading prior. Not an empirical optimum; changing it also affects achievable spread and ordinal dependence. |
| K, primary concentration | **6** in optional primary proposal; 4 and 12 are analytical sensitivity illustrations only | Dispersion | Produces a continuous unimodal Beta prior with shapes ≈4.3100 and 1.6900, loading SD≈.08161 versus Original prior SD≈.03721. A transparent moderate broadening without endpoint point masses; not chosen from detections. No claim K=6 is uniquely correct. |
| L,H | .50,.98 | Feasible dispersion/support; can affect center if not reparameterized | Avoid zero signal and perfect measurement, leave positive residual noise. Bounds are simulation assumptions, not observed-r targets or healthcare evidence. |
| Secondary scale a | Derived ≈.672515 at K=6 | Secondary contribution to dispersion | Retains original prior secondary variance B_ref; coupled to K through the remaining variance budget. It is not a four-factor correlation parameter. |
| Team logit SD | .10, fixed per team/item | Team dispersion and slightly center | Small departures around shared item anchors; nonlinear transformation slightly shifts moments. No independently extreme departmental parameter assignment. |
| Stable/annual factor ratio | .82/.38, normalized to unit variance | Longitudinal persistence | Inherited original ingredients; factor cross-year correlation ≈.82321, no lag decay. Normalization changes variance accounting, not the identity ratio. |
| Stable item fraction χ | .147929 | Longitudinal persistence | Derived from original .20/.48 residual scales. Observed item persistence depends on shared variance, so K can affect it indirectly. |
| Mean effects | Original .35 location; SDs .16,.12,.28; trend N(.015,.035²); annual mean SD .10 | Means, score direction; ordinal Pearson/pooling indirectly | Retain documented prior assumptions and regenerate effects independently, not old trajectories. No guarantee of prior score findings or benchmark gap. |
| Thresholds | Original −1.35,−.45,.35,1.20 | Ordinal marginal shape and attenuation | Keep an existing transparent mechanism. Unit conditional variance means marginals need fresh validation. |
| Number/factor assignment | Two exchangeable factors; all 13 items independently parameterized | Parsimony and covariance structure | No hierarchy-based grouping, cross-question response formula or pair/trio list. Factor 1 remains generally positive; no claim of validated psychometric dimensions. |

The narrow question is whether the original expected association level can coexist with more loading dispersion. These parameters answer that question algebraically. They do not define an optimization problem against mean observed r, bins, classifications or detections. A future fixed seed must be preregistered before generation; none was selected or searched in this phase.

## 5. Mean correlation versus dispersion: exact and approximate statements

For the global prior with no team perturbation, independent item draws have

```text
ρ_qp = λ_q λ_p + β_q β_p,                  q≠p
E[β] = 0, E[λβ] = 0
E[ρ_qp] = μ²
Var(ρ_qp) = 2 μ² v + v² + B_ref².
```

The variance formula follows from E[λ²]=μ²+v, E[β²]=B_ref and symmetry of ξ; the cross term vanishes because E[λβ]=0. Thus holding μ fixed and changing K changes v and the prior dispersion **without changing expected latent pair correlation**. This separation applies to an ensemble of exchangeable item-parameter draws, not a forced average within one synthetic dataset.

| Analytical case | Expected latent pair r | SD of latent pair r | Primary-loading SD | Derived a |
| --- | ---: | ---: | ---: | ---: |
| Original loading prior, normalized analytically | .713689 | .061284 | .037211 | Not this parameterization |
| Optional model K=12 | .713689 | .083119 | .059882 | .668849 |
| Optional primary K=6 | .713689 | .106431 | .081606 | .672515 |
| Optional model K=4 | .713689 | .123176 | .096557 | .675741 |

These are **zero-simulation mathematical prior moments**, not new survey coefficients, model selection scores or predicted IQ12 counts. They establish that uniformly reducing common association is not mathematically necessary for wider population-level spread. They do not establish that K=4 is better than K=6 or that K=6 will achieve a desired observed interval share.

### Why realized and ordinal properties remain coupled

- There are only **13** item anchors, reused across years/teams. The empirical average of their products can shift by chance as dispersion changes. No recentering, sorting, seed selection or rejection will force a realized mean back to μ².
- Exactly, for K_items=13, the realized off-diagonal average is `mean(λ)²−var_pop(λ)/12 + mean(β)²−var_pop(β)/12`. The random mean and variance terms do not separately remain fixed.
- Bounds constrain feasible μ/v combinations; a must remain below one. Average and dispersion are not globally unconstrained knobs.
- Team logit perturbations introduce small nonlinear moment changes. Shared organization/team/item mean effects influence discretization and pooled covariance.
- Pearson correlation of ordinal Y is a nonlinear function of latent correlation and both items' thresholds/locations. Equal expected latent correlation does not imply equal expected ordinal correlation under a changed latent distribution.
- Finite N=45–220, repeated employees and shared benchmarks add sampling variation/dependence. The 4,290 coefficients do not represent 4,290 independent parameter draws.
- Expected shared variance is μ²+v+B_ref, so changing K slightly changes item temporal consistency and composite/classification variability even while E[ρ] is fixed.

These limits prohibit promising an observed mean .6612, a prescribed SD, a fixed percentage in .40–.85 or any Connected/Unique inventory.

## 6. Covariance validity, identifiability and longitudinal implications

For each team's 13 items, let Λ_t have columns λ_t and β_t, and Ψ_t=diag(ψ_tq). Then

```text
Σ_t = Λ_t Λ_tᵀ + Ψ_t
diag(Σ_t) = 1
ψ_tq = (1−λ_tq²)(1−a² ξ_q²)
      ≥ (1−H²)(1−a²) > 0.
```

For K=6, the residual lower bound is approximately **.02168986**. For every nonzero vector x, `xᵀΣ_tx=||Λ_tᵀx||²+Σ_qψ_tq x_q²>0`; hence Σ is positive definite, not merely pairwise-plausible. Valid joint employee trajectories are constructed from shared Gaussian identities and independent annual noises, so their cross-year block covariance is also coherent. No independently hand-set correlation entries, eigenvalue repairs or coefficient clipping are needed.

Conditional same-item cross-year correlation for different waves is

```text
h_tq = λ_tq²+β_tq²
Corr(Z_iyq,Z_izq | fixed means/parameters) = h_tq cF + (1−h_tq) χ
cF = .82321254.
```

The global-prior average at K=6 is about .66283848 before ordinal conversion and mean changes. Actual response persistence, class transitions and yearly composites must be measured. The lack of lag decay, original independent annual mean noise and stable workforce are explicit simplifications; a more complex longitudinal model is not necessary just to test loading dispersion.

Latent variance and factor orientation are identifying conventions, not discovered constructs. With rotated factors the same covariance can have other representations. The positive bounded first factor and signed secondary coordinate provide a transparent simulation parameterization; they do not establish causal pathways or validate a two-factor healthcare instrument. With one organization and only 13 items/five waves, fitting all such parameters from the synthetic outcomes would not establish empirical realism.

## 7. Benchmark and Unique Relationship limitations

The official reference remains the unchanged pooled individual benchmark responses for the same year: 20 organizations, 220 teams, 20,069 employees per wave, no Willowmere records. It is not the mean of benchmark-team correlations or a role-matched reference.

Pooling heterogeneous teams changes both covariance and marginal variances:

```text
Cov(X,Y) = E[Cov(X,Y | group)] + Cov(E[X | group],E[Y | group]).
```

Between-group covariance can raise or lower pooled r after total marginal variances are considered. The existing reassessment verified this decomposition in all five years. Its median pooled benchmark r is roughly .59–.61; typical within-team medians are around .66. These observations explain reference scope, **not** values to supply to the proposed generator.

Many team pairs can differ together from this pooled population. Fisher qualification depends on transformed correlation differences and sample sizes, not just high team r. Connected additionally requires every participating item's significant same-direction Welch difference and strict r>.75 on every edge. Broader moderate associations can improve diversity while never meeting Connected gates. Original Nursing 2026's 41 Unique pairs with no Connected illustrates that distinction.

Consequently a Willowmere-only revision cannot guarantee fewer Unique findings, balanced relationship types, independent managerial problems or lighter progress workload. Matching its correlations to the benchmark, selecting a seed with fewer Fisher findings, or altering score locations to force weaknesses/strengths would be a different, unapproved objective. The benchmark is excluded from generation inputs; only downstream frozen-candidate analysis may compare it.

## 8. Proposed validation plan if a future experiment is approved

### 8.1 Freeze and protect before generation

Approve one configuration and a new fixed seed before any response draw. Preserve the first valid realization rather than screening seeds by findings. Keep input limited to canonical metadata and the four roster identity columns. An all-old-answers-1 versus all-5 test in isolated fixtures must yield identical new output; response values must never enter generation.

Use explicit independent RNG streams for item parameters, team effects, stable employees and annual innovations, with fixed purpose/team coordinates and canonical ID order. Record software/RNG versions, complete configuration, realized item/team parameters and file hashes. No production source, old notebooks or active paths are modified. Any candidate remains inactive in a new approved location.

### 8.2 Structural and response quality checks

- Exactly 1,000 original employees, 11 original assignments, years 2022–2026, 5,000 unique employee/year rows and all 65,000 complete integer 1–5 responses. Exact four canonical CSV schemas/order, foreign keys and metadata bytes; no extra columns.
- All five categories represented for each item across the complete candidate; question/team/year means, variances, frequencies, floors/ceilings and category concentration. Report any structural failure or non-evaluable constant item; do not silently impute/edit/reroll.
- Full Q01–Q12 individual composite and existing classification distributions, team/organization mean trajectories, class transitions, adjacent and longer-lag same-item/composite persistence, mean absolute annual change and unchanged-survey prevalence. Q00 excluded from engagement throughout.
- Model checks: λ bounds, a<1, positive residuals, unit covariance diagonal and positive definiteness; mathematical factor/residual temporal formulas; no hierarchy or detector dependency in generation.
- Two complete same-seed/configuration runs produce identical response and parameter artifacts; reproduction is not seed search. Protect all original/candidate/benchmark hashes and historical records before/after.

### 8.3 Correlation diversity — complete distributions

Calculate all **4,290** within-team/year unordered Pearson pairs, plus all **390** annual organization-pooled pairs. Report every context and annual distribution: mean, median, SD, min/max, quantiles (.05,.25,.75,.95), negative count, proportion .40–.85 and predefined bins `<.40`, `[.40,.50)`, `[.50,.60)`, `[.60,.70)`, `[.70,.75)`, `[.75,.80)`, `[.80,.85]`, `>.85`. Count negative values within the first bin and separately disclose them, not twice.

Compare team distributions and annual changes; distinguish aggregating 11×78 team coefficients from calculating 78 organization-pooled coefficients. Optionally report all-wave pooled correlations as descriptive only; the same employees repeat across years. Report all versus distinct displayed-edge distributions separately to avoid selecting only high-r or Fisher-qualified pairs.

No exact observed moments, bin quotas, clipping or required endpoints. Realism review must consider credible distributions and ordinal/longitudinal behavior, not simply maximum SD. If the result shifts mean r downward or produces many weak edges, retain and explain it; do not tune until it looks attractive.

### 8.4 Detection diagnostics only after freezing the candidate

Run the untouched official detector on all 55 contexts at **strict r>.75**, alpha=.05. Report every raw and displayed type: Score Difference, Unique, Connected Strength/Weakness; pairs/trios, total findings and progress eligibility; suppression reasons and team/year/question coverage. Keep type and relationship-size totals distinct to avoid adding the same finding twice.

Then, in isolated analysis only, vary the Connected gate to **strict r>.70 and r>.725**, retaining all other rules and recomputing Connected qualification, trio all-edge checks, suppression, Unique visibility and progress eligibility. Raw Score and raw Unique must remain invariant across those gates. Keep the official .75 result unmistakable.

Use numerical regressions and independent edge/trio/progress invariants, temporary state and protected hashes. Do not activate a candidate, transfer notes/status, modify IDs or write the application's SQLite. Report findings even if none are visually attractive. Detection counts must not select a seed, adjust parameters or determine statistical-realism acceptance.

### 8.5 Comparison and decision criteria

Compare Original, V2, V3 and any approved fresh candidate on all above diagnostics; the abandoned four-factor V4 can be compared **conceptually only**, because no responses exist. Identify advantages, adverse changes and uncertainty separately. No empirical pass/fail target for realistic correlations or an acceptable manager workload is presently specified. Structural correctness is mandatory; substantive realism and whether the extra experiment adds value require stakeholder review.

An additional experiment could be informative if fresh marginals are required or the team wants to test mean/dispersion separation. A result is not rejected solely because it has many Unique findings or few trios. Nor should a candidate be called realistic solely because it preserves the expected average latent association.

## 9. Comparison with existing and abandoned approaches

| Approach | Association structure / response source | Mean–dispersion treatment | Longitudinal and marginal behavior | Principal risk / status |
| --- | --- | --- | --- | --- |
| Original | Two factors, team-specific unnormalized item loadings, fresh ordinal scores | Strength/spread are not separately parameterized; item variance changes with loading | Stable employee/item components, simple annual changes | Narrower observed association distribution; pooled benchmark contrast; currently active and untouched |
| V2 | Shared measurement with team/year perturbations; old item categories reassigned by latent ranks | Broader observed r with lower mean; empirical marginals fixed | Preserves each old item/team/year frequency, changes joint employee composites | Meets meaningful portions of original request; selected weak edges and trio concentration remain; retain inactive for review |
| V3 | General plus two exchangeable contextual factors; all scores fresh | Broader r but much lower observed mean; angles, variance shares and annual loadings interact | Explicit persistent/AR components, new means/categories | More Unique and scarce Strength/trios; not evidence of invalid mathematics; inactive |
| Proposed minimal model | Two factors, bounded exchangeable item anchors, small stable team departures; fresh scores only if approved | μ controls expected latent mean; K controls its spread, with finite/ordinal caveats | Original time ingredients, unit conditional item variance, original location/threshold assumptions | Optional experiment, not a certified winner; parameters are documented assumptions, not healthcare estimates |
| Four-factor V4 proposal | Hierarchy-aligned blocks, team covariance hierarchy and shocks, separate satisfaction process | .35 between-factor center creates weak cross-block associations; no observed evidence | Richer but unvalidated dynamics | Unnecessary complexity for this task, potential extra Unique contrasts and hierarchy exception; abandoned/unimplemented |

## 10. Risks, approvals and unresolved assumptions

| Issue | What is established | What remains uncertain / approval implication |
| --- | --- | --- |
| Need for a fresh candidate | V2 improves both covariance spread and non-Unique availability | Fresh marginals or a methodological experiment may add value, but another version is not necessary by default. Recommend retaining V2 now. |
| μ reference | Deterministically derived from original model distributions | Original assumptions themselves are not calibrated to healthcare; this is continuity, not an empirical optimum. |
| K=6 and support .50–.98 | Valid, unimodal, bounded loading prior; analytical spread wider than original | No empirical evidence establishes these as uniquely realistic. They require approval before a future experiment, not iterative adjustment from findings. |
| Shared measurement anchors | Avoid independent arbitrary item definitions in every team | Can understate genuine measurement heterogeneity; small logit perturbations and ordinal means may or may not produce desired organization-level variation. |
| Unit item variance | Separates conditional marginals from loading parameters | Changes original latent variance distribution; actual ordinal scores and tail frequencies can change. |
| Common-factor influence | Preserves original average-association premise without hierarchy groups | General association may still dominate many items. This model is not a validated multidimensional employee instrument. |
| Temporal simplification | Original stable/annual ratios retained explicitly | Flat nonzero-lag factor correlations, annual item mean noise and no turnover are prototype assumptions, not fitted trajectories. |
| Sample/ordinal dependence | Classical Fisher/Welch calculations remain unchanged | Validity under ordinal, clustered and reused-reference data is not established by synthesis. No adjustment or alternative estimator is introduced. |
| Managerial usefulness | Distinct pairs have distinct IDs/progress under current decisions | Multiple pairs need not be independent managerial issues. Data synthesis alone does not resolve review prioritization. |
| Historical isolation | Dataset-independent IDs can refer to changed evidence | No activation/migration. Future activation would need separate version isolation/history protection approval, per V3 report §11. |

Every number here is either an existing observed diagnostic, an original documented generator parameter, a labeled proposal or a deterministic mathematical result. None is evidence that an ungenerated candidate satisfies the intended manager experience.

## 11. Official rules and protected-file verification

The proposed design leaves **all existing datasets and production behavior unchanged**. Any later downstream evaluation must preserve two-sided Welch, Pearson, independent-correlation Fisher p≤.05 without a practical-difference gate or multiple-testing correction, fixed alpha=.05, strict Connected r>.75, significant same-direction scores, all three trio edges, internal qualification retention, Connected precedence, contained-pair suppression, independent overlapping trios, Score coverage/progress rules, Q00 exclusion from composites, stable IDs and all notes/completion/history. Counterfactual .70/.725 gates stay downstream only. The benchmark and GWU/RAG configuration never enter generation.

Before this document was created, SHA256 fingerprints were captured for **235 existing files**, including prior documentation/analysis, datasets/candidates/benchmark, original generators/notebooks, production backend/frontend, tests, RAG resources, build/start inputs and existing SQLite files. The final comparison must show the same bytes and only this new specification document added in the inspected locations. No credential values or credential files were inspected.

**Final preservation verification: PASS.** All **235 pre-existing file hashes matched**; no existing path was missing or changed. The only addition in the inspected project areas is `docs/DATA_SYNTHESIS_MINIMAL_MODEL_SPECIFICATION.md`. The checked SQLite database/sidecar bytes, earlier analysis outputs, prior specifications and protected source remain unchanged.

Selected unchanged SHA256 evidence:

| File | Before = after SHA256 |
| --- | --- |
| Original Willowmere `outputs/synthetic_engagement.csv` | `e5bda07f1a710e5cc01f217cad4d233c32daf7c6e70724e0f0751d01517fc02c` |
| V2 `outputs/synthetic_engagement.csv` | `c3e8fe506c16059fcabb10900224c6015cc63fa01764a4f5dc637cd7f165b149` |
| V3 `outputs/synthetic_engagement.csv` | `740563ddae11f13879f4559801d5f2960c1e883394c3359c0a880e2b35659c15` |
| Healthcare benchmark `outputs/synthetic_engagement.csv` | `1b24bc7b653c8264c556c9e8c58d119bf81fdf8452a7294c83232cc8cade8613` |
| `runtime/iq12.sqlite3` | `18c92aa107826153a61f844b650eeb0dcfad4ee8521539cbaccf94b1c6727cf5` |

No generator code, candidate data, extra analysis file, dependency or configuration was created. Deterministic quadrature and closed-form calculations used zero random draws, no old response values and no benchmark inputs. These are specification checks, not tests of a generated candidate or live application.

### Mathematical verification performed

- Independent 40×40 and 80×80 Gauss–Legendre/Gauss–Hermite quadrature agreed on the original standardized loading moments at displayed precision.
- Verified the primary Beta mean/variance formula, symmetric secondary budget and expected pair mean/variance algebra. Analytical K=4/6/12 comparisons all retain E[ρ]=.71368915 without generating item parameters or responses.
- Independently integrated the proposed joint loading distribution using 24 Gauss–Jacobi nodes for Beta loadings and 8 Gauss–Legendre nodes for uniform secondary directions, then their deterministic pair-product weights. Mean/variance, E[λβ]=0 and E[β²]=B_ref agreed with the formulas to absolute tolerance 1e−13 at K=4,6,12. These numerical integration nodes are not employees, synthetic answers or random draws.
- Verified a<1 and positive residual lower bounds for each illustrative K; at the proposed K=6 the bound is .02168986.
- Checked unit diagonal and positive eigenvalues in deterministic three-coordinate boundary/center covariance examples; the positive-diagonal-residual proof above establishes validity for any permitted 13-item realization without sampling one.
- Verified original factor/residual persistence ratios and the implied central average conditional latent item persistence.
- Analytic category probabilities at M=.35 are positive and sum to one. No observed marginal or correlation was forced to those values.

All relevant data-integrity, realized covariance, future statistical and browser tests remain **not run/not applicable** because no new generator/data/application change exists. Existing pass counts from prior phases are not presented as validation of this optional model.

## 12. Final decision and stop boundary

**Retain V2 as the inactive candidate for review; do not proceed automatically with a new experimental candidate.** It already demonstrates improved correlation diversity and more Connected patterns under unchanged methodology. Approval to use it in the application would be a separate decision; the active Original stays unchanged.

The minimal model is available as a narrowly justified experiment **only if** the team specifically wants fresh responses or to test whether wider loading variation at the original expected latent association adds value. It addresses that generative limitation, not an assumed need to reduce Unique counts or maximize trios. Its new parameters and expected behavior have not been empirically validated.

**Stop after this specification. No generator implementation, seed search, response generation, dataset activation, migration, API call, Git operation or deployment is authorized or performed. Wait for explicit approval before any next phase.**
