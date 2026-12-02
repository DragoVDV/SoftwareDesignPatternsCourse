"""Achievements, leaderboard and challenges."""

from fastapi import APIRouter, status

from app.api.deps import CurrentUser, Services
from app.schemas.common import ErrorResponse
from app.schemas.social import (
    LeaderboardOut,
    MyAchievementOut,
    MyChallengeOut,
    RankingKey,
    RankingPeriod,
)

router = APIRouter(tags=["social"])


@router.get("/achievements", summary="All achievements with my progress and earned ones")
def list_achievements(user: CurrentUser, services: Services) -> list[MyAchievementOut]:
    return services.achievements.list_for_user(user)


@router.get(
    "/leaderboard",
    summary="Top 20 + my position, scored by the chosen RankingStrategy",
)
def leaderboard(
    user: CurrentUser,
    services: Services,
    by: RankingKey = "calories",
    period: RankingPeriod = "week",
) -> LeaderboardOut:
    return services.leaderboard.leaderboard(user, by, period)


@router.get("/challenges", summary="Active challenges with my progress")
def list_challenges(user: CurrentUser, services: Services) -> list[MyChallengeOut]:
    return services.challenges.list_active(user)


@router.get(
    "/challenges/{challenge_id}",
    summary="Challenge and my progress",
    responses={404: {"model": ErrorResponse}},
)
def get_challenge(challenge_id: int, user: CurrentUser, services: Services) -> MyChallengeOut:
    return services.challenges.get(user, challenge_id)


@router.post(
    "/challenges/{challenge_id}/join",
    status_code=status.HTTP_201_CREATED,
    summary="Join an active challenge",
    responses={
        400: {"model": ErrorResponse, "description": "Challenge is not active"},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse, "description": "Already joined"},
    },
)
def join_challenge(challenge_id: int, user: CurrentUser, services: Services) -> MyChallengeOut:
    return services.challenges.join(user, challenge_id)
