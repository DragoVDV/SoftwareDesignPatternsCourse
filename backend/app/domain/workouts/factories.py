"""Abstract Factory (GoF): creates a family of matching objects for one workout type.

A factory produces the Workout, its CalorieStrategy and its ExerciseItems, so a cardio
workout can never end up with a strength formula or a yoga exercise inside it.
"""

from abc import ABC, abstractmethod

from app.domain.enums import FitnessLevel, WorkoutType
from app.domain.errors import ValidationError
from app.domain.workouts.calorie_strategies import (
    CalorieStrategy,
    CardioCalorieStrategy,
    StrengthCalorieStrategy,
    YogaCalorieStrategy,
)
from app.domain.workouts.components import ExerciseInfo, ExerciseItem, Workout


class WorkoutTypeFactory(ABC):
    """Abstract Factory: interface plus the creation steps shared by all types."""

    workout_type: WorkoutType

    @abstractmethod
    def create_calorie_strategy(self) -> CalorieStrategy: ...

    @abstractmethod
    def _validate_volume(
        self, name: str, sets: int | None, reps: int | None, duration_min: float | None
    ) -> None: ...

    def create_workout(
        self, name: str, difficulty: FitnessLevel, workout_id: int | None = None
    ) -> Workout:
        return Workout(
            name, self.workout_type, difficulty, self.create_calorie_strategy(), workout_id
        )

    def create_exercise_item(
        self,
        exercise: ExerciseInfo,
        sets: int | None = None,
        reps: int | None = None,
        duration_min: float | None = None,
    ) -> ExerciseItem:
        if exercise.workout_type != self.workout_type:
            raise ValidationError(
                f"Exercise '{exercise.name}' is {exercise.workout_type}, "
                f"but the workout is {self.workout_type}"
            )
        self._validate_volume(exercise.name, sets, reps, duration_min)
        return ExerciseItem(exercise, self.create_calorie_strategy(), sets, reps, duration_min)


class _DurationBasedFactory(WorkoutTypeFactory, ABC):
    """Cardio and yoga exercises are measured in minutes."""

    def _validate_volume(
        self, name: str, sets: int | None, reps: int | None, duration_min: float | None
    ) -> None:
        if duration_min is None or duration_min <= 0:
            raise ValidationError(f"Exercise '{name}' needs a positive duration_min")


class CardioWorkoutFactory(_DurationBasedFactory):
    """Abstract Factory: concrete factory for cardio."""

    workout_type = WorkoutType.CARDIO

    def create_calorie_strategy(self) -> CalorieStrategy:
        return CardioCalorieStrategy()


class YogaWorkoutFactory(_DurationBasedFactory):
    """Abstract Factory: concrete factory for yoga."""

    workout_type = WorkoutType.YOGA

    def create_calorie_strategy(self) -> CalorieStrategy:
        return YogaCalorieStrategy()


class StrengthWorkoutFactory(WorkoutTypeFactory):
    """Abstract Factory: concrete factory for strength; exercises are sets x reps."""

    workout_type = WorkoutType.STRENGTH

    def create_calorie_strategy(self) -> CalorieStrategy:
        return StrengthCalorieStrategy()

    def _validate_volume(
        self, name: str, sets: int | None, reps: int | None, duration_min: float | None
    ) -> None:
        if not sets or not reps or sets <= 0 or reps <= 0:
            raise ValidationError(f"Exercise '{name}' needs positive sets and reps")


class WorkoutFactoryProvider:
    """Selects the concrete factory by workout type (the only way to create a workout)."""

    def __init__(self, factories: list[WorkoutTypeFactory] | None = None) -> None:
        default = [CardioWorkoutFactory(), StrengthWorkoutFactory(), YogaWorkoutFactory()]
        self._factories = {factory.workout_type: factory for factory in factories or default}

    def get_factory(self, workout_type: WorkoutType) -> WorkoutTypeFactory:
        return self._factories[workout_type]
