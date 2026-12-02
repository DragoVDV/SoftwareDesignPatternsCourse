from collections import Counter

import pytest

from app.domain.enums import FitnessGoal, FitnessLevel, WorkoutType
from app.domain.errors import BusinessRuleError
from app.domain.profile import ProfileData
from app.domain.programs import GENERATED_PROGRAM_WEEKS, ProgramGenerator, WorkoutRef

EXPECTED_SPLIT = {
    FitnessGoal.LOSE_WEIGHT: (WorkoutType.CARDIO, WorkoutType.STRENGTH),
    FitnessGoal.BUILD_MUSCLE: (WorkoutType.STRENGTH, WorkoutType.CARDIO),
    FitnessGoal.ENDURANCE: (WorkoutType.CARDIO, WorkoutType.YOGA),
    FitnessGoal.FLEXIBILITY: (WorkoutType.YOGA, WorkoutType.CARDIO),
}
DAYS_PER_LEVEL = {
    FitnessLevel.BEGINNER: 3,
    FitnessLevel.INTERMEDIATE: 4,
    FitnessLevel.ADVANCED: 5,
}


class FakeCatalog:
    """Two workouts for every type and level."""

    def __init__(self, levels: tuple[FitnessLevel, ...] = tuple(FitnessLevel)) -> None:
        self._levels = levels

    def find(self, workout_type: WorkoutType, difficulty: FitnessLevel) -> list[WorkoutRef]:
        if difficulty not in self._levels:
            return []
        base = hash((workout_type, difficulty)) % 1000 * 10
        return [
            WorkoutRef(base + n, f"{workout_type}-{n}", workout_type, difficulty) for n in (1, 2)
        ]


def profile(goal: FitnessGoal, level: FitnessLevel) -> ProfileData:
    return ProfileData(weight_kg=70, goal=goal, level=level)


@pytest.mark.parametrize("goal", list(FitnessGoal))
@pytest.mark.parametrize("level", list(FitnessLevel))
def test_generated_program_matches_split_table(goal: FitnessGoal, level: FitnessLevel) -> None:
    program = ProgramGenerator(FakeCatalog()).generate(1, profile(goal, level), "Auto")

    primary, secondary = EXPECTED_SPLIT[goal]
    assert program.weeks == GENERATED_PROGRAM_WEEKS
    for week in range(1, GENERATED_PROGRAM_WEEKS + 1):
        days = program.days_in_week(week)
        types = Counter(day.workout.workout_type for day in days)
        assert len(days) == DAYS_PER_LEVEL[level]
        assert types == {primary: DAYS_PER_LEVEL[level] - 1, secondary: 1}
        assert all(day.workout.difficulty == level for day in days)


def test_intermediate_week_is_exactly_three_plus_one() -> None:
    program = ProgramGenerator(FakeCatalog()).generate(
        1, profile(FitnessGoal.LOSE_WEIGHT, FitnessLevel.INTERMEDIATE), "Auto"
    )

    types = Counter(day.workout.workout_type for day in program.days_in_week(1))

    assert types == {WorkoutType.CARDIO: 3, WorkoutType.STRENGTH: 1}


def test_generator_rotates_workouts_between_weeks() -> None:
    program = ProgramGenerator(FakeCatalog()).generate(
        1, profile(FitnessGoal.ENDURANCE, FitnessLevel.BEGINNER), "Auto"
    )

    first_monday = program.days_in_week(1)[0].workout
    second_monday = program.days_in_week(2)[0].workout

    assert first_monday != second_monday


def test_generator_falls_back_to_other_difficulty() -> None:
    catalog = FakeCatalog(levels=(FitnessLevel.BEGINNER,))

    program = ProgramGenerator(catalog).generate(
        1, profile(FitnessGoal.ENDURANCE, FitnessLevel.ADVANCED), "Auto"
    )

    assert all(day.workout.difficulty == FitnessLevel.BEGINNER for day in program.days)


def test_generator_fails_when_library_has_no_workouts_of_type() -> None:
    with pytest.raises(BusinessRuleError, match="no"):
        ProgramGenerator(FakeCatalog(levels=())).generate(
            1, profile(FitnessGoal.ENDURANCE, FitnessLevel.BEGINNER), "Auto"
        )
