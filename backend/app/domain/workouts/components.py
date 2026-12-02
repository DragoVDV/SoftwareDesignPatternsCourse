"""Composite (GoF): a workout is a tree of exercises (leaves) and circuit blocks (composites).

Duration, calories and the number of exercises are computed the same way for any node,
so callers never need to know whether they hold a single exercise or a whole workout.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING

from app.domain.enums import FitnessLevel, WorkoutType
from app.domain.errors import ValidationError
from app.domain.profile import ProfileData

if TYPE_CHECKING:
    from app.domain.workouts.calorie_strategies import CalorieStrategy

SECONDS_PER_REP = 3
SECONDS_IN_MINUTE = 60


@dataclass(frozen=True)
class ExerciseInfo:
    """Catalog data about an exercise that a leaf needs for its calculations."""

    id: int
    name: str
    muscle_group: str
    workout_type: WorkoutType
    met_value: float


class WorkoutComponent(ABC):
    """Composite: Component. Common interface for leaves and containers."""

    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def duration_min(self) -> float: ...

    @abstractmethod
    def calculate_calories(self, profile: ProfileData) -> float: ...

    @abstractmethod
    def exercises_count(self) -> int: ...

    @property
    def children(self) -> list[WorkoutComponent]:
        return []

    def add(self, component: WorkoutComponent) -> None:
        raise ValidationError(f"'{self.name}' cannot contain other items")


class ExerciseItem(WorkoutComponent):
    """Composite: Leaf. One exercise; its calories come from the injected CalorieStrategy."""

    def __init__(
        self,
        exercise: ExerciseInfo,
        strategy: CalorieStrategy,
        sets: int | None = None,
        reps: int | None = None,
        duration_min: float | None = None,
    ) -> None:
        super().__init__(exercise.name)
        self.exercise = exercise
        self.strategy = strategy
        self.sets = sets
        self.reps = reps
        self.planned_duration_min = duration_min

    @property
    def total_reps(self) -> int:
        return (self.sets or 0) * (self.reps or 0)

    def duration_min(self) -> float:
        if self.planned_duration_min is not None:
            return self.planned_duration_min
        return self.total_reps * SECONDS_PER_REP / SECONDS_IN_MINUTE

    def calculate_calories(self, profile: ProfileData) -> float:
        return self.strategy.calculate(self, profile)

    def exercises_count(self) -> int:
        return 1


class CompositeComponent(WorkoutComponent):
    """Composite: Composite. Sums the values of its children."""

    def __init__(self, name: str) -> None:
        super().__init__(name)
        self._children: list[WorkoutComponent] = []

    @property
    def children(self) -> list[WorkoutComponent]:
        return list(self._children)

    def add(self, component: WorkoutComponent) -> None:
        self._children.append(component)

    def remove(self, component: WorkoutComponent) -> None:
        self._children.remove(component)

    def duration_min(self) -> float:
        return sum(child.duration_min() for child in self._children)

    def calculate_calories(self, profile: ProfileData) -> float:
        return sum(child.calculate_calories(profile) for child in self._children)

    def exercises_count(self) -> int:
        return sum(child.exercises_count() for child in self._children)


class CircuitBlock(CompositeComponent):
    """Composite: Composite. A group of exercises repeated `rounds` times."""

    def __init__(self, name: str, rounds: int = 1) -> None:
        if rounds < 1:
            raise ValidationError(f"Block '{name}' must have at least 1 round")
        super().__init__(name)
        self.rounds = rounds

    def duration_min(self) -> float:
        return super().duration_min() * self.rounds

    def calculate_calories(self, profile: ProfileData) -> float:
        return super().calculate_calories(profile) * self.rounds

    def exercises_count(self) -> int:
        return super().exercises_count() * self.rounds


class Workout(CompositeComponent):
    """Composite: root. Knows its type and the calorie strategy matching that type."""

    def __init__(
        self,
        name: str,
        workout_type: WorkoutType,
        difficulty: FitnessLevel,
        calorie_strategy: CalorieStrategy,
        workout_id: int | None = None,
    ) -> None:
        super().__init__(name)
        self.id = workout_id
        self.workout_type = workout_type
        self.difficulty = difficulty
        self.calorie_strategy = calorie_strategy
