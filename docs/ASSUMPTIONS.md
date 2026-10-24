# Implementation assumptions and source precedence

The user's authorization to build independently supersedes earlier requirements to obtain approval at every generation/development step. Existing Goal Prompt, source documents and connectivity notebook are unchanged. Statistical formulas, detection thresholds and dataset schemas follow the Goal Prompt.

## Statistical methodology

- Score Difference: two-sided Welch independent-samples comparison of individual responses, same survey year.
- Connected Strength/Weakness: every included question above/below its benchmark, every pairwise **positive r strictly > .70**. No score-test qualification gate and no Fisher qualification.
- Unique Relationship: pairwise independent-correlation Fisher r-to-z; no bootstrap or multiple-comparison correction, following the explicit Goal Prompt override.
- Benchmark means/correlations pool individual responses from the 20 independent organizations in the same year. Willowmere never enters the benchmark. Pooling does not establish causal inference or eliminate organizational clustering limitations.
- α tiers remain .05, .10, .15 and .20. The operational coverage policy uses the strictest tier attaining at least two findings for questions for which that target is achievable within the permitted ladder. Questions that cannot reach two at any tier do not alone force a relaxation; their shortfalls are retained in QA. This reconciles §4.2 with §8's explicit acceptance of uneven/zero coverage. Counts greater than four are neither removed nor treated as a mandate to tune data.
- Constant items, insufficient sample sizes and exact perfect correlations yield explicit non-evaluable evidence where the formula is undefined; correlations are not silently clipped to create Fisher detections.
- Percentiles follow the Features document's midrank rule: 20 equally weighted organization means for all-team views, or 20 exact-role team means for a selected team. Overall score uses Q01–Q12. Detection benchmark weighting is intentionally different.

## Data generation

- Willowmere seed: 12022026. Benchmark seed: 22022026. No responses, fitted parameters or outcome-calibration information crosses between tasks.
- Willowmere team allocation follows the canonical team order: 220, 130, 125, 85, 75, 65, 80, 55, 45, 60, 60, totaling exactly 1,000.
- Benchmark organization sizes are independently sampled integers from 800–1,200. Varied team allocations use a Dirichlet/multinomial staffing allocation with a minimum of 20 employees per team. Actual total is 20,069 employees, not forced to a detector outcome.
- Both generators use the same documented population assumptions with independent random draws. Persistent employee factors, independent item residuals, team/organization variation, modest annual changes and ordinal cut points produce complete 1–5 responses. Loadings are exchangeable random draws, not Gallup-hierarchy factors or named question-pair targets.
- Q00 is generated as its own item with independent residual variation; it may share general engagement influences. It is never computed from Q01–Q12.
- Benchmark baseline ages are rounded draws from a normal distribution (mean 40, standard deviation 11) clipped to 18–66 in 2022, then increase one year per wave. Willowmere has no age field, preserving the exact schema. No demographic app feature is implemented.
- Five complete waves, 2022–2026, stable employee and team assignments, no turnover or missingness. Each task writes only its four specified CSVs.
- No regeneration or parameter selection based on correlation, significance, detection or percentile results. Unit-test fixtures with planted known results remain separate from demo data.

## Manager workflow and issue accounting

- Initial selection opens score comparison; relationships follow through Next Pattern. All qualifying findings are retained and browseable.
- A connected pair contained within a same-type trio shares that trio's tracked issue; overlapping trios remain separate. Lower-priority score/unique representations map to a containing connected pattern. A sign-reversed Unique Relationship remains distinct. A standalone score can share a containing Unique Relationship issue. Deterministic ordering resolves multiple possible parents; a shared question alone never merges connected trios.
- Overall progress is addressed distinct issues divided by all distinct issues. Question progress uses distinct issues involving that question. Zero issues means no findings to address, not a fabricated completed task. All representations of an issue share status.
- Status/feedback is shared by authorized managers for that team/year, can be reopened, and retains a timestamped change history. New survey years do not inherit completed status.
- The cross-team manager can view internal evidence. Team managers see only granted-team results. This access rule is a documented prototype choice, not an enterprise identity solution.
- All score panels follow selected scope/year; changes compare the immediately previous survey wave. 2022 displays no previous wave. No selectable nonadjacent lookback, forecast, Question Roadmap or Action Manager is implemented.
- Gauge intervals are [1,3), [3,4), [4,5], aligning the explicit engagement-level definitions and correcting the contradictory gauge typo. Engagement levels are prototype rules based on Q01–Q12 means, not Gallup's proprietary classification algorithm.

## AI behavior

- GWU `gw-sb-05` only; `GW_AZURE_OPENAI_KEY` stays server-side. Environment lookup takes precedence over an IQ12-specific macOS Keychain fallback. The existing key was registered securely in Keychain to support independent Terminal/VS Code launches; no new API key, plaintext credential file, or Codex configuration change is involved. Credentials are never logged or returned to the browser.
- Responses API `gpt-5-mini`, API version `2025-03-01-preview`, minimal reasoning, 4,000 output-token budget for explanations; 3,000 for chat. Embeddings use `text-embedding-3-small`.
- AI generation is explicit, not triggered by navigation or Home. Refresh intentionally requests new output. Valid explanation caches include facts, feedback, corpus fingerprint, model and prompt version; no mocked text substitutes for missing API access.
- Feedback is qualitative context, not proof of cause or improvement. Potential Impact is qualitative. The AI must not generate numeric uplift forecasts, manager-facing significance labels or unsupported citations.
- Suggestions are exactly three distinct strings and should be direct, exploratory and free of causal assumptions. Provider constraints validate structure and citation IDs; they do not prove every research claim or guarantee ideal question quality. Human review and a broader evaluation set remain appropriate before production use.
