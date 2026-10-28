# Existing Render Web Service

Deployment target: existing **IQ12-Group05**, service
`srv-dbe9a33ncjis73dft9pg`, branch `main`,
<https://iq12-group05.onrender.com>. Do not create another service.
The October 28 update is held pending a persistence decision and secure
access to the existing service. See [deployment update report](DEPLOYMENT_UPDATE_REPORT.md).

This configuration hosts the compiled React frontend and FastAPI API in one
Python service. Vite runs only during the build. FastAPI serves `frontend/dist`
and the existing relative `/api` routes at the same HTTPS origin. No Vite dev
server or separate frontend service is needed.

This repository includes the deployment configuration and reference assets.
Publishing this configuration does not authorize a Render deployment; keep
Auto-Deploy off until deployment is explicitly authorized.

## Dashboard fields

| Field | Value |
| --- | --- |
| Service type | Web Service |
| Repository | `norhelia-ea/IQ12-Group05` (connect through the Git provider for private access) |
| Branch | `main` |
| Name | Existing `IQ12-Group05` |
| Language / Runtime | Python 3 |
| Root Directory | Leave blank: repository root, not `backend` or `frontend` |
| Build Command | `bash scripts/render-build.sh` |
| Start Command | `bash scripts/render-start.sh` |
| Instance type | Verify existing plan; Free cannot preserve SQLite. Await storage approval before changing or deploying. |
| Health Check Path | `/api/health` |
| Auto-Deploy | Off until an intentional deployment is authorized |

The tracked `.python-version` and `.node-version` pin Python `3.11.16` and Node
`26.9.0`, matching local validation. Render's Python runtime also includes Node
and npm. The build uses a runtime-only Linux-compatible Python dependency lock,
then `npm ci --include=dev` and the production TypeScript/Vite build. Notebook,
test, and macOS-only packages are excluded from the hosted Python install.

## Environment variables

| Variable | What to configure |
| --- | --- |
| `GW_AZURE_OPENAI_KEY` | Required secret: enter the existing authorized key directly in Render's secure environment settings. Never put it in source, frontend settings, command arguments, or documentation. The Mac Keychain is not available on Render. |
| `PYTHON_VERSION` | Optional explicit dashboard override: `3.11.16`; otherwise the tracked version file supplies it. Remove any incompatible existing override. |
| `NODE_VERSION` | Optional explicit dashboard override: `26.9.0`; otherwise the tracked version file supplies it. Remove any incompatible existing override. |
| `APP_ORIGIN` | Optional, only for a custom domain: its exact HTTPS origin, without a path. Leave unset for the standard Render URL. |

Render supplies `PORT`, `RENDER=true`, and `RENDER_EXTERNAL_URL` automatically.
Do not manually set these. The startup script binds `0.0.0.0:$PORT` (fallback
10000 for local checks) with exactly one worker. The origin check accepts the
exact Render URL, and session cookies use Secure, HttpOnly and SameSite Strict.
Unrelated origins remain rejected; no wildcard CORS is introduced.

The scripts set `IQ12_RAG_DIR` to the absolute `knowledge/index` directory.
The startup script limits numerical-library threads to one. Neither requires
dashboard configuration. The backend endpoint remains fixed to
`https://gw-sb-05.openai.azure.com/`; no endpoint, deployment-name, or API-version
environment variable is required. Do not add a `VITE_` credential variable. The
build removes `GW_AZURE_OPENAI_KEY` from the npm subprocess environment and the
frontend bundle contains no credential. No `.env` file is required or loaded.

## Datasets and RAG availability

All eight synthetic CSV files are already versioned. The build and every startup
verify their SHA-256 hashes against `data_generation/MANIFEST.json`; neither
generates nor edits datasets.

