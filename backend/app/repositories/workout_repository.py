"""Queries for exercises and workouts."""

from sqlalchemy import exists, select
from sqlalchemy.orm import selectinload

from app.domain.enums import FitnessLevel, WorkoutType
from app.models import Exercise, Workout, WorkoutItem, WorkoutLog
from app.repositories.base import Repository


class ExerciseRepository(Repository):
    def get(self, exercise_id: int) -> Exercise | None:
        return self._session.get(Exercise, exercise_id)

    def get_by_name(self, name: str) -> Exercise | None:
        return self._session.scalar(select(Exercise).where(Exercise.name == name))

    def get_many(self, exercise_ids: set[int]) -> list[Exercise]:
        query = select(Exercise).where(Exercise.id.in_(exercise_ids))
        return list(self._session.scalars(query))

    def find(self, workout_type: WorkoutType | None = None) -> list[Exercise]:
        query = select(Exercise).order_by(Exercise.workout_type, Exercise.name)
        if workout_type is not None:
            query = query.where(Exercise.workout_type == workout_type)
        return list(self._session.scalars(query))

    def is_used(self, exercise_id: int) -> bool:
        query = select(exists().where(WorkoutItem.exercise_id == exercise_id))
        return bool(self._session.scalar(query))


class WorkoutRepository(Repository):
    _with_tree = selectinload(Workout.items).selectinload(WorkoutItem.exercise)

    def get(self, workout_id: int) -> Workout | None:
        query = select(Workout).where(Workout.id == workout_id).options(self._with_tree)
        return self._session.scalar(query)

    def find(
        self,
        workout_type: WorkoutType | None = None,
        difficulty: FitnessLevel | None = None,
        include_private: bool = False,
    ) -> list[Workout]:
        query = select(Workout).options(self._with_tree).order_by(Workout.id)
        if workout_type is not None:
            query = query.where(Workout.type == workout_type)
        if difficulty is not None:
            query = query.where(Workout.difficulty == difficulty)
        if not include_private:
            query = query.where(Workout.is_public.is_(True))
        return list(self._session.scalars(query))

    def get_by_name(self, name: str) -> Workout | None:
        return self._session.scalar(select(Workout).where(Workout.name == name))

    def get_many(self, workout_ids: set[int]) -> list[Workout]:
        return list(self._session.scalars(select(Workout).where(Workout.id.in_(workout_ids))))

    def has_logs(self, workout_id: int) -> bool:
        query = select(exists().where(WorkoutLog.workout_id == workout_id))
        return bool(self._session.scalar(query))
