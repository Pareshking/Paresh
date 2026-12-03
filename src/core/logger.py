"""
Structured logger for NSE Momentum Dashboard.
Standardized timestamped format for high-throughput quantitative pipelines.
"""

from __future__ import annotations

import logging
import sys


def setup_logger(
    name: str = "nse_momentum", level: int = logging.INFO
) -> logging.Logger:
    """Configures and returns a thread-safe structured logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(level)
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(level)
        formatter = logging.Formatter(
            fmt="%(asctime)s [%(levelname)s] (%(name)s) %(message)s",
            datefmt="%H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.propagate = False
    return logger


logger: logging.Logger = setup_logger()


def read_failed(path, exc: BaseException, fallback: str) -> None:
    """Say why a file was not read, before its reader falls back to an empty answer (S264 C02-035).

    An absent file is logged at info, an unreadable one at warning, so "absent" and "broken" no
    longer look the same. `fallback` says what the reader does instead ("no renames are joined").
    """
    if isinstance(exc, FileNotFoundError):
        logger.info("%s is absent; %s.", path, fallback)
    else:
        logger.warning("%s could not be read (%s: %s); %s.", path, type(exc).__name__, exc, fallback)
