"""Streaming reader for Chromium browser History SQLite databases."""

from __future__ import annotations

import hashlib
import sqlite3
from collections.abc import Iterator
from pathlib import Path

from browser_history_tracker.browser.snapshot import HistoryDatabaseSnapshotter
from browser_history_tracker.browser.timestamps import chromium_timestamp_to_datetime
from browser_history_tracker.errors import BrowserHistoryReadError
from browser_history_tracker.models import BrowserProfile, HistoryRecord, ImportCursor
from browser_history_tracker.logging_config import get_logger


READ_HISTORY_SQL = """
SELECT
    visits.id AS source_visit_id,
    urls.id AS source_url_id,
    urls.url AS url,
    urls.title AS title,
    urls.visit_count AS visit_count,
    visits.visit_time AS source_visit_time
FROM visits
JOIN urls ON urls.id = visits.url
ORDER BY visits.visit_time ASC, visits.id ASC
"""


READ_HISTORY_SINCE_SQL = """
SELECT
    visits.id AS source_visit_id,
    urls.id AS source_url_id,
    urls.url AS url,
    urls.title AS title,
    urls.visit_count AS visit_count,
    visits.visit_time AS source_visit_time
FROM visits
JOIN urls ON urls.id = visits.url
WHERE
    visits.visit_time > ?
    OR (visits.visit_time = ? AND visits.id > ?)
ORDER BY visits.visit_time ASC, visits.id ASC
"""


class ChromiumHistoryReader:
    """Read Chromium History SQLite records in bounded batches."""

    def __init__(
        self,
        snapshotter: HistoryDatabaseSnapshotter | None = None,
    ) -> None:
        self._snapshotter = snapshotter or HistoryDatabaseSnapshotter()

    def read(
        self,
        profile: BrowserProfile,
        batch_size: int,
    ) -> Iterator[HistoryRecord]:
        """Stream all records for a browser profile."""
        yield from self._read_query(profile, READ_HISTORY_SQL, (), batch_size)

    def read_since(
        self,
        profile: BrowserProfile,
        cursor: ImportCursor,
        batch_size: int,
    ) -> Iterator[HistoryRecord]:
        """Stream records newer than a durable profile cursor."""
        last_visit_time = cursor.last_visit_time or 0
        last_source_visit_id = cursor.last_source_visit_id or 0
        params = (last_visit_time, last_visit_time, last_source_visit_id)
        yield from self._read_query(profile, READ_HISTORY_SINCE_SQL, params, batch_size)

    def _read_query(
        self,
        profile: BrowserProfile,
        sql: str,
        params: tuple[int, ...],
        batch_size: int,
    ) -> Iterator[HistoryRecord]:
        if batch_size <= 0:
            msg = "batch_size must be a positive integer"
            raise ValueError(msg)

        with self._snapshotter.snapshot(profile) as snapshot_path:
            yield from read_chromium_history_file(
                snapshot_path=snapshot_path,
                profile=profile,
                sql=sql,
                params=params,
                batch_size=batch_size,
            )


def read_chromium_history_file(
    snapshot_path: Path,
    profile: BrowserProfile,
    sql: str = READ_HISTORY_SQL,
    params: tuple[int, ...] = (),
    batch_size: int = 1_000,
) -> Iterator[HistoryRecord]:
    """Stream history records from an already copied Chromium History file."""
    logger = get_logger(__name__)
    try:
        connection = sqlite3.connect(snapshot_path)
        try:
            connection.row_factory = sqlite3.Row
            cursor = connection.execute(sql, params)
            # Use fetchmany to avoid building a huge list in memory.
            while True:
                rows = cursor.fetchmany(batch_size)
                if not rows:
                    break
                logger.debug("Fetched %d rows from %s", len(rows), snapshot_path)
                for row in rows:
                    yield _record_from_row(profile, row)
        finally:
            connection.close()
    except sqlite3.Error as exc:
        msg = f"Unable to read Chromium History database: {snapshot_path}"
        raise BrowserHistoryReadError(msg) from exc


def _record_from_row(profile: BrowserProfile, row: sqlite3.Row) -> HistoryRecord:
    source_visit_time = int(row["source_visit_time"])
    url = str(row["url"])
    title = _optional_str(row["title"])
    source_visit_id = _optional_int(row["source_visit_id"])
    source_url_id = _optional_int(row["source_url_id"])

    return HistoryRecord(
        browser_name=profile.browser_name,
        profile_name=profile.profile_name,
        url=url,
        title=title,
        visited_at=chromium_timestamp_to_datetime(source_visit_time),
        visit_count=_optional_int(row["visit_count"]),
        source_visit_time=source_visit_time,
        source_visit_id=source_visit_id,
        source_url_id=source_url_id,
        dedupe_key=_dedupe_key(
            profile=profile,
            url=url,
            title=title,
            source_visit_time=source_visit_time,
            source_visit_id=source_visit_id,
            source_url_id=source_url_id,
        ),
    )


def _dedupe_key(
    profile: BrowserProfile,
    url: str,
    title: str | None,
    source_visit_time: int,
    source_visit_id: int | None,
    source_url_id: int | None,
) -> str:
    key_parts = (
        profile.browser_name.strip().lower(),
        profile.profile_name.strip().lower(),
        url.strip(),
        (title or "").strip(),
        str(source_visit_time),
        str(source_visit_id or ""),
        str(source_url_id or ""),
    )
    key = "\x1f".join(key_parts)
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def _optional_int(value: object) -> int | None:
    if value is None:
        return None
    return int(value)


def _optional_str(value: object) -> str | None:
    if value is None:
        return None
    return str(value)
