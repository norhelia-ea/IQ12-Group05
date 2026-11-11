"""Offline daily-tip contract tests; no credentials or live network access."""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from threading import Event
from types import SimpleNamespace

import pytest
from iq12.ai.daily_tip import DailyTips
from iq12.ai.model import GENERATION_MODEL, model_cache_key
from iq12.storage import Store
from test_api import client, login


def fixture_service(tmp_path):
    now = [datetime(2026, 11, 5, 18, tzinfo=timezone.utc)]
    store = Store(tmp_path / "tips.sqlite3")
    service = DailyTips(store, clock=lambda: now[0])
    calls = []
    def generate(day):
        calls.append(day)
        return {"tip":f"Offline tip fixture for {day}.", "sources":[{"title":"Fixture research", "page":2}], "model":"offline-fixture"}
    service.generate = generate
    return service, store, now, calls


def test_shared_persistent_cache_and_new_york_midnight(tmp_path):
    service, store, now, calls = fixture_service(tmp_path)
    store.append_note("team", 2026, "finding", "note-1", "Preserve this note", "manager")
    first = service.get()
    assert first["date"] == "2026-11-05" and first["status"] == "ready"
    assert "sources" not in first
    second = DailyTips(Store(store.path), clock=lambda: now[0])
    second.generate = lambda day: pytest.fail("Same day must not regenerate after restart")
    assert second.get(retry=True) == first
    now[0] = datetime(2026, 11, 6, 4, 59, tzinfo=timezone.utc)
    assert service.get()["date"] == "2026-11-05"
    now[0] += timedelta(minutes=1)
    assert service.get()["date"] == "2026-11-06"
    assert calls == ["2026-11-05", "2026-11-06"]
    assert store.notes("team",2026,"finding")[0]["text"] == "Preserve this note"
    with store.db() as db:
        assert json.loads(db.execute("SELECT payload FROM daily_tips LIMIT 1").fetchone()[0])["sources"][0]["page"] == 2


def test_concurrent_services_claim_once_without_blocking_readers(tmp_path):
    service, store, now, calls = fixture_service(tmp_path)
    started, release = Event(), Event()
    original = service.generate
    def delayed(day):
        started.set()
        assert release.wait(5)
        return original(day)
    service.generate = delayed
    other = DailyTips(Store(store.path), clock=lambda: now[0])
    other.generate = lambda day: pytest.fail("Concurrent worker must not generate")
    with ThreadPoolExecutor(max_workers=2) as pool:
        future = pool.submit(service.get)
        assert started.wait(5)
        assert other.get()["status"] == "generating"
        release.set()
        assert future.result()["status"] == "ready"
    assert len(calls) == 1
    assert other.get()["tip"] == service.get()["tip"]


def test_failure_is_safe_persistent_and_requires_explicit_cooled_down_retry(tmp_path):
    service, store, now, calls = fixture_service(tmp_path)
    original = service.generate
    def fail(day):
        calls.append(day)
        raise RuntimeError("PRIVATE_PROVIDER_BODY_DO_NOT_DISPLAY")
    service.generate = fail
    failed = service.get()
    assert failed["status"] == "failed"
    assert "PRIVATE" not in json.dumps(failed)
    service.get(); service.get(retry=True)
    assert len(calls) == 1
    now[0] += timedelta(seconds=61)
    assert service.get()["status"] == "failed"
    assert len(calls) == 1
    service.generate = original
    assert service.get(retry=True)["status"] == "ready"
    assert len(calls) == 2


def test_crashed_generation_requires_explicit_recovery(tmp_path):
    service, store, now, calls = fixture_service(tmp_path)
    with store.db() as db:
        db.execute("INSERT INTO daily_tips(day,status,owner,updated_at) VALUES (?,?,?,?)",
                   (model_cache_key("2026-11-05"), "generating", "old-worker", (now[0]-timedelta(minutes=6)).isoformat()))
    assert service.get()["status"] == "failed" and not calls
    assert service.get(retry=True)["status"] == "ready" and len(calls) == 1


def test_dst_day_refresh_uses_calendar_midnight(tmp_path):
    service, store, now, calls = fixture_service(tmp_path)
    now[0] = datetime(2026, 11, 1, 4, tzinfo=timezone.utc)
    result = service.get()
    assert result["date"] == "2026-11-01"
    assert result["next_refresh_at"] == "2026-11-02T00:00:00-05:00"


