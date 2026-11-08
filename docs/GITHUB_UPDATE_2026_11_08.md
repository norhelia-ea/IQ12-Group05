# GitHub update — November 8, 2026

## Scope

Update only the existing private repository `norhelia-ea/IQ12-Group05`, branch
`main`, based on `731f3b264b138cd0b20c4c5042d803336c419186`. No force push,
history replacement, new repository, Render action or GWU request is authorized
by this release. The commit includes `[skip render]` to suppress linked automatic
deployment. Local and remote main matched before preparation.

## Included

- Current React/FastAPI source, statistical profile support and stable identities.
- Approved local V2 synthetic CSVs and provenance; original and benchmark data
  remain unchanged. The inactive minimal-model synthetic inputs and latent arrays
  are included because frozen reproduction tests require them.
- Daily Tip, Team Performance selection, accessibility and workflow styling,
  AI/RAG response-quality improvements and audience-specific reports with
  measured page-limited printing.
- Source tests, generation/analysis scripts, secret-free configuration templates,
  requirements/locks, existing packaged RAG reference index and documentation.

## Excluded and preserved locally

`.gitignore` excludes credentials and private environment/configuration files,
Python/Node environments, runtime SQLite and journals, Saved Notes/chat/history,
local assistant state, compiled frontend, caches, browser screenshots and private
validation captures. Root `analysis/` includes saved GWU output/feedback captures
and is deliberately not published. Research/preview captures and backups under
`data_generation/willowmere/analysis/` and bulky candidate analyses remain local.
Exclusion does not delete or rewrite any local files.

Some implementation reports refer to those local-only evidence paths; they are
not required to run the application. The source reproduction/regression inputs
needed by the ordinary test suite are included independently.

## Validation

The application checkpoint immediately preceding release passed 277 Python
tests, 58 Chrome tests (1 optional saved-output test skipped), and the
TypeScript/Vite build. Its extra targeted pagination regressions passed on Letter
and A4 for team/organization reports at two and six pages. Previously captured
real GWU report text was replayed offline; no fresh AI acceptance is claimed.

The first source-only copy exposed three test-portability failures: a RAG test
assumed an ignored runtime index, and two parameterized cases called `samefile`
on a production SQLite path that correctly does not exist in a fresh clone.
The tests now select the packaged reference index and compare isolation paths
without requiring a shipped database. Application logic is unchanged.

Release preparation additionally scans candidate source, notebooks, Office/PDF
text and binary filenames for credentials without logging matched values,
checks forbidden Git paths, builds a temporary source-only copy and runs its
offline Python suite and packaged deployment preflight.

Final preparation results:

- **277 / 277 Python tests passed from the source-only copy** after the test
  portability corrections; no runtime database/index was copied in.
- **TypeScript/Vite build passed** from that same copy.
- **All 55 local V2 team/year inventories match** the previously validated
  activation: 382 Score Differences, 584 displayed Unique, 58 Connected Strength,
  71 Connected Weakness, 55 displayed trios and 792 distinct progress items.
- Packaged deployment preflight passed: 8 original/benchmark CSV checksums,
  185 RAG chunks and 1,536 embedding dimensions; no API request.
- Credential scan reviewed the complete candidate tree (233 files including this
  final document). Its single flag is the deliberately invalid URL fixture in
  `tests/test_deployment.py:29`, not a real credential. Changed final documents
  and corrected tests were separately rescanned. No secret values were logged.
- No forbidden database, private environment, credential, runtime, dependency or
  captured-conversation path is staged. Synthetic inputs were preserved exactly.

The actual pushed commit hash is provided in the user handoff; no deployment is
claimed by these checks.

## Before a later Render update

The local launcher selects `validated-v2`, but `scripts/render-start.sh` still
uses `original`. `config.py` explicitly prevents `validated-v2` on Render. This
GitHub release intentionally does not remove that restriction or silently change
hosted statistical methodology. Deploying it as-is would update features while
retaining original hosted qualification/data. Separately authorize the intended
hosted profile before deployment if it must match the active local V2 profile.

The existing service remains `IQ12-Group05` (`srv-dbe9a33ncjis73dft9pg`). SQLite on
Render Free is ephemeral, as previously accepted for the academic demo. No hosted
notes/history backup or persistence guarantee is established by a GitHub push.
Use the existing service and securely preserve recoverable hosted records before
any separately approved deploy. Never upload SQLite or credentials to GitHub.

Render skip-marker behavior: <https://render.com/docs/deploys#skipping-an-auto-deploy>.
