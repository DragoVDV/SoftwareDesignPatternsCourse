"""Workout library: Composite tree, calorie Strategy, Abstract Factory and the Assembler."""

from app.domain.workouts.assembler import ItemNode, WorkoutAssembler, to_exercise_info
from app.domain.workouts.calorie_strategies import (
    CalorieStrategy,
    CardioCalorieStrategy,
    StrengthCalorieStrategy,
    YogaCalorieStrategy,
)
from app.domain.workouts.components import (
    CircuitBlock,
    CompositeComponent,
    ExerciseInfo,
    ExerciseItem,
    Workout,
    WorkoutComponent,
)
from app.domain.workouts.factories import (
    CardioWorkoutFactory,
    StrengthWorkoutFactory,
    WorkoutFactoryProvider,
    WorkoutTypeFactory,
    YogaWorkoutFactory,
)

__all__ = [
    "CalorieStrategy",
    "CardioCalorieStrategy",
    "CardioWorkoutFactory",
    "CircuitBlock",
    "CompositeComponent",
    "ExerciseInfo",
    "ExerciseItem",
    "ItemNode",
    "StrengthCalorieStrategy",
    "StrengthWorkoutFactory",
    "Workout",
    "WorkoutAssembler",
    "WorkoutComponent",
    "WorkoutFactoryProvider",
    "WorkoutTypeFactory",
    "YogaCalorieStrategy",
    "YogaWorkoutFactory",
    "to_exercise_info",
]
