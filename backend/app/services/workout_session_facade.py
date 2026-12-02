"""Facade (GoF): one entry point for "complete a workout".

Behind complete_workout() several subsystems cooperate (SPEC 5.1): the Assembler builds
the Composite tree, Strategies compute calories, the log is saved and the Observer
publisher notifies the listeners. The router only calls this one method.
"""

from collections.abc import Callable
from datetime import UTC, datetime

from app.domain.errors import ValidationError
from app.domain.events import WorkoutCompletedEvent, WorkoutEventPublisher
from app.domain.workouts import Workout
from app.models import User, WorkoutLog
from app.repositories.workout_log_repository import WorkoutLogRepository
from app.services.library_service import LibraryService
from app.services.profile_service import to_profile_data

DECIMALS = 1


def scaled_calories(workout_calories: float, planned_min: float, actual_min: float) -> float:
    """Calories are proportional to the actual duration (SPEC 7.4)."""
    if planned_min <= 0:
        return workout_calories
    return workout_calories * actual_min / planned_min


class WorkoutSessionFacade:
    """Facade; also the GRASP Controller of the "complete a workout" use case."""

    def __init__(
        self,
        library: LibraryService,
        logs: WorkoutLogRepository,
        publisher: WorkoutEventPublisher,
        now: Callable[[], datetime],
    ) -> None:
        self._library = library
        self._logs = logs
        self._publisher = publisher
        self._now = now

    def complete_workout(
        self,
        user: User,
        workout_id: int,
        actual_duration_min: float | None = None,
        completed_at: datetime | None = None,
    ) -> WorkoutLog:
        when = self._completion_time(completed_at)
        record, workout = self._library.load_workout(workout_id)
        duration, calories = self._measure(user, workout, actual_duration_min)
        log = WorkoutLog(
            user_id=user.id,
            workout_id=record.id,
            completed_at=when,
            duration_min=duration,
            calories_burned=calories,
            exercises_count=workout.exercises_count(),
        )
        self._logs.add(log)
        self._logs.commit()
        self._publisher.publish(
            WorkoutCompletedEvent(
                user_id=user.id,
                log_id=log.id,
                workout_id=record.id,
                workout_name=record.name,
                workout_type=record.type,
                completed_at=log.completed_at,
                duration_min=log.duration_min,
                calories=log.calories_burned,
                exercises_count=log.exercises_count,
            )
        )
        return log

    def _completion_time(self, completed_at: datetime | None) -> datetime:
        now = self._now()
        if completed_at is not None and completed_at.tzinfo is not None:
            completed_at = completed_at.astimezone(UTC).replace(tzinfo=None)
        if completed_at is not None and completed_at > now:
            raise ValidationError("completed_at cannot be in the future")
        return completed_at or now

    def _measure(
        self, user: User, workout: Workout, actual_min: float | None
    ) -> tuple[float, float]:
        """Returns (duration, calories): the Composite tree computes both via Strategies."""
        planned_min = workout.duration_min()
        duration = actual_min or planned_min
        calories = scaled_calories(
            workout.calculate_calories(to_profile_data(user)), planned_min, duration
        )
        return round(duration, DECIMALS), round(calories, DECIMALS)
