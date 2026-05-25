import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path("consultant_log.sqlite3")

def init_db(path: Path = DB_PATH):
    with sqlite3.connect(path) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS dialog_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            mode TEXT NOT NULL
        )""")
        con.commit()

def save_dialog(question: str, answer: str, mode: str, path: Path = DB_PATH):
    init_db(path)
    with sqlite3.connect(path) as con:
        con.execute(
            "INSERT INTO dialog_log(created_at, question, answer, mode) VALUES (?, ?, ?, ?)",
            (datetime.utcnow().isoformat(timespec="seconds"), question, answer, mode),
        )
        con.commit()

def count_dialogs(path: Path = DB_PATH) -> int:
    init_db(path)
    with sqlite3.connect(path) as con:
        row = con.execute("SELECT COUNT(*) FROM dialog_log").fetchone()
        return int(row[0])
