import pytest

from app.domain.enums import FitnessLevel, WorkoutType
from app.domain.errors import ValidationError
from app.domain.workouts import (
    CardioCalorieStrategy,
    CardioWorkoutFactory,
    StrengthCalorieStrategy,
    StrengthWorkoutFactory,
    WorkoutFactoryProvider,
    YogaCalorieStrategy,
    YogaWorkoutFactory,
)
from tests.unit.conftest import PUSH_UPS, RUNNING


@pytest.mark.parametrize(
    ("workout_type", "factory_class", "strategy_class"),
    [
        (WorkoutType.CARDIO, CardioWorkoutFactory, CardioCalorieStrategy),
        (WorkoutType.STRENGTH, StrengthWorkoutFactory, StrengthCalorieStrategy),
        (WorkoutType.YOGA, YogaWorkoutFactory, YogaCalorieStrategy),
    ],
)
def test_provider_factory_creates_workout_with_matching_strategy(
    workout_type: WorkoutType, factory_class: type, strategy_class: type
) -> None:
    factory = WorkoutFactoryProvider().get_factory(workout_type)

    workout = factory.create_workout("Any", FitnessLevel.BEGINNER)

    assert isinstance(factory, factory_class)
    assert workout.workout_type == workout_type
    assert isinstance(workout.calorie_strategy, strategy_class)


def test_factory_item_gets_strategy_of_its_type() -> None:
    item = CardioWorkoutFactory().create_exercise_item(RUNNING, duration_min=10)

    assert isinstance(item.strategy, CardioCalorieStrategy)


def test_factory_rejects_exercise_of_other_type() -> None:
    with pytest.raises(ValidationError, match="STRENGTH"):
        CardioWorkoutFactory().create_exercise_item(PUSH_UPS, duration_min=10)


def test_cardio_exercise_requires_duration() -> None:
    with pytest.raises(ValidationError, match="duration_min"):
        CardioWorkoutFactory().create_exercise_item(RUNNING, sets=3, reps=10)


def test_strength_exercise_requires_sets_and_reps() -> None:
    with pytest.raises(ValidationError, match="sets and reps"):
        StrengthWorkoutFactory().create_exercise_item(PUSH_UPS, duration_min=10)


def test_provider_accepts_custom_factory_list() -> None:
    provider = WorkoutFactoryProvider([YogaWorkoutFactory()])

    with pytest.raises(KeyError):
        provider.get_factory(WorkoutType.CARDIO)
