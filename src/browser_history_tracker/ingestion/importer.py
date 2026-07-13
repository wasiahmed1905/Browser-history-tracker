"""Import browser history into local outputs."""

from __future__ import annotations

from pathlib import Path

from browser_history_tracker.browser.chromium_reader import ChromiumHistoryReader
from browser_history_tracker.browser.discovery import BrowserProfileDiscovery
from browser_history_tracker.config import AppConfig
from browser_history_tracker.errors import BrowserHistoryReadError
from browser_history_tracker.ingestion.batching import process_record_batches
from browser_history_tracker.logging_config import configure_logging
from browser_history_tracker.models import ImportSummary
from browser_history_tracker.logging_config import get_logger


def run_import(config: AppConfig) -> ImportSummary:
    """Discover browser profiles, import their history, and persist local outputs."""
    configure_logging(config)
    config.ensure_directories()
    logger = get_logger(__name__)

    profiles = BrowserProfileDiscovery(config).discover_profiles()
    if not profiles:
        return ImportSummary(profiles_seen=0, records_seen=0, records_inserted=0, duplicates_skipped=0, errors=0)

    reader = ChromiumHistoryReader()
    summary = ImportSummary(profiles_seen=len(profiles))
    text_output_path = config.text_output_path
    text_output_path.parent.mkdir(parents=True, exist_ok=True)
    processed_profiles: list[str] = []

    for profile in profiles:
        processed_profiles.append(str(profile.history_path))
        try:
            summary = process_record_batches(
                reader.read(profile, batch_size=config.batch_size),
                batch_size=config.batch_size,
                output_path=text_output_path,
                profile=profile,
                logger=logger,
                summary=summary,
            )
        except BrowserHistoryReadError:
            summary = ImportSummary(
                profiles_seen=summary.profiles_seen,
                records_seen=summary.records_seen,
                records_inserted=summary.records_inserted,
                duplicates_skipped=summary.duplicates_skipped,
                errors=summary.errors + 1,
            )
            logger.exception("Failed to read history for %s/%s", profile.browser_name, profile.profile_name)

    logger.info("Import finished — profiles processed: %d", len(processed_profiles))
    for p in processed_profiles:
        logger.debug("Processed profile file: %s", p)

    return summary
