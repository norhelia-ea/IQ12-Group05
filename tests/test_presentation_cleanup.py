"""Focused, offline checks for presentation note and chat cleanup."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from iq12.storage import Store
import iq12.main as main


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    monkeypatch.setattr("iq12.ai.client.credential", lambda: None)
    isolated = Store(tmp_path / "presentation.sqlite3")
    monkeypatch.setattr(main, "store", lambda: isolated)
    main.ai.cache_clear()
    with TestClient(main.app) as client:
        assert client.post("/api/session", json={"profile": "coordinator"}).status_code == 200
        yield client, isolated
    main.ai.cache_clear()


def _finding(client, team="WH-O01-T01", year=2026):
    inventory = client.get("/api/analysis", params={"team_id": team, "year": year}).json()["inventory"]
    return next(item["id"] for item in inventory if item["displayed"])


def _scope(team, year, finding_id):
    return {"team_id": team, "year": year, "finding_id": finding_id}


def test_delete_one_note_preserves_other_notes_snapshots_and_context(workspace):
    client, store = workspace
    finding_id = _finding(client)
    scope = _scope("WH-O01-T01", 2026, finding_id)
    ids = [str(uuid4()), str(uuid4())]
    for note_id, text in zip(ids, ("First observation", "Second observation")):
        assert client.post("/api/notes", params=scope, json={"note_id": note_id, "text": text}).status_code == 200
    with store.db() as db:
        db.execute("INSERT INTO generations VALUES (?,?,?,?,?,?)", ("preserved-key", scope["team_id"], 2026, finding_id, "{}", "now"))
        db.execute("INSERT INTO ai_snapshots_v2(snapshot_id,team_id,year,finding_id,created_at,note_ids_json,policy_version,prompt_version,corpus_fingerprint,payload_json,cache_key,anchor_note_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                   (str(uuid4()), scope["team_id"], 2026, finding_id, "now", "[]", "v2", "19.22", "index", "{}", "preserved-key", ids[0]))
    response = client.delete(f"/api/notes/{ids[0]}", params=scope)
    assert response.status_code == 200
    assert [n["note_id"] for n in response.json()["notes"]] == [ids[1]]
    assert [n["note_id"] for n in client.get("/api/notes", params=scope).json()["notes"]] == [ids[1]]
    assert "First observation" not in store.note_context(**scope)[0]
    assert "Second observation" in store.note_context(**scope)[0]
    with store.db() as db:
        assert db.execute("SELECT count(*) FROM ai_snapshots_v2").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM generations WHERE cache_key='preserved-key'").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM events_v2 WHERE kind='note'").fetchone()[0] == 1
    assert client.delete(f"/api/notes/{ids[0]}", params=scope).status_code == 404


def test_clear_chat_removes_only_scoped_messages_citations_and_context(workspace):
    client, store = workspace
    first = _finding(client)
    second = _finding(client, "WH-O01-T02")
    same_team_other_year = _finding(client, "WH-O01-T01", 2025)
    scope = _scope("WH-O01-T01", 2026, first)
    other = _scope("WH-O01-T02", 2026, second)
    older = _scope("WH-O01-T01", 2025, same_team_other_year)
    store.save_messages(scope["team_id"], 2026, first, "Hello", "Answer", [{"id": "source"}])
    store.save_messages(other["team_id"], 2026, second, "Other", "Other answer", [{"id": "other-source"}])
    store.save_messages(older["team_id"], 2025, same_team_other_year, "Earlier year", "Earlier answer")
    store.record_activity(first, scope["team_id"], 2026, "chat", "coordinator")
    store.record_activity(second, other["team_id"], 2026, "chat", "coordinator")
    assert len(client.get("/api/ai/history", params=scope).json()) == 2
    assert client.delete("/api/ai/history", params=scope).json() == {"cleared": 2}
    assert client.get("/api/ai/history", params=scope).json() == []
    assert len(client.get("/api/ai/history", params=other).json()) == 2
    assert len(client.get("/api/ai/history", params=older).json()) == 2
    with store.db() as db:
        assert db.execute("SELECT count(*) FROM message_citations").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM events_v2 WHERE kind='chat'").fetchone()[0] == 1
    assert client.delete("/api/ai/history", params=scope).json() == {"cleared": 0}


def test_delete_routes_enforce_existing_team_permissions(workspace):
    client, store = workspace
    first = _finding(client)
    second = _finding(client, "WH-O01-T02")
    note_id = str(uuid4())
    own = _scope("WH-O01-T01", 2026, first)
    other = _scope("WH-O01-T02", 2026, second)
    assert client.post("/api/notes", params=own, json={"note_id": note_id, "text": "Keep this"}).status_code == 200
    store.save_messages(other["team_id"], 2026, second, "Other team", "Answer")
    assert client.post("/api/access/WH-O01-T01", json={"enabled": True}).status_code == 200
    with TestClient(main.app) as manager:
        assert manager.post("/api/session", json={"profile": "WH-O01-T01"}).status_code == 200
        assert manager.delete(f"/api/notes/{note_id}", params=other).status_code == 403
        assert manager.delete("/api/ai/history", params=other).status_code == 403
        assert manager.delete(f"/api/notes/{note_id}", params=own).status_code == 200
    assert len(client.get("/api/ai/history", params=other).json()) == 2
