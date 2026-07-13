"""Batching and metrics helpers for simple import workflows."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def collect_batches_and_metrics(records: list[dict[str, Any]], *, batch_size: int, output_path: Path | str) -> dict[str, int]:
    """Write records to a file in batches and collect metrics."""
    if batch_size <= 0:
        raise ValueError("batch_size must be a positive integer")

    output = Path(output_path)
    seen = 0
    inserted = 0
    duplicates = 0
    existing: set[str] = set()

    with output.open("a", encoding="utf-8") as handle:
        for index, record in enumerate(records, start=1):
            seen += 1
            key = record.get("url", "")
            if key in existing:
                duplicates += 1
                continue

            existing.add(key)
            inserted += 1
            handle.write(f"{record['url']}\t{record.get('title', '')}\n")

            if index % batch_size == 0:
                handle.flush()

    return {
        "records_seen": seen,
        "records_inserted": inserted,
        "duplicates_skipped": duplicates,
    }
