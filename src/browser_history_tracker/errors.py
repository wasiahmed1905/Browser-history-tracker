"""Custom exception hierarchy for the browser history tracker."""

from __future__ import annotations


class BrowserHistoryTrackerError(Exception):
    """Base exception for application-specific failures."""


class ConfigurationError(BrowserHistoryTrackerError):
    """Raised when configuration cannot be loaded or validated."""


class BrowserDiscoveryError(BrowserHistoryTrackerError):
    """Raised when browser profile discovery cannot continue."""


class BrowserHistoryReadError(BrowserHistoryTrackerError):
    """Raised when a browser History database cannot be read."""
