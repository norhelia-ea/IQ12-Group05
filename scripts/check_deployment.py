"""Offline deployment preflight. Never constructs an Azure client or prints secrets."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT)]
from iq12.config import RAG_DIR, allowed_origins
from iq12.ai.rag import Retriever
import numpy as np

def check(require_key=False):
    allowed_origins()
    if require_key and not os.environ.get("GW_AZURE_OPENAI_KEY", "").strip():
        raise ValueError("Configure GW_AZURE_OPENAI_KEY securely in the Render environment")
    if not (ROOT / "frontend/dist/index.html").is_file():
        raise ValueError("Build the frontend before starting the hosted service")
    count = 0
    for dataset in json.loads((ROOT / "data_generation/MANIFEST.json").read_text()):
        for path, expected in dataset["sha256"].items():
            if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != expected:
                raise ValueError("A synthetic dataset failed its deployment checksum")
            count += 1
    # Verify the actual V2 response files as well as the preserved originals.
    candidate = ROOT / "data_generation/willowmere/candidates/varied_correlations_v2"
    provenance = json.loads((candidate / "METHODOLOGY.json").read_text())
    names = {"organizations", "teams", "questions", "synthetic_engagement"}
    if set(provenance["candidate_sha256"]) != names:
        raise ValueError("Incomplete V2 synthetic dataset provenance")
    for name, expected in provenance["candidate_sha256"].items():
        if hashlib.sha256((candidate / "outputs" / f"{name}.csv").read_bytes()).hexdigest() != expected:
            raise ValueError("The approved V2 dataset failed its deployment checksum")
        count += 1
    manifest = json.loads((RAG_DIR / "MANIFEST.json").read_text())
    for name, expected in manifest["sha256"].items():
        if name not in {"rag-chunks.json", "rag-vectors.npy"}:
            raise ValueError("Unexpected knowledge artifact")
        if hashlib.sha256((RAG_DIR / name).read_bytes()).hexdigest() != expected:
            raise ValueError("A reference index failed its deployment checksum")
    if set(manifest["sha256"]) != {"rag-chunks.json", "rag-vectors.npy"}:
        raise ValueError("Incomplete reference index manifest")
    retriever = Retriever()
    retriever.load()  # Also verifies all curated PDFs against the index fingerprint.
    matrix = retriever.vectors
    if matrix.shape != (len(retriever.chunks), 1536) or not np.isfinite(matrix).all():
        raise ValueError("Invalid reference embedding dimensions or values")
    if not np.allclose(np.linalg.norm(matrix, axis=1), 1, atol=1e-5):
        raise ValueError("Reference embeddings must be normalized")
    return {"synthetic_files": count, "reference_chunks": len(retriever.chunks), "embedding_dimensions": matrix.shape[1], "api_requests": 0}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-key", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.require_key)))
    except (ValueError, FileNotFoundError) as exc:
        # Messages contain only fixed configuration guidance/asset paths, never values.
        raise SystemExit(f"Deployment preflight failed: {exc}") from None
