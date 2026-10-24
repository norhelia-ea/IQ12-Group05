#!/bin/zsh
set -eu
cd -- "$(dirname -- "$0")"
if [ ! -x .venv/bin/python ]; then
  echo "The workspace Python environment is missing. See README.md."
  exit 1
fi
if [ ! -f frontend/dist/index.html ]; then
  echo "Build the frontend first: npm --prefix frontend run build"
  exit 1
fi
exec .venv/bin/python -m uvicorn iq12.main:app --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
