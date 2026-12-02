import sqlite3, os, json
from datetime import datetime

DB_PATH = "data/chat_history.db"

def _conn():
    os.makedirs("data", exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            title TEXT,
            mode TEXT,
            data TEXT,
            created_at TEXT
        )
    """)
    return con

def save_session(session_id: str, title: str, mode: str, data: dict):
    con = _conn()
    con.execute(
        "INSERT OR REPLACE INTO sessions (id, title, mode, data, created_at) VALUES (?,?,?,?,?)",
        (session_id, title, mode, json.dumps(data), datetime.now().isoformat()),
    )
    con.commit(); con.close()

def load_session(session_id: str) -> dict:
    con = _conn()
    row = con.execute("SELECT data FROM sessions WHERE id=?", (session_id,)).fetchone()
    con.close()
    return json.loads(row[0]) if row else {}

def list_sessions(search: str = "") -> list:
    con = _conn()
    q = "SELECT id, title, mode, created_at FROM sessions"
    params = ()
    if search:
        q += " WHERE title LIKE ?"
        params = (f"%{search}%",)
    q += " ORDER BY created_at DESC"
    rows = con.execute(q, params).fetchall()
    con.close()
    return [{"id": r[0], "title": r[1], "mode": r[2], "created_at": r[3]} for r in rows]

def delete_session(session_id: str):
    con = _conn()
    con.execute("DELETE FROM sessions WHERE id=?", (session_id,))
    con.commit()
    con.close()