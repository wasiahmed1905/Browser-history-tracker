"""Tests for application configuration."""

from __future__ import annotations

import json

import pytest

from browser_history_tracker.config import AppConfig, load_config


def test_default_config_uses_expected_file_names() -> None:
    config = AppConfig.defaults()

    assert config.database_path.name == "history.sqlite3"
    assert config.text_output_path.name == "history.txt"
    assert config.json_export_path.name == "history.jsonl"
    assert config.batch_size == 1_000
    assert config.enabled_browsers == ("chrome", "edge")


def test_load_config_overrides_defaults(tmp_path) -> None:
    config_path = tmp_path / "config.json"
    config_path.write_text(
        json.dumps(
            {
                "app_data_dir": str(tmp_path / "app"),
                "batch_size": 250,
                "polling_interval_seconds": 5,
                "enabled_browsers": ["edge"],
                "log_level": "debug",
            }
        ),
        encoding="utf-8",
    )

    config = load_config(config_path)

    assert config.app_data_dir == tmp_path / "app"
    assert config.database_path == tmp_path / "app" / "history.sqlite3"
    assert config.batch_size == 250
    assert config.polling_interval_seconds == 5
    assert config.enabled_browsers == ("edge",)
    assert config.log_level == "DEBUG"


@pytest.mark.parametrize("value", [0, -1, True, "not-an-int"])
def test_invalid_batch_size_raises(value) -> None:
    with pytest.raises(ValueError, match="batch_size"):
        AppConfig.from_mapping({"batch_size": value})

