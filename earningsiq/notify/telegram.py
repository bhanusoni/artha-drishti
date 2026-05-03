"""
Sends the daily EarningsIQ digest to a Telegram chat via Bot API.

Responsibilities:
- Format a list of Verdict objects into a readable Telegram message (Markdown)
- Send via python-telegram-bot using TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID from env
- Retry up to 3 times on network failure
- Log delivery success/failure without raising — notification is best-effort

Functions implemented in Phase 4:
    send_digest(verdicts: list[Verdict]) -> bool
    format_message(verdicts: list[Verdict]) -> str
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from earningsiq.agents.verdict import Verdict
