# IQ12 2.0 — Documentation index

Navigation index created November 8, 2026; updated for the December final-deliverable organization. This index does not change requirements, approve decisions, or certify the version currently running on Render.

## Start here

- [Project README](../README.md): installation, startup, configuration and tests.
- [Final deliverable validation](FINAL_DELIVERABLE_VALIDATION.md): current checks, publication exclusions, and limits.
- [Render setup](RENDER.md): existing service configuration and storage limitations.
- [Local/Render V2 alignment](RENDER_V2_ALIGNMENT.md): intended alignment and verification boundary.
- [Architecture](ARCHITECTURE.md): application responsibilities and boundaries.
- [Approved Unique Relationship trios](UNIQUE_RELATIONSHIP_TRIOS.md): local extension, exact rules, counts, preservation and validation; not yet deployed by this task.

The authoritative Goal Prompt is [Goal Prompt v2](../Goal%20Prompting/IQ12_Codex_Goal_Promp%20v2.docx), read together with subsequent explicitly approved decisions. Earlier phase reports and audits can describe superseded configurations. Do not treat a historical report, its test count, or a proposed decision as proof of current behavior or approval.

## Production and operations

These are references for operations, not instructions to deploy automatically.

- [Render configuration](RENDER.md)
- [V2 alignment record](RENDER_V2_ALIGNMENT.md)
- [November 8 GitHub update record](GITHUB_UPDATE_2026_11_08.md)
- [Earlier deployment update report](DEPLOYMENT_UPDATE_REPORT.md)
- [Initial repository upload review](REPOSITORY_UPLOAD.md)
- [Backend credential startup fix](AI_CREDENTIAL_FIX.md)
- [Original environment assessment](../ENVIRONMENT.md)
- [Original connection test results](../CONNECTION_TEST_RESULTS.md)

## Requirements, decisions and verification

These records were written at different checkpoints. Consult their scope and date before using a status or pending decision as current.

- [Implementation assumptions and source precedence](ASSUMPTIONS.md)
- [Decision register](DECISION_REGISTER.md)
- [Implementation gap report](IMPLEMENTATION_GAP_REPORT.md)
- [Completion roadmap](COMPLETION_ROADMAP.md)
- [Team executive summary](TEAM_EXECUTIVE_SUMMARY.md)
- [Goal Prompt v2 verification matrix](V2_REQUIREMENTS_VERIFICATION.md)
- [Validation record](VALIDATION.md)
- [Earlier audit attachment](../Codex%20Assumption.docx)

## AI and manager workflows

- [Historical Detection Details / Suggested Questions 19.16 assessment](../archive/docs/previous_ai_reviews/AI_DETAILS_19_16_RELEASE_CANDIDATE.md): superseded review, retained as a comparison baseline.
- [Current Suggested Questions 19.22 implementation](SUGGESTED_QUESTIONS_V19_22.md): active local prompt and validation scope.
- [Definitive Details / Suggested Questions — Phase 1](DEFINITIVE_AI_DETAILS_PHASE1.md): candidate implemented and measured; not accepted for adoption. Current version remains the default.

- [AI-generated reports](AI_GENERATED_REPORTS.md)
- [AI response and Suggested Questions quality](AI_QUALITY_IMPROVEMENTS.md)
- [Suggested Questions validation correction](SUGGESTED_QUESTIONS_VALIDATION_FIX.md)
- [Automatic Score Analysis notes](AUTOMATIC_SCORE_ANALYSIS_NOTES.md)
- [Conversational chat behavior](CHAT_BEHAVIOR.md)
- [Chat readability and source presentation](CHAT_DISPLAY_FIX.md)
- [V2 live AI validation checkpoint](V2_LIVE_AI_VALIDATION.md)

## Visual design and accessibility

