"""Consolidated main module for browser history batching and metrics workflow."""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Any

from browser_history_tracker.browser.chromium_reader import ChromiumHistoryReader
from browser_history_tracker.browser.discovery import BrowserProfileDiscovery
from browser_history_tracker.config import AppConfig, load_config
from browser_history_tracker.errors import BrowserHistoryReadError
from browser_history_tracker.logging_config import configure_logging, get_logger
from browser_history_tracker.models import BrowserProfile, HistoryRecord, ImportSummary
from version import __version__


def discover_and_process_browser_history(config: AppConfig | None = None, batch_size: int = 1000) -> dict[str, Any]:
    """Discover browser profiles and process history in batches.
    
    Returns a dictionary with:
    - summary: ImportSummary with metrics
    - output_file: Path to the exported history file
    - profiles_found: List of profiles discovered
    - records_by_profile: Dict of records per profile
    """
    if config is None:
        config = AppConfig.defaults()
    
    configure_logging(config)
    config.ensure_directories()
    logger = get_logger(__name__)
    
    profiles = BrowserProfileDiscovery(config).discover_profiles()
    if not profiles:
        logger.warning("No browser profiles found")
        return {
            "summary": ImportSummary(profiles_seen=0, records_seen=0, records_inserted=0, duplicates_skipped=0, errors=0),
            "output_file": config.text_output_path,
            "profiles_found": [],
            "records_by_profile": {},
        }
    
    logger.info(f"Discovered {len(profiles)} profile(s)")
    reader = ChromiumHistoryReader()
    summary = ImportSummary(profiles_seen=len(profiles))
    output_file = config.text_output_path
    output_file.parent.mkdir(parents=True, exist_ok=True)
    records_by_profile = {}
    
    for profile in profiles:
        logger.info(f"Processing {profile.browser_name}/{profile.profile_name}")
        profile_key = f"{profile.browser_name}/{profile.profile_name}"
        batch: list[HistoryRecord] = []
        batch_count = 0
        
        try:
            for record in reader.read(profile, batch_size=batch_size):
                batch.append(record)
                if len(batch) >= batch_size:
                    batch_count += 1
                    batch_size_bytes = sum(len(str(r).encode("utf-8")) for r in batch)
                    logger.info(
                        f"  Batch {batch_count}: {len(batch)} records ({_human_readable_bytes(batch_size_bytes)}) for {profile_key}"
                    )
                    summary = ImportSummary(
                        profiles_seen=summary.profiles_seen,
                        records_seen=summary.records_seen + len(batch),
                        records_inserted=summary.records_inserted + len(batch),
                        duplicates_skipped=summary.duplicates_skipped,
                        errors=summary.errors,
                    )
                    _write_batch_to_file(batch, output_file)
                    records_by_profile[profile_key] = len(batch)
                    batch = []
            
            if batch:
                batch_count += 1
                batch_size_bytes = sum(len(str(r).encode("utf-8")) for r in batch)
                logger.info(
                    f"  Batch {batch_count}: {len(batch)} records ({_human_readable_bytes(batch_size_bytes)}) for {profile_key}"
                )
                summary = ImportSummary(
                    profiles_seen=summary.profiles_seen,
                    records_seen=summary.records_seen + len(batch),
                    records_inserted=summary.records_inserted + len(batch),
                    duplicates_skipped=summary.duplicates_skipped,
                    errors=summary.errors,
                )
                _write_batch_to_file(batch, output_file)
                records_by_profile[profile_key] = len(batch)
        
        except BrowserHistoryReadError as e:
            logger.error(f"Failed to read {profile_key}: {e}")
            summary = ImportSummary(
                profiles_seen=summary.profiles_seen,
                records_seen=summary.records_seen,
                records_inserted=summary.records_inserted,
                duplicates_skipped=summary.duplicates_skipped,
                errors=summary.errors + 1,
            )
    
    logger.info(f"Processing complete: {summary.records_seen} records, {summary.records_inserted} inserted")
    
    return {
        "summary": summary,
        "output_file": output_file,
        "profiles_found": [f"{p.browser_name}/{p.profile_name}" for p in profiles],
        "records_by_profile": records_by_profile,
    }


def _write_batch_to_file(batch: list[HistoryRecord], output_file: Path) -> None:
    """Write a batch of history records to a file."""
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with output_file.open("a", encoding="utf-8") as handle:
        for record in batch:
            handle.write(f"{record.url}\t{record.title or ''}\t{record.visited_at.isoformat()}\n")
        handle.flush()


def _human_readable_bytes(n: int) -> str:
    """Convert bytes to human readable format."""
    if n < 1024:
        return f"{n} B"
    for unit in ("KB", "MB", "GB", "TB"):
        n /= 1024.0
        if n < 1024.0:
            return f"{n:.1f} {unit}"
    return f"{n:.1f} PB"


def main():
    """Main entry point for the browser history tracker utility."""
    print(f"--- Running Utility v{__version__} ---")
    print("=" * 60)
    
    result = discover_and_process_browser_history(batch_size=1000)
    
    print(f"\nProfiles found: {len(result['profiles_found'])}")
    for profile in result['profiles_found']:
        records = result['records_by_profile'].get(profile, 0)
        print(f"  - {profile}: {records} records")
    
    summary = result['summary']
    print(f"\nMetrics:")
    print(f"  Records seen: {summary.records_seen}")
    print(f"  Records inserted: {summary.records_inserted}")
    print(f"  Duplicates skipped: {summary.duplicates_skipped}")
    print(f"  Errors: {summary.errors}")
    print(f"\nOutput file: {result['output_file']}")
    print("=" * 60)
    
    input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()


