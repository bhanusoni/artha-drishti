"""
Loads and validates the user's portfolio from a CSV file.

Responsibilities:
- Read config/portfolio.csv (path from PORTFOLIO_PATH env var)
- Validate required columns: ticker, buy_price, quantity, exchange, buy_date
- Return a list of Position dataclass instances used by all downstream modules
- Raise clear errors for missing files or malformed rows

Functions implemented in Phase 1:
    load_portfolio(path: str) -> list[Position]
    validate_row(row: dict) -> bool
"""

from typing import NamedTuple


class Position(NamedTuple):
    ticker: str
    buy_price: float
    quantity: int
    exchange: str
    buy_date: str
    notes: str
