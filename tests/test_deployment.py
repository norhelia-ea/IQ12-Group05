"""Deployment contracts, offline: hosted cookies/origins and immutable assets."""
import json
import subprocess
import os
import sys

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

def test_alternate_local_port_permits_only_its_loopback_origins(monkeypatch, tmp_path):
    import iq12.main as main
    monkeypatch.setattr(main, "store", lambda: Store(tmp_path / "local-port.sqlite3"))
    monkeypatch.setenv("IQ12_PORT", "8001")
    assert "http://127.0.0.1:8001" in allowed_origins()
    assert "http://localhost:8001" in allowed_origins()
    with TestClient(app, base_url="http://127.0.0.1:8001") as client:
        assert client.post("/api/session", json={"profile": "coordinator"}, headers={"origin": "http://127.0.0.1:8001"}).status_code == 200
        assert client.post("/api/session", json={"profile": "coordinator"}, headers={"origin": "http://attacker.example:8001"}).status_code == 403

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
    assert result == {"synthetic_files": 12, "reference_chunks": 185, "embedding_dimensions": 1536, "api_requests": 0}
    metadata = json.loads((check.RAG_DIR / "rag-chunks.json").read_text())
    assert metadata["chunks"] == rag.extract_chunks()
    monkeypatch.delenv("GW_AZURE_OPENAI_KEY", raising=False)
    with pytest.raises(ValueError, match="Configure GW_AZURE_OPENAI_KEY"):
        check.check(require_key=True)

def test_start_script_honors_assigned_port_and_one_process(tmp_path):
    # Intercept Python instead of binding sockets or accessing any credential.
    executable = tmp_path / "python"
    executable.write_text('#!/bin/sh\nprintf "%s|%s\\n" "$IQ12_LOCAL_PROFILE" "$*" >> "$CALL_LOG"\n')
    executable.chmod(0o755)
    log = tmp_path / "calls"
    env = {**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}", "CALL_LOG": str(log), "PORT": "12345"}
    subprocess.run(["bash", str(ROOT / "scripts/render-start.sh")], env=env, check=True)
    calls = log.read_text().splitlines()
    assert calls[0] == "validated-v2|scripts/check_deployment.py --require-key"
    assert calls[1] == "validated-v2|-m uvicorn iq12.main:app --app-dir backend --host 0.0.0.0 --port 12345 --workers 1 --no-access-log"


def test_hosted_v2_matches_all_validated_contexts_and_isolates_history(tmp_path):
    # A separate interpreter selects the approved profile without touching the
    # active process or constructing a Store/database/provider client.
    code = """
import sys, json
sys.path[:0] = ['backend', '.']
from pathlib import Path
from iq12.config import RUNTIME, ORIGINAL_RUNTIME, WILLOWMERE_DIR, SESSION_COOKIE
from iq12.data import DataRepository
from iq12.analytics import QUALIFICATION_POLICY, map_issues
from data_generation.candidate_analysis import summarize_inventory
import pandas as pd
repo=DataRepository()
expected=pd.read_csv('tests/fixtures/unique_trio_v2_context_counts.csv')
legacy_expected=pd.read_csv('tests/fixtures/validated_v2_context_counts.csv')
assert RUNTIME == ORIGINAL_RUNTIME / 'local-v2'
assert SESSION_COOKIE == 'iq12_v2_local_session'
assert WILLOWMERE_DIR.name == 'outputs' and WILLOWMERE_DIR.parent.name == 'varied_correlations_v2'
assert QUALIFICATION_POLICY.connected_r_min_exclusive == .70
assert QUALIFICATION_POLICY.unique_adjustment == 'BH' and QUALIFICATION_POLICY.bh_family_size == 78
rows=[]
for team in repo.teams:
 for year in range(2022,2027):
  inventory=repo.analysis(team['team_id'],year)['inventory']
  legacy=map_issues([i for i in inventory if not (i['type']=='Unique Relationship' and len(i['questions'])==3)])
  old=legacy_expected[(legacy_expected.team_id==team['team_id'])&(legacy_expected.year==year)].iloc[0]
  assert all(value==old[key] for key,value in summarize_inventory(legacy).items())
  counts=summarize_inventory(inventory)
  prior=expected[(expected.team_id==team['team_id'])&(expected.year==year)].iloc[0]
  assert all(value==prior[key] for key,value in counts.items()),(team['team_id'],year)
  rows.append(counts)
keys=['displayed_score_difference','displayed_unique_relationship','displayed_connected_strength','displayed_connected_weakness','three_node_detections','distinct_progress_items']
assert [sum(r[k] for r in rows) for k in keys]==[382,528,58,71,325,736]
nursing=repo.analysis('WH-O01-T01',2026)['inventory']
assert summarize_inventory(nursing)['distinct_progress_items']==16
# Exercise the actual HTTPS API with isolated V2 state; no normal Store is opened.
import tempfile
import iq12.storage as storage
import iq12.main as main
from fastapi.testclient import TestClient
with tempfile.TemporaryDirectory(prefix='iq12-hosted-v2-') as folder:
 storage.RUNTIME=Path(folder)
 state=storage.Store(Path(folder)/'test.sqlite3')
 main.store=lambda:state
 main.repository=lambda:repo
 with TestClient(main.app,base_url='https://iq12-group05.onrender.com') as client:
  assert client.post('/api/session',json={'profile':'coordinator'}).status_code==200
  for record in expected.to_dict('records'):
   response=client.get('/api/analysis',params={'team_id':record['team_id'],'year':record['year']})
   assert response.status_code==200
   payload=response.json()
   assert payload['progress']['total']==record['distinct_progress_items']
   assert payload['progress']['done']==0
   actual=summarize_inventory(payload['inventory'])
   assert all(value==record[key] for key,value in actual.items())
  health=client.get('/api/health').json()
  assert health['local_profile']=='validated-v2'
  assert health['qualification_policy']['bh_family_size']==78
  assert health['dataset_sha256']['willowmere']=='c3e8fe506c16059fcabb10900224c6015cc63fa01764a4f5dc637cd7f165b149'
print(json.dumps({'contexts':len(rows),'progress':736,'nursing_2026':16}))
"""
    result=subprocess.run([sys.executable,'-B','-c',code],cwd=ROOT,
        env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','IQ12_LOCAL_PROFILE':'validated-v2','RENDER':'true','IQ12_DISABLE_LIVE_AI':'1'},
        text=True,capture_output=True,check=True)
    assert json.loads(result.stdout)=={'contexts':55,'progress':736,'nursing_2026':16}


def test_health_exposes_only_safe_release_and_dataset_identity(monkeypatch):
    from iq12.main import health
    monkeypatch.setenv('RENDER_GIT_COMMIT','a'*40)
    result=health()
    assert result['release_commit']=='a'*40
    assert result['qualification_policy']['alpha']==.05
    assert set(result['dataset_sha256'])=={'willowmere','benchmark'}
    assert all(len(value)==64 for value in result['dataset_sha256'].values())
    assert 'GW_AZURE_OPENAI_KEY' not in json.dumps(result)
