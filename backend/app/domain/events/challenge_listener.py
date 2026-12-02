"""ChallengeListener: adds a workout's contribution to the user's open challenges."""

from dataclasses import dataclass
from datetime import date
from typing import Protocol

from app.domain.enums import Metric
from app.domain.events.events import WorkoutCompletedEvent
from app.domain.events.ports import MetricsProvider, Notifier

CHALLENGE_COMPLETED_MESSAGE = "Челендж «{title}» виконано! Вітаємо!"


@dataclass(frozen=True)
class ChallengeProgress:
    participation_id: int
    title: str
    metric: Metric
    target_value: float
    start_date: date
    end_date: date
    progress: float


class ChallengeStore(Protocol):
    def open_participations(self, user_id: int, day: date) -> list[ChallengeProgress]:
        """Joined, not completed challenges whose dates include `day`."""
        ...

    def save_progress(self, participation_id: int, progress: float, completed: bool) -> None: ...


class ChallengeListener:
    """Observer: concrete listener."""

    def __init__(self, store: ChallengeStore, metrics: MetricsProvider, notifier: Notifier) -> None:
        self._store = store
        self._metrics = metrics
        self._notifier = notifier

    def on_workout_completed(self, event: WorkoutCompletedEvent) -> None:
        day = event.completed_at.date()
        for challenge in self._store.open_participations(event.user_id, day):
            progress = self._new_progress(challenge, event)
            completed = progress >= challenge.target_value
            self._store.save_progress(challenge.participation_id, progress, completed)
            if completed:
                self._notifier.notify(
                    event.user_id, CHALLENGE_COMPLETED_MESSAGE.format(title=challenge.title)
                )

    def _new_progress(self, challenge: ChallengeProgress, event: WorkoutCompletedEvent) -> float:
        if challenge.metric == Metric.STREAK_DAYS:
            # A streak is not additive: take the streak reached inside the challenge window.
            window = self._metrics.totals(
                event.user_id, challenge.start_date, event.completed_at.date()
            )
            return max(challenge.progress, float(window.streak_days))
        contribution = {
            Metric.WORKOUT_COUNT: 1.0,
            Metric.TOTAL_CALORIES: event.calories,
            Metric.TOTAL_MINUTES: event.duration_min,
        }[challenge.metric]
        return round(challenge.progress + contribution, 1)
