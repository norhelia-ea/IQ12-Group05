"""Explicit, real GWU embedding-index build. Never runs automatically at startup."""
import json
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/"backend"),str(root)]
from iq12.ai.rag import build_index
from iq12.ai.client import AIUnavailable, safe_error

try:
    print(json.dumps(build_index(),indent=2))
except Exception as exc:
    print(str(exc) if isinstance(exc,AIUnavailable) else safe_error(exc))
    raise SystemExit(1) from None
