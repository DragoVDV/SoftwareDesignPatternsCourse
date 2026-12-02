"""Completed workouts: the source for statistics, leaderboards and reports."""

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.time import utc_now
from app.models.workout import Workout


class WorkoutLog(Base):
    __tablename__ = "workout_logs"
    __table_args__ = (
        Index("ix_workout_logs_user_completed", "user_id", "completed_at"),
        Index("ix_workout_logs_workout", "workout_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    # RESTRICT: a workout with history cannot be deleted, otherwise statistics would change.
    workout_id: Mapped[int] = mapped_column(ForeignKey("workouts.id", ondelete="RESTRICT"))
    completed_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    duration_min: Mapped[float] = mapped_column(Float)
    calories_burned: Mapped[float] = mapped_column(Float)
    exercises_count: Mapped[int] = mapped_column(Integer, default=0)

    workout: Mapped[Workout] = relationship()
