from __future__ import annotations

from datetime import datetime

from balatro_clone.ports.interfaces import IClock


class SystemClock(IClock):
    def now(self) -> datetime:
        return datetime.utcnow()


class FixedClock(IClock):
    def __init__(self, current: datetime):
        self._current = current

    def now(self) -> datetime:
        return self._current
