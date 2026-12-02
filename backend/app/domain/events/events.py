"""Events published after something happens in the domain."""

from dataclasses import dataclass
from datetime import datetime

from app.domain.enums import WorkoutType


@dataclass(frozen=True)
class WorkoutCompletedEvent:
    """Published by WorkoutSessionFacade after a WorkoutLog has been saved."""

    user_id: int
    log_id: int
    workout_id: int
    workout_name: str
    workout_type: WorkoutType
    completed_at: datetime
    duration_min: float
    calories: float
    exercises_count: int
