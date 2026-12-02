import pytest

from app.domain.enums import FitnessLevel, WorkoutType
from app.domain.errors import ValidationError
from app.domain.workouts import CalorieStrategy, CircuitBlock, ExerciseItem, Workout
from tests.unit.conftest import PROFILE_70KG, RUNNING


def test_block_calories_multiply_by_rounds(cardio_strategy: CalorieStrategy) -> None:
    run = ExerciseItem(RUNNING, cardio_strategy, duration_min=5)
    block = CircuitBlock("Intervals", rounds=3)
    block.add(run)

    calories = block.calculate_calories(PROFILE_70KG)

    assert calories == pytest.approx(run.calculate_calories(PROFILE_70KG) * 3)


def test_workout_with_nested_block_sums_leaves_with_rounds(
    cardio_strategy: CalorieStrategy,
) -> None:
    warm_up = ExerciseItem(RUNNING, cardio_strategy, duration_min=10)
    sprint = ExerciseItem(RUNNING, cardio_strategy, duration_min=1)
    inner = CircuitBlock("Sprints", rounds=3)
    inner.add(sprint)
    outer = CircuitBlock("Main set", rounds=2)
    outer.add(ExerciseItem(RUNNING, cardio_strategy, duration_min=5))
    outer.add(inner)
    workout = Workout("Run", WorkoutType.CARDIO, FitnessLevel.BEGINNER, cardio_strategy)
    workout.add(warm_up)
    workout.add(outer)

    calories = workout.calculate_calories(PROFILE_70KG)

    per_minute = sprint.calculate_calories(PROFILE_70KG)
    assert workout.duration_min() == pytest.approx(10 + 2 * (5 + 3 * 1))
    assert calories == pytest.approx(per_minute * 26)
    assert workout.exercises_count() == 1 + 2 * (1 + 3)


def test_leaf_cannot_contain_children(cardio_strategy: CalorieStrategy) -> None:
    run = ExerciseItem(RUNNING, cardio_strategy, duration_min=5)

    with pytest.raises(ValidationError):
        run.add(ExerciseItem(RUNNING, cardio_strategy, duration_min=5))
    assert run.children == []


def test_block_requires_at_least_one_round() -> None:
    with pytest.raises(ValidationError):
        CircuitBlock("Broken", rounds=0)


def test_removed_child_is_not_counted(cardio_strategy: CalorieStrategy) -> None:
    run = ExerciseItem(RUNNING, cardio_strategy, duration_min=5)
    block = CircuitBlock("Block")
    block.add(run)

    block.remove(run)

    assert block.duration_min() == 0
    assert block.children == []
