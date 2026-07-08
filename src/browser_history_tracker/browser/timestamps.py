"""Timestamp conversion helpers for Chromium History databases."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta


CHROMIUM_EPOCH = datetime(1601, 1, 1, tzinfo=UTC)


def chromium_timestamp_to_datetime(value: int) -> datetime:
    """Convert Chromium microseconds since 1601-01-01 UTC to a datetime."""
    if value < 0:
        msg = "Chromium timestamp cannot be negative"
        raise ValueError(msg)
    return CHROMIUM_EPOCH + timedelta(microseconds=value)


def datetime_to_chromium_timestamp(value: datetime) -> int:
    """Convert a datetime to Chromium microseconds since 1601-01-01 UTC."""
    if value.tzinfo is None:
        msg = "datetime must be timezone-aware"
        raise ValueError(msg)
    delta = value.astimezone(UTC) - CHROMIUM_EPOCH
    return int(delta.total_seconds() * 1_000_000)

