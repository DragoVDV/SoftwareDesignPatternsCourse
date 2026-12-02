"""Exercise catalog and workouts stored as a tree of items (source for the Composite)."""

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.domain.enums import FitnessLevel, WorkoutItemKind, WorkoutType
from app.models.types import enum_type


class Exercise(Base):
    __tablename__ = "exercises"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    muscle_group: Mapped[str] = mapped_column(String(50))
    workout_type: Mapped[WorkoutType] = mapped_column(enum_type(WorkoutType))
    met_value: Mapped[float] = mapped_column(Float)
    description: Mapped[str] = mapped_column(Text, default="")


class Workout(Base):
    __tablename__ = "workouts"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text, default="")
    type: Mapped[WorkoutType] = mapped_column(enum_type(WorkoutType), index=True)
    difficulty: Mapped[FitnessLevel] = mapped_column(enum_type(FitnessLevel))
    is_public: Mapped[bool] = mapped_column(Boolean, default=True)
    created_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    items: Mapped[list["WorkoutItem"]] = relationship(
        back_populates="workout",
        cascade="all, delete-orphan",
        order_by="WorkoutItem.position",
    )


class WorkoutItem(Base):
    """One node of a workout tree: an exercise (leaf) or a block (has children)."""

    __tablename__ = "workout_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    workout_id: Mapped[int] = mapped_column(
        ForeignKey("workouts.id", ondelete="CASCADE"), index=True
    )
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("workout_items.id", ondelete="CASCADE"), nullable=True
    )
    position: Mapped[int] = mapped_column(Integer, default=0)
    kind: Mapped[WorkoutItemKind] = mapped_column(enum_type(WorkoutItemKind))
    exercise_id: Mapped[int | None] = mapped_column(
        ForeignKey("exercises.id", ondelete="RESTRICT"), nullable=True
    )
    sets: Mapped[int | None] = mapped_column(Integer, nullable=True)
    reps: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duration_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    rounds: Mapped[int | None] = mapped_column(Integer, nullable=True)

    workout: Mapped[Workout] = relationship(back_populates="items")
    exercise: Mapped[Exercise | None] = relationship()
    parent: Mapped["WorkoutItem | None"] = relationship(remote_side="WorkoutItem.id")
