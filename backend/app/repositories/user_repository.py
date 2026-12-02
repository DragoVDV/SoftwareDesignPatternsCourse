"""Queries for users, profiles and weight entries."""

from datetime import date

from sqlalchemy import func, select

from app.models import User, WeightEntry
from app.repositories.base import Repository


class UserRepository(Repository):
    def get(self, user_id: int) -> User | None:
        return self._session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self._session.scalar(select(User).where(User.email == email.lower()))

    def list_page(self, limit: int, offset: int) -> list[User]:
        query = select(User).order_by(User.id).limit(limit).offset(offset)
        return list(self._session.scalars(query))

    def count(self) -> int:
        return self._session.scalar(select(func.count(User.id))) or 0

    def list_by_ids(self, user_ids: list[int]) -> list[User]:
        return list(self._session.scalars(select(User).where(User.id.in_(user_ids))))


class WeightRepository(Repository):
    def list_for_user(self, user_id: int, since: date | None = None) -> list[WeightEntry]:
        query = select(WeightEntry).where(WeightEntry.user_id == user_id)
        if since is not None:
            query = query.where(WeightEntry.date >= since)
        query = query.order_by(WeightEntry.date, WeightEntry.id)
        return list(self._session.scalars(query))

    def list_in_period(self, user_id: int, start: date, end: date) -> list[WeightEntry]:
        query = (
            select(WeightEntry)
            .where(WeightEntry.user_id == user_id)
            .where(WeightEntry.date >= start, WeightEntry.date <= end)
            .order_by(WeightEntry.date, WeightEntry.id)
        )
        return list(self._session.scalars(query))
