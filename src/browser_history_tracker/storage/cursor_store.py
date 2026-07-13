"""Persistent cursor store for incremental imports."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

from browser_history_tracker.models import ImportCursor, BrowserProfile


class CursorStore:
    """Simple JSON-backed store for import cursors."""

    def __init__(self, path: Path) -> None:
        self._path = path
        self._path.parent.mkdir(parents=True, exist_ok=True)

    def _load(self) -> Dict[str, dict]:
        if not self._path.exists():
            return {}
        try:
            with self._path.open("r", encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:
            return {}

    def _save(self, data: Dict[str, dict]) -> None:
        with self._path.open("w", encoding="utf-8") as fh:
            json.dump(data, fh)

    def _key(self, profile: BrowserProfile) -> str:
        return f"{profile.browser_name}::{profile.profile_name}"

    def get_cursor(self, profile: BrowserProfile) -> ImportCursor | None:
        data = self._load()
        key = self._key(profile)
        entry = data.get(key)
        if not entry:
            return None
        return ImportCursor(
            browser_name=profile.browser_name,
            profile_name=profile.profile_name,
            last_visit_time=entry.get("last_visit_time"),
            last_source_visit_id=entry.get("last_source_visit_id"),
        )

    def save_cursor(self, profile: BrowserProfile, cursor: ImportCursor) -> None:
        data = self._load()
        key = self._key(profile)
        data[key] = {
            "last_visit_time": cursor.last_visit_time,
            "last_source_visit_id": cursor.last_source_visit_id,
        }
        self._save(data)
