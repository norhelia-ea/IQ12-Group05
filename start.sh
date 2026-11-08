#!/bin/zsh
set -eu
cd -- "$(dirname -- "$0")"
export IQ12_LOCAL_PROFILE=validated-v2
for option in "$@"; do
  case "$option" in
    --original) export IQ12_LOCAL_PROFILE=original ;;
    --offline) export IQ12_DISABLE_LIVE_AI=1 ;;
    *) echo "Usage: ./start.sh [--original] [--offline]"; exit 2 ;;
  esac
done
if [ ! -x .venv/bin/python ]; then
  echo "The workspace Python environment is missing. See README.md."
  exit 1
fi
if [ ! -f frontend/dist/index.html ]; then
  echo "Build the frontend first: npm --prefix frontend run build"
  exit 1
fi
exec .venv/bin/python -m uvicorn iq12.main:app --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
