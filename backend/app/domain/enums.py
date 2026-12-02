"""Enumerations shared by the domain, ORM models and API schemas."""

from enum import StrEnum


class Role(StrEnum):
    USER = "USER"
    ADMIN = "ADMIN"


class Gender(StrEnum):
    MALE = "MALE"
    FEMALE = "FEMALE"


class FitnessGoal(StrEnum):
    LOSE_WEIGHT = "LOSE_WEIGHT"
    BUILD_MUSCLE = "BUILD_MUSCLE"
    ENDURANCE = "ENDURANCE"
    FLEXIBILITY = "FLEXIBILITY"


class FitnessLevel(StrEnum):
    BEGINNER = "BEGINNER"
    INTERMEDIATE = "INTERMEDIATE"
    ADVANCED = "ADVANCED"


class WorkoutType(StrEnum):
    CARDIO = "CARDIO"
    STRENGTH = "STRENGTH"
    YOGA = "YOGA"


class WorkoutItemKind(StrEnum):
    EXERCISE = "EXERCISE"
    BLOCK = "BLOCK"


class Metric(StrEnum):
    WORKOUT_COUNT = "WORKOUT_COUNT"
    TOTAL_CALORIES = "TOTAL_CALORIES"
    TOTAL_MINUTES = "TOTAL_MINUTES"
    STREAK_DAYS = "STREAK_DAYS"


class ChannelType(StrEnum):
    EMAIL = "EMAIL"
    PUSH = "PUSH"
    IN_APP = "IN_APP"