- [Basic visualization and text adjustments](BASIC_VISUALIZATION_TEXT_ADJUSTMENTS.md)
- [Basic adjustments: live local verification](BASIC_VISUALIZATION_LIVE_VERIFICATION.md)
- [Text accessibility implementation](OVERALL_TEXT_ACCESSIBILITY_IMPLEMENTATION.md)
- [Layout and typography readability](LAYOUT_READABILITY.md)
- [Accessibility evidence](accessibility-evidence/): local evidence; availability in a fresh clone is not guaranteed.

## Data synthesis and statistical research

These include audits, proposals and experiments. Their presence does not activate a dataset or statistical policy. In particular, do not infer the active configuration from an older report's thresholds or from a candidate folder name.

- [Statistical detection audit: Original, V2 and V3](STATISTICAL_DETECTION_AUDIT.md)
- [Varied-correlation candidate review](SYNTHETIC_DATA_VARIATION_CANDIDATE.md)
- [V3 fresh-response experiment](SYNTHETIC_DATA_VARIATION_V3.md)
- [V4 model specification](DATA_SYNTHESIS_V4_MODEL_SPECIFICATION.md)
- [Original synthesis requirement reassessment](DATA_SYNTHESIS_REQUIREMENT_REASSESSMENT.md)
- [Minimal model specification](DATA_SYNTHESIS_MINIMAL_MODEL_SPECIFICATION.md)
- [Minimal candidate results](DATA_SYNTHESIS_MINIMAL_CANDIDATE_RESULTS.md)
- [Generation scripts, notebooks and data](../data_generation/)
- [Additional local analysis evidence](../analysis/): some evidence is excluded from version control.

## Historical v2 implementation phases

These preserve the implementation history; they are not a replacement for the current code or later approved changes.

1. [Phase 1: contracts and preservation](V2_PHASE1_CONTRACTS.md)
2. [Phase 2: statistical qualification](V2_PHASE2_STATISTICS.md)
3. [Phase 3: display and progress](V2_PHASE3_PROGRESS.md)
4. [Phase 4: Saved Notes and AI history](V2_PHASE4_NOTES_AI.md)
5. [Phase 5: presentation](V2_PHASE5_PRESENTATION.md)
6. [Phase 6: validation](V2_PHASE6_VALIDATION.md)

- [Completion follow-up checkpoint](V2_COMPLETION_REPORT.md)

## Presentations

- [Historical presentations](../archive/presentations/): commercial proposals retained for reference. Proposed prices are not validated customer quotes or application requirements.

## Workspace map and preservation rules

| Location | Purpose | Organization boundary |
| --- | --- | --- |
| `frontend/`, `backend/` | Application source and build configuration | Keep existing paths. |
| `scripts/`, `tests/` | Operational helpers and regression checks | Keep existing paths and test fixtures. |
| `data_generation/` | Reproduction scripts, benchmark, Original and candidate data | Keep all dataset paths; do not regenerate or remove data during organization. |
| `knowledge/index/` | Packaged RAG index | Keep index and source references intact. |
| `Goal Prompting/`, `RAG Model Documents/` | Requirements and reference sources | Keep filenames and locations; some are referenced directly by code. |
| `runtime/`, including `runtime/local-v2/` | SQLite, Saved Notes, conversations, progress and local evidence | Do not relocate, reset or delete as cleanup. Local and hosted records are separate. |
| `docs/`, `analysis/` | Documentation and investigation evidence | Current guidance stays in `docs/`; private raw evaluation captures stay ignored in `analysis/`. |
| `archive/` | Superseded AI review and commercial presentation proposals | Historical provenance only; not an application or deployment input. |
| `frontend/frontend/test-results/` | Three local Team Performance screenshots found during this review | Test artifacts, not a second frontend. Left untouched. |

The December organization moved two historical presentation decks and one untracked superseded AI review into `archive/`; it did not move application files, datasets, databases, credentials, or RAG resources. See [archive README](../archive/README.md). A GitHub submission, if later completed, does not deploy Render by itself when the service is set to manual deployment; verify the service setting before relying on that separation.
