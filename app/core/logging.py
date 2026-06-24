"""Centralised logging configuration.

A single ``configure_logging`` call wires up a consistent, timestamped log
format for the whole application. Calling it from the app's startup keeps
logging behaviour predictable instead of relying on library defaults.
"""

import logging

from app.core.config import get_settings

_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def configure_logging() -> None:
    """Configure the root logger using the level from application settings."""

    settings = get_settings()
    logging.basicConfig(
        level=settings.log_level.upper(),
        format=_LOG_FORMAT,
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def get_logger(name: str) -> logging.Logger:
    """Return a module-scoped logger.

    Using ``__name__`` as ``name`` at the call site keeps log lines traceable
    back to the exact module that emitted them.
    """

    return logging.getLogger(name)
