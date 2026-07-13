"""Main entrypoint for a simple batching and metrics workflow."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from simple_core_logic import process_records
from simple_batching_metrics import collect_batches_and_metrics


def run_import_workflow(records: list[dict[str, Any]], *, batch_size: int, output_path: Path | str) -> dict[str, int]:
    """Run the simple import workflow and write batched output to disk."""
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    normalized = process_records(records)
    summary = collect_batches_and_metrics(normalized, batch_size=batch_size, output_path=output)
    summary["records_seen"] = len(records)
    summary["duplicates_skipped"] = len(records) - len(normalized)
    return summary
