"""Snapshot live Chromium History databases before reading them."""

from __future__ import annotations

import shutil
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from browser_history_tracker.errors import BrowserHistoryReadError
from browser_history_tracker.models import BrowserProfile


class HistoryDatabaseSnapshotter:
    """Create temporary copies of browser History databases."""

    @contextmanager
    def snapshot(self, profile: BrowserProfile) -> Iterator[Path]:
        """Yield a temporary readable copy of a profile's History database."""
        if not profile.history_path.is_file():
            msg = f"History database does not exist: {profile.history_path}"
            raise BrowserHistoryReadError(msg)

        with tempfile.TemporaryDirectory(prefix="browser-history-") as temp_dir:
            destination = Path(temp_dir) / "History"
            try:
                shutil.copy2(profile.history_path, destination)
                self._copy_optional_sidecar(profile.history_path, destination, "-wal")
                self._copy_optional_sidecar(profile.history_path, destination, "-shm")
            except OSError as exc:
                msg = f"Unable to snapshot History database: {profile.history_path}"
                raise BrowserHistoryReadError(msg) from exc

            yield destination

    @staticmethod
    def _copy_optional_sidecar(source: Path, destination: Path, suffix: str) -> None:
        sidecar = Path(f"{source}{suffix}")
        if sidecar.is_file():
            shutil.copy2(sidecar, Path(f"{destination}{suffix}"))

