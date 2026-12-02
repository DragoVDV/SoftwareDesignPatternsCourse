"""StatisticsListener: after a workout, reports this week's progress to the user."""

from datetime import timedelta

from app.domain.events.events import WorkoutCompletedEvent
from app.domain.events.ports import MetricsProvider, Notifier

WEEKLY_SUMMARY = (
    "Тренування «{workout}» зараховано: {calories:.0f} ккал за {minutes:.0f} хв. "
    "Тренувань цього тижня: {week_workouts}, спалено {week_calories:.0f} ккал. "
    "Серія: {streak} дн."
)


class StatisticsListener:
    """Observer: concrete listener."""

    def __init__(self, metrics: MetricsProvider, notifier: Notifier) -> None:
        self._metrics = metrics
        self._notifier = notifier

    def on_workout_completed(self, event: WorkoutCompletedEvent) -> None:
        today = event.completed_at.date()
        monday = today - timedelta(days=today.weekday())
        week = self._metrics.totals(event.user_id, monday, today)
        all_time = self._metrics.totals(event.user_id, end=today)
        message = WEEKLY_SUMMARY.format(
            workout=event.workout_name,
            calories=event.calories,
            minutes=event.duration_min,
            week_workouts=week.workouts,
            week_calories=week.calories,
            streak=all_time.streak_days,
        )
        self._notifier.notify(event.user_id, message)
