"""Entry point — orchestrates the full Phase 1 data pipeline."""

import time

from artha_drishti.earnings_calendar import EarningsEvent, fetch_earnings_calendar, filter_unprocessed
from artha_drishti.db.processed_reports_repo import ProcessedReportsRepo
from artha_drishti.db.run_log_repo import RunLogRepo
from artha_drishti.extractor import extract_text
from artha_drishti.fetcher import fetch_report
from artha_drishti.portfolio import get_tickers, load_portfolio
from artha_drishti.utils.logger import get_logger

logger = get_logger(__name__)
_reports_repo = ProcessedReportsRepo()
_run_log = RunLogRepo()


def _process_event(event: EarningsEvent) -> bool:
    """Fetch and extract one event; return True on success, False on failure."""
    _reports_repo.mark_processing(event.ticker, event.quarter, event.year, event.exchange)
    try:
        file_path = fetch_report(event)
        if not file_path:
            raise RuntimeError("no report downloaded")

        text = extract_text(file_path)
        if not text:
            raise RuntimeError("no text extracted")

        _reports_repo.mark_done(event.ticker, event.quarter, event.year)
        return True

    except Exception as exc:
        _reports_repo.mark_failed(event.ticker, event.quarter, event.year, str(exc))
        logger.error(f"{event.ticker}/{event.quarter}: {exc}")
        return False


def run_pipeline() -> None:
    """Load portfolio → fetch calendar → download + extract unprocessed reports → log run."""
    start = time.time()
    errors = 0

    portfolio = load_portfolio()
    tickers = get_tickers(portfolio)

    events = fetch_earnings_calendar(tickers)
    unprocessed = filter_unprocessed(events)

    processed = 0
    for event in unprocessed:
        if _process_event(event):
            processed += 1
        else:
            errors += 1

    duration = round(time.time() - start, 2)

    _run_log.log_run(
        tickers_checked=len(tickers),
        reports_found=len(unprocessed),
        reports_processed=processed,
        errors=errors,
        duration_seconds=duration,
    )

    print(
        f"\nArthaDrishti run complete.\n"
        f"  Tickers checked      : {len(tickers)}\n"
        f"  New reports found    : {len(unprocessed)}\n"
        f"  Successfully processed: {processed}\n"
        f"  Failed               : {errors}\n"
        f"  Duration             : {duration}s"
    )


if __name__ == "__main__":
    run_pipeline()
