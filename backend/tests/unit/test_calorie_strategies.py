import pytest

from app.domain.workouts import CalorieStrategy, ExerciseItem
from tests.unit.conftest import PROFILE_70KG, PUSH_UPS, RUNNING, SUN_SALUTATION


def test_cardio_uses_met_weight_and_hours(cardio_strategy: CalorieStrategy) -> None:
    run = ExerciseItem(RUNNING, cardio_strategy, duration_min=30)

    calories = run.calculate_calories(PROFILE_70KG)

    assert calories == pytest.approx(10.0 * 70 * 0.5)


def test_strength_adds_time_under_load_and_cost_per_rep(
    strength_strategy: CalorieStrategy,
) -> None:
    push_ups = ExerciseItem(PUSH_UPS, strength_strategy, sets=3, reps=10)

    calories = push_ups.calculate_calories(PROFILE_70KG)

    assert calories == pytest.approx(6.0 * 70 * 90 / 3600 + 0.1 * 30)


def test_yoga_is_cardio_formula_scaled_by_intensity(yoga_strategy: CalorieStrategy) -> None:
    flow = ExerciseItem(SUN_SALUTATION, yoga_strategy, duration_min=60)

    calories = flow.calculate_calories(PROFILE_70KG)

    assert calories == pytest.approx(3.0 * 70 * 1 * 0.9)


def test_strength_item_duration_is_estimated_from_reps(
    strength_strategy: CalorieStrategy,
) -> None:
    push_ups = ExerciseItem(PUSH_UPS, strength_strategy, sets=4, reps=15)

    assert push_ups.duration_min() == pytest.approx(60 * 3 / 60)


def test_planned_duration_overrides_estimate(strength_strategy: CalorieStrategy) -> None:
    push_ups = ExerciseItem(PUSH_UPS, strength_strategy, sets=4, reps=15, duration_min=8)

    assert push_ups.duration_min() == 8
