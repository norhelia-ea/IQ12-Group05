"""Local prototype state. No API keys or raw employee survey records are stored."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from .config import RUNTIME


class Store:
    def __init__(self, path=None):
        RUNTIME.mkdir(exist_ok=True)
        self.path = path or RUNTIME / "iq12.sqlite3"
        with self.db() as db:
            db.executescript('''
            CREATE TABLE IF NOT EXISTS issue_status (issue_id TEXT PRIMARY KEY, team_id TEXT, year INTEGER, addressed INTEGER, feedback TEXT, updated_at TEXT, updated_by TEXT);
            CREATE TABLE IF NOT EXISTS status_history (id INTEGER PRIMARY KEY, issue_id TEXT, addressed INTEGER, feedback TEXT, actor TEXT, created_at TEXT);
            CREATE TABLE IF NOT EXISTS access_grants (team_id TEXT PRIMARY KEY, enabled INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS generations (cache_key TEXT PRIMARY KEY, team_id TEXT, year INTEGER, finding_id TEXT, payload TEXT, created_at TEXT);
            CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, team_id TEXT, year INTEGER, finding_id TEXT, role TEXT, content TEXT, created_at TEXT);
            CREATE TABLE IF NOT EXISTS message_citations (message_id INTEGER PRIMARY KEY REFERENCES messages(id), payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, profile TEXT, created_at TEXT);
            ''')

    @contextmanager
    def db(self):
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

    def save_messages(self, team_id, year, finding_id, message, answer, citations=None):
        with self.db() as db:
            for role,text in [("user",message),("assistant",answer)]:
                inserted = db.execute("INSERT INTO messages(team_id,year,finding_id,role,content,created_at) VALUES (?,?,?,?,?,?)",(team_id,year,finding_id,role,text,datetime.now(timezone.utc).isoformat()))
                if role == 'assistant' and citations:
                    db.execute('INSERT INTO message_citations VALUES (?,?)', (inserted.lastrowid, json.dumps(citations)))
