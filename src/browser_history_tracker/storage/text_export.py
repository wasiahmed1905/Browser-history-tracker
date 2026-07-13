"""Text export helpers for browser history records."""

from __future__ import annotations

from pathlib import Path

from browser_history_tracker.models import HistoryRecord


def append_history_records(path: Path, records: list[HistoryRecord]) -> list[HistoryRecord]:
    """Append new normalized history records to a text export file."""
    seen_keys = _existing_dedupe_keys(path)
    new_records: list[HistoryRecord] = []

    with path.open("a", encoding="utf-8") as handle:
        for record in records:
            identities = _record_identities(record)
            if identities & seen_keys:
                continue
            handle.write(_format_record(record))
            handle.write("\n")
            seen_keys.update(identities)
            new_records.append(record)

    return new_records


def _existing_dedupe_keys(path: Path) -> set[str]:
    if not path.exists():
        return set()

    keys: set[str] = set()
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) >= 6:
                keys.add(parts[5])
            elif len(parts) >= 5:
                keys.add(_legacy_identity(parts[0], parts[1], parts[2], parts[3], parts[4]))
    return keys


def _record_identities(record: HistoryRecord) -> set[str]:
    identities = {
        _legacy_identity(
            record.visited_at.isoformat(),
            record.browser_name,
            record.profile_name,
            record.url,
            record.title or "",
        )
    }
    if record.dedupe_key:
        identities.add(record.dedupe_key)
    return identities


def _legacy_identity(
    visited_at: str,
    browser_name: str,
    profile_name: str,
    url: str,
    title: str,
) -> str:
    return f"{visited_at}\t{browser_name}\t{profile_name}\t{url}\t{title}"


def _format_record(record: HistoryRecord) -> str:
    visited_at = record.visited_at.isoformat()
    return (
        f"{visited_at}\t{record.browser_name}\t{record.profile_name}\t"
        f"{record.url}\t{record.title or ''}\t{record.dedupe_key}"
    )
