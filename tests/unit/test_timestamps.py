"""Tests for Chromium timestamp conversion."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from browser_history_tracker.browser.timestamps import (
    CHROMIUM_EPOCH,
    chromium_timestamp_to_datetime,
    datetime_to_chromium_timestamp,
)


def test_chromium_zero_timestamp_is_epoch() -> None:
    assert chromium_timestamp_to_datetime(0) == CHROMIUM_EPOCH


def test_chromium_timestamp_round_trip() -> None:
    value = datetime(2026, 7, 8, 12, 30, 15, 123456, tzinfo=UTC)

    chromium_value = datetime_to_chromium_timestamp(value)

    assert chromium_timestamp_to_datetime(chromium_value) == value


def test_naive_datetime_rejected() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        datetime_to_chromium_timestamp(datetime(2026, 7, 8))


def test_negative_chromium_timestamp_rejected() -> None:
    with pytest.raises(ValueError, match="negative"):
        chromium_timestamp_to_datetime(-1)

