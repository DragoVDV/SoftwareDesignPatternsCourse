"""Reminders: CRUD for the owner and sending the ones that are due."""

import logging
from datetime import datetime, time, timedelta

from app.domain.errors import NotFoundError
from app.domain.notifications import NotificationService
from app.models import Reminder, User
from app.repositories.reminder_repository import ReminderRepository
from app.schemas.notification import ReminderIn
from app.services.notification_support import to_recipient

logger = logging.getLogger(__name__)

REMINDER_MESSAGE = "Час тренуватися! Заплановане тренування чекає на вас."


class ReminderService:
    def __init__(self, reminders: ReminderRepository, notifications: NotificationService) -> None:
        self._reminders = reminders
        self._notifications = notifications

    def list_reminders(self, user: User) -> list[Reminder]:
        return self._reminders.list_for_user(user.id)

    def create(self, user: User, data: ReminderIn) -> Reminder:
        reminder = Reminder(user_id=user.id, **data.model_dump())
        self._reminders.add(reminder)
        self._reminders.commit()
        return reminder

    def update(self, user: User, reminder_id: int, data: ReminderIn) -> Reminder:
        reminder = self._get(user, reminder_id)
        for field, value in data.model_dump().items():
            setattr(reminder, field, value)
        self._reminders.commit()
        return reminder

    def delete(self, user: User, reminder_id: int) -> None:
        self._reminders.delete(self._get(user, reminder_id))
        self._reminders.commit()

    def send_due(self, local_now: datetime) -> int:
        """Sends reminders set for the current day and minute; returns how many were sent."""
        minute_start = time(local_now.hour, local_now.minute)
        minute_end = (
            datetime.combine(local_now.date(), minute_start) + timedelta(minutes=1)
        ).time()
        if minute_end == time.min:
            minute_end = time.max
        sent = 0
        for reminder in self._reminders.due(local_now.weekday(), minute_start, minute_end):
            self._notifications.notify(
                to_recipient(reminder.user), REMINDER_MESSAGE, reminder.channel
            )
            sent += 1
        logger.info("Sent %d reminders for %s", sent, local_now.isoformat(timespec="minutes"))
        return sent

    def _get(self, user: User, reminder_id: int) -> Reminder:
        reminder = self._reminders.get_for_user(reminder_id, user.id)
        if reminder is None:
            raise NotFoundError("Reminder", reminder_id)
        return reminder
