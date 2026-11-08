#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
# Match the approved local dataset, statistical policy and isolated V2 state.
export IQ12_LOCAL_PROFILE=validated-v2
export IQ12_RAG_DIR="$PWD/knowledge/index"
# Keep numerical libraries within the small service's CPU/memory budget.
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python scripts/check_deployment.py --require-key
exec python -m uvicorn iq12.main:app --app-dir backend --host 0.0.0.0 --port "${PORT:-10000}" --workers 1 --no-access-log
