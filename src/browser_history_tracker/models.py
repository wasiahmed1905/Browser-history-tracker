"""Core domain models shared across future modules."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class BrowserProfile:
    """A Chromium browser profile that may contain a History database."""

    browser_name: str
    profile_name: str
    profile_path: Path
    history_path: Path


@dataclass(frozen=True)
class HistoryRecord:
    """Normalized browser history record used by the ingestion pipeline."""

    browser_name: str
    profile_name: str
    url: str
    title: str | None
    visited_at: datetime
    visit_count: int | None
    source_visit_time: int | None
    source_visit_id: int | None
    source_url_id: int | None
    dedupe_key: str


@dataclass(frozen=True)
class ImportCursor:
    """Durable progress marker for incremental browser history imports."""

    browser_name: str
    profile_name: str
    last_visit_time: int | None
    last_source_visit_id: int | None


@dataclass(frozen=True)
class ImportSummary:
    """Aggregate result from an import or monitor polling cycle."""

    profiles_seen: int = 0
    records_seen: int = 0
    records_inserted: int = 0
    duplicates_skipped: int = 0
    errors: int = 0
