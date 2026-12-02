"""Strategy (GoF): interchangeable calorie formulas, one per workout type.

The leaf (ExerciseItem) delegates to its strategy, so adding a new formula means adding
a class, not another `if` on the workout type (Open/Closed).
"""

from typing import Protocol

from app.domain.profile import ProfileData
from app.domain.workouts.components import SECONDS_PER_REP, ExerciseItem

MINUTES_IN_HOUR = 60
SECONDS_IN_HOUR = 3600
KCAL_PER_REP = 0.1
YOGA_INTENSITY_FACTOR = 0.9


class CalorieStrategy(Protocol):
    """Strategy: interface."""

    def calculate(self, item: ExerciseItem, profile: ProfileData) -> float: ...


def _hours(item: ExerciseItem) -> float:
    return item.duration_min() / MINUTES_IN_HOUR


class CardioCalorieStrategy:
    """Strategy: concrete. MET x weight x hours."""

    def calculate(self, item: ExerciseItem, profile: ProfileData) -> float:
        return item.exercise.met_value * profile.weight_kg * _hours(item)


class StrengthCalorieStrategy:
    """Strategy: concrete. MET x weight x time under load + a fixed cost per repetition."""

    def calculate(self, item: ExerciseItem, profile: ProfileData) -> float:
        load_hours = item.total_reps * SECONDS_PER_REP / SECONDS_IN_HOUR
        return item.exercise.met_value * profile.weight_kg * load_hours + (
            KCAL_PER_REP * item.total_reps
        )


class YogaCalorieStrategy:
    """Strategy: concrete. Like cardio, scaled down for lower intensity."""

    def calculate(self, item: ExerciseItem, profile: ProfileData) -> float:
        return item.exercise.met_value * profile.weight_kg * _hours(item) * YOGA_INTENSITY_FACTOR
