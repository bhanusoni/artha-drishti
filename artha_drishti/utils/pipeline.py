"""Pipeline stage decorator — uniform logging and timing for every stage."""

import time
from collections.abc import Callable
from functools import wraps
from typing import Any

from artha_drishti.utils.logger import get_logger

logger = get_logger(__name__)


def pipeline_stage(stage_name: str) -> Callable:
    """Wrap a function with start/complete/error logging and elapsed-time reporting."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            logger.info(f"[{stage_name}] Starting")
            start = time.time()
            try:
                result = func(*args, **kwargs)
                duration = round(time.time() - start, 2)
                logger.info(f"[{stage_name}] Completed in {duration}s")
                return result
            except Exception as e:
                logger.error(f"[{stage_name}] Failed: {e}")
                raise
        return wrapper
    return decorator
