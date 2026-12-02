"""ProgramGenerator (Builder: Director): turns a user profile into a ready training program.

Rules (SPEC 7.3): each week has one session of the secondary type and the rest of the
primary type; the number of days depends on the level; difficulty equals the level.
"""

from typing import Protocol

from app.domain.enums import FitnessGoal, FitnessLevel, WorkoutType
from app.domain.errors import BusinessRuleError
from app.domain.profile import ProfileData
from app.domain.programs.builder import TrainingProgramBuilder
from app.domain.programs.program import TrainingProgram, WorkoutRef

GENERATED_PROGRAM_WEEKS = 4

# goal -> (primary type, secondary type)
SPLIT_BY_GOAL: dict[FitnessGoal, tuple[WorkoutType, WorkoutType]] = {
    FitnessGoal.LOSE_WEIGHT: (WorkoutType.CARDIO, WorkoutType.STRENGTH),
    FitnessGoal.BUILD_MUSCLE: (WorkoutType.STRENGTH, WorkoutType.CARDIO),
    FitnessGoal.ENDURANCE: (WorkoutType.CARDIO, WorkoutType.YOGA),
    FitnessGoal.FLEXIBILITY: (WorkoutType.YOGA, WorkoutType.CARDIO),
}

# level -> training days (0 = Monday); spread out to leave rest days in between
SCHEDULE_BY_LEVEL: dict[FitnessLevel, tuple[int, ...]] = {
    FitnessLevel.BEGINNER: (0, 2, 4),
    FitnessLevel.INTERMEDIATE: (0, 1, 3, 5),
    FitnessLevel.ADVANCED: (0, 1, 2, 4, 5),
}

SECONDARY_SLOT = 1


class WorkoutCatalog(Protocol):
    """Where the Director looks for workouts; implemented on top of the repository."""

    def find(self, workout_type: WorkoutType, difficulty: FitnessLevel) -> list[WorkoutRef]: ...


def weekly_types(goal: FitnessGoal, level: FitnessLevel) -> list[WorkoutType]:
    primary, secondary = SPLIT_BY_GOAL[goal]
    days = len(SCHEDULE_BY_LEVEL[level])
    return [secondary if slot == SECONDARY_SLOT else primary for slot in range(days)]


class ProgramGenerator:
    """Builder: Director. Knows the order of building steps, not how a program is stored."""

    def __init__(self, catalog: WorkoutCatalog) -> None:
        self._catalog = catalog

    def generate(self, owner_id: int, profile: ProfileData, name: str) -> TrainingProgram:
        builder = (
            TrainingProgramBuilder()
            .name(name)
            .for_owner(owner_id)
            .goal(profile.goal)
            .duration_weeks(GENERATED_PROGRAM_WEEKS)
        )
        types = weekly_types(profile.goal, profile.level)
        choices = {kind: self._choices(kind, profile.level) for kind in set(types)}
        for week in range(1, GENERATED_PROGRAM_WEEKS + 1):
            used: dict[WorkoutType, int] = {}
            for day, kind in zip(SCHEDULE_BY_LEVEL[profile.level], types):
                index = (week - 1) + used.get(kind, 0)
                used[kind] = used.get(kind, 0) + 1
                options = choices[kind]
                builder.add_workout(week, day, options[index % len(options)])
        return builder.build()

    def _choices(self, workout_type: WorkoutType, level: FitnessLevel) -> list[WorkoutRef]:
        options = self._catalog.find(workout_type, level)
        if not options:
            options = [
                workout
                for other_level in FitnessLevel
                for workout in self._catalog.find(workout_type, other_level)
            ]
        if not options:
            raise BusinessRuleError(f"The library has no {workout_type} workouts yet")
        return options
