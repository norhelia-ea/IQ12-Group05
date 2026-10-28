import sqlite3
from dataclasses import FrozenInstanceError

import pytest

from iq12.preservation import read_legacy_history
from iq12.storage import Store


def test_legacy_capture_preserves_history_and_reopening_is_nondestructive(tmp_path):
    path = tmp_path / "legacy.sqlite3"
    store = Store(path)
    issue = "WH-O01-T01:2026:Connected Weakness:Q01-Q04-Q06"
    store.update_status(issue, "WH-O01-T01", 2026, True, "Shared legacy feedback", "coordinator")
    store.update_status(issue, "WH-O01-T01", 2026, False, "Reopened, original history retained", "coordinator")
    store.save_generation("legacy-key", "WH-O01-T01", 2026, issue, {"text": "Original output", "citations": []})
    store.save_messages("WH-O01-T01", 2026, issue, "Question", "Answer", [{"title": "Original source"}])
    # Retired IDs and history without a current status row must not disappear
    # from a capture merely because the new detector cannot find the issue.
    with store.db() as db:
        db.execute("INSERT INTO status_history(issue_id,addressed,feedback,actor,created_at) VALUES (?,?,?,?,?)",
                   ("retired-issue", 1, "Do not reassign this", "legacy-manager", "2025-01-01T00:00:00Z"))
        db.execute("INSERT INTO sessions VALUES (?,?,?)", ("fixture-session-token", "coordinator", "fixture-time"))
    before_bytes = path.read_bytes()
    before = read_legacy_history(path)
    assert path.read_bytes() == before_bytes
    tables = {t.name: t for t in before.tables}
    assert len(tables["issue_status"].rows) == 1
    assert len(tables["status_history"].rows) == 3
    assert any("retired-issue" in row for row in tables["status_history"].rows)
    assert len(tables["messages"].rows) == 2
    assert len(tables["generations"].rows) == len(tables["message_citations"].rows) == 1
    assert "sessions" not in tables
    Store(path)
    assert read_legacy_history(path) == before
    assert store.statuses("WH-O01-T01", 2026)[issue]["addressed"] == 0
    with pytest.raises(FrozenInstanceError):
        before.tables = ()


def test_read_only_capture_does_not_create_a_database(tmp_path):
    path = tmp_path / "not-created.sqlite3"
    with pytest.raises(sqlite3.OperationalError):
        read_legacy_history(path)
    assert not path.exists()


def test_older_schema_and_verbatim_payload_are_preserved(tmp_path):
    path = tmp_path / "older.sqlite3"
    raw = '{ "old": "spacing and \\n text", "questions": ["Original?"] }'
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE generations(cache_key TEXT, payload TEXT)")
        db.execute("INSERT INTO generations VALUES (?,?)", ("key", raw))
    capture = read_legacy_history(path)
    assert len(capture.tables) == 1
    assert capture.tables[0].columns == ("cache_key", "payload")
    assert capture.tables[0].rows == (("key", raw),)
