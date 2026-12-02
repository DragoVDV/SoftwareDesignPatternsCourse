"""Statistics for a period and workout history."""

from collections.abc import Callable
from datetime import date

from app.domain.events import MetricsProvider
from app.domain.period import DatePeriod
from app.models import User, WorkoutLog
from app.repositories.user_repository import WeightRepository
from app.repositories.workout_log_repository import WorkoutLogRepository
from app.schemas.session import SessionOut, StatsOut


def present_session(log: WorkoutLog) -> SessionOut:
    return SessionOut(
        id=log.id,
        workout_id=log.workout_id,
        workout_name=log.workout.name,
        workout_type=log.workout.type,
        completed_at=log.completed_at,
        duration_min=log.duration_min,
        calories_burned=log.calories_burned,
        exercises_count=log.exercises_count,
    )


class StatsService:
    def __init__(
        self,
        metrics: MetricsProvider,
        logs: WorkoutLogRepository,
        weights: WeightRepository,
        today: Callable[[], date],
    ) -> None:
        self._metrics = metrics
        self._logs = logs
        self._weights = weights
        self._today = today

    def history(self, user: User, limit: int, offset: int) -> tuple[list[SessionOut], int]:
        logs = self._logs.page_for_user(user.id, limit, offset)
        return [present_session(log) for log in logs], self._logs.count_for_user(user.id)

    def stats(self, user: User, period: DatePeriod) -> StatsOut:
        totals = self._metrics.totals(user.id, period.start, period.end)
        current = self._metrics.totals(user.id, end=self._today())
        return StatsOut(
            period_from=period.start,
            period_to=period.end,
            workouts=totals.workouts,
            minutes=totals.minutes,
            calories=totals.calories,
            exercises=totals.exercises,
            weight_change_kg=self._weight_change(user, period),
            streak_days=current.streak_days,
        )

    def _weight_change(self, user: User, period: DatePeriod) -> float | None:
        entries = self._weights.list_in_period(user.id, period.start, period.end)
        if len(entries) < 2:
            return None
        return round(entries[-1].weight_kg - entries[0].weight_kg, 1)
