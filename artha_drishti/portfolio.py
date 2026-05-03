"""Loads and validates the user portfolio from a CSV file."""

import csv
from dataclasses import dataclass
from pathlib import Path

from artha_drishti.config import config
from artha_drishti.utils.logger import get_logger

logger = get_logger(__name__)

VALID_EXCHANGES = {"NSE", "BSE", "NASDAQ", "NYSE"}


@dataclass
class Portfolio:
    """Represents a single holding in the user's portfolio."""

    ticker: str
    buy_price: float
    quantity: int
    exchange: str
    buy_date: str = ""
    notes: str = ""


def load_portfolio() -> list[Portfolio]:
    """Read portfolio CSV from config.portfolio_path and return validated positions."""
    path = Path(config.portfolio_path)
    if not path.exists():
        raise FileNotFoundError(f"Portfolio CSV not found: {path}")
    with path.open(newline="") as fh:
        rows = list(csv.DictReader(fh))
    logger.info(f"Loaded {len(rows)} rows from {path}")
    return validate_portfolio(rows)


def validate_portfolio(rows: list[dict]) -> list[Portfolio]:
    """Validate each row; log and skip invalid ones, never raise on a bad row."""
    portfolio: list[Portfolio] = []
    for i, row in enumerate(rows, start=1):
        try:
            ticker = row.get("ticker", "").strip()
            if not ticker:
                raise ValueError("ticker is empty")

            buy_price = float(row.get("buy_price", 0))
            if buy_price <= 0:
                raise ValueError(f"buy_price must be > 0, got {buy_price}")

            quantity = int(row.get("quantity", 0))
            if quantity <= 0:
                raise ValueError(f"quantity must be > 0, got {quantity}")

            exchange = row.get("exchange", "").strip().upper()
            if exchange not in VALID_EXCHANGES:
                raise ValueError(f"exchange must be one of {VALID_EXCHANGES}, got {exchange!r}")

            portfolio.append(
                Portfolio(
                    ticker=ticker,
                    buy_price=buy_price,
                    quantity=quantity,
                    exchange=exchange,
                    buy_date=row.get("buy_date", "").strip(),
                    notes=row.get("notes", "").strip(),
                )
            )
        except (ValueError, KeyError) as exc:
            logger.warning(f"Row {i} skipped: {exc}")

    logger.info(f"Validated {len(portfolio)}/{len(rows)} portfolio rows")
    return portfolio


def get_tickers(portfolio: list[Portfolio]) -> list[str]:
    """Return the list of ticker symbols from a validated portfolio."""
    return [p.ticker for p in portfolio]
