"""
Optional email delivery of the EarningsIQ digest (deferred to Phase 6).

Responsibilities:
- Format verdicts as an HTML email
- Send via SMTP using credentials from env (SMTP_HOST, SMTP_USER, SMTP_PASS)
- Intended as a fallback when Telegram is unavailable

Functions implemented in Phase 6:
    send_email_digest(verdicts: list[Verdict], recipient: str) -> bool
    format_html(verdicts: list[Verdict]) -> str
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from earningsiq.agents.verdict import Verdict
