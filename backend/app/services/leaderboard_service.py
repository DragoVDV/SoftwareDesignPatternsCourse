"""Leaderboard: computed on request from workout logs with a RankingStrategy."""

from collections.abc import Callable
from datetime import date, datetime, time, timedelta

from app.domain.ranking import RANKING_STRATEGIES, RankEntry, UserActivity, build_leaderboard
from app.domain.stats import calculate_streak
from app.models import User
from app.repositories.workout_log_repository import WorkoutLogRepository
from app.schemas.social import LeaderboardOut, RankEntryOut, RankingKey, RankingPeriod

PERIOD_DAYS: dict[RankingPeriod, int | None] = {"week": 7, "month": 30, "all": None}


def _present(entry: RankEntry | None) -> RankEntryOut | None:
    if entry is None:
        return None
    return RankEntryOut(
        rank=entry.rank, user_id=entry.user_id, display_name=entry.display_name, score=entry.score
    )


class LeaderboardService:
    def __init__(self, logs: WorkoutLogRepository, today: Callable[[], date]) -> None:
        self._logs = logs
        self._today = today

    def leaderboard(self, user: User, by: RankingKey, period: RankingPeriod) -> LeaderboardOut:
        today = self._today()
        days = PERIOD_DAYS[period]
        start = datetime.combine(today - timedelta(days=days - 1), time.min) if days else None
        end = datetime.combine(today + timedelta(days=1), time.min)
        board = build_leaderboard(
            self._activities(start, end, today), RANKING_STRATEGIES[by], user.id
        )
        entries = [entry for entry in map(_present, board.entries) if entry is not None]
        return LeaderboardOut(by=by, period=period, entries=entries, me=_present(board.me))

    def _activities(self, start: datetime | None, end: datetime, today: date) -> list[UserActivity]:
        days_by_user = self._logs.days_by_user(start, end)
        return [
            UserActivity(
                user_id=user_id,
                display_name=name,
                workouts=workouts,
                calories=calories,
                streak_days=calculate_streak(days_by_user.get(user_id, set()), today),
            )
            for user_id, name, workouts, calories in self._logs.activity_by_user(start, end)
        ]
