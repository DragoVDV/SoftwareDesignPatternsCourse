"""Builder (GoF): assembles a TrainingProgram step by step and validates it in build()."""

from typing import Self

from app.domain.enums import FitnessGoal
from app.domain.programs.program import (
    DAYS_IN_WEEK,
    MAX_PROGRAM_WEEKS,
    MIN_PROGRAM_WEEKS,
    InvalidProgramError,
    ProgramDay,
    TrainingProgram,
    WorkoutRef,
)

DEFAULT_GOAL = FitnessGoal.ENDURANCE


class TrainingProgramBuilder:
    """Builder: ConcreteBuilder. Each step returns self, so calls can be chained."""

    def __init__(self) -> None:
        self._name: str | None = None
        self._owner_id: int | None = None
        self._goal = DEFAULT_GOAL
        self._weeks = MIN_PROGRAM_WEEKS
        self._days: list[ProgramDay] = []

    def name(self, name: str) -> Self:
        self._name = name.strip()
        return self

    def for_owner(self, owner_id: int) -> Self:
        self._owner_id = owner_id
        return self

    def goal(self, goal: FitnessGoal) -> Self:
        self._goal = goal
        return self

    def duration_weeks(self, weeks: int) -> Self:
        self._weeks = weeks
        return self

    def add_workout(self, week_number: int, day_of_week: int, workout: WorkoutRef) -> Self:
        self._days.append(ProgramDay(week_number, day_of_week, workout))
        return self

    def build(self) -> TrainingProgram:
        if not self._name:
            raise InvalidProgramError("Program name is required")
        if self._owner_id is None:
            raise InvalidProgramError("Program owner is required")
        if not MIN_PROGRAM_WEEKS <= self._weeks <= MAX_PROGRAM_WEEKS:
            raise InvalidProgramError(
                f"Program must last {MIN_PROGRAM_WEEKS}-{MAX_PROGRAM_WEEKS} weeks"
            )
        self._validate_days()
        days = sorted(self._days, key=lambda day: (day.week_number, day.day_of_week))
        return TrainingProgram(self._name, self._owner_id, self._goal, self._weeks, tuple(days))

    def _validate_days(self) -> None:
        if not self._days:
            raise InvalidProgramError("Program must contain at least one workout day")
        seen: set[tuple[int, int]] = set()
        for day in self._days:
            if not 1 <= day.week_number <= self._weeks:
                raise InvalidProgramError(f"Week {day.week_number} is outside the program")
            if not 0 <= day.day_of_week < DAYS_IN_WEEK:
                raise InvalidProgramError(f"Day of week {day.day_of_week} must be 0-6")
            slot = (day.week_number, day.day_of_week)
            if slot in seen:
                raise InvalidProgramError(
                    f"Week {day.week_number}, day {day.day_of_week} already has a workout"
                )
            seen.add(slot)
