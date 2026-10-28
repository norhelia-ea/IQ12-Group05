"""Read-only legacy history capture for future migration verification.

The Phase 3 additive storage upgrade uses this to verify its private backup.
It never infers that an old issue is equivalent to a new detection.
"""
from dataclasses import dataclass
from contextlib import closing
from pathlib import Path
import sqlite3

LEGACY_HISTORY_TABLES = (
    "issue_status", "status_history", "generations", "messages", "message_citations"
)


@dataclass(frozen=True)
class LegacyTableSnapshot:
    name: str
    columns: tuple[str, ...]
    rows: tuple[tuple, ...]


@dataclass(frozen=True)
class LegacyHistorySnapshot:
    tables: tuple[LegacyTableSnapshot, ...]


def read_legacy_history(path: Path | str) -> LegacyHistorySnapshot:
    """Capture every legacy history row, including orphaned/retired issue IDs.

    Uses a consistent read transaction and SQLite mode=ro. Missing databases are
    never created. Raw stored payloads, IDs, timestamps and actor fields are kept
    verbatim; sessions and access tokens are deliberately outside this snapshot.
    This is an in-memory verification object, not a disk backup or migration.
    """
    uri = Path(path).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        try:
            db.execute("BEGIN")
            available = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            tables = []
            for name in LEGACY_HISTORY_TABLES:
                if name not in available:
                    continue
                cursor = db.execute(f'SELECT * FROM "{name}" ORDER BY rowid')
                tables.append(LegacyTableSnapshot(
                    name, tuple(column[0] for column in cursor.description), tuple(cursor.fetchall())
                ))
            return LegacyHistorySnapshot(tuple(tables))
        finally:
            db.rollback()
