"""Strategy (GoF): interchangeable leaderboard scoring rules.

A new kind of leaderboard is a new class registered in RANKING_STRATEGIES (Open/Closed).
"""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class UserActivity:
    """What a user did during the leaderboard period."""

    user_id: int
    display_name: str
    workouts: int
    calories: float
    streak_days: int


class RankingStrategy(Protocol):
    """Strategy: interface."""

    def score(self, activity: UserActivity) -> float: ...


class CaloriesRanking:
    """Strategy: concrete. Total calories burned."""

    def score(self, activity: UserActivity) -> float:
        return round(activity.calories, 1)


class WorkoutCountRanking:
    """Strategy: concrete. Number of completed workouts."""

    def score(self, activity: UserActivity) -> float:
        return float(activity.workouts)


class StreakRanking:
    """Strategy: concrete. Current streak of consecutive training days."""

    def score(self, activity: UserActivity) -> float:
        return float(activity.streak_days)


RANKING_STRATEGIES: dict[str, RankingStrategy] = {
    "calories": CaloriesRanking(),
    "workouts": WorkoutCountRanking(),
    "streak": StreakRanking(),
}
