"""Core logic for normalizing and deduplicating simple record input."""

from __future__ import annotations

from typing import Any


def process_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Normalize and deduplicate records by URL."""
    seen: set[str] = set()
    normalized: list[dict[str, Any]] = []

    for record in records:
        url = str(record.get("url", "")).strip()
        if not url or url in seen:
            continue
        seen.add(url)
        normalized.append(
            {
                "url": url,
                "title": str(record.get("title", "") or ""),
            }
        )

    return normalized
