"""Profile and weight history use cases."""

from app.domain.profile import AVERAGE_PROFILE, ProfileData
from app.models import User, UserProfile, WeightEntry
from app.repositories.user_repository import UserRepository, WeightRepository
from app.schemas.user import ProfileIn, WeightEntryIn


def to_profile_data(user: User | None) -> ProfileData:
    """Converts the ORM profile into a domain snapshot; guests get the average profile."""
    if user is None or user.profile is None:
        return AVERAGE_PROFILE
    profile = user.profile
    return ProfileData(
        weight_kg=profile.weight_kg,
        height_cm=profile.height_cm,
        gender=profile.gender,
        birth_date=profile.birth_date,
        goal=profile.goal,
        level=profile.level,
    )


class ProfileService:
    def __init__(self, users: UserRepository, weights: WeightRepository) -> None:
        self._users = users
        self._weights = weights

    def save_profile(self, user: User, data: ProfileIn) -> UserProfile:
        if user.profile is None:
            user.profile = UserProfile(**data.model_dump())
        else:
            for field, value in data.model_dump().items():
                setattr(user.profile, field, value)
        self._users.commit()
        return user.profile

    def record_weight(self, user: User, data: WeightEntryIn) -> WeightEntry:
        entry = WeightEntry(user_id=user.id, date=data.date, weight_kg=data.weight_kg)
        self._weights.add(entry)
        if user.profile is not None:
            user.profile.weight_kg = data.weight_kg
        self._weights.commit()
        return entry

    def weight_history(self, user: User) -> list[WeightEntry]:
        return self._weights.list_for_user(user.id)
