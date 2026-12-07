"""Local prototype state. No API keys or raw employee survey records are stored."""
import json
import sqlite3
import os
from pathlib import Path
from uuid import uuid4
from contextlib import contextmanager
from datetime import datetime, timezone
from .config import RUNTIME, ORIGINAL_RUNTIME, LOCAL_V2


class Store:
    def __init__(self, path=None):
        if LOCAL_V2 and RUNTIME.is_symlink():
            raise ValueError("Local V2 runtime cannot be a symlink to another profile")
        RUNTIME.mkdir(parents=True,exist_ok=True)
        self.path = Path(path or RUNTIME / "iq12.sqlite3")
        if LOCAL_V2 and (self.path.resolve()==(ORIGINAL_RUNTIME/"iq12.sqlite3").resolve() or not self.path.resolve().is_relative_to(RUNTIME.resolve())):
            raise ValueError("Local V2 state must remain in its separate runtime directory")
        self._backup_before_v2()
        with self.db() as db:
            db.executescript('''
            CREATE TABLE IF NOT EXISTS issue_status (issue_id TEXT PRIMARY KEY, team_id TEXT, year INTEGER, addressed INTEGER, feedback TEXT, updated_at TEXT, updated_by TEXT);
            CREATE TABLE IF NOT EXISTS status_history (id INTEGER PRIMARY KEY, issue_id TEXT, addressed INTEGER, feedback TEXT, actor TEXT, created_at TEXT);
            CREATE TABLE IF NOT EXISTS access_grants (team_id TEXT PRIMARY KEY, enabled INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS generations (cache_key TEXT PRIMARY KEY, team_id TEXT, year INTEGER, finding_id TEXT, payload TEXT, created_at TEXT);
            CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, team_id TEXT, year INTEGER, finding_id TEXT, role TEXT, content TEXT, created_at TEXT);
            CREATE TABLE IF NOT EXISTS message_citations (message_id INTEGER PRIMARY KEY REFERENCES messages(id), payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, profile TEXT, created_at TEXT);
            CREATE TABLE IF NOT EXISTS daily_tips (day TEXT PRIMARY KEY, status TEXT NOT NULL, owner TEXT, payload TEXT, error TEXT, retry_at TEXT, updated_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS progress_v2 (finding_id TEXT PRIMARY KEY, team_id TEXT, year INTEGER, addressed INTEGER, updated_at TEXT, updated_by TEXT);
            CREATE TABLE IF NOT EXISTS feedback_v2 (finding_id TEXT PRIMARY KEY, team_id TEXT, year INTEGER, feedback TEXT, updated_at TEXT, updated_by TEXT);
            CREATE TABLE IF NOT EXISTS events_v2 (id INTEGER PRIMARY KEY, finding_id TEXT, team_id TEXT, year INTEGER, kind TEXT, addressed INTEGER, feedback TEXT, actor TEXT, created_at TEXT);
            CREATE TABLE IF NOT EXISTS saved_notes_v2 (seq INTEGER PRIMARY KEY, note_id TEXT UNIQUE NOT NULL, team_id TEXT NOT NULL, year INTEGER NOT NULL, finding_id TEXT NOT NULL, text TEXT NOT NULL, saved_by TEXT NOT NULL, saved_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS ai_snapshots_v2 (seq INTEGER PRIMARY KEY, snapshot_id TEXT UNIQUE NOT NULL, team_id TEXT NOT NULL, year INTEGER NOT NULL, finding_id TEXT NOT NULL, created_at TEXT NOT NULL, note_ids_json TEXT NOT NULL, policy_version TEXT NOT NULL, prompt_version TEXT NOT NULL, corpus_fingerprint TEXT NOT NULL, payload_json TEXT NOT NULL, cache_key TEXT NOT NULL, anchor_note_id TEXT);
            ''')

    def _backup_before_v2(self):
        """Fail closed before the first additive upgrade; never reinterpret legacy rows."""
        if not self.path.exists():
            return
        from .preservation import read_legacy_history
        with sqlite3.connect(self.path) as source:
            names = {r[0] for r in source.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if "issue_status" not in names or {"progress_v2", "feedback_v2", "events_v2", "saved_notes_v2", "ai_snapshots_v2"} <= names:
                return
            folder = self.path.parent / "backups"
            folder.mkdir(mode=0o700, exist_ok=True)
            os.chmod(folder, 0o700)
            target = folder / f"{self.path.stem}-before-v2-notes-{uuid4().hex}.sqlite3"
            fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            os.close(fd)
            with sqlite3.connect(target) as backup:
                source.backup(backup)
                if backup.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise RuntimeError("Local history backup integrity check failed; upgrade stopped")
                # Compare every table, including Phase 3 feedback/events/status.
                # Dumps stay in memory and are never printed or written as SQL.
                if list(source.iterdump()) != list(backup.iterdump()):
                    raise RuntimeError("Local state backup verification failed; upgrade stopped")
            if read_legacy_history(self.path) != read_legacy_history(target):
                raise RuntimeError("Local history changed during backup; upgrade stopped")

    def detection_states(self, team_id, year):
        """Only v2 records; legacy IDs are not proof of equivalent grouping."""
        with self.db() as db:
            states = {r["finding_id"]: dict(r) | {"feedback": ""} for r in db.execute(
                "SELECT * FROM progress_v2 WHERE team_id=? AND year=?", (team_id, year))}
            for row in db.execute("SELECT * FROM feedback_v2 WHERE team_id=? AND year=?", (team_id, year)):
                item = dict(row)
                states.setdefault(row["finding_id"], {"addressed": 0}).update(item)
            return states

    def update_detection(self, finding_id, team_id, year, actor, *, addressed=None, feedback=None):
        """Completion and feedback are independent; append audit events atomically."""
        now = datetime.now(timezone.utc).isoformat()
        with self.db() as db:
            if addressed is not None:
                db.execute("INSERT OR REPLACE INTO progress_v2 VALUES (?,?,?,?,?,?)", (finding_id, team_id, year, int(addressed), now, actor))
                db.execute("INSERT INTO events_v2(finding_id,team_id,year,kind,addressed,actor,created_at) VALUES (?,?,?,?,?,?,?)", (finding_id,team_id,year,"completion",int(addressed),actor,now))
            if feedback is not None:
                db.execute("INSERT OR REPLACE INTO feedback_v2 VALUES (?,?,?,?,?,?)", (finding_id,team_id,year,feedback,now,actor))
                db.execute("INSERT INTO events_v2(finding_id,team_id,year,kind,feedback,actor,created_at) VALUES (?,?,?,?,?,?,?)", (finding_id,team_id,year,"feedback",feedback,actor,now))

    def record_activity(self, finding_id, team_id, year, kind, actor):
        """Append interaction metadata; never change notes or completion."""
        if kind not in {"generation", "refresh", "chat"}:
            raise ValueError("Unsupported activity kind")
        with self.db() as db:
            db.execute("INSERT INTO events_v2(finding_id,team_id,year,kind,actor,created_at) VALUES (?,?,?,?,?,?)",
                (finding_id,team_id,year,kind,actor,datetime.now(timezone.utc).isoformat()))

    def legacy_records(self, team_id, year):
        """Include retired IDs and orphaned history; read-only, never copied to v2."""
        prefix = f"{team_id}:{year}:"
        with self.db() as db:
            current = [dict(r) | {"legacy": True, "record_kind": "status"} for r in db.execute(
                "SELECT * FROM issue_status WHERE team_id=? AND year=? ORDER BY updated_at DESC", (team_id,year))]
            history = [dict(r) | {"legacy": True, "record_kind": "history"} for r in db.execute(
                "SELECT * FROM status_history WHERE substr(issue_id,1,?)=? ORDER BY id DESC", (len(prefix),prefix))]
            return current + history

    def notes(self, team_id, year, finding_id):
        with self.db() as db:
            scope = (team_id, year, finding_id)
            snapshots = {}
            for row in db.execute("SELECT anchor_note_id,snapshot_id FROM ai_snapshots_v2 WHERE team_id=? AND year=? AND finding_id=? ORDER BY seq", scope):
                snapshots.setdefault(row["anchor_note_id"], row["snapshot_id"])
            return [dict(r) | {"snapshot_id": snapshots.get(r["note_id"])} for r in db.execute(
                "SELECT note_id,text,saved_by,saved_at FROM saved_notes_v2 WHERE team_id=? AND year=? AND finding_id=? ORDER BY seq", scope)]

    def append_note(self, team_id, year, finding_id, note_id, text, actor):
        """Client UUID makes a repeated save idempotent, never an edit or copy."""
        now = datetime.now(timezone.utc).isoformat()
        with self.db() as db:
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute("SELECT * FROM saved_notes_v2 WHERE note_id=?", (note_id,)).fetchone()
            if existing:
                if tuple(existing[k] for k in ("team_id","year","finding_id","text","saved_by")) != (team_id,year,finding_id,text,actor):
                    raise ValueError("Note identifier is already in use")
                return
            db.execute("INSERT INTO saved_notes_v2(note_id,team_id,year,finding_id,text,saved_by,saved_at) VALUES (?,?,?,?,?,?,?)", (note_id,team_id,year,finding_id,text,actor,now))
            db.execute("INSERT INTO events_v2(finding_id,team_id,year,kind,feedback,actor,created_at) VALUES (?,?,?,?,?,?,?)", (finding_id,team_id,year,"note",text,actor,now))

    def delete_note(self, team_id, year, finding_id, note_id):
        """Delete one scoped note and its matching activity entry; retain AI history."""
        with self.db() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT text,saved_by,saved_at FROM saved_notes_v2 WHERE team_id=? AND year=? AND finding_id=? AND note_id=?",
                (team_id, year, finding_id, note_id),
            ).fetchone()
            if row is None:
                return False
            db.execute("DELETE FROM saved_notes_v2 WHERE team_id=? AND year=? AND finding_id=? AND note_id=?",
                       (team_id, year, finding_id, note_id))
            db.execute("DELETE FROM events_v2 WHERE team_id=? AND year=? AND finding_id=? AND kind='note' AND feedback=? AND actor=? AND created_at=?",
                       (team_id, year, finding_id, row['text'], row['saved_by'], row['saved_at']))
            return True

    def note_context(self, team_id, year, finding_id):
        notes = self.notes(team_id,year,finding_id)
        previous = self.detection_states(team_id,year).get(finding_id,{}).get("feedback","")
        parts = (["Preserved detection feedback (before Saved Notes):\n" + previous] if previous else [])
        parts.extend(f"Saved note {i+1} ({n['saved_at']}):\n{n['text']}" for i,n in enumerate(notes))
        return "\n\n".join(parts), tuple(n["note_id"] for n in notes)

    def preserved_pair_history(self, team_id, year, finding_id):
        """Read historical pair records without moving them to a new trio."""
        with self.db() as db:
            snapshots = [dict(r) for r in db.execute(
                "SELECT snapshot_id,created_at FROM ai_snapshots_v2 WHERE team_id=? AND year=? AND finding_id=? ORDER BY seq DESC",
                (team_id, year, finding_id))]
            events = [dict(r) for r in db.execute(
                "SELECT kind,addressed,feedback,actor,created_at FROM events_v2 WHERE team_id=? AND year=? AND finding_id=? ORDER BY id DESC",
                (team_id, year, finding_id))]
        return {"state": self.detection_states(team_id, year).get(finding_id),
                "notes": self.notes(team_id, year, finding_id), "events": events,
                "messages": self.history(team_id, year, finding_id), "snapshots": snapshots}

    def team_note_context(self, team_id, year):
        """Preserve Score Analysis's existing team/year feedback context path."""
        scope_sql = "year=?" + ("" if team_id=="all" else " AND team_id=?")
        scope = (year,) if team_id=="all" else (year,team_id)
        parts=[]
        with self.db() as db:
            for table,column,label in [("feedback_v2","feedback","Preserved manager feedback"),
                                       ("saved_notes_v2","text","Saved Note"),
                                       ("messages","content","Manager conversation (not a Saved Note)")]:
                extra=" AND role='user'" if table=='messages' else ""
                for row in db.execute(f"SELECT team_id,finding_id,{column} AS text FROM {table} WHERE {scope_sql}{extra} ORDER BY rowid",scope):
                    parts.append(f"{label} [{row['team_id']} / {row['finding_id']}]:\n{row['text']}")
        return "\n\n".join(parts)

    def related_questions(self, item, policy, corpus, *, prompt_version=None):
        """Latest compatible saved suggestions for other overlapping findings; no provider calls."""
        with self.db() as db:
            rows=db.execute("SELECT finding_id,payload_json FROM ai_snapshots_v2 WHERE team_id=? AND year=? AND policy_version=? AND corpus_fingerprint=? AND finding_id!=?" + (" AND prompt_version=?" if prompt_version else "") + " ORDER BY seq DESC",
                (item['team_id'],item['year'],policy,corpus,item['id']) + ((prompt_version,) if prompt_version else ()))
            seen=set(); result=[]
            for row in rows:
                if row['finding_id'] in seen: continue
                seen.add(row['finding_id'])
                questions=row['finding_id'].split(':')[-1].split('-')
                if set(questions)&set(item['questions']):
                    result.append({'finding_id':row['finding_id'],'questions':json.loads(row['payload_json']).get('questions',[])})
            return result

    def save_snapshot_generation(self, key, item, payload, note_ids, policy, prompt, corpus):
        """A successful generation and its immutable snapshot commit together."""
        now = datetime.now(timezone.utc).isoformat()
        raw = json.dumps(payload)
        with self.db() as db:
            db.execute("INSERT INTO ai_snapshots_v2(snapshot_id,team_id,year,finding_id,created_at,note_ids_json,policy_version,prompt_version,corpus_fingerprint,payload_json,cache_key,anchor_note_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (payload["snapshot_id"],item["team_id"],item["year"],item["id"],now,json.dumps(note_ids),policy,prompt,corpus,raw,key,note_ids[-1] if note_ids else None))
            db.execute("INSERT OR REPLACE INTO generations VALUES (?,?,?,?,?,?)", (key,item["team_id"],item["year"],item["id"],raw,now))

    def snapshot(self, team_id, year, finding_id, snapshot_id=None):
        with self.db() as db:
            scope = (team_id,year,finding_id)
            row = db.execute("SELECT * FROM ai_snapshots_v2 WHERE team_id=? AND year=? AND finding_id=?" +
                (" AND snapshot_id=?" if snapshot_id else "") + " ORDER BY seq DESC LIMIT 1", scope + ((snapshot_id,) if snapshot_id else ())).fetchone()
            if not row:
                return None
            return {"snapshot_id":row["snapshot_id"],"created_at":row["created_at"],"note_ids":json.loads(row["note_ids_json"]),
                    "policy_version":row["policy_version"],"prompt_version":row["prompt_version"],"corpus_fingerprint":row["corpus_fingerprint"],"details":json.loads(row["payload_json"])}

    @contextmanager
    def db(self):
        if LOCAL_V2 and (RUNTIME.is_symlink() or not self.path.resolve().is_relative_to(RUNTIME.resolve())):
            raise ValueError("Local V2 cannot access another profile's database")
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        try:
            yield db
            db.commit()
        finally:
            db.close()

    def statuses(self, team_id, year):
        with self.db() as db:
            return {r["issue_id"]: dict(r) for r in db.execute("SELECT * FROM issue_status WHERE team_id=? AND year=?", (team_id,year))}

    def update_status(self, issue_id, team_id, year, addressed, feedback, actor):
        now = datetime.now(timezone.utc).isoformat()
        with self.db() as db:
            db.execute("INSERT OR REPLACE INTO issue_status VALUES (?,?,?,?,?,?,?)", (issue_id,team_id,year,int(addressed),feedback,now,actor))
            db.execute("INSERT INTO status_history(issue_id,addressed,feedback,actor,created_at) VALUES (?,?,?,?,?)",(issue_id,int(addressed),feedback,actor,now))

    def cached(self, key):
        with self.db() as db:
            row = db.execute("SELECT payload FROM generations WHERE cache_key=?",(key,)).fetchone()
            return json.loads(row[0]) if row else None

    def save_generation(self, key, team_id, year, finding_id, payload):
        with self.db() as db:
            db.execute("INSERT OR REPLACE INTO generations VALUES (?,?,?,?,?,?)",(key,team_id,year,finding_id,json.dumps(payload),datetime.now(timezone.utc).isoformat()))

    def history(self, team_id, year, finding_id):
        with self.db() as db:
            rows = db.execute("SELECT m.id,m.role,m.content,m.created_at,c.payload FROM messages m LEFT JOIN message_citations c ON c.message_id=m.id WHERE m.team_id=? AND m.year=? AND m.finding_id=? ORDER BY m.id",(team_id,year,finding_id))
            return [{k:r[k] for k in ['id','role','content','created_at']} | {'citations':json.loads(r['payload']) if r['payload'] else []} for r in rows]

    def clear_history(self, team_id, year, finding_id):
        """Remove only this finding's chat and its citations and chat activity."""
        scope = (team_id, year, finding_id)
        with self.db() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("DELETE FROM message_citations WHERE message_id IN (SELECT id FROM messages WHERE team_id=? AND year=? AND finding_id=?)", scope)
            removed = db.execute("DELETE FROM messages WHERE team_id=? AND year=? AND finding_id=?", scope).rowcount
            db.execute("DELETE FROM events_v2 WHERE team_id=? AND year=? AND finding_id=? AND kind='chat'", scope)
            return removed

    def save_messages(self, team_id, year, finding_id, message, answer, citations=None):
        with self.db() as db:
            for role,text in [("user",message),("assistant",answer)]:
                inserted = db.execute("INSERT INTO messages(team_id,year,finding_id,role,content,created_at) VALUES (?,?,?,?,?,?)",(team_id,year,finding_id,role,text,datetime.now(timezone.utc).isoformat()))
                if role == 'assistant' and citations:
                    db.execute('INSERT INTO message_citations VALUES (?,?)', (inserted.lastrowid, json.dumps(citations)))
