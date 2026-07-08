"""Text export helpers for browser history records."""

from __future__ import annotations

from pathlib import Path

from browser_history_tracker.models import HistoryRecord


def append_history_records(path: Path, records: list[HistoryRecord]) -> None:
    """Append normalized history records to a text export file."""
    with path.open("a", encoding="utf-8") as handle:
        for record in records:
            handle.write(_format_record(record))
            handle.write("\n")


def _format_record(record: HistoryRecord) -> str:
    visited_at = record.visited_at.isoformat()
    return f"{visited_at}\t{record.browser_name}\t{record.profile_name}\t{record.url}\t{record.title or ''}"
