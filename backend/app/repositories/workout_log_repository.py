"""Queries over completed workouts."""

from dataclasses import dataclass
from datetime import date, datetime

from sqlalchemy import Select, func, select
from sqlalchemy.orm import selectinload

from app.models import WorkoutLog
from app.repositories.base import Repository


@dataclass(frozen=True)
class LogAggregate:
    workouts: int
    minutes: float
    calories: float
    exercises: int


def _within(query: Select, start: datetime | None, end: datetime | None) -> Select:  # type: ignore[type-arg]
    if start is not None:
        query = query.where(WorkoutLog.completed_at >= start)
    if end is not None:
        query = query.where(WorkoutLog.completed_at < end)
    return query


class WorkoutLogRepository(Repository):
    def page_for_user(self, user_id: int, limit: int, offset: int) -> list[WorkoutLog]:
        query = (
            select(WorkoutLog)
            .where(WorkoutLog.user_id == user_id)
            .options(selectinload(WorkoutLog.workout))
            .order_by(WorkoutLog.completed_at.desc(), WorkoutLog.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self._session.scalars(query))

    def count_for_user(self, user_id: int) -> int:
        query = select(func.count(WorkoutLog.id)).where(WorkoutLog.user_id == user_id)
        return self._session.scalar(query) or 0

    def aggregate(
        self, user_id: int, start: datetime | None = None, end: datetime | None = None
    ) -> LogAggregate:
        query = select(
            func.count(WorkoutLog.id),
            func.coalesce(func.sum(WorkoutLog.duration_min), 0.0),
            func.coalesce(func.sum(WorkoutLog.calories_burned), 0.0),
            func.coalesce(func.sum(WorkoutLog.exercises_count), 0),
        ).where(WorkoutLog.user_id == user_id)
        count, minutes, calories, exercises = self._session.execute(
            _within(query, start, end)
        ).one()
        return LogAggregate(int(count), float(minutes), float(calories), int(exercises))

    def workout_days(
        self, user_id: int, start: datetime | None = None, end: datetime | None = None
    ) -> set[date]:
        query = select(WorkoutLog.completed_at).where(WorkoutLog.user_id == user_id)
        return {completed.date() for completed in self._session.scalars(_within(query, start, end))}

    def list_between(self, start: datetime, end: datetime) -> list[WorkoutLog]:
        query = _within(select(WorkoutLog), start, end).order_by(WorkoutLog.completed_at)
        return list(self._session.scalars(query))
