"""
SQLite-backed cache layer for LLM responses and parsed report metadata.

Responsibilities:
- Store (ticker, report_date, llm_response) rows to avoid re-running LLM on the same report
- Store parsed text extracted from PDFs so pdfplumber runs only once per document
- Expose simple get/set interface; callers do not interact with SQLite directly
- Handle schema migrations between versions

Functions implemented in Phase 3:
    init_db(db_path: str) -> None
    get_cached_response(ticker: str, report_date: str) -> str | None
    set_cached_response(ticker: str, report_date: str, response: str) -> None
    get_cached_text(ticker: str, report_date: str) -> str | None
    set_cached_text(ticker: str, report_date: str, text: str) -> None
"""
