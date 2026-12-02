"""Infrastructure helpers for Observer listeners."""

from collections.abc import Callable

from app.domain.events import WorkoutCompletedEvent, WorkoutEventListener
from app.models import Notification
from app.repositories.notification_repository import NotificationRepository


class TransactionalListener:
    """Decorator around a listener: rolls back its unfinished DB work if it fails.

    The workout log is already committed by the facade, so the rollback only discards
    the failing listener's own changes and the next listeners get a clean session.
    """

    def __init__(self, listener: WorkoutEventListener, rollback: Callable[[], None]) -> None:
        self.wrapped = listener
        self._rollback = rollback

    def on_workout_completed(self, event: WorkoutCompletedEvent) -> None:
        try:
            self.wrapped.on_workout_completed(event)
        except Exception:
            self._rollback()
            raise


class InAppNotifier:
    """Notifier that stores the message as an in-app notification."""

    def __init__(self, notifications: NotificationRepository) -> None:
        self._notifications = notifications

    def notify(self, user_id: int, message: str) -> None:
        self._notifications.add(Notification(user_id=user_id, message=message))
        self._notifications.commit()
