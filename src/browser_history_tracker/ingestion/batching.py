from __future__ import annotations

import logging
from collections.abc import Callable, Iterable
from pathlib import Path

from browser_history_tracker.models import BrowserProfile, HistoryRecord, ImportSummary
from browser_history_tracker.storage.text_export import _format_record, append_history_records


BatchFlushCallback = Callable[[list[HistoryRecord], list[HistoryRecord], ImportSummary], None]


def process_record_batches(
    records: Iterable[HistoryRecord],
    *,
    batch_size: int,
    output_path: Path,
    profile: BrowserProfile,
    logger: logging.Logger,
    summary: ImportSummary | None = None,
    on_batch_flushed: BatchFlushCallback | None = None,
) -> ImportSummary:
    """Stream records through bounded batches and update import metrics."""
    if batch_size <= 0:
        msg = "batch_size must be a positive integer"
        raise ValueError(msg)

    current_summary = summary or ImportSummary()
    batch: list[HistoryRecord] = []

    for record in records:
        batch.append(record)
        if len(batch) >= batch_size:
            current_summary = _flush_batch(
                batch=batch,
                output_path=output_path,
                profile=profile,
                logger=logger,
                summary=current_summary,
                on_batch_flushed=on_batch_flushed,
            )
            batch = []

    if batch:
        current_summary = _flush_batch(
            batch=batch,
            output_path=output_path,
            profile=profile,
            logger=logger,
            summary=current_summary,
            on_batch_flushed=on_batch_flushed,
        )

    return current_summary


def _flush_batch(
    *,
    batch: list[HistoryRecord],
    output_path: Path,
    profile: BrowserProfile,
    logger: logging.Logger,
    summary: ImportSummary,
    on_batch_flushed: BatchFlushCallback | None,
) -> ImportSummary:
    batch_bytes = sum(len(_format_record(record).encode("utf-8")) + 1 for record in batch)
    new_records = append_history_records(output_path, batch)
    logger.info(
        "Wrote %d new records (seen %d, duplicates %d) for %s/%s — batch %s",
        len(new_records),
        len(batch),
        len(batch) - len(new_records),
        profile.browser_name,
        profile.profile_name,
        _human_readable_bytes(batch_bytes),
    )

    updated_summary = ImportSummary(
        profiles_seen=summary.profiles_seen,
        records_seen=summary.records_seen + len(batch),
        records_inserted=summary.records_inserted + len(new_records),
        duplicates_skipped=summary.duplicates_skipped + (len(batch) - len(new_records)),
        errors=summary.errors,
    )

    if on_batch_flushed is not None:
        on_batch_flushed(batch, new_records, updated_summary)

    return updated_summary


def _human_readable_bytes(n: int) -> str:
    if n < 10240:
        return f"{n} B"
    for unit in ("KB", "MB", "GB", "TB"):
        n /= 1024.0
        if n < 1024.0:
            return f"{n:.1f} {unit}"
    return f"{n:.1f} PB"
