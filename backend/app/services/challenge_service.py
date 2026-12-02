"""Challenges: listing with my progress, joining, and admin CRUD."""

from collections.abc import Callable
from datetime import date

from app.domain.errors import AlreadyJoinedError, ChallengeClosedError, NotFoundError
from app.models import Challenge, ChallengeParticipation, User
from app.repositories.social_repository import ChallengeRepository
from app.schemas.social import ChallengeIn, MyChallengeOut


class ChallengeService:
    def __init__(self, challenges: ChallengeRepository, today: Callable[[], date]) -> None:
        self._challenges = challenges
        self._today = today

    def list_active(self, user: User) -> list[MyChallengeOut]:
        mine = self._challenges.participations_by_challenge(user.id)
        active = self._challenges.find_active(self._today())
        return [self._present(challenge, mine.get(challenge.id)) for challenge in active]

    def get(self, user: User, challenge_id: int) -> MyChallengeOut:
        challenge = self._get(challenge_id)
        return self._present(challenge, self._challenges.participation(user.id, challenge_id))

    def join(self, user: User, challenge_id: int) -> MyChallengeOut:
        challenge = self._get(challenge_id)
        if not self._is_active(challenge):
            raise ChallengeClosedError(challenge_id)
        if self._challenges.participation(user.id, challenge_id) is not None:
            raise AlreadyJoinedError(challenge_id)
        participation = ChallengeParticipation(user_id=user.id, challenge_id=challenge_id)
        self._challenges.add(participation)
        self._challenges.commit()
        return self._present(challenge, participation)

    def list_all(self) -> list[Challenge]:
        return self._challenges.find_all()

    def create(self, data: ChallengeIn) -> Challenge:
        challenge = Challenge(**data.model_dump())
        self._challenges.add(challenge)
        self._challenges.commit()
        return challenge

    def update(self, challenge_id: int, data: ChallengeIn) -> Challenge:
        challenge = self._get(challenge_id)
        for field, value in data.model_dump().items():
            setattr(challenge, field, value)
        self._challenges.commit()
        return challenge

    def delete(self, challenge_id: int) -> None:
        self._challenges.delete(self._get(challenge_id))
        self._challenges.commit()

    def _get(self, challenge_id: int) -> Challenge:
        challenge = self._challenges.get(challenge_id)
        if challenge is None:
            raise NotFoundError("Challenge", challenge_id)
        return challenge

    def _is_active(self, challenge: Challenge) -> bool:
        return challenge.start_date <= self._today() <= challenge.end_date

    def _present(
        self, challenge: Challenge, participation: ChallengeParticipation | None
    ) -> MyChallengeOut:
        return MyChallengeOut(
            id=challenge.id,
            title=challenge.title,
            description=challenge.description,
            metric=challenge.metric,
            target_value=challenge.target_value,
            start_date=challenge.start_date,
            end_date=challenge.end_date,
            is_active=self._is_active(challenge),
            participants=self._challenges.participants_count(challenge.id),
            joined=participation is not None,
            progress=participation.progress if participation else 0.0,
            completed=participation.completed if participation else False,
        )
