"""Application configuration loading and validation."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any


DEFAULT_BATCH_SIZE = 1_000
DEFAULT_POLLING_INTERVAL_SECONDS = 10
DEFAULT_ENABLED_BROWSERS = ("chrome", "edge")


def default_app_data_dir() -> Path:
    """Return the default local application data directory."""
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        return Path(local_app_data) / "BrowserHistoryTracker"
    return Path.home() / ".browser_history_tracker"


@dataclass(frozen=True)
class AppConfig:
    """Runtime configuration for the browser history tracker."""

    app_data_dir: Path
    database_path: Path
    text_output_path: Path
    json_export_path: Path
    log_dir: Path
    log_level: str
    batch_size: int
    polling_interval_seconds: int
    enabled_browsers: tuple[str, ...]

    @classmethod
    def defaults(cls) -> "AppConfig":
        """Build the default configuration."""
        app_data_dir = default_app_data_dir()
        return cls(
            app_data_dir=app_data_dir,
            database_path=app_data_dir / "history.sqlite3",
            text_output_path=app_data_dir / "history.txt",
            json_export_path=app_data_dir / "history.jsonl",
            log_dir=app_data_dir / "logs",
            log_level="INFO",
            batch_size=DEFAULT_BATCH_SIZE,
            polling_interval_seconds=DEFAULT_POLLING_INTERVAL_SECONDS,
            enabled_browsers=DEFAULT_ENABLED_BROWSERS,
        )

    @classmethod
    def from_mapping(
        cls,
        data: dict[str, Any],
        base_dir: Path | None = None,
    ) -> "AppConfig":
        """Build configuration from a dictionary, filling missing defaults."""
        defaults = cls.defaults()
        app_data_dir = _path_value(
            data.get("app_data_dir"),
            defaults.app_data_dir,
            base_dir,
        )

        return cls(
            app_data_dir=app_data_dir,
            database_path=_path_value(
                data.get("database_path"),
                app_data_dir / "history.sqlite3",
                base_dir,
            ),
            text_output_path=_path_value(
                data.get("text_output_path"),
                app_data_dir / "history.txt",
                base_dir,
            ),
            json_export_path=_path_value(
                data.get("json_export_path"),
                app_data_dir / "history.jsonl",
                base_dir,
            ),
            log_dir=_path_value(data.get("log_dir"), app_data_dir / "logs", base_dir),
            log_level=str(data.get("log_level", defaults.log_level)).upper(),
            batch_size=_positive_int(
                data.get("batch_size"),
                defaults.batch_size,
                "batch_size",
            ),
            polling_interval_seconds=_positive_int(
                data.get("polling_interval_seconds"),
                defaults.polling_interval_seconds,
                "polling_interval_seconds",
            ),
            enabled_browsers=_browser_tuple(
                data.get("enabled_browsers"),
                defaults.enabled_browsers,
            ),
        )

    def ensure_directories(self) -> None:
        """Create local directories needed by the current configuration."""
        self.app_data_dir.mkdir(parents=True, exist_ok=True)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.text_output_path.parent.mkdir(parents=True, exist_ok=True)
        self.json_export_path.parent.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)


def load_config(path: str | Path | None = None) -> AppConfig:
    """Load application configuration from JSON or return defaults."""
    if path is None:
        return AppConfig.defaults()

    config_path = Path(path).expanduser()
    if not config_path.is_absolute():
        config_path = (Path.cwd() / config_path).resolve()

    with config_path.open("r", encoding="utf-8") as config_file:
        data = json.load(config_file)

    if not isinstance(data, dict):
        msg = f"Configuration file must contain a JSON object: {config_path}"
        raise ValueError(msg)

    return AppConfig.from_mapping(data, base_dir=config_path.parent)


def _path_value(value: object, default: Path, base_dir: Path | None = None) -> Path:
    if value is None:
        return default
    if isinstance(value, str):
        path = Path(value).expanduser()
        if not path.is_absolute() and base_dir is not None:
            path = base_dir / path
        return path
    msg = f"Expected a string path, got {type(value).__name__}"
    raise ValueError(msg)


def _positive_int(value: object, default: int, field_name: str) -> int:
    if value is None:
        return default
    if isinstance(value, bool):
        msg = f"{field_name} must be a positive integer"
        raise ValueError(msg)
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        msg = f"{field_name} must be a positive integer"
        raise ValueError(msg) from exc
    if parsed <= 0:
        msg = f"{field_name} must be a positive integer"
        raise ValueError(msg)
    return parsed


def _browser_tuple(value: object, default: tuple[str, ...]) -> tuple[str, ...]:
    if value is None:
        return default
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        msg = "enabled_browsers must be a list of browser names"
        raise ValueError(msg)
    browsers = tuple(item.strip().lower() for item in value if item.strip())
    if not browsers:
        msg = "enabled_browsers must contain at least one browser"
        raise ValueError(msg)
    return browsers

