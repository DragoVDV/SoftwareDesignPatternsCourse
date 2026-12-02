"""Ports (Protocols) through which listeners reach data and notifications (DIP)."""

from datetime import date
from typing import Protocol

from app.domain.stats import UserTotals


class MetricsProvider(Protocol):
    def totals(
        self, user_id: int, start: date | None = None, end: date | None = None
    ) -> UserTotals:
        """Totals for the user; None bounds mean "since the first / until the last workout"."""
        ...


class Notifier(Protocol):
    def notify(self, user_id: int, message: str) -> None: ...
