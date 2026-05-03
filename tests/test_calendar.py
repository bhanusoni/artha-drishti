"""Tests for artha_drishti.earnings_calendar — quarter parsing and event filtering."""

from artha_drishti.earnings_calendar import EarningsEvent, filter_unprocessed, parse_quarter


def test_parse_quarter_q2fy26() -> None:
    quarter, year = parse_quarter("2025-08-15")
    assert quarter == "Q2FY26"
    assert year == 2025


def test_parse_quarter_q1fy26() -> None:
    quarter, year = parse_quarter("2025-05-20")
    assert quarter == "Q1FY26"
    assert year == 2025


def test_parse_quarter_q3fy26() -> None:
    quarter, year = parse_quarter("2025-11-01")
    assert quarter == "Q3FY26"
    assert year == 2025


def test_parse_quarter_q4fy26() -> None:
    # Jan–Mar belongs to Q4 of the same fiscal year
    quarter, year = parse_quarter("2026-02-10")
    assert quarter == "Q4FY26"
    assert year == 2026


def test_filter_unprocessed_excludes_done_events() -> None:
    events = [
        EarningsEvent("INFY.NS", "Infosys", "Q2FY26", 2025, "2025-08-15", "NSE", is_processed=True),
        EarningsEvent("TCS.NS", "TCS", "Q2FY26", 2025, "2025-08-20", "NSE", is_processed=False),
    ]
    result = filter_unprocessed(events)
    assert len(result) == 1
    assert result[0].ticker == "TCS.NS"


def test_filter_unprocessed_all_done_returns_empty() -> None:
    events = [
        EarningsEvent("INFY.NS", "Infosys", "Q2FY26", 2025, "2025-08-15", "NSE", is_processed=True),
    ]
    assert filter_unprocessed(events) == []


def test_filter_unprocessed_all_pending_returns_all() -> None:
    events = [
        EarningsEvent("INFY.NS", "Infosys", "Q2FY26", 2025, "2025-08-15", "NSE", is_processed=False),
        EarningsEvent("TCS.NS", "TCS", "Q2FY26", 2025, "2025-08-20", "NSE", is_processed=False),
    ]
    assert len(filter_unprocessed(events)) == 2
