import sqlite3
from pathlib import Path
from src.config import DB_PATH

SCHEMA = (
    "CREATE TABLE IF NOT EXISTS users ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL UNIQUE, "
    "password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('Administrator','Advisor')), "
    "is_active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);"
    "CREATE TABLE IF NOT EXISTS students ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT, student_id TEXT NOT NULL UNIQUE, "
    "display_name TEXT NOT NULL, outcome TEXT NOT NULL, data_json TEXT NOT NULL, "
    "created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);"
    "CREATE INDEX IF NOT EXISTS idx_students_student_id ON students(student_id);"
    "CREATE INDEX IF NOT EXISTS idx_students_outcome ON students(outcome);"
)

def get_connection(db_path=None):
    path = Path(db_path or DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def initialize_database(db_path=None):
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA)
