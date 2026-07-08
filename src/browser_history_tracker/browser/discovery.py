"""Discovery for Chromium browser profile History databases."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from browser_history_tracker.config import AppConfig
from browser_history_tracker.models import BrowserProfile


CHROME = "chrome"
EDGE = "edge"


@dataclass(frozen=True)
class ChromiumBrowserDefinition:
    """Filesystem definition for a Chromium-based browser."""

    browser_name: str
    user_data_dir: Path


class BrowserProfileDiscovery:
    """Find supported Chromium browser profiles on the local filesystem."""

    def __init__(
        self,
        config: AppConfig,
        browser_roots: dict[str, Path] | None = None,
    ) -> None:
        self._enabled_browsers = config.enabled_browsers
        self._browser_roots = browser_roots

    def discover_profiles(self) -> list[BrowserProfile]:
        """Return browser profiles that contain a Chromium History database."""
        profiles: list[BrowserProfile] = []

        for definition in self._definitions():
            if not definition.user_data_dir.exists():
                continue
            profiles.extend(self._profiles_for_browser(definition))

        return sorted(
            profiles,
            key=lambda profile: (profile.browser_name, profile.profile_name.lower()),
        )

    def _definitions(self) -> list[ChromiumBrowserDefinition]:
        roots = self._browser_roots or default_browser_roots()
        definitions: list[ChromiumBrowserDefinition] = []

        for browser_name in self._enabled_browsers:
            root = roots.get(browser_name.lower())
            if root is not None:
                definitions.append(
                    ChromiumBrowserDefinition(
                        browser_name=browser_name.lower(),
                        user_data_dir=root,
                    )
                )

        return definitions

    def _profiles_for_browser(
        self,
        definition: ChromiumBrowserDefinition,
    ) -> list[BrowserProfile]:
        profiles: list[BrowserProfile] = []

        root_history = definition.user_data_dir / "History"
        if root_history.is_file():
            profiles.append(
                BrowserProfile(
                    browser_name=definition.browser_name,
                    profile_name=definition.user_data_dir.name,
                    profile_path=definition.user_data_dir,
                    history_path=root_history,
                )
            )

        for child in definition.user_data_dir.iterdir():
            if not child.is_dir():
                continue
            history_path = child / "History"
            if history_path.is_file():
                profiles.append(
                    BrowserProfile(
                        browser_name=definition.browser_name,
                        profile_name=child.name,
                        profile_path=child,
                        history_path=history_path,
                    )
                )

        return profiles


def default_browser_roots() -> dict[str, Path]:
    """Return default Windows profile roots for supported Chromium browsers."""
    local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        return {}

    base = Path(local_app_data)
    return {
        CHROME: base / "Google" / "Chrome" / "User Data",
        EDGE: base / "Microsoft" / "Edge" / "User Data",
    }

