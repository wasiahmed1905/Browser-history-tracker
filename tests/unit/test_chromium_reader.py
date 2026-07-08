"""Tests for the streaming Chromium History reader."""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime
from pathlib import Path

import pytest

from browser_history_tracker.browser.chromium_reader import ChromiumHistoryReader
from browser_history_tracker.browser.timestamps import datetime_to_chromium_timestamp
from browser_history_tracker.errors import BrowserHistoryReadError
from browser_history_tracker.models import BrowserProfile, ImportCursor


def test_reader_streams_history_records(tmp_path) -> None:
    history_path = _create_history_database(tmp_path)
    profile = BrowserProfile("chrome", "Default", tmp_path, history_path)

    records = list(ChromiumHistoryReader().read(profile, batch_size=1))

    assert [record.url for record in records] == [
        "https://example.com/",
        "https://example.com/about",
    ]
    assert records[0].browser_name == "chrome"
    assert records[0].profile_name == "Default"
    assert records[0].title == "Example"
    assert records[0].source_visit_id == 10
    assert records[0].source_url_id == 1
    assert records[0].source_visit_time is not None
    assert len(records[0].dedupe_key) == 64


def test_reader_reads_since_cursor(tmp_path) -> None:
    history_path = _create_history_database(tmp_path)
    profile = BrowserProfile("chrome", "Default", tmp_path, history_path)
    first_visit_time = datetime_to_chromium_timestamp(
        datetime(2026, 7, 8, 10, 0, tzinfo=UTC)
    )
    cursor = ImportCursor(
        browser_name="chrome",
        profile_name="Default",
        last_visit_time=first_visit_time,
        last_source_visit_id=10,
    )

    records = list(ChromiumHistoryReader().read_since(profile, cursor, batch_size=100))

    assert [record.url for record in records] == ["https://example.com/about"]


def test_reader_rejects_invalid_batch_size(tmp_path) -> None:
    history_path = _create_history_database(tmp_path)
    profile = BrowserProfile("chrome", "Default", tmp_path, history_path)

    with pytest.raises(ValueError, match="batch_size"):
        list(ChromiumHistoryReader().read(profile, batch_size=0))


def test_reader_wraps_sqlite_errors(tmp_path) -> None:
    history_path = tmp_path / "History"
    history_path.write_text("not sqlite", encoding="utf-8")
    profile = BrowserProfile("chrome", "Default", tmp_path, history_path)

    with pytest.raises(BrowserHistoryReadError, match="Unable to read"):
        list(ChromiumHistoryReader().read(profile, batch_size=100))


def _create_history_database(tmp_path) -> Path:
    history_path = tmp_path / "History"
    first_visit_time = datetime_to_chromium_timestamp(
        datetime(2026, 7, 8, 10, 0, tzinfo=UTC)
    )
    second_visit_time = datetime_to_chromium_timestamp(
        datetime(2026, 7, 8, 11, 0, tzinfo=UTC)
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
        connection.executemany(
            """
            INSERT INTO urls
                (id, url, title, visit_count, typed_count, last_visit_time, hidden)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    1,
                    "https://example.com/",
                    "Example",
                    2,
                    0,
                    first_visit_time,
                    0,
                ),
                (
                    2,
                    "https://example.com/about",
                    "About",
                    1,
                    0,
                    second_visit_time,
                    0,
                ),
            ],
        )
        connection.executemany(
            """
            INSERT INTO visits
                (id, url, visit_time, from_visit, transition, segment_id, visit_duration)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (10, 1, first_visit_time, 0, 805306368, 0, 0),
                (11, 2, second_visit_time, 10, 805306368, 0, 0),
            ],
        )

    return history_path
