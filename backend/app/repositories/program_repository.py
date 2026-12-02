"""Queries for training programs."""

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import ProgramDay, TrainingProgram
from app.repositories.base import Repository


class ProgramRepository(Repository):
    _with_days = selectinload(TrainingProgram.days).selectinload(ProgramDay.workout)

    def list_for_owner(self, owner_id: int) -> list[TrainingProgram]:
        query = (
            select(TrainingProgram)
            .where(TrainingProgram.owner_id == owner_id)
            .options(self._with_days)
            .order_by(TrainingProgram.created_at.desc(), TrainingProgram.id.desc())
        )
        return list(self._session.scalars(query))

    def get_for_owner(self, program_id: int, owner_id: int) -> TrainingProgram | None:
        query = (
            select(TrainingProgram)
            .where(TrainingProgram.id == program_id, TrainingProgram.owner_id == owner_id)
            .options(self._with_days)
        )
        return self._session.scalar(query)
