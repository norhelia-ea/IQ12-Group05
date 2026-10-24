"""Deployment contracts, offline: hosted cookies/origins and immutable assets."""
import json
import subprocess
import os

from fastapi.testclient import TestClient
from iq12.main import app
from iq12.storage import Store
from iq12.config import ROOT, allowed_origins
import pytest

def test_render_https_sessions_and_origin_boundary(monkeypatch, tmp_path):
    import iq12.main as main
    monkeypatch.setattr(main, "store", lambda: Store(tmp_path / "hosted.sqlite3"))
    monkeypatch.setenv("RENDER", "true")
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://iq12-example.onrender.com")
    monkeypatch.setenv("APP_ORIGIN", "https://iq12.example.edu/")
    with TestClient(app, base_url="https://iq12-example.onrender.com") as client:
        for origin in ("https://iq12-example.onrender.com", "https://iq12.example.edu"):
            response = client.post("/api/session", json={"profile": "coordinator"}, headers={"origin": origin})
            assert response.status_code == 200
            cookie = response.headers["set-cookie"].lower()
            assert "secure" in cookie and "httponly" in cookie and "samesite=strict" in cookie
            assert client.get("/api/bootstrap").status_code == 200
        for origin in ("https://attacker.example", "https://iq12-example.onrender.com.attacker.example"):
            assert client.post("/api/session", json={"profile": "coordinator"}, headers={"origin": origin}).status_code == 403

def test_invalid_custom_origin_rejected_without_echoing_value(monkeypatch):
    monkeypatch.setenv("APP_ORIGIN", "https://user:private@example.org/path")
    with pytest.raises(ValueError, match="APP_ORIGIN must be") as error:
        allowed_origins()
    assert "private" not in str(error.value)

def test_packaged_rag_and_datasets_preflight_without_network(monkeypatch):
    import scripts.check_deployment as check
    import iq12.ai.rag as rag
    monkeypatch.setattr(check, "RAG_DIR", ROOT / "knowledge/index")
    monkeypatch.setattr(rag, "RAG_DIR", ROOT / "knowledge/index")
    def forbidden():
        raise AssertionError("Deployment must not request embeddings")
    monkeypatch.setattr(rag, "azure_client", forbidden)
    result = check.check()
    assert result == {"synthetic_files": 8, "reference_chunks": 185, "embedding_dimensions": 1536, "api_requests": 0}
    metadata = json.loads((check.RAG_DIR / "rag-chunks.json").read_text())
    assert metadata["chunks"] == rag.extract_chunks()
    monkeypatch.delenv("GW_AZURE_OPENAI_KEY", raising=False)
    with pytest.raises(ValueError, match="Configure GW_AZURE_OPENAI_KEY"):
        check.check(require_key=True)

def test_start_script_honors_assigned_port_and_one_process(tmp_path):
    # Intercept Python instead of binding sockets or accessing any credential.
    executable = tmp_path / "python"
    executable.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$CALL_LOG"\n')
    executable.chmod(0o755)
    log = tmp_path / "calls"
    env = {**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}", "CALL_LOG": str(log), "PORT": "12345"}
    subprocess.run(["bash", str(ROOT / "scripts/render-start.sh")], env=env, check=True)
    calls = log.read_text().splitlines()
    assert calls[0] == "scripts/check_deployment.py --require-key"
    assert calls[1] == "-m uvicorn iq12.main:app --app-dir backend --host 0.0.0.0 --port 12345 --workers 1 --no-access-log"
