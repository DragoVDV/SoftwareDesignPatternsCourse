"""AchievementListener: awards achievements whose condition is met after a workout."""

from dataclasses import dataclass
from typing import Protocol

from app.domain.enums import Metric
from app.domain.events.events import WorkoutCompletedEvent
from app.domain.events.ports import MetricsProvider, Notifier
from app.domain.stats import metric_value

ACHIEVEMENT_MESSAGE = "Нове досягнення: «{title}»!"


@dataclass(frozen=True)
class AchievementInfo:
    id: int
    code: str
    title: str
    metric: Metric
    threshold: float


class AchievementStore(Protocol):
    def not_earned(self, user_id: int) -> list[AchievementInfo]: ...

    def award(self, user_id: int, achievement_id: int) -> None: ...


class AchievementListener:
    """Observer: concrete listener. Checks only achievements the user does not have yet,
    so an achievement can never be awarded twice."""

    def __init__(
        self, store: AchievementStore, metrics: MetricsProvider, notifier: Notifier
    ) -> None:
        self._store = store
        self._metrics = metrics
        self._notifier = notifier

    def on_workout_completed(self, event: WorkoutCompletedEvent) -> None:
        candidates = self._store.not_earned(event.user_id)
        if not candidates:
            return
        totals = self._metrics.totals(event.user_id)
        for achievement in candidates:
            if metric_value(totals, achievement.metric) >= achievement.threshold:
                self._store.award(event.user_id, achievement.id)
                self._notifier.notify(
                    event.user_id, ACHIEVEMENT_MESSAGE.format(title=achievement.title)
                )
