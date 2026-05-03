"""
Verdict agent — combines analyst output with portfolio context to produce Hold/Trim/Exit.

Responsibilities:
- Accept an AnalystOutput and the user's Position (buy price, quantity)
- Compute unrealised P&L and position size context
- Build a second LLM prompt asking for a portfolio-aware recommendation
- Return a Verdict dataclass with action, confidence, and one-line rationale

Functions implemented in Phase 3:
    generate_verdict(analysis: AnalystOutput, position: Position) -> Verdict
    build_verdict_prompt(analysis: AnalystOutput, position: Position) -> str
    parse_verdict(raw: str) -> Verdict | None
"""

from typing import NamedTuple


class Verdict(NamedTuple):
    ticker: str
    action: str        # "Hold" | "Trim" | "Exit"
    confidence: str    # "High" | "Medium" | "Low"
    rationale: str
