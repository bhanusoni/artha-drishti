"""Tests for artha_drishti.portfolio — loading and validation."""

import csv
from pathlib import Path

import pytest

from artha_drishti.portfolio import Portfolio, get_tickers, load_portfolio, validate_portfolio


def _write_csv(tmp_path: Path, rows: list[dict]) -> Path:
    """Helper — write rows to a temp CSV and return its path."""
    path = tmp_path / "portfolio.csv"
    fieldnames = ["ticker", "buy_price", "quantity", "exchange", "buy_date", "notes"]
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return path


_VALID_ROW = {
    "ticker": "INFY.NS",
    "buy_price": "1420.50",
    "quantity": "50",
    "exchange": "NSE",
    "buy_date": "2023-03-15",
    "notes": "core holding",
}


def test_valid_csv_loads_correctly(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = _write_csv(tmp_path, [_VALID_ROW])
    monkeypatch.setattr("artha_drishti.portfolio.config.portfolio_path", str(path))
    result = load_portfolio()
    assert len(result) == 1
    assert result[0].ticker == "INFY.NS"
    assert result[0].buy_price == 1420.50
    assert result[0].quantity == 50


def test_invalid_buy_price_is_skipped() -> None:
    rows = [{**_VALID_ROW, "buy_price": "0"}]
    result = validate_portfolio(rows)
    assert result == []


def test_negative_buy_price_is_skipped() -> None:
    rows = [{**_VALID_ROW, "buy_price": "-100"}]
    result = validate_portfolio(rows)
    assert result == []


def test_missing_ticker_raises_value_error() -> None:
    rows = [{**_VALID_ROW, "ticker": ""}]
    result = validate_portfolio(rows)
    assert result == []


def test_empty_csv_returns_empty_list() -> None:
    result = validate_portfolio([])
    assert result == []


def test_get_tickers_returns_correct_list() -> None:
    positions = [
        Portfolio("INFY.NS", 1420.0, 50, "NSE"),
        Portfolio("TCS.NS", 3480.0, 20, "NSE"),
    ]
    assert get_tickers(positions) == ["INFY.NS", "TCS.NS"]


def test_invalid_exchange_is_skipped() -> None:
    rows = [{**_VALID_ROW, "exchange": "UNKNOWN"}]
    result = validate_portfolio(rows)
    assert result == []


def test_mixed_rows_skips_invalid_keeps_valid() -> None:
    rows = [
        _VALID_ROW,
        {**_VALID_ROW, "ticker": "TCS.NS", "buy_price": "-5"},
        {**_VALID_ROW, "ticker": "WIPRO.NS"},
    ]
    result = validate_portfolio(rows)
    assert len(result) == 2
    assert {p.ticker for p in result} == {"INFY.NS", "WIPRO.NS"}
