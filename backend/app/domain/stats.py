"""User activity totals and the metrics used by achievements, challenges and leaderboards."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta

from app.domain.enums import Metric

ONE_DAY = timedelta(days=1)


@dataclass(frozen=True)
class UserTotals:
    workouts: int = 0
    calories: float = 0.0
    minutes: float = 0.0
    exercises: int = 0
    streak_days: int = 0


def calculate_streak(workout_days: Iterable[date], today: date) -> int:
    """Consecutive days with a workout, ending today or yesterday (SPEC 7.4)."""
    days = set(workout_days)
    current = today if today in days else today - ONE_DAY
    streak = 0
    while current in days:
        streak += 1
        current -= ONE_DAY
    return streak


def metric_value(totals: UserTotals, metric: Metric) -> float:
    values: dict[Metric, float] = {
        Metric.WORKOUT_COUNT: totals.workouts,
        Metric.TOTAL_CALORIES: totals.calories,
        Metric.TOTAL_MINUTES: totals.minutes,
        Metric.STREAK_DAYS: totals.streak_days,
    }
    return values[metric]
