"""Centralised logger — writes to stdout and logs/artha_drishti.log."""

import logging
import sys
from pathlib import Path

_configured = False


def get_logger(name: str) -> logging.Logger:
    """Return a configured logger; sets up handlers on first call."""
    global _configured
    if not _configured:
        from artha_drishti.config import config

        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)

        fmt = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        level = getattr(logging, config.log_level.upper(), logging.INFO)

        root = logging.getLogger()
        root.setLevel(level)

        if not root.handlers:
            stdout_handler = logging.StreamHandler(sys.stdout)
            stdout_handler.setFormatter(logging.Formatter(fmt))

            file_handler = logging.FileHandler(log_dir / "artha_drishti.log")
            file_handler.setFormatter(logging.Formatter(fmt))

            root.addHandler(stdout_handler)
            root.addHandler(file_handler)

        _configured = True

    return logging.getLogger(name)
