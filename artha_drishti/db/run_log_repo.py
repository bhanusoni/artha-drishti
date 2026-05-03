"""Repository for the run_log table — records each pipeline execution."""

from datetime import datetime, timezone

from artha_drishti.db.connection import get_db


class RunLogRepo:
    """Append-only log of pipeline runs; used for missed-run detection in scheduler."""

    def log_run(
        self,
        tickers_checked: int,
        reports_found: int,
        reports_processed: int,
        errors: int,
        duration_seconds: float,
    ) -> None:
        """Insert a new run record."""
        now = datetime.now(timezone.utc).isoformat()
        with get_db() as conn:
            conn.execute(
                "INSERT INTO run_log "
                "(run_at, tickers_checked, reports_found, reports_processed, errors, duration_seconds) "
                "VALUES (?,?,?,?,?,?)",
                (now, tickers_checked, reports_found, reports_processed, errors, duration_seconds),
            )
            conn.commit()

    def get_last_run(self) -> dict | None:
        """Return the most recent run record, or None if no runs exist."""
        with get_db() as conn:
            row = conn.execute(
                "SELECT * FROM run_log ORDER BY run_at DESC LIMIT 1"
            ).fetchone()
            return dict(row) if row else None

    def get_all_runs(self) -> list[dict]:
        """Return all run records ordered most-recent first."""
        with get_db() as conn:
            rows = conn.execute(
                "SELECT * FROM run_log ORDER BY run_at DESC"
            ).fetchall()
            return [dict(r) for r in rows]