@pytest.mark.parametrize("bad", ["unknown_source", "brackets", "incomplete"])
def test_real_generation_path_validates_sources_and_safe_output(tmp_path, monkeypatch, bad):
    from iq12.ai import client as provider
    class Retrieval:
        fingerprint = "offline-fingerprint"
        def retrieve(self, query):
            return [{"id":"research-1", "source_id":"document", "title":"Research title", "page":3, "text":"Listen and invite colleagues to describe their experiences."}]
    store = Store(tmp_path/"provider.sqlite3")
    service = DailyTips(store, retriever=Retrieval())
    requests=[]
    output = {"tip":"Invite a colleague to describe one work experience, then listen before offering suggestions.", "source_ids":["research-1"]}
    response = SimpleNamespace(status="completed", output_text=json.dumps(output))
    def create(**kwargs):
        requests.append(kwargs)
        return response
    closed=[]
    monkeypatch.setattr(provider,"azure_client", lambda: SimpleNamespace(responses=SimpleNamespace(create=create), close=lambda:closed.append(True)))
    monkeypatch.setattr(provider,"protect_text", lambda text:text)
    good = service.generate("2026-11-05")
    assert good["sources"][0]["page"] == 3 and good["corpus_fingerprint"] == "offline-fingerprint"
    assert requests[0]["model"] == GENERATION_MODEL and closed == [True]
    assert "team" not in json.loads(requests[0]["input"])
    if bad == "unknown_source": output["source_ids"] = ["unknown"]
    elif bad == "brackets": output["tip"] += " [1]"
    else: response.status = "incomplete"
    response.output_text = json.dumps(output)
    with pytest.raises(provider.AIUnavailable): service.generate("2026-11-06")


def test_route_requires_session_and_returns_same_global_tip(client, monkeypatch, tmp_path):
    import iq12.main as main
    service, store, now, calls = fixture_service(tmp_path)
    monkeypatch.setattr(main,"daily_tips", lambda:service)
    assert client.post('/api/daily-tip',json={}).status_code == 401
    login(client)
    a=client.post('/api/daily-tip',json={}).json()
    b=client.post('/api/daily-tip?team_id=ignored&year=2022',json={}).json()
    assert a == b and len(calls) == 1
    assert "sources" not in a and "owner" not in a
    assert client.post('/api/access/WH-O01-T02',json={'enabled':True}).status_code == 200
    login(client, 'WH-O01-T02')
    assert client.post('/api/daily-tip',json={}).json() == a
    assert len(calls) == 1


def test_additive_daily_tip_upgrade_preserves_every_existing_table_row(tmp_path):
    path=tmp_path/'existing.sqlite3'
    original=Store(path)
    original.append_note('team',2026,'finding','note-1','Original saved note','manager')
    original.update_detection('finding','team',2026,'manager',addressed=True,feedback='Original feedback')
    original.update_status('legacy','team',2026,True,'Legacy feedback','manager')
    original.save_messages('team',2026,'finding','Original question','Original answer')
    with original.db() as db:
        db.execute('DROP TABLE daily_tips')
        names=[r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        before={name:[tuple(r) for r in db.execute(f'SELECT * FROM "{name}"')] for name in names}
    upgraded=Store(path)
    with upgraded.db() as db:
        after={name:[tuple(r) for r in db.execute(f'SELECT * FROM "{name}"')] for name in names}
        assert db.execute('SELECT count(*) FROM daily_tips').fetchone()[0] == 0
    assert before == after


def test_old_model_tip_is_preserved_but_not_reused_for_gpt54(tmp_path):
    service, store, now, calls = fixture_service(tmp_path)
    old = {"tip":"Historical GPT-5 mini tip.","model":"gpt-5-mini"}
    with store.db() as db:
        db.execute("INSERT INTO daily_tips(day,status,payload,updated_at) VALUES (?,?,?,?)",
                   ("2026-11-05","ready",json.dumps(old),now[0].isoformat()))
    result = service.get()
    assert result["status"] == "ready" and calls == ["2026-11-05"]
    with store.db() as db:
        rows = {r["day"]:json.loads(r["payload"])["tip"] for r in db.execute(
            "SELECT day,payload FROM daily_tips ORDER BY day")}
    assert rows["2026-11-05"] == old["tip"]
    assert rows[model_cache_key("2026-11-05")].startswith("Offline tip fixture")
