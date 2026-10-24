# Initial private repository upload review

Target: `https://github.com/norhelia-ea/IQ12-Group05.git`.
The initial read-only remote check returned no refs or commits. The repository
was accessible through existing Git authentication and returned 404 to an
unauthenticated GitHub API lookup, consistent with its private setting.

## Included

- React/TypeScript/Vite frontend and FastAPI/Python backend source.
- Direct and locked dependency manifests, the executable local startup script,
  secret-free environment template and workspace-relative VS Code interpreter setting.
- Automated Python/browser tests and local maintenance/verification scripts.
- Technical documentation, project requirements, mockups and original RAG reference
  documents. Only the curated manifest selects which references are indexed.
- Independent reproducible generation scripts/notebooks and exactly eight synthetic
  CSVs. Both datasets reproduce byte-for-byte; their SHA-256 hashes and provenance
  are in `data_generation/MANIFEST.json`. They contain generated survey records,
  fictional organizations and generated identifiers, not actual employee or patient data.
- The professor's connection notebook, with no stored execution outputs.

## Excluded

Virtual environments, Node dependencies, built frontend bundles, runtime SQLite
databases and journals, saved chat/manager state, embeddings and extracted RAG
passages, logs, screenshots, test reports, caches, temporary files, macOS metadata,
local assistant configuration, shell/R/Python session history, private key files,
credential files and `.env`
values. `.env.example` contains only an empty key field and the public sandbox
endpoint. macOS Keychain credentials and Git authentication are not project files
and are not copied into the repository.

## Security and reproducibility checks

The audit examined every proposed file for standard token/private-key patterns,
credential literals and URLs, possible Azure key literals, and exact matches to
the already available environment credential. It printed only finding locations
and counts, never credential values. PDF text/metadata/attachments, Office XML,
notebook source/output fields, and local OCR of the four mockup PNGs were included.
There were no secret findings. All three notebooks have empty execution outputs.
Subsequent packaging-document changes were checked before staging as well.

Ignore-rule checks exercised environment files, virtual environments, dependencies,
runtime state, database extensions/journals, secret/private-key files, assistant
settings, package credentials and unrelated generated outputs. The eight reviewed
synthetic CSVs and secret-free template are explicit exceptions.

The README documents installation from a fresh clone, hidden credential entry,
optional macOS Keychain registration, explicit billable RAG indexing, local startup
and offline/browser tests. Credentials, conversations and the RAG index are not
transferred by Git. A new clone needs its own authorized credential and index for
AI features; deterministic features use the included synthetic CSVs immediately.

A clean temporary copy of the reviewed application files passed
all 51 Python tests. The TypeScript check and frontend production build passed,
and `pip check` found no broken requirements. No Azure requests were made during
upload preparation. The clean-copy check used the existing installed dependencies;
it did not transfer a virtual environment or Node modules into the repository.

Upload uses a new initial `main` branch with no force push or remote-history
replacement. A final remote-ref check is required immediately before pushing.
Commit identity uses the account's GitHub noreply address in repository-local
configuration. No global Git identity or personal Codex configuration is changed.
IQ12 Old remains untouched. No Render or other deployment is performed.
