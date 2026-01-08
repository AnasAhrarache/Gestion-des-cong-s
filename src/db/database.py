import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

_ENV_DB_PATH = os.getenv("CONGES_DB_PATH")
DB_PATH = Path(_ENV_DB_PATH).resolve() if _ENV_DB_PATH else Path(__file__).resolve().parents[2] / "conges.db"

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # Important in SQLite: foreign keys must be enabled per-connection
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def db_cursor():
    conn = get_connection()
    try:
        cur = conn.cursor()
        yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


