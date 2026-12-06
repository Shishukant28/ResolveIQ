"""
Transactional SQLite Connection & Migration Manager.
"""
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Generator, List, Optional
from ..core.config import settings

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"

def get_db_path() -> Path:
    return settings.SQLITE_PATH

def init_db(db_path: Optional[Path] = None) -> None:
    target = db_path or get_db_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with sqlite3.connect(str(target)) as conn:
        conn.executescript(schema_sql)
        conn.commit()

@contextmanager
def get_db_connection(db_path: Optional[Path] = None) -> Generator[sqlite3.Connection, None, None]:
    target = db_path or get_db_path()
    if not target.exists():
        init_db(target)
    conn = sqlite3.connect(str(target), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def fetch_all(conn: sqlite3.Connection, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
    cur = conn.execute(query, params)
    return [dict(row) for row in cur.fetchall()]

def fetch_one(conn: sqlite3.Connection, query: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
    cur = conn.execute(query, params)
    row = cur.fetchone()
    return dict(row) if row else None

def execute_insert(conn: sqlite3.Connection, query: str, params: tuple = ()) -> int:
    cur = conn.execute(query, params)
    return int(cur.lastrowid)
