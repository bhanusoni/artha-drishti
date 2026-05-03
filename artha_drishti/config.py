"""Config singleton — loads all settings from .env once at import time."""

import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    ollama_model: str = field(default_factory=lambda: os.getenv("OLLAMA_MODEL", "llama3.1:8b"))
    ollama_base_url: str = field(default_factory=lambda: os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"))
    db_path: str = field(default_factory=lambda: os.getenv("DB_PATH", "data/artha_drishti.db"))
    reports_dir: str = field(default_factory=lambda: os.getenv("REPORTS_DIR", "data/reports/"))
    telegram_bot_token: str = field(default_factory=lambda: os.getenv("TELEGRAM_BOT_TOKEN", ""))
    telegram_chat_id: str = field(default_factory=lambda: os.getenv("TELEGRAM_CHAT_ID", ""))
    portfolio_path: str = field(default_factory=lambda: os.getenv("PORTFOLIO_PATH", "config/portfolio.csv"))
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
    max_report_age_days: int = field(
        default_factory=lambda: int(os.getenv("MAX_REPORT_AGE_DAYS", "7"))
    )


config = Config()
