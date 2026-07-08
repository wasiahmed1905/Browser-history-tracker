"""Tests for importing browser history into local outputs."""

from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from browser_history_tracker.browser.timestamps import datetime_to_chromium_timestamp
from browser_history_tracker.cli import main


def test_import_command_writes_history_file(tmp_path, monkeypatch) -> None:
    config_dir = tmp_path / "app"
    config_dir.mkdir()
    chrome_root = tmp_path / "Google" / "Chrome" / "User Data"
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    _create_history_database(chrome_root / "Default")
    config_path = tmp_path / "config.json"
    config_path.write_text(
        json.dumps(
            {
                "app_data_dir": str(config_dir),
                "enabled_browsers": ["chrome"],
                "batch_size": 1,
            }
        ),
        encoding="utf-8",
    )

    exit_code = main(["import", "--config", str(config_path)])

    output_path = config_dir / "history.txt"
    assert exit_code == 0
    assert output_path.exists()
    assert "https://example.com/" in output_path.read_text(encoding="utf-8")
    assert "Example" in output_path.read_text(encoding="utf-8")


def _create_history_database(profile_dir: Path) -> Path:
    profile_dir.mkdir(parents=True, exist_ok=True)
    history_path = profile_dir / "History"
    first_visit_time = datetime_to_chromium_timestamp(
        datetime(2026, 7, 8, 10, 0, tzinfo=UTC)
    )

    with sqlite3.connect(history_path) as connection:
        connection.executescript(
            """
            CREATE TABLE urls (
                id INTEGER PRIMARY KEY,
                url LONGVARCHAR,
                title LONGVARCHAR,
                visit_count INTEGER,
                typed_count INTEGER,
                last_visit_time INTEGER,
                hidden INTEGER
            );

            CREATE TABLE visits (
                id INTEGER PRIMARY KEY,
                url INTEGER,
                visit_time INTEGER,
                from_visit INTEGER,
                transition INTEGER,
                segment_id INTEGER,
                visit_duration INTEGER
            );
            """
        )
        connection.execute(
            """
            INSERT INTO urls (id, url, title, visit_count, typed_count, last_visit_time, hidden)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (1, "https://example.com/", "Example", 2, 0, first_visit_time, 0),
        )
        connection.execute(
            """
            INSERT INTO visits (id, url, visit_time, from_visit, transition, segment_id, visit_duration)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (10, 1, first_visit_time, 0, 805306368, 0, 0),
        )

    return history_path
