# Implementation assumptions and source precedence

## Live AI acceptance follow-up — October 28, 2026

The user expressly authorized further reasonable live testing on `gw-sb-05` and
fixes to problems found. See [the live validation report](V2_LIVE_AI_VALIDATION.md)
and [current matrix](V2_REQUIREMENTS_VERIFICATION.md). Earlier no-more-live-calls
statements below describe their historical checkpoint, not the current authorization.

- Keep `gpt-5-mini`, the existing Azure endpoint/version, secure credential accessor
  and zero SDK retries. Generation now uses medium reasoning; conversational chat
  uses low reasoning. Budgets remain 4,000/3,000 output tokens. These are output
  quality settings, not a change to statistical qualification or the application architecture.
- New prompt versions are `13-evidence-reviewed-details` and
  `12-evidence-reviewed-notes`. Existing historical snapshots stay immutable;
  revised current generations use separate cache identities.
- Give the model item-specific score-direction and measurement limits. Means do
  not establish event frequency, staff consensus or a causal explanation. Q05
  includes a supervisor **or anyone else at work**, rather than supervisors alone.
- For a relationship's three questions, give explicit item-theme pairs and
  distinct exploratory angles (example, contrast, existing practice). The AI
  writes the actual questions. For overlapping trios, prefer new edges and the
  full distinct combination rather than re-asking the shared pair alone.
  Clear causal/two-request constructions and unknown corrupt controls are rejected
  without replacement/retry. Known GWU NUL separators become spaces; U+0002 is
  repaired only in bounded English possessive/contraction-apostrophe positions.
  A narrow validator is not proof of every future sentence's meaning.
- Prefer an explicit Q00 measurement passage for single-item Q00 contexts when
  retrieved. Otherwise acknowledge general context only. Broad engagement studies
  cannot be renamed as direct research evidence about Q00 satisfaction. The corpus,
  chunks, vectors and source documents have not been changed.
- Exclude bibliography-only passages beginning with a References heading from
  new context. Study titles cannot establish study findings. New generation
  schema/instructions distinguish higher/lower Q11/Q12 ratings from event counts.
- Give the latest included manager note explicit qualitative prominence, using
  only the generation's captured IDs. All earlier notes remain context; a
  concurrently saved later note cannot contaminate an earlier snapshot.
- Overlap nonredundancy applies to detections. Grouped Score Analysis is descriptive
  and may reuse a relevant single-item question without failing that guard. Current
  overlapping detection context excludes superseded prompt-version wording; old
  snapshots remain stored, not deleted or remapped.
- Live validation uses private, ignored, isolated QA storage and synthetic notes.
  Only the existing backend handles credentials. Passing sampled checks does not
  constitute Group 05 approval or hosted-deployment verification.

## Completion follow-up — confirmed interpretations and approval

Current evidence: [V2_COMPLETION_REPORT.md](V2_COMPLETION_REPORT.md) and
[V2_REQUIREMENTS_VERIFICATION.md](V2_REQUIREMENTS_VERIFICATION.md).

- User explicitly answered **“Approve metadata-only correction”** on October28,
  2026. Only Individual→Individual Contribution metadata labels and corresponding
  notebook definitions/checksums changed. Private originals retained. No response,
  roster, qualification, progress or historical record was altered.
- The explicit All-teams default applies to the coordinator's first ordinary
  Score Analysis entry; explicit team-result links retain the intended team.
  Later visits keep intentional selection. Team managers cannot select All teams.
- Lookback means an earlier wave (default immediately previous), never an equal
  or future wave. Score/percentile/category changes use that comparison's own
  unrounded data/reference units.2022 has no earlier reference.
- Home progress, next conversations and activity follow selected team/year.
  Its comparison plot and heatmap retain all authorized rows, as their explicit
  written requirements specify; copy explains the distinction.
- Remaining diagnostic-tier language is implemented as read-only internal
  sensitivity for Welch/Fisher candidates. It cannot select alpha or relax
  Connected criteria. No methodological decision or threshold is reopened.
