"""Single SQLite connection context manager; runs schema migrations on first call."""

import sqlite3
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path

from artha_drishti.config import config


def _run_migrations(conn: sqlite3.Connection) -> None:
    """Create tables if they don't exist — safe to call on every connection open."""
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS processed_reports (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker          TEXT    NOT NULL,
            quarter         TEXT    NOT NULL,
            year            INTEGER NOT NULL,
            exchange        TEXT,
            status          TEXT    NOT NULL DEFAULT 'processing',
            fetched_at      TEXT,
            processed_at    TEXT,
            error_message   TEXT,
            UNIQUE(ticker, quarter, year)
        );

        CREATE TABLE IF NOT EXISTS run_log (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            run_at              TEXT    NOT NULL,
            tickers_checked     INTEGER,
            reports_found       INTEGER,
            reports_processed   INTEGER,
            errors              INTEGER,
            duration_seconds    REAL
        );

        CREATE TABLE IF NOT EXISTS llm_cache (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            cache_key   TEXT    NOT NULL UNIQUE,
            agent_name  TEXT    NOT NULL,
            output_json TEXT    NOT NULL,
            created_at  TEXT    NOT NULL
        );
    """)
    conn.commit()


@contextmanager
def get_db() -> Generator[sqlite3.Connection, None, None]:
    """Yield an open, migration-ready SQLite connection; close it on exit."""
    db_path = Path(config.db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        _run_migrations(conn)
        yield conn
    finally:
        conn.close()
