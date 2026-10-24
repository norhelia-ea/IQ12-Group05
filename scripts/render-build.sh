#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python -m pip install -r requirements-render.txt
python -m pip check
env -u GW_AZURE_OPENAI_KEY npm --prefix frontend ci --include=dev --no-audit --no-fund
env -u GW_AZURE_OPENAI_KEY npm --prefix frontend run build
export IQ12_RAG_DIR="$PWD/knowledge/index"
python scripts/check_deployment.py
