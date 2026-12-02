"""Workout session and statistics schemas."""

from datetime import date, datetime

from pydantic import BaseModel, Field

from app.domain.enums import WorkoutType

MAX_SESSION_MINUTES = 600


class SessionIn(BaseModel):
    workout_id: int
    duration_min: float | None = Field(
        None, gt=0, le=MAX_SESSION_MINUTES, description="Actual duration; planned if omitted"
    )
    completed_at: datetime | None = Field(None, description="Defaults to now (UTC)")


class SessionOut(BaseModel):
    id: int
    workout_id: int
    workout_name: str
    workout_type: WorkoutType
    completed_at: datetime
    duration_min: float
    calories_burned: float
    exercises_count: int


class StatsOut(BaseModel):
    period_from: date
    period_to: date
    workouts: int
    minutes: float
    calories: float
    exercises: int
    weight_change_kg: float | None
    streak_days: int
