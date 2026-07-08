"""Logging setup for the browser history tracker."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from browser_history_tracker.config import AppConfig


LOGGER_NAME = "browser_history_tracker"


def configure_logging(config: AppConfig) -> logging.Logger:
    """Configure package logging and return the package logger."""
    config.ensure_directories()

    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(_log_level(config.log_level))
    logger.handlers.clear()
    logger.propagate = False

    formatter = logging.Formatter(
        fmt="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z",
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(_log_level(config.log_level))
    logger.addHandler(console_handler)

    file_handler = RotatingFileHandler(
        config.log_dir / "browser_history_tracker.log",
        maxBytes=5_000_000,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(_log_level(config.log_level))
    logger.addHandler(file_handler)

    return logger


def get_logger(name: str) -> logging.Logger:
    """Return a child logger for a package module."""
    return logging.getLogger(f"{LOGGER_NAME}.{name}")


def _log_level(value: str) -> int:
    level = logging.getLevelName(value.upper())
    if isinstance(level, int):
        return level
    return logging.INFO

