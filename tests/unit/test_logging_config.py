"""Tests for logging configuration."""

from __future__ import annotations

from browser_history_tracker.config import AppConfig
from browser_history_tracker.logging_config import configure_logging


def test_configure_logging_creates_log_file(tmp_path) -> None:
    config = AppConfig.from_mapping({"app_data_dir": str(tmp_path)})

    logger = configure_logging(config)
    logger.info("setup test")

    log_file = tmp_path / "logs" / "browser_history_tracker.log"
    assert log_file.exists()
    assert logger.handlers

