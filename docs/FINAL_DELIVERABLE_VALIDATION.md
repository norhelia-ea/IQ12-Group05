# Final deliverable validation — December 3, 2026

## Scope and preservation

The current local application at `http://127.0.0.1:8001/` is the reference. Its `/api/health` returned HTTP 200 with `local_profile=validated-v2`, fixed alpha 0.05, Connected strict `r > 0.70`, Unique BH-FDR `q = 0.05` over 78 tests, and the expected Willowmere V2/benchmark hashes. The backend code selects GPT-5.4 and Detection Details/Suggested Questions prompt 19.22. This preparation did not make a GWU API request, regenerate datasets, edit RAG resources, change statistical criteria, or alter the user's local SQLite records. A private recovery copy of the preorganization working files and a SQLite backup was made outside the repository before editing.

## Completed checks

| Check | Result |
| --- | --- |
| Python regression suite | **361 collected; exit code 0** with the current working tree. No live GWU calls. |
| Frontend TypeScript and Vite production build | **Passed**; 1,577 modules transformed. |
| Deployment preflight | **Passed** with validated V2, 12 synthetic files, 185 RAG passages, 1,536 embedding dimensions, and zero API requests. |
| Python dependency health | `pip check`: **no broken requirements**. |
| Fresh Python 3.11 virtual environment | Installing `requirements-lock.txt` into a disposable `/private/tmp` environment **passed**. |
| Chrome browser suite, disposable offline backend | Initial run: **86 passed, 4 skipped, 2 failed** out of 92. One failure was a reproducible chat scroll issue; it was corrected with a one-line follow-latest guard. The other was a transient 5-second initial-load timeout. **Both focused tests passed on rerun** after the correction. The other 86 successes were not rerun after this isolated change. |
| Isolated source-copy setup | Copied all **276 staged source files** to `/private/tmp`, installed pinned Python dependencies in a fresh Python 3.11 virtual environment, ran offline `npm ci`, built TypeScript/Vite, and passed the V2 deployment preflight. The isolated `./start.sh --offline` served `/api/health` with HTTP 200 and the expected V2 policy/hashes. The isolated server was stopped; the user's port-8001 server was untouched. |
| Git whitespace check | **Passed** after removing one trailing-space issue in an AI test and normalizing the reviewer form. |
| Credential scan | High-confidence token/key scan of current tracked content, all **12 existing Git commits**, and all **30 staged paths** (including Office XML inside archived presentations) found **zero matches**. This is a pattern-based scan, not a guarantee against every possible secret format. |

The browser server used temporary SQLite inside the isolated V2 runtime and explicitly disabled live Azure access. The browser's generated screenshots and test results are ignored by Git. The previously completed six-generation GPT-5.4 live evaluation of 19.22 is documented in `docs/SUGGESTED_QUESTIONS_V19_22.md`; its private raw output remains outside Git.

## Publication boundaries

The initial Git commit included the application changes, reproducible scripts, active synthetic data, packaged RAG index, requirements, tests, documentation, and a small historical archive. The two academic pricing/pilot decks were subsequently removed from the archive; the superseded 19.16 AI review remains. Inactive data candidates remain in their original paths because current tests and reproduction scripts reference them. Local SQLite databases, Saved Notes, chat history, credentials, virtual environments, dependency folders, raw AI evaluation captures, blind-review answer keys, and browser artifacts remain excluded.

The curated PDF collection includes third-party Gallup and healthcare materials already tracked in this private academic repository. Their public redistribution rights were not independently established; do not make the repository public or reuse the PDFs commercially without a rights review. The current GitHub remote is the existing private `norhelia-ea/IQ12-Group05` repository on `main`; no Render deployment is authorized by this task.

## Release gate

Before publication, confirm the remote `main` commit has not diverged and confirm a GitHub push cannot trigger an unapproved automatic Render deployment. GitHub authentication and Render dashboard access were unavailable to this session at the time of this document's initial preparation. The user has explicitly directed that this task update GitHub only, with no Render action. Do not describe local checks as proof of a successful GitHub publication or hosted deployment.