- Historical relationship view is descriptive annual Pearson comparison for
  the current pair/trio. It neither claims qualification in every wave nor
  transfers completion between survey years. The existing Pearson operation is
  shared with qualification, with identical all 55 numerical results.
- Score Analysis includes all scoped saved feedback/notes and manager user chat
  turns, attributed as context, excluding assistant text. Chat is not converted
  to Saved Notes and cannot complete a detection. Provider context-size failures
  remain explicit; context is no longer silently truncated at8000 characters.
- Overlap suggestions use latest compatible saved wording as untrusted prior
  text, not evidence. Exact repeats are rejected without retry; current cache
  reuse is not invalidated repeatedly by sibling generations. Semantic quality
  still requires real/human review; fixture passes are not that approval.
- New generated prose is display-formatted with team names/one decimal before
  storage; source IDs/facts/old exact snapshots are unchanged. Version7 keys
  isolate current guidance while retaining original snapshots/caches.
- No enterprise identity, PostgreSQL service or new deployment is inferred from
  this work. Render Free history persistence and actual hosted acceptance remain
  explicit constraints, not silently approved infrastructure choices.

The earlier recorded choices below are historical wherever this section or the
confirmed v2 rules supersede them.

## Phase 6 integration choices — October 28, 2026

Current evidence and remaining decisions are in
[Phase 6 validation](V2_PHASE6_VALIDATION.md) and the
[v2 requirements matrix](V2_REQUIREMENTS_VERIFICATION.md). These choices do not
reopen fixed .05 / strict positive .75 or the confirmed overlap/progress rules:

- Chat references the exact server-resolved, scope-checked immutable snapshot
  currently displayed. A UUID is accepted from the client, not trusted generated
  text or analytical numbers. A missing/other-scope snapshot is rejected before
  the provider; pre-snapshot legacy suggestion wording is not fabricated.
- Successful new details generation/refresh and chat append activity metadata to
  existing `events_v2`. Cache hits/failures do not create successful-generation
  events; interactions never change completion. Historical missing interactions
  are not backfilled. Home activity applies selected team/year; broader Home
  overview/recommendation filter semantics still require clarification.
- Home resumes a stable finding ID rather than selecting only its first question.
  Historical findings no longer displayed produce a clear preservation message;
  no status is assigned to another finding as a substitute.
- AI instructions now explicitly distinguish Connected versus Fisher qualification,
  require neutral noncausal explanations and coherent relationship questions, and
  supply team names/one-decimal prose guidance. Versioned cache keys preserve
  earlier output as history/previous output. Revised semantic quality remains
  unverified live because all 14 authorized requests were consumed; instructions
  and passing fixture tests do not establish output quality.
- Missing/invalid datasets produce a fixed actionable503 message instead of
  exposing internal validation details. No imputation or data rewrite occurs.

The matrix also records remaining exported hierarchy metadata, supporting Score
Analysis/Home requirements, historical relationship presentation, diagnostic-tier
wording and hosted preservation decisions. Existing code is not evidence of team
approval. Earlier recorded assumptions below remain historical where superseded.

**V2 status:** the original statistical assumptions below record the earlier v1
implementation. [Phase 2](V2_PHASE2_STATISTICS.md) supersedes adaptive alpha and
direction-only Connected qualification with fixed .05, strict r > .75 and an
all-item Welch gate. [Phase 3](V2_PHASE3_PROGRESS.md) activates the confirmed
overlap/progress rules documented in [the v2 contracts](V2_PHASE1_CONTRACTS.md).
Earlier issue-parent and sign-reversal assumptions below are historical, not
current policy. [Phase 4](V2_PHASE4_NOTES_AI.md) now implements Saved Notes,
automatic generation and immutable historical snapshots. Its report records
snapshot anchoring, legacy preservation and failure-recovery choices. [Phase 5](V2_PHASE5_PRESENTATION.md) now completes
the explicit v2 presentation updates; its report documents display-only colors,
rounding, protected metadata normalization and permission-aware heatmap behavior.
Phase 6 validation is recorded above; full v2 compliance is not yet signed off.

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
