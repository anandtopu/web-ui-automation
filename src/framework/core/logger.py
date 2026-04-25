"""Structured logging with a single configuration entry point.

Java analogue: SLF4J + Logback. Here we use stdlib `logging` plus `rich` for
pretty console output. A single `configure_logging()` is called from
conftest before the first test; tests/page objects just call `get_logger()`.
"""
from __future__ import annotations

import logging
import os
from typing import Any

from rich.logging import RichHandler

_CONFIGURED = False
_DEFAULT_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()


def configure_logging(level: str | int = _DEFAULT_LEVEL) -> None:
    """Idempotent root-logger setup. Safe to call multiple times."""
    global _CONFIGURED
    if _CONFIGURED:
        return

    handler = RichHandler(
        rich_tracebacks=True,
        show_path=False,
        markup=False,
        log_time_format="[%X]",
    )
    logging.basicConfig(
        level=level,
        format="%(name)s | %(message)s",
        handlers=[handler],
        force=True,
    )

    # Silence noisy third-party loggers
    for noisy in ("urllib3", "asyncio", "playwright"):
        logging.getLogger(noisy).setLevel(logging.WARNING)

    _CONFIGURED = True


def get_logger(name: str | None = None, **context: Any) -> logging.Logger:
    """Return a logger. `context` is reserved for future structlog migration."""
    if not _CONFIGURED:
        configure_logging()
    return logging.getLogger(name or "framework")
