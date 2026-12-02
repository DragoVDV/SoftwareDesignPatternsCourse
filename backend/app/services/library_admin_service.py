"""Admin CRUD for exercises and workouts.

A workout tree is first built through WorkoutAssembler -> Abstract Factory, which enforces
the type rules; only a tree that passed that validation is written to the database.
"""

from app.domain.errors import ConflictError, NotFoundError, ValidationError
from app.domain.workouts import ExerciseInfo, ItemNode, WorkoutAssembler, to_exercise_info
from app.models import Exercise, User, Workout, WorkoutItem
from app.repositories.workout_repository import ExerciseRepository, WorkoutRepository
from app.schemas.library import ExerciseIn, WorkoutIn, WorkoutItemIn
from app.services.records import as_exercise_record


def _collect_exercise_ids(items: list[WorkoutItemIn]) -> set[int]:
    ids = {item.exercise_id for item in items if item.exercise_id is not None}
    for item in items:
        ids |= _collect_exercise_ids(item.children)
    return ids


def _to_node(item: WorkoutItemIn, exercises: dict[int, ExerciseInfo]) -> ItemNode:
    return ItemNode(
        kind=item.kind,
        exercise=exercises.get(item.exercise_id) if item.exercise_id else None,
        sets=item.sets,
        reps=item.reps,
        duration_min=item.duration_min,
        name=item.name,
        rounds=item.rounds,
        children=tuple(_to_node(child, exercises) for child in item.children),
    )


class LibraryAdminService:
    def __init__(
        self,
        exercises: ExerciseRepository,
        workouts: WorkoutRepository,
        assembler: WorkoutAssembler,
    ) -> None:
        self._exercises = exercises
        self._workouts = workouts
        self._assembler = assembler

    def create_exercise(self, data: ExerciseIn) -> Exercise:
        self._ensure_exercise_name_free(data.name)
        exercise = Exercise(**data.model_dump())
        self._exercises.add(exercise)
        self._exercises.commit()
        return exercise

    def update_exercise(self, exercise_id: int, data: ExerciseIn) -> Exercise:
        exercise = self._get_exercise(exercise_id)
        self._ensure_exercise_name_free(data.name, exercise_id)
        type_changed = exercise.workout_type != data.workout_type
        if type_changed and self._exercises.is_used(exercise_id):
            raise ConflictError("Cannot change the type of an exercise used in workouts")
        for field, value in data.model_dump().items():
            setattr(exercise, field, value)
        self._exercises.commit()
        return exercise

    def delete_exercise(self, exercise_id: int) -> None:
        exercise = self._get_exercise(exercise_id)
        if self._exercises.is_used(exercise_id):
            raise ConflictError("Exercise is used in workouts and cannot be deleted")
        self._exercises.delete(exercise)
        self._exercises.commit()

    def create_workout(self, data: WorkoutIn, author: User | None) -> Workout:
        self._validate_tree(data)
        workout = Workout(created_by_id=author.id if author else None)
        self._fill_workout(workout, data)
        self._workouts.add(workout)
        self._workouts.commit()
        return workout

    def update_workout(self, workout_id: int, data: WorkoutIn) -> Workout:
        workout = self._get_workout(workout_id)
        self._validate_tree(data)
        workout.items.clear()
        self._workouts.flush_changes()
        self._fill_workout(workout, data)
        self._workouts.commit()
        return workout

    def delete_workout(self, workout_id: int) -> None:
        workout = self._get_workout(workout_id)
        if self._workouts.has_logs(workout_id):
            raise ConflictError("Workout has completed sessions and cannot be deleted")
        self._workouts.delete(workout)
        self._workouts.commit()

    def _validate_tree(self, data: WorkoutIn) -> None:
        ids = _collect_exercise_ids(data.items)
        found = {
            record.id: to_exercise_info(as_exercise_record(record))
            for record in self._exercises.get_many(ids)
        }
        missing = ids - found.keys()
        if missing:
            raise ValidationError(f"Exercises not found: {sorted(missing)}")
        nodes = [_to_node(item, found) for item in data.items]
        self._assembler.build(data.name, data.type, data.difficulty, nodes)

    def _fill_workout(self, workout: Workout, data: WorkoutIn) -> None:
        workout.name, workout.description = data.name, data.description
        workout.type, workout.difficulty = data.type, data.difficulty
        workout.is_public = data.is_public
        for position, item in enumerate(data.items):
            self._add_item(workout, item, position, parent=None)

    def _add_item(
        self, workout: Workout, item: WorkoutItemIn, position: int, parent: WorkoutItem | None
    ) -> None:
        fields = item.model_dump(exclude={"children"})
        record = WorkoutItem(**fields, position=position, parent=parent)
        workout.items.append(record)
        for child_position, child in enumerate(item.children):
            self._add_item(workout, child, child_position, parent=record)

    def _ensure_exercise_name_free(self, name: str, own_id: int | None = None) -> None:
        existing = self._exercises.get_by_name(name)
        if existing is not None and existing.id != own_id:
            raise ConflictError(f"Exercise '{name}' already exists")

    def _get_exercise(self, exercise_id: int) -> Exercise:
        exercise = self._exercises.get(exercise_id)
        if exercise is None:
            raise NotFoundError("Exercise", exercise_id)
        return exercise

    def _get_workout(self, workout_id: int) -> Workout:
        workout = self._workouts.get(workout_id)
        if workout is None:
            raise NotFoundError("Workout", workout_id)
        return workout
