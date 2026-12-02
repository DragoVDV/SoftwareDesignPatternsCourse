"""Current user, profile and weight history."""

from fastapi import APIRouter, status

from app.api.deps import CurrentUser, Services
from app.schemas.user import MeOut, ProfileIn, ProfileOut, WeightEntryIn, WeightEntryOut

router = APIRouter(prefix="/me", tags=["profile"])


@router.get("", summary="Current user with profile")
def get_me(user: CurrentUser) -> MeOut:
    return MeOut.model_validate(user)


@router.put("/profile", summary="Create or update my profile")
def put_profile(data: ProfileIn, user: CurrentUser, services: Services) -> ProfileOut:
    return ProfileOut.model_validate(services.profiles.save_profile(user, data))


@router.get("/weight", summary="My weight history")
def get_weight(user: CurrentUser, services: Services) -> list[WeightEntryOut]:
    entries = services.profiles.weight_history(user)
    return [WeightEntryOut.model_validate(entry) for entry in entries]


@router.post(
    "/weight",
    status_code=status.HTTP_201_CREATED,
    summary="Record my current weight (also updates the profile)",
)
def post_weight(data: WeightEntryIn, user: CurrentUser, services: Services) -> WeightEntryOut:
    return WeightEntryOut.model_validate(services.profiles.record_weight(user, data))
