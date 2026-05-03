"""Fetches earnings calendar via yfinance and filters to unprocessed events."""

import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import yfinance as yf

from artha_drishti.config import config
from artha_drishti.db.processed_reports_repo import ProcessedReportsRepo
from artha_drishti.utils.logger import get_logger
from artha_drishti.utils.pipeline import pipeline_stage

logger = get_logger(__name__)
_repo = ProcessedReportsRepo()


@dataclass
class EarningsEvent:
    """A single earnings report event for one ticker."""

    ticker: str
    company_name: str
    quarter: str
    year: int
    report_date: str
    exchange: str
    is_processed: bool = False


def parse_quarter(report_date: str) -> tuple[str, int]:
    """Derive an Indian fiscal quarter label (e.g. Q2FY26) and calendar year from a date string."""
    dt = datetime.strptime(report_date[:10], "%Y-%m-%d")
    year = dt.year
    month = dt.month

    # Indian fiscal year: Apr–Mar; FY26 = Apr-2025 to Mar-2026
    if month in (4, 5, 6):
        quarter, fy = "Q1", year + 1
    elif month in (7, 8, 9):
        quarter, fy = "Q2", year + 1
    elif month in (10, 11, 12):
        quarter, fy = "Q3", year + 1
    else:
        quarter, fy = "Q4", year

    return f"{quarter}FY{str(fy)[-2:]}", year


@pipeline_stage("EarningsCalendar")
def fetch_earnings_calendar(tickers: list[str]) -> list[EarningsEvent]:
    """Fetch recent earnings dates for each ticker; skip tickers with no data."""
    events: list[EarningsEvent] = []
    cutoff = datetime.now(timezone.utc) - timedelta(days=config.max_report_age_days)

    for ticker in tickers:
        try:
            yf_ticker = yf.Ticker(ticker)
            earnings_dates = yf_ticker.earnings_dates

            if earnings_dates is None or earnings_dates.empty:
                logger.info(f"{ticker}: no earnings dates available")
                time.sleep(0.5)
                continue

            # earnings_dates is a DataFrame indexed by datetime (tz-aware)
            for dt_index, _ in earnings_dates.iterrows():
                report_dt = dt_index.to_pydatetime()
                if report_dt.tzinfo is None:
                    report_dt = report_dt.replace(tzinfo=timezone.utc)

                if report_dt < cutoff:
                    continue

                report_date_str = report_dt.strftime("%Y-%m-%d")
                quarter, year = parse_quarter(report_date_str)
                exchange = "NSE" if ticker.endswith(".NS") else (
                    "BSE" if ticker.endswith(".BO") else "NASDAQ"
                )

                events.append(
                    EarningsEvent(
                        ticker=ticker,
                        company_name=ticker,
                        quarter=quarter,
                        year=year,
                        report_date=report_date_str,
                        exchange=exchange,
                        is_processed=_repo.exists(ticker, quarter, year),
                    )
                )

            time.sleep(0.5)

        except Exception as exc:
            logger.warning(f"{ticker}: failed to fetch calendar — {exc}")

    logger.info(f"Found {len(events)} earnings events across {len(tickers)} tickers")
    return events


def filter_unprocessed(events: list[EarningsEvent]) -> list[EarningsEvent]:
    """Return only events that have not yet been successfully processed."""
    unprocessed = [e for e in events if not e.is_processed]
    logger.info(f"{len(unprocessed)} unprocessed events (skipped {len(events) - len(unprocessed)})")
    return unprocessed
