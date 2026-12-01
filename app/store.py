"""История диалогов в SQLite: агент помнит контекст каждой сделки."""
import sqlite3
from pathlib import Path

from .config import settings

Path(settings.db_path).parent.mkdir(parents=True, exist_ok=True)
_db = sqlite3.connect(settings.db_path, check_same_thread=False)
_db.execute(
    "CREATE TABLE IF NOT EXISTS messages ("
    "id INTEGER PRIMARY KEY, lead_id INTEGER, role TEXT, content TEXT, "
    "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
)
_db.commit()


def add(lead_id: int, role: str, content: str) -> None:
    _db.execute("INSERT INTO messages (lead_id, role, content) VALUES (?, ?, ?)", (lead_id, role, content))
    _db.commit()


def history(lead_id: int) -> list[dict]:
    rows = _db.execute(
        "SELECT role, content FROM messages WHERE lead_id = ? ORDER BY id DESC LIMIT ?",
        (lead_id, settings.history_limit),
    ).fetchall()
    return [{"role": r, "content": c} for r, c in reversed(rows)]
