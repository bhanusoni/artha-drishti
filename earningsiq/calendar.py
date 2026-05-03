"""
Manages the earnings calendar — which stocks report when.

Responsibilities:
- Query yfinance for upcoming earnings dates for all tickers in the portfolio
- Return a sorted list of (ticker, report_date) pairs for the next N days
- Persist the calendar to SQLite so repeated runs don't hammer the API

Functions implemented in Phase 2:
    fetch_calendar(tickers: list[str], lookahead_days: int) -> list[tuple[str, str]]
    get_reporting_today(tickers: list[str]) -> list[str]
"""
