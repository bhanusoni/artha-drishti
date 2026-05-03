"""Repository for the processed_reports table — no raw SQL anywhere else."""

from datetime import datetime, timezone

from artha_drishti.db.connection import get_db


class ProcessedReportsRepo:
    """CRUD interface for tracking which earnings reports have been processed."""

    def exists(self, ticker: str, quarter: str, year: int) -> bool:
        """Return True if a report for this ticker/quarter/year is already done."""
        with get_db() as conn:
            row = conn.execute(
                "SELECT id FROM processed_reports "
                "WHERE ticker=? AND quarter=? AND year=? AND status='done'",
                (ticker, quarter, year),
            ).fetchone()
            return row is not None

    def mark_processing(self, ticker: str, quarter: str, year: int, exchange: str) -> None:
        """Insert or ignore a row with status=processing and set fetched_at."""
        now = datetime.now(timezone.utc).isoformat()
        with get_db() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO processed_reports "
                "(ticker, quarter, year, exchange, status, fetched_at) "
                "VALUES (?,?,?,?,'processing',?)",
                (ticker, quarter, year, exchange, now),
            )
            conn.commit()

    def mark_done(self, ticker: str, quarter: str, year: int) -> None:
        """Set status=done and processed_at for an existing row."""
        now = datetime.now(timezone.utc).isoformat()
        with get_db() as conn:
            conn.execute(
                "UPDATE processed_reports SET status='done', processed_at=? "
                "WHERE ticker=? AND quarter=? AND year=?",
                (now, ticker, quarter, year),
            )
            conn.commit()

    def mark_failed(self, ticker: str, quarter: str, year: int, error: str) -> None:
        """Set status=failed and record the error message."""
        now = datetime.now(timezone.utc).isoformat()
        with get_db() as conn:
            conn.execute(
                "UPDATE processed_reports SET status='failed', processed_at=?, error_message=? "
                "WHERE ticker=? AND quarter=? AND year=?",
                (now, error, ticker, quarter, year),
            )
            conn.commit()

    def get_pending(self) -> list[dict]:
        """Return all rows with status=processing."""
        with get_db() as conn:
            rows = conn.execute(
                "SELECT * FROM processed_reports WHERE status='processing'"
            ).fetchall()
            return [dict(r) for r in rows]

    def get_all(self) -> list[dict]:
        """Return all rows in processed_reports ordered by fetched_at desc."""
        with get_db() as conn:
            rows = conn.execute(
                "SELECT * FROM processed_reports ORDER BY fetched_at DESC"
            ).fetchall()
            return [dict(r) for r in rows]
