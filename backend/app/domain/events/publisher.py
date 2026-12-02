"""Observer (GoF): one "workout completed" event, many independent reactions.

The publisher (Subject) knows listeners only through a narrow Protocol (Interface
Segregation), so adding a reaction never changes the code that completes a workout.
"""

import logging
from typing import Protocol

from app.domain.events.events import WorkoutCompletedEvent

logger = logging.getLogger(__name__)


class WorkoutEventListener(Protocol):
    """Observer: interface."""

    def on_workout_completed(self, event: WorkoutCompletedEvent) -> None: ...


class WorkoutEventPublisher:
    """Observer: Subject. A failing listener is logged and does not stop the others."""

    def __init__(self) -> None:
        self._listeners: list[WorkoutEventListener] = []

    @property
    def listeners(self) -> list[WorkoutEventListener]:
        return list(self._listeners)

    def subscribe(self, listener: WorkoutEventListener) -> None:
        if listener not in self._listeners:
            self._listeners.append(listener)

    def unsubscribe(self, listener: WorkoutEventListener) -> None:
        self._listeners.remove(listener)

    def publish(self, event: WorkoutCompletedEvent) -> list[Exception]:
        """Notifies every listener; returns the errors that were caught and logged."""
        errors: list[Exception] = []
        for listener in self._listeners:
            try:
                listener.on_workout_completed(event)
            except Exception as error:  # isolation of listeners is the point of this class
                logger.exception("Listener %s failed", type(listener).__name__)
                errors.append(error)
        return errors