`knowledge/index/` contains a reference-only copy of the existing validated
`rag-chunks.json` and `rag-vectors.npy`, plus a checksum/provenance manifest.
The 185 passages were compared exactly with newly extracted text and metadata
from the ten curated PDFs. The matrix contains 185 normalized 1,536-dimensional
vectors from the existing `text-embedding-3-small` index. No conversations,
feedback, sessions, keys, or local databases are included.

Preflight verifies the artifact checksums, embedding shape/finite values/norms,
and the original corpus fingerprint, which reads every curated PDF. Original
reference PDFs remain at their existing versioned paths for source links. The
build fails on missing or stale assets instead of silently deploying without RAG.
Neither build, startup, health checks nor deployment tests call Azure. Normal
user-triggered AI actions still use the real existing GWU integration and RAG.
Index rebuilding remains an explicit separate operation, never a deployment step.
If the corpus changes, deliberately rebuild and review an index before updating
the packaged artifacts and their manifest; do not just change the checksums.

## Free-plan persistence and access limits

Render Free services sleep after 15 minutes without inbound traffic and can take
about a minute to wake. Their filesystem is ephemeral, and Free services cannot
attach persistent disks. Runtime SQLite changes can disappear on spin-down,
restart, or redeploy. Consequently saved chats, notes, addressed status, access
grants, sessions, and AI caches are temporary; cache loss can cause later explicit
AI actions to generate again. No development database is shipped. Versioned
datasets, PDFs, and the packaged index return with the deployed application.
Durable state requires a later approved persistent database/storage solution;
this preparation does not migrate SQLite or claim durable Free hosting.

Use this as a controlled demonstration. The current manager profile selector
is a demonstration mechanism, not authenticated production identity. A private
GitHub repository does not make the Render web URL private. Real deployment
access control would be a separate application change.

## Original deployment-preparation verification (historical)

The following results describe the earlier deployment preparation. Current
release checks are recorded in [deployment update report](DEPLOYMENT_UPDATE_REPORT.md).

- 55 Python tests passed, including hosted HTTPS session cookies, exact allowed
  origins, unrelated-origin rejection, no-secret configuration errors, offline
  packaged-index validation, and the assigned-port/one-worker startup contract.
- TypeScript and Vite production build passed; shell syntax checks passed.
- The complete build script also passed in a clean temporary copy without any
  local `runtime/` files or Azure credential. `pip check` found no broken
  requirements. npm emitted a non-blocking install-script warning for optional
  macOS-only `fsevents`; the build succeeded and that package is not required on
  Render's Linux runtime.
- Download/resolution of all 28 pinned deployment packages as Python 3.11 Linux
  x86-64 binary/universal wheels passed, without installing them into the Mac
  environment. Render's native runtime uses Debian 12. No local Docker/Linux
  runtime was available, so this is dependency compatibility validation, not an
  actual Linux service execution.
- One FastAPI instance served health, production HTML/JS/CSS, session selection,
  bootstrap, score analysis, detections, and an original reference PDF successfully
  in an isolated offline smoke test. The real local SQLite file was untouched.
- Eight synthetic checksums and all 185 reference passages/embedding dimensions
  passed preflight. No Azure requests were made.
- Loading data and filling all 55 team/year analysis-cache entries peaked at
  about 234 MiB RSS on this Mac. This is a useful local baseline, not a guarantee
  for Render's 512 MiB instance or simultaneous traffic; use one worker and
  review actual memory after a separately authorized deployment.

The health route is a liveness check, not an Azure connectivity test. Startup
requires the secret to be present but does not authenticate it remotely. Actual
Render build/start, memory, HTTPS/browser behavior, and outbound GWU connectivity
remain to be verified after deployment is separately authorized.

Sources: [Render native runtimes](https://render.com/docs/native-runtimes),
[web service configuration and PORT](https://render.com/docs/web-services),
[default environment variables](https://render.com/docs/environment-variables),
[Python versions](https://render.com/docs/python-version),
[Node versions](https://render.com/docs/node-version),
[Free service limits](https://render.com/docs/free).
