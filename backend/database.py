from __future__ import annotations
import sqlite3
from contextlib import contextmanager
from config import DB_PATH

SCHEMA = '''
CREATE TABLE IF NOT EXISTS media (
 id TEXT PRIMARY KEY, path TEXT NOT NULL UNIQUE, name TEXT NOT NULL,
 relative_path TEXT NOT NULL, category TEXT NOT NULL, extension TEXT,
 size INTEGER NOT NULL DEFAULT 0, modified TEXT, device_serial TEXT,
 updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_media_category ON media(category);
CREATE INDEX IF NOT EXISTS idx_media_name ON media(name);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS downloads (
 id TEXT PRIMARY KEY, media_id TEXT NOT NULL, filename TEXT NOT NULL,
 destination TEXT NOT NULL, status TEXT NOT NULL, progress INTEGER NOT NULL DEFAULT 0,
 error TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
'''

@contextmanager
def db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()

def init_db():
    with db() as conn:
        conn.executescript(SCHEMA)

def rows(sql: str, params=()):
    with db() as conn:
        return [dict(row) for row in conn.execute(sql, params).fetchall()]

def one(sql: str, params=()):
    with db() as conn:
        row = conn.execute(sql, params).fetchone()
        return dict(row) if row else None
