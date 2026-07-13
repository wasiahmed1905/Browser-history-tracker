"""Polling monitor for incremental browser history imports."""

from __future__ import annotations

import time


from browser_history_tracker.browser.chromium_reader import ChromiumHistoryReader
from browser_history_tracker.browser.discovery import BrowserProfileDiscovery
from browser_history_tracker.config import AppConfig
from browser_history_tracker.ingestion.batching import process_record_batches
from browser_history_tracker.logging_config import get_logger, configure_logging
from browser_history_tracker.models import ImportCursor
from browser_history_tracker.storage.cursor_store import CursorStore


class PollingHistoryMonitor:
    """Polling monitor that reads new records since a durable cursor.

    The monitor runs continuously until interrupted (KeyboardInterrupt). It persists
    per-profile cursors to a JSON file so restarts resume from the last processed
    position.
    """

    def __init__(self, config: AppConfig) -> None:
        configure_logging(config)
        self._config = config
        self._logger = get_logger(__name__)
        self._reader = ChromiumHistoryReader()
        self._discovery = BrowserProfileDiscovery(config)
        self._cursor_store = CursorStore(config.app_data_dir / "import_cursors.json")

    def run(self) -> None:
        self._logger.info("Starting polling monitor (interval=%ds)", self._config.polling_interval_seconds)
        try:
            while True:
                self._poll_once()
                time.sleep(self._config.polling_interval_seconds)
        except KeyboardInterrupt:
            self._logger.info("Polling monitor stopped by user")

    def _poll_once(self) -> None:
        profiles = self._discovery.discover_profiles()
        if not profiles:
            self._logger.debug("No browser profiles found during poll")
            return

        for profile in profiles:
            cursor = self._cursor_store.get_cursor(profile)
            self._logger.debug("Loaded cursor for %s/%s: %r — history=%s", profile.browser_name, profile.profile_name, cursor, profile.history_path)
            # If no cursor exists, start from beginning (None) which causes read_since
            # to behave like a full read. In future this could default to latest.
            cursor = cursor or ImportCursor(profile.browser_name, profile.profile_name, None, None)
            try:
                records = self._reader.read_since(profile, cursor, batch_size=self._config.batch_size)
                process_record_batches(
                    records,
                    batch_size=self._config.batch_size,
                    output_path=self._config.text_output_path,
                    profile=profile,
                    logger=self._logger,
                    on_batch_flushed=lambda batch, new_records, summary: self._cursor_store.save_cursor(
                        profile,
                        ImportCursor(
                            profile.browser_name,
                            profile.profile_name,
                            batch[-1].source_visit_time,
                            batch[-1].source_visit_id,
                        ),
                    ),
                )
            except Exception:
                self._logger.exception("Error while polling profile %s/%s", profile.browser_name, profile.profile_name)


def run_monitor(config: AppConfig) -> None:
    PollingHistoryMonitor(config).run()
