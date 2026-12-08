"""SQLite-backed calculation history."""
import sqlite3
from datetime import datetime
from pathlib import Path


def _connect(path):
    db = sqlite3.connect(str(path), timeout=10)
    db.row_factory = sqlite3.Row
    return db


def initialize(path):
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    with _connect(path) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT, expression TEXT NOT NULL, result TEXT NOT NULL,
            transcription TEXT, created_at TEXT NOT NULL)""")


def add(path, expression, result, transcription=None):
    with _connect(path) as db:
        cur = db.execute(
            "INSERT INTO calculations(expression,result,transcription,created_at) VALUES(?,?,?,?)",
            (expression, str(result), transcription, datetime.now().astimezone().isoformat(timespec="seconds")),
        )
        return cur.lastrowid


def list_all(path, limit=100):
    with _connect(path) as db:
        return db.execute(
            "SELECT id,expression,result,transcription,created_at FROM calculations ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()


def delete(path, calculation_id):
    with _connect(path) as db:
        db.execute("DELETE FROM calculations WHERE id=?", (int(calculation_id),))


def clear_all(path):
    with _connect(path) as db:
        db.execute("DELETE FROM calculations")


def close(path):
    """Compatibility no-op: connections are scoped per operation."""
    return None
