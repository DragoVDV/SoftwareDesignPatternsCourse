"""Initial achievements and challenges."""

from datetime import date, timedelta

from app.domain.enums import Metric
from app.schemas.social import AchievementIn, ChallengeIn

ACHIEVEMENTS: list[AchievementIn] = [
    AchievementIn(
        code="first_workout",
        title="Перше тренування",
        description="Завершіть своє перше тренування",
        metric=Metric.WORKOUT_COUNT,
        threshold=1,
    ),
    AchievementIn(
        code="ten_workouts",
        title="10 тренувань",
        description="Завершіть 10 тренувань",
        metric=Metric.WORKOUT_COUNT,
        threshold=10,
    ),
    AchievementIn(
        code="kcal_5000",
        title="5000 ккал",
        description="Спаліть 5000 ккал загалом",
        metric=Metric.TOTAL_CALORIES,
        threshold=5000,
    ),
    AchievementIn(
        code="ten_hours",
        title="10 годин руху",
        description="Тренуйтеся загалом 600 хвилин",
        metric=Metric.TOTAL_MINUTES,
        threshold=600,
    ),
    AchievementIn(
        code="streak_7",
        title="Тиждень без перерви",
        description="Тренуйтеся 7 днів поспіль",
        metric=Metric.STREAK_DAYS,
        threshold=7,
    ),
]


def challenges(today: date) -> list[ChallengeIn]:
    month_start = today.replace(day=1)
    return [
        ChallengeIn(
            title="Місячний марафон",
            description="Завершіть 12 тренувань до кінця періоду",
            metric=Metric.WORKOUT_COUNT,
            target_value=12,
            start_date=month_start,
            end_date=month_start + timedelta(days=40),
        ),
        ChallengeIn(
            title="Спали 3000 ккал",
            description="Спаліть 3000 ккал за 30 днів",
            metric=Metric.TOTAL_CALORIES,
            target_value=3000,
            start_date=today - timedelta(days=3),
            end_date=today + timedelta(days=27),
        ),
        ChallengeIn(
            title="5 днів поспіль",
            description="Тренуйтеся п'ять днів підряд",
            metric=Metric.STREAK_DAYS,
            target_value=5,
            start_date=today,
            end_date=today + timedelta(days=14),
        ),
    ]
