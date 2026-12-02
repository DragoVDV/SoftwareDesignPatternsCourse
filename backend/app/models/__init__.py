"""ORM models (one class = one table). Importing this package registers all tables."""

from app.models.notification import Notification, Reminder
from app.models.program import ProgramDay, TrainingProgram
from app.models.social import Achievement, Challenge, ChallengeParticipation, UserAchievement
from app.models.user import User, UserProfile, WeightEntry
from app.models.workout import Exercise, Workout, WorkoutItem
from app.models.workout_log import WorkoutLog

__all__ = [
    "Achievement",
    "Challenge",
    "ChallengeParticipation",
    "Exercise",
    "Notification",
    "ProgramDay",
    "Reminder",
    "TrainingProgram",
    "User",
    "UserAchievement",
    "UserProfile",
    "WeightEntry",
    "Workout",
    "WorkoutItem",
    "WorkoutLog",
]
