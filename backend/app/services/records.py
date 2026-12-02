"""Bridges ORM models to the domain's record Protocols."""

from typing import cast

from app.domain.workouts.assembler import ExerciseRecord, WorkoutRecord
from app.models import Exercise, Workout


def as_workout_record(model: Workout) -> WorkoutRecord:
    # ORM attributes are Mapped[...] descriptors: they return plain values at runtime, so the
    # model satisfies the Protocol, but mypy cannot see through descriptors in Protocol checks.
    return cast(WorkoutRecord, model)


def as_exercise_record(model: Exercise) -> ExerciseRecord:
    return cast(ExerciseRecord, model)
