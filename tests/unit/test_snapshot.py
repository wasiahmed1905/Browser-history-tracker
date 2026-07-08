"""Tests for safe History database snapshotting."""

from __future__ import annotations

from pathlib import Path

import pytest

from browser_history_tracker.browser.snapshot import HistoryDatabaseSnapshotter
from browser_history_tracker.errors import BrowserHistoryReadError
from browser_history_tracker.models import BrowserProfile


def test_snapshot_copies_history_and_cleans_up(tmp_path) -> None:
    profile_dir = tmp_path / "Default"
    profile_dir.mkdir()
    history_path = profile_dir / "History"
    history_path.write_text("history", encoding="utf-8")
    Path(f"{history_path}-wal").write_text("wal", encoding="utf-8")

    profile = BrowserProfile("chrome", "Default", profile_dir, history_path)
    snapshotter = HistoryDatabaseSnapshotter()

    with snapshotter.snapshot(profile) as snapshot_path:
        temp_dir = snapshot_path.parent
        assert snapshot_path.read_text(encoding="utf-8") == "history"
        assert Path(f"{snapshot_path}-wal").read_text(encoding="utf-8") == "wal"

    assert not temp_dir.exists()


def test_snapshot_missing_history_raises(tmp_path) -> None:
    profile = BrowserProfile(
        browser_name="chrome",
        profile_name="Default",
        profile_path=tmp_path,
        history_path=tmp_path / "History",
    )

    with pytest.raises(BrowserHistoryReadError, match="does not exist"):
        with HistoryDatabaseSnapshotter().snapshot(profile):
            pass

