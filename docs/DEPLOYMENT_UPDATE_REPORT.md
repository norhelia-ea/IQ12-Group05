# Existing-service update: October 28, 2026

## Target and release boundary

- Repository: <https://github.com/norhelia-ea/IQ12-Group05>, branch `main`.
- Existing Render service: **IQ12-Group05**, `srv-dbe9a33ncjis73dft9pg`,
  <https://iq12-group05.onrender.com>.
- Local base and remote `main` were both verified as
  `d82e1baf6d21caa31549a8a2c54a23d3caab219f` before release preparation.
- The release includes the completed v2 implementation, source requirements,
  documentation, tests, reproducible generators, reviewed synthetic datasets,
  and packaged reference-only RAG index. Existing architecture is retained.
- The release commit uses `[skip render]` so updating GitHub does not initiate
  the linked Render auto-deploy. The final handoff supplies the actual pushed
  commit hash and remote verification result.
- Deployment is held for the user's expressly required storage approval.
  No new repository/service is created; IQ12 Old/v1 is untouched.

## Checks performed on this release

| Check | Result |
| --- | --- |
| Local Python regression suite | 140 passed |
| TypeScript/Vite production build | Passed |
| Deployment asset preflight | 8 synthetic CSVs; 185 RAG passages; 1,536 embedding dimensions; passed |
| Secret review | Candidate text, notebooks, DOCX XML, PDF text and file paths scanned; one false positive is the deliberately invalid URL in `tests/test_deployment.py::test_invalid_custom_origin_rejected_without_echoing_value` |
| Local SQLite preservation | Consistent private backup; SQLite integrity check and logical comparison passed; source byte checksum unchanged |
| Hosted SQLite preservation | Not verified or backed up: authenticated Render access unavailable |
| New GWU requests during release preparation | None |

The private local backup and scan evidence are excluded under `runtime/`.
The local backup is **not** a backup of hosted records. Credentials, local
databases, Saved Notes/chat history, caches, virtual environments, dependencies,
test artifacts and compiled frontend output are excluded from Git. The build
recreates frontend output. Statistical response files are preserved; previously
approved question-category metadata corrections are included.

Earlier AI acceptance is recorded in [V2_LIVE_AI_VALIDATION.md](V2_LIVE_AI_VALIDATION.md).
Those local results do not establish that the existing hosted service is healthy
or that its configured credential is valid. Current requirement coverage and
remaining human acceptance are in [V2_REQUIREMENTS_VERIFICATION.md](V2_REQUIREMENTS_VERIFICATION.md).

## Why deployment must wait

`backend/iq12/config.py` defines runtime state under the repository's `runtime/`;
`backend/iq12/storage.py::Store` defaults to `runtime/iq12.sqlite3`. Notes,
completion/progress, sessions, chat, AI caches and historical snapshots reside
there. Additive v2 migrations preserve legacy records and create a pre-upgrade
backup, but both database and backup remain on the same ephemeral filesystem
unless durable storage is configured.

[Render Free](https://render.com/docs/free) cannot attach persistent disks and
does not preserve filesystem changes across restarts/redeploys/spin-down.
Therefore an ordinary deploy could erase existing hosted records before the
application migration or backup runs. The service's actual current plan, disk
mount, deployed commit and auto-deploy setting could not be inspected: no
authenticated Render integration, CLI or API credential is available here.
Do not infer these settings from repository files or the service ID.

## Storage choices requiring approval

| Choice | Consequence and prerequisites |
| --- | --- |
| Upgrade the existing service and attach a persistent disk | Smallest storage change for this single-instance SQLite application. Proposed mount `/opt/render/project/src/runtime` matches current paths; packaged RAG stays separate under `knowledge/index`. Paid resources require approval. Recover and securely back up current hosted state **before** changing the service; restore and validate on the disk. This does not retroactively recover already-lost data. |
| Keep the existing web service on Free and use a durable external database | Requires approved storage-adapter implementation, migration, preservation tests and database provisioning/access. Current code does not support a PostgreSQL URL as a configuration-only change. Render Free PostgreSQL expires after 30 days and is not a durable long-term alternative. |
| Continue Free with ephemeral SQLite | Resettable demonstration only. Requires explicit acceptance that hosted records can disappear; it cannot meet a guarantee of preserving history. Back up recoverable hosted state first. |

[Adding a Render disk triggers a deploy](https://render.com/docs/disks), so even
attaching storage must wait until the existing-state recovery plan is settled.
Free service shell/SSH limitations may constrain recovery. No full hosted-history
export has been established; do not promise recovery without first verifying a
secure extraction route. Do not publish a database-download endpoint or upload
local databases to GitHub as a workaround.

## Existing build and start settings

- Repository root directory: blank.
- Build: `bash scripts/render-build.sh`.
- Start: `bash scripts/render-start.sh`.
- Health: `/api/health`.
- One FastAPI process serves the compiled frontend and API on `0.0.0.0:$PORT`.
- Required backend secret: `GW_AZURE_OPENAI_KEY`, configured securely on the
  existing service; no frontend key or Codex configuration change.
- Runtime/version and origin details: [RENDER.md](RENDER.md).

[Render's deploy skip marker](https://render.com/docs/deploys) holds the linked
auto-deploy for this release. It does not lock the service against an independent
manual deploy; leave dashboard deployment actions untouched until approval.

## Verification still required after storage approval

1. Obtain secure access to the existing service and verify plan, disk, secret
   presence, deployed commit and auto-deploy settings without logging values.
2. Securely extract recoverable hosted SQLite state before any redeploy;
   validate integrity and historical record identities/counts. Preserve the
   original backup privately. If extraction is unavailable, report that blocker
   rather than silently replacing history with a new or local database.
3. Implement only the approved storage option; migrate/restore before acceptance.
   Deploy the specific approved commit to the existing service.
4. Check actual Linux build/start, assigned port, HTTPS/static assets, reference
   PDFs, packaged RAG, health, manager workflows and unchanged statistical results.
5. Verify restored Saved Notes, progress and snapshots; verify persistence across
   a controlled restart only after durable storage is established.
6. Make a small set of real hosted GWU checks covering Detection Details,
   Suggested Questions, Chat and note-aware regeneration; check saved-snapshot
   restoration/cache reuse without additional API calls. Keep test records
   separate from preserved historical records and report request usage.

No hosted deployment, hosted persistence test or hosted GWU connectivity success
is claimed in this report. Human Group 05 manager acceptance remains distinct
from technical release checks.
