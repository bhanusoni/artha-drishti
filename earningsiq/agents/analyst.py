"""
LLM analyst agent — extracts key financial signals from earnings report text.

Responsibilities:
- Accept raw text extracted from an earnings PDF or press release
- Build a structured prompt and send it to the local Ollama model
- Parse the LLM response into a structured AnalystOutput (revenue, EPS, guidance, risks)
- Return None on parse failure so the pipeline degrades gracefully

Functions implemented in Phase 3:
    analyse(report_text: str, ticker: str) -> AnalystOutput | None
    build_prompt(report_text: str, ticker: str) -> str
    parse_response(raw: str) -> AnalystOutput | None
"""

from typing import NamedTuple


class AnalystOutput(NamedTuple):
    ticker: str
    revenue_growth: str
    eps_beat: bool | None
    guidance: str
    key_risks: list[str]
    raw_summary: str
