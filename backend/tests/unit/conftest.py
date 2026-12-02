"""Domain fixtures shared by unit tests."""

import pytest

from app.domain.enums import WorkoutType
from app.domain.profile import ProfileData
from app.domain.workouts import (
    CalorieStrategy,
    CardioCalorieStrategy,
    ExerciseInfo,
    StrengthCalorieStrategy,
    YogaCalorieStrategy,
)

PROFILE_70KG = ProfileData(weight_kg=70)
RUNNING = ExerciseInfo(1, "Running", "legs", WorkoutType.CARDIO, met_value=10.0)
PUSH_UPS = ExerciseInfo(2, "Push-ups", "chest", WorkoutType.STRENGTH, met_value=6.0)
SUN_SALUTATION = ExerciseInfo(3, "Sun salutation", "full body", WorkoutType.YOGA, met_value=3.0)


@pytest.fixture
def cardio_strategy() -> CalorieStrategy:
    return CardioCalorieStrategy()


@pytest.fixture
def strength_strategy() -> CalorieStrategy:
    return StrengthCalorieStrategy()


@pytest.fixture
def yoga_strategy() -> CalorieStrategy:
    return YogaCalorieStrategy()
