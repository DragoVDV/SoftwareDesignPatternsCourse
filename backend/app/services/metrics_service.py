"""MetricsProvider implementation on top of workout logs."""

from collections.abc import Callable
from datetime import date, datetime, time, timedelta

from app.domain.stats import UserTotals, calculate_streak
from app.repositories.workout_log_repository import WorkoutLogRepository


def _day_start(day: date | None) -> datetime | None:
    return datetime.combine(day, time.min) if day else None


class RepositoryMetricsProvider:
    """Implements domain.events.MetricsProvider (DIP: listeners never see repositories)."""

    def __init__(self, logs: WorkoutLogRepository, today: Callable[[], date]) -> None:
        self._logs = logs
        self._today = today

    def totals(
        self, user_id: int, start: date | None = None, end: date | None = None
    ) -> UserTotals:
        last_day = end or self._today()
        start_at = _day_start(start)
        end_at = _day_start(last_day + timedelta(days=1))
        aggregate = self._logs.aggregate(user_id, start_at, end_at)
        days = self._logs.workout_days(user_id, start_at, end_at)
        return UserTotals(
            workouts=aggregate.workouts,
            calories=round(aggregate.calories, 1),
            minutes=round(aggregate.minutes, 1),
            exercises=aggregate.exercises,
            streak_days=calculate_streak(days, last_day),
        )
