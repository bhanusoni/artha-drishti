"""APScheduler daily job — fires at 08:00 and handles missed runs on startup."""

import signal
import sys
from datetime import datetime, timedelta, timezone

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from artha_drishti.db.run_log_repo import RunLogRepo
from artha_drishti.utils.logger import get_logger

logger = get_logger(__name__)
_run_log = RunLogRepo()
_scheduler = BlockingScheduler()


def _run_with_logging() -> None:
    """Wrap run_pipeline with run-log bookkeeping for the scheduler."""
    from artha_drishti.main import run_pipeline
    logger.info("Scheduled run starting")
    run_pipeline()
    logger.info("Scheduled run finished")


def _check_missed_run() -> None:
    """If the last run was more than 25 hours ago, execute immediately on startup."""
    last = _run_log.get_last_run()
    if last is None:
        logger.info("No previous run found — running immediately")
        _run_with_logging()
        return

    last_run_at = datetime.fromisoformat(last["run_at"])
    if last_run_at.tzinfo is None:
        last_run_at = last_run_at.replace(tzinfo=timezone.utc)

    if datetime.now(timezone.utc) - last_run_at > timedelta(hours=25):
        logger.info("Missed run detected (>25 h since last run) — running immediately")
        _run_with_logging()


def _shutdown(signum: int, frame: object) -> None:
    """Gracefully stop the scheduler on SIGINT or SIGTERM."""
    logger.info(f"Signal {signum} received — shutting down scheduler")
    _scheduler.shutdown(wait=False)
    sys.exit(0)


def start_scheduler() -> None:
    """Register the daily 08:00 job, handle missed runs, then block."""
    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    _check_missed_run()

    _scheduler.add_job(_run_with_logging, CronTrigger(hour=8, minute=0))
    logger.info("Scheduler started — next run at 08:00")
    _scheduler.start()
