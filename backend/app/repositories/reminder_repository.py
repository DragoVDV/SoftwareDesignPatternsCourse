"""Queries for workout reminders."""

from datetime import time

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.models import Reminder
from app.repositories.base import Repository


class ReminderRepository(Repository):
    def list_for_user(self, user_id: int) -> list[Reminder]:
        query = (
            select(Reminder)
            .where(Reminder.user_id == user_id)
            .order_by(Reminder.day_of_week, Reminder.time, Reminder.id)
        )
        return list(self._session.scalars(query))

    def get_for_user(self, reminder_id: int, user_id: int) -> Reminder | None:
        query = select(Reminder).where(Reminder.id == reminder_id, Reminder.user_id == user_id)
        return self._session.scalar(query)

    def due(self, day_of_week: int, minute_start: time, minute_end: time) -> list[Reminder]:
        """Active reminders set for this day within [minute_start, minute_end)."""
        query = (
            select(Reminder)
            .where(
                Reminder.active.is_(True),
                Reminder.day_of_week == day_of_week,
                Reminder.time >= minute_start,
                Reminder.time < minute_end,
            )
            .options(joinedload(Reminder.user))
        )
        return list(self._session.scalars(query))
