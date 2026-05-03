"""
Downloads earnings reports (PDFs and press releases) for a given ticker.

Responsibilities:
- Try SEC EDGAR first (for US-listed stocks via sec-edgar-downloader)
- Fall back to investor-relations page scraping for Indian stocks
- Save raw files under REPORTS_DIR/<ticker>/<date>/
- Return the local file path for the cache and LLM pipeline

Functions implemented in Phase 2:
    fetch_report(ticker: str, report_date: str) -> str | None
    fetch_from_edgar(ticker: str) -> str | None
    fetch_from_web(ticker: str, report_date: str) -> str | None
"""
