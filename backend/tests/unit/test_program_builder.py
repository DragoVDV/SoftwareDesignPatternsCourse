import pytest

from app.domain.enums import FitnessGoal, FitnessLevel, WorkoutType
from app.domain.programs import TrainingProgramBuilder, WorkoutRef

RUN = WorkoutRef(1, "Run", WorkoutType.CARDIO, FitnessLevel.BEGINNER)


def valid_builder() -> TrainingProgramBuilder:
    return (
        TrainingProgramBuilder()
        .name("My plan")
        .for_owner(7)
        .goal(FitnessGoal.LOSE_WEIGHT)
        .duration_weeks(2)
        .add_workout(2, 3, RUN)
        .add_workout(1, 0, RUN)
    )


def test_builder_builds_program_with_sorted_days() -> None:
    program = valid_builder().build()

    assert program.name == "My plan"
    assert program.owner_id == 7
    assert program.goal == FitnessGoal.LOSE_WEIGHT
    assert [(day.week_number, day.day_of_week) for day in program.days] == [(1, 0), (2, 3)]
    assert len(program.days_in_week(2)) == 1


def test_builder_raises_without_name() -> None:
    builder = TrainingProgramBuilder().for_owner(1).add_workout(1, 0, RUN)

    with pytest.raises(ValueError, match="name"):
        builder.build()


def test_builder_raises_without_owner() -> None:
    builder = TrainingProgramBuilder().name("Plan").add_workout(1, 0, RUN)

    with pytest.raises(ValueError, match="owner"):
        builder.build()


@pytest.mark.parametrize("weeks", [0, 13])
def test_builder_raises_when_weeks_outside_limits(weeks: int) -> None:
    with pytest.raises(ValueError, match="weeks"):
        valid_builder().duration_weeks(weeks).build()


def test_builder_raises_without_days() -> None:
    builder = TrainingProgramBuilder().name("Plan").for_owner(1)

    with pytest.raises(ValueError, match="at least one"):
        builder.build()


def test_builder_raises_when_day_is_outside_weeks() -> None:
    with pytest.raises(ValueError, match="Week 3"):
        valid_builder().add_workout(3, 0, RUN).build()


def test_builder_raises_for_invalid_day_of_week() -> None:
    with pytest.raises(ValueError, match="0-6"):
        valid_builder().add_workout(1, 7, RUN).build()


def test_builder_allows_only_one_workout_per_day() -> None:
    with pytest.raises(ValueError, match="already has a workout"):
        valid_builder().add_workout(1, 0, RUN).build()
