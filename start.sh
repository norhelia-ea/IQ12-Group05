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
local_port=${IQ12_PORT:-8000}
case "$local_port" in
  ''|*[!0-9]*) echo "IQ12_PORT must be a port number from 1 to 65535."; exit 2 ;;
esac
if [ "$local_port" -lt 1 ] || [ "$local_port" -gt 65535 ]; then
  echo "IQ12_PORT must be a port number from 1 to 65535."
  exit 2
fi
exec .venv/bin/python -m uvicorn iq12.main:app --app-dir backend --host 127.0.0.1 --port "$local_port" --no-access-log
