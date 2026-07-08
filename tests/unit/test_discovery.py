"""Tests for Chromium profile discovery."""

from __future__ import annotations

from browser_history_tracker.browser.discovery import BrowserProfileDiscovery
from browser_history_tracker.config import AppConfig


def test_discover_profiles_finds_history_files(tmp_path) -> None:
    chrome_root = tmp_path / "chrome"
    edge_root = tmp_path / "edge"
    chrome_default = chrome_root / "Default"
    chrome_profile = chrome_root / "Profile 1"
    edge_default = edge_root / "Default"

    chrome_default.mkdir(parents=True)
    chrome_profile.mkdir(parents=True)
    edge_default.mkdir(parents=True)
    (chrome_default / "History").write_bytes(b"")
    (chrome_profile / "History").write_bytes(b"")
    (edge_default / "History").write_bytes(b"")
    (chrome_root / "No History").mkdir()

    config = AppConfig.from_mapping({"enabled_browsers": ["chrome", "edge"]})
    discovery = BrowserProfileDiscovery(
        config,
        browser_roots={"chrome": chrome_root, "edge": edge_root},
    )

    profiles = discovery.discover_profiles()

    assert [(p.browser_name, p.profile_name) for p in profiles] == [
        ("chrome", "Default"),
        ("chrome", "Profile 1"),
        ("edge", "Default"),
    ]


def test_discover_profiles_respects_enabled_browsers(tmp_path) -> None:
    chrome_root = tmp_path / "chrome"
    edge_root = tmp_path / "edge"
    (chrome_root / "Default").mkdir(parents=True)
    (edge_root / "Default").mkdir(parents=True)
    (chrome_root / "Default" / "History").write_bytes(b"")
    (edge_root / "Default" / "History").write_bytes(b"")

    config = AppConfig.from_mapping({"enabled_browsers": ["edge"]})
    discovery = BrowserProfileDiscovery(
        config,
        browser_roots={"chrome": chrome_root, "edge": edge_root},
    )

    profiles = discovery.discover_profiles()

    assert [(p.browser_name, p.profile_name) for p in profiles] == [
        ("edge", "Default")
    ]

