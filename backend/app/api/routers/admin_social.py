"""Admin CRUD for achievements and challenges."""

from typing import Any

from fastapi import APIRouter, Response, status

from app.api.deps import AdminUser, Services
from app.schemas.common import ErrorResponse
from app.schemas.social import AchievementIn, AchievementOut, ChallengeIn, ChallengeOut

router = APIRouter(prefix="/admin", tags=["admin"])

NOT_FOUND: dict[int | str, dict[str, Any]] = {404: {"model": ErrorResponse}}
CONFLICT: dict[int | str, dict[str, Any]] = {409: {"model": ErrorResponse}}
NO_CONTENT = status.HTTP_204_NO_CONTENT


@router.post("/achievements", status_code=201, summary="Create achievement", responses=CONFLICT)
def create_achievement(
    data: AchievementIn, _admin: AdminUser, services: Services
) -> AchievementOut:
    return AchievementOut.model_validate(services.achievements.create(data))


@router.put(
    "/achievements/{achievement_id}",
    summary="Update achievement",
    responses={**NOT_FOUND, **CONFLICT},
)
def update_achievement(
    achievement_id: int, data: AchievementIn, _admin: AdminUser, services: Services
) -> AchievementOut:
    return AchievementOut.model_validate(services.achievements.update(achievement_id, data))


@router.delete(
    "/achievements/{achievement_id}",
    status_code=NO_CONTENT,
    summary="Delete achievement",
    responses=NOT_FOUND,
)
def delete_achievement(achievement_id: int, _admin: AdminUser, services: Services) -> Response:
    services.achievements.delete(achievement_id)
    return Response(status_code=NO_CONTENT)


@router.get("/challenges", summary="All challenges, including past and future ones")
def list_all_challenges(_admin: AdminUser, services: Services) -> list[ChallengeOut]:
    return [ChallengeOut.model_validate(item) for item in services.challenges.list_all()]


@router.post("/challenges", status_code=201, summary="Create challenge")
def create_challenge(data: ChallengeIn, _admin: AdminUser, services: Services) -> ChallengeOut:
    return ChallengeOut.model_validate(services.challenges.create(data))


@router.put("/challenges/{challenge_id}", summary="Update challenge", responses=NOT_FOUND)
def update_challenge(
    challenge_id: int, data: ChallengeIn, _admin: AdminUser, services: Services
) -> ChallengeOut:
    return ChallengeOut.model_validate(services.challenges.update(challenge_id, data))


@router.delete(
    "/challenges/{challenge_id}",
    status_code=NO_CONTENT,
    summary="Delete challenge",
    responses=NOT_FOUND,
)
def delete_challenge(challenge_id: int, _admin: AdminUser, services: Services) -> Response:
    services.challenges.delete(challenge_id)
    return Response(status_code=NO_CONTENT)
