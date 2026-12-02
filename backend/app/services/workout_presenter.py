"""Converts the domain Composite tree into API schemas."""

from app.domain.enums import WorkoutItemKind
from app.domain.profile import ProfileData
from app.domain.workouts import CircuitBlock, ExerciseItem, Workout, WorkoutComponent
from app.models import Workout as WorkoutModel
from app.schemas.library import (
    ExerciseBrief,
    WorkoutDetailOut,
    WorkoutNodeOut,
    WorkoutSummaryOut,
)

DECIMALS = 1


def present_node(component: WorkoutComponent, profile: ProfileData) -> WorkoutNodeOut:
    node = WorkoutNodeOut(
        kind=WorkoutItemKind.EXERCISE,
        name=component.name,
        duration_min=round(component.duration_min(), DECIMALS),
        calories=round(component.calculate_calories(profile), DECIMALS),
        children=[present_node(child, profile) for child in component.children],
    )
    if isinstance(component, ExerciseItem):
        exercise = component.exercise
        node.exercise = ExerciseBrief(
            id=exercise.id,
            name=exercise.name,
            muscle_group=exercise.muscle_group,
            met_value=exercise.met_value,
        )
        node.sets, node.reps = component.sets, component.reps
    if isinstance(component, CircuitBlock):
        node.kind, node.rounds = WorkoutItemKind.BLOCK, component.rounds
    return node


def present_summary(
    record: WorkoutModel, workout: Workout, profile: ProfileData
) -> WorkoutSummaryOut:
    return WorkoutSummaryOut(
        id=record.id,
        name=record.name,
        description=record.description,
        type=record.type,
        difficulty=record.difficulty,
        is_public=record.is_public,
        duration_min=round(workout.duration_min(), DECIMALS),
        calories=round(workout.calculate_calories(profile), DECIMALS),
        exercises_count=workout.exercises_count(),
    )


def present_detail(
    record: WorkoutModel, workout: Workout, profile: ProfileData
) -> WorkoutDetailOut:
    summary = present_summary(record, workout, profile)
    items = [present_node(child, profile) for child in workout.children]
    return WorkoutDetailOut(**summary.model_dump(), items=items)
