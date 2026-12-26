import sqlite3
from pathlib import Path
from typing import List, Dict

class LivingMemory:
    """Shared persistent SQLite memory across all agents & group chat rooms."""
    def __init__(self, db_path: str = "open_agent_hub.db"):
        self.db_path = Path(db_path)
        self._init_db()

    def _conn(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self._conn() as c:
            c.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    room_id TEXT NOT NULL,
                    sender TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            c.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    room_id TEXT NOT NULL,
                    key TEXT NOT NULL,
                    value TEXT NOT NULL,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def add_message(self, room_id: str, sender: str, role: str, content: str):
        with self._conn() as c:
            c.execute("INSERT INTO messages (room_id, sender, role, content) VALUES (?, ?, ?, ?)",
                      (room_id, sender, role, content))

    def get_history(self, room_id: str, limit: int = 20) -> List[Dict]:
        with self._conn() as c:
            rows = c.execute(
                "SELECT sender, role, content, created_at FROM messages WHERE room_id = ? ORDER BY id DESC LIMIT ?",
                (room_id, limit),
            ).fetchall()
        return [{"sender": r[0], "role": r[1], "content": r[2], "created_at": r[3]} for r in reversed(rows)]

    def save_note(self, room_id: str, key: str, value: str):
        with self._conn() as c:
            c.execute("INSERT INTO notes (room_id, key, value) VALUES (?, ?, ?)", (room_id, key, value))

    def get_notes(self, room_id: str, limit: int = 10) -> List[Dict]:
        with self._conn() as c:
            rows = c.execute(
                "SELECT key, value FROM notes WHERE room_id = ? ORDER BY id DESC LIMIT ?",
                (room_id, limit),
            ).fetchall()
        return [{"key": r[0], "value": r[1]} for r in reversed(rows)]
