"""Training program schemas."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.enums import FitnessGoal, FitnessLevel, WorkoutType
from app.schemas.common import OrmModel


class ProgramDayIn(BaseModel):
    week_number: int
    day_of_week: int = Field(description="0 = Monday ... 6 = Sunday")
    workout_id: int


class ProgramIn(BaseModel):
    """Week and day ranges are checked by TrainingProgramBuilder.build()."""

    name: str = Field(max_length=100)
    goal: FitnessGoal
    weeks: int
    days: list[ProgramDayIn]


class ProgramWorkoutOut(OrmModel):
    id: int
    name: str
    type: WorkoutType
    difficulty: FitnessLevel


class ProgramDayOut(OrmModel):
    week_number: int
    day_of_week: int
    workout: ProgramWorkoutOut


class ProgramSummaryOut(OrmModel):
    id: int
    name: str
    goal: FitnessGoal
    weeks: int
    created_at: datetime


class ProgramOut(ProgramSummaryOut):
    days: list[ProgramDayOut]
