# Render alignment with the current local V2 application — November 8, 2026

## Authorization and target

The user explicitly requested that the existing Render application match the
current normal local V2 application. Existing target only:

- GitHub: `norhelia-ea/IQ12-Group05`, branch `main`.
- Render: `IQ12-Group05`, `srv-dbe9a33ncjis73dft9pg`.
- URL: https://iq12-group05.onrender.com

The user confirmed that deployment is initiated manually in their Render
Dashboard. This preparation can update GitHub but does not itself prove a hosted
deploy. No new service/repository or billing/storage change is required.

## Exact scope

- Render build and start explicitly select `validated-v2`, just like `./start.sh`.
- Remove only the previous restriction preventing the approved V2 profile on
  Render. Policy values, statistical algorithms, identity format and data remain
  unchanged: Welch two-sided p ≤ .05; Connected strict positive r > .70 on every
  edge; Unique independent Fisher with BH-FDR q ≤ .05 over all 78 comparisons.
- Preserve V2 isolation under `runtime/local-v2/iq12.sqlite3` and its separate
  session cookie. Do not copy, reinterpret or delete Original records or upload
  the Mac database. Each host continues to have its own records.
- Include the latest automatic five-category Score Analysis notes, interactive
  legend hint and percentile-circle fix, alongside existing reports and other
  working functionality.
- Preflight checks the four V2 CSVs as well as the eight preserved
  Original/Benchmark CSVs, and the existing 185-chunk reference index. It does
  not request embeddings or generate another dataset.
- Health exposes safe profile/policy/dataset fingerprints and Render's supplied
  Git commit SHA, allowing actual release verification without an AI call.

## Preservation boundary

The earlier explicit approval to use Render Free with ephemeral SQLite remains
in effect. Deploys/restarts can discard hosted notes, progress and history. There
is no authenticated Render shell/API/backup access available in this session;
no hosted database export is claimed. This release avoids application-level
reset/delete/migration of Original state but cannot preserve an ephemeral
filesystem across a platform replacement. Existing local history is untouched.

Same application/data/methodology does not mean the same database contents on
two independent hosts. Do not transfer a completion merely because the canonical
finding ID appears in both Original and V2. If recovery is required, keep any
backup private and separate; never commit SQLite or credentials.

## Expected verification

`tests/fixtures/validated_v2_context_counts.csv` contains the existing validated
55 aggregate inventories, not new employee responses. The deployment regression
selects V2 with `RENDER=true` in a separate process and compares every recorded
metric in every team/year, alongside policy/path isolation and these totals:

| Measure | Expected |
|---|---:|
| Displayed Score Differences | 382 |
| Displayed Unique Relationships | 584 |
| Displayed Connected Strengths | 58 |
| Displayed Connected Weaknesses | 71 |
| Displayed Connected trios | 55 |
| Distinct progress items | 792 |
| Nursing 2026 distinct progress | 22 |

For Nursing 2026: 19 displayed Unique, 2 Strength trios, 1 Weakness pair; all 12
Score Differences remain visible without additional progress items. Original's
41-item result is not the approved hosted V2 outcome.

## Manual deployment and acceptance

After GitHub has the verified release:

1. In the **existing IQ12-Group05 service**, use **Manual Deploy → Deploy latest
   commit**. No build-cache clearing, environment-key change or new service is
   required. Keep build `bash scripts/render-build.sh`, start
   `bash scripts/render-start.sh`, root blank and health `/api/health`.
2. Wait for Render to report **Live**. Refresh the application; V2 uses a distinct
   session cookie, so choosing a manager profile again can be necessary.
3. Check `/api/health`: `local_profile` must be `validated-v2`; Connected cutoff
   `.70`; BH family 78/q `.05`; release SHA must match GitHub. Dataset hashes must
   match the unchanged local V2 and benchmark files.
4. Compare Nursing 2026 and all 55 inventories to the versioned reference. Check
   Home, Score Analysis, Engagement Progress, two/trio visibility, independent
   progress and reports/navigation. Do not run destructive status/notes resets.
5. GWU configuration and RAG assets are preserved. Deployment preflight verifies
   reference assets and configured key presence, not live authentication or AI
   output quality. No new live GWU request is part of offline validation; any
   hosted generation must be separately authorized or performed by the manager.

No hosted success is claimed until the manual deployment has actually occurred
and the public/backend checks have passed. Final test results and the pushed
commit are supplied in the handoff after verification.

## Completed local verification

- Full Python suite: **279 passed**.
- Final full Chrome suite: **65 passed, 1 optional persisted-output fixture skipped**.
- TypeScript/Vite production build and shell syntax checks passed.
- Hosted-mode HTTPS API tested in an isolated V2 database: all 55 inventories and
  progress denominators match the previously validated reference, including
  Nursing 2026 = 22. Six focused deployment checks passed after adding that API
  coverage.
- Preflight passed: 12 CSVs, 185 reference chunks, 1,536 embedding dimensions,
  zero API requests. Original/V2/benchmark survey hashes are unchanged.
- Changed release files were scanned without printing values; the sole flag is
  the existing deliberately invalid URL fixture, not a real credential.
- One initial browser failure was an offline route-callback teardown race. The
  test now drains pending handlers; the complete final suite passed. This did not
  require a production report/AI behavior change.

These are local acceptance results. The user's manual Render deployment and
subsequent hosted verification remain pending at the time of this commit.

## Modified deployment files

`backend/iq12/config.py`, `backend/iq12/contracts.py` (documentation only),
`backend/iq12/main.py` (safe release identity), `scripts/render-build.sh`,
`scripts/render-start.sh`, `scripts/check_deployment.py`, `tests/test_deployment.py`,
`tests/fixtures/validated_v2_context_counts.csv`, README and Render documentation.
The release additionally includes previously completed, unpushed frontend changes
and their tests. Original/V2/benchmark response files, statistical algorithms,
RAG corpus/index, credentials and existing databases are not edited.

References: https://render.com/docs/deploys and
https://render.com/docs/environment-variables
