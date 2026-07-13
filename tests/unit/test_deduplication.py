"""Tests for deduplicating repeated imports."""

from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from browser_history_tracker.browser.timestamps import datetime_to_chromium_timestamp
from browser_history_tracker.cli import main
from browser_history_tracker.models import HistoryRecord
from browser_history_tracker.storage.text_export import append_history_records


def test_import_skips_existing_records_on_repeat_run(tmp_path, monkeypatch) -> None:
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

    first_exit = main(["import", "--config", str(config_path)])
    second_exit = main(["import", "--config", str(config_path)])

    output_path = config_dir / "history.txt"
    lines = output_path.read_text(encoding="utf-8").splitlines()
    assert first_exit == 0
    assert second_exit == 0
    assert len(lines) == 1
    assert "https://example.com/" in lines[0]


def test_legacy_history_lines_are_treated_as_seen(tmp_path) -> None:
    history_path = tmp_path / "history.txt"
    history_path.write_text(
        "2026-07-08T10:00:00+00:00\tchrome\tDefault\thttps://example.com/\tExample\n",
        encoding="utf-8",
    )

    record = _sample_record(tmp_path)
    new_records = append_history_records(history_path, [record])

    assert new_records == []
    assert history_path.read_text(encoding="utf-8").splitlines() == [
        "2026-07-08T10:00:00+00:00\tchrome\tDefault\thttps://example.com/\tExample"
    ]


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


def _sample_record(tmp_path: Path) -> HistoryRecord:
    return HistoryRecord(
        browser_name="chrome",
        profile_name="Default",
        url="https://example.com/",
        title="Example",
        visited_at=datetime(2026, 7, 8, 10, 0, tzinfo=UTC),
        visit_count=1,
        source_visit_time=1,
        source_visit_id=1,
        source_url_id=1,
        dedupe_key="sample-key",
    )
