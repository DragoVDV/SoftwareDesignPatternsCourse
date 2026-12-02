"""Builds a leaderboard from activities using any RankingStrategy (the Strategy's Context)."""

from collections.abc import Iterable
from dataclasses import dataclass

from app.domain.ranking.strategies import RankingStrategy, UserActivity

LEADERBOARD_SIZE = 20


@dataclass(frozen=True)
class RankEntry:
    rank: int
    user_id: int
    display_name: str
    score: float


@dataclass(frozen=True)
class Leaderboard:
    entries: list[RankEntry]
    me: RankEntry | None


def build_leaderboard(
    activities: Iterable[UserActivity],
    strategy: RankingStrategy,
    current_user_id: int,
    size: int = LEADERBOARD_SIZE,
) -> Leaderboard:
    """Users with equal scores share a rank (1, 1, 3); users with a zero score are skipped."""
    scored = [(strategy.score(activity), activity) for activity in activities]
    scored = [(score, activity) for score, activity in scored if score > 0]
    scored.sort(key=lambda pair: (-pair[0], pair[1].display_name, pair[1].user_id))
    ranked: list[RankEntry] = []
    for position, (score, activity) in enumerate(scored, start=1):
        is_tie = bool(ranked) and ranked[-1].score == score
        rank = ranked[-1].rank if is_tie else position
        ranked.append(RankEntry(rank, activity.user_id, activity.display_name, score))
    me = next((entry for entry in ranked if entry.user_id == current_user_id), None)
    return Leaderboard(entries=ranked[:size], me=me)
