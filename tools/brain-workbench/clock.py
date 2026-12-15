# Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
"""Injectable UTC clock. Storage and auth never call datetime.now directly."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Protocol


class Clock(Protocol):
    """UTC time source used by sessions, rate limits, and stored timestamps."""

    def now_utc(self) -> datetime:
        """Return the current timezone-aware UTC datetime."""

    def now_iso(self) -> str:
        """Return UTC as a trailing-Z ISO-8601 string."""

    def now_epoch_ms(self) -> int:
        """Return Unix epoch milliseconds as an int."""


class SystemClock:
    """Production clock backed by datetime.now(timezone.utc)."""

    def now_utc(self) -> datetime:
        """Return the current timezone-aware UTC datetime."""
        return datetime.now(timezone.utc)

    def now_iso(self) -> str:
        """Return UTC as a trailing-Z ISO-8601 string."""
        return self.now_utc().strftime("%Y-%m-%dT%H:%M:%SZ")

    def now_epoch_ms(self) -> int:
        """Return Unix epoch milliseconds as an int."""
        return int(self.now_utc().timestamp() * 1000)


class FixedClock:
    """Deterministic clock for tests. advance() moves it forward."""

    def __init__(self, initial_epoch_ms: int) -> None:
        """Start the clock at an absolute Unix epoch in milliseconds."""
        self._epoch_ms = int(initial_epoch_ms)

    def advance(self, seconds: float) -> None:
        """Move the clock forward by seconds. Negative values move it backward."""
        self._epoch_ms += int(float(seconds) * 1000)

    def now_utc(self) -> datetime:
        """Return the frozen timezone-aware UTC datetime."""
        return datetime.fromtimestamp(self._epoch_ms / 1000, tz=timezone.utc)

    def now_iso(self) -> str:
        """Return the frozen instant as a trailing-Z ISO-8601 string."""
        return self.now_utc().strftime("%Y-%m-%dT%H:%M:%SZ")

    def now_epoch_ms(self) -> int:
        """Return the frozen Unix epoch milliseconds."""
        return self._epoch_ms
