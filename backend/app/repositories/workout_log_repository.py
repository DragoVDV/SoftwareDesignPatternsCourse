"""Queries over completed workouts."""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.orm import selectinload

from app.models import User, WorkoutLog
from app.repositories.base import Repository

# Select is generic over its row type; any row shape can be filtered by date.
SelectAny = Select[Any]


@dataclass(frozen=True)
class LogAggregate:
    workouts: int
    minutes: float
    calories: float
    exercises: int


def _within(query: SelectAny, start: datetime | None, end: datetime | None) -> SelectAny:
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

    def activity_by_user(
        self, start: datetime | None, end: datetime | None
    ) -> list[tuple[int, str, int, float]]:
        """(user_id, display_name, workouts, calories) for every user active in the window."""
        query = (
            select(
                User.id,
                User.display_name,
                func.count(WorkoutLog.id),
                func.coalesce(func.sum(WorkoutLog.calories_burned), 0.0),
            )
            .join(WorkoutLog, WorkoutLog.user_id == User.id)
            .group_by(User.id, User.display_name)
        )
        rows = self._session.execute(_within(query, start, end)).all()
        return [(row[0], row[1], int(row[2]), float(row[3])) for row in rows]

    def days_by_user(self, start: datetime | None, end: datetime | None) -> dict[int, set[date]]:
        query = _within(select(WorkoutLog.user_id, WorkoutLog.completed_at), start, end)
        days: dict[int, set[date]] = {}
        for user_id, completed_at in self._session.execute(query):
            days.setdefault(user_id, set()).add(completed_at.date())
        return days

    def list_between(
        self, start: datetime, end: datetime, user_id: int | None = None
    ) -> list[WorkoutLog]:
        query = (
            _within(select(WorkoutLog), start, end)
            .options(selectinload(WorkoutLog.workout))
            .order_by(WorkoutLog.completed_at, WorkoutLog.id)
        )
        if user_id is not None:
            query = query.where(WorkoutLog.user_id == user_id)
        return list(self._session.scalars(query))
