"""TrainingProgram: the Product assembled by TrainingProgramBuilder."""

from dataclasses import dataclass

from app.domain.enums import FitnessGoal, FitnessLevel, WorkoutType
from app.domain.errors import ValidationError

MIN_PROGRAM_WEEKS = 1
MAX_PROGRAM_WEEKS = 12
DAYS_IN_WEEK = 7


class InvalidProgramError(ValidationError, ValueError):
    """Raised by build(); is a ValueError for the domain and a 422 for the API."""


@dataclass(frozen=True)
class WorkoutRef:
    """Lightweight reference to a library workout."""

    id: int
    name: str
    workout_type: WorkoutType
    difficulty: FitnessLevel


@dataclass(frozen=True)
class ProgramDay:
    week_number: int
    day_of_week: int
    workout: WorkoutRef


@dataclass(frozen=True)
class TrainingProgram:
    """Builder: Product. Immutable and always valid once built."""

    name: str
    owner_id: int
    goal: FitnessGoal
    weeks: int
    days: tuple[ProgramDay, ...]

    def days_in_week(self, week_number: int) -> list[ProgramDay]:
        return [day for day in self.days if day.week_number == week_number]
