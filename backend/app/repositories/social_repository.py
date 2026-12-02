"""Queries for achievements and challenges."""

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.models import Achievement, Challenge, ChallengeParticipation, UserAchievement
from app.repositories.base import Repository


class AchievementRepository(Repository):
    def find_all(self) -> list[Achievement]:
        query = select(Achievement).order_by(Achievement.metric, Achievement.threshold)
        return list(self._session.scalars(query))

    def get(self, achievement_id: int) -> Achievement | None:
        return self._session.get(Achievement, achievement_id)

    def get_by_code(self, code: str) -> Achievement | None:
        return self._session.scalar(select(Achievement).where(Achievement.code == code))

    def earned_by_user(self, user_id: int) -> dict[int, UserAchievement]:
        query = select(UserAchievement).where(UserAchievement.user_id == user_id)
        return {item.achievement_id: item for item in self._session.scalars(query)}

    def not_earned(self, user_id: int) -> list[Achievement]:
        earned = select(UserAchievement.achievement_id).where(UserAchievement.user_id == user_id)
        query = select(Achievement).where(Achievement.id.not_in(earned))
        return list(self._session.scalars(query))


class ChallengeRepository(Repository):
    def find_all(self) -> list[Challenge]:
        query = select(Challenge).order_by(Challenge.start_date.desc(), Challenge.id)
        return list(self._session.scalars(query))

    def find_active(self, day: date) -> list[Challenge]:
        query = (
            select(Challenge)
            .where(Challenge.start_date <= day, Challenge.end_date >= day)
            .order_by(Challenge.end_date, Challenge.id)
        )
        return list(self._session.scalars(query))

    def get(self, challenge_id: int) -> Challenge | None:
        return self._session.get(Challenge, challenge_id)

    def get_participation(self, participation_id: int) -> ChallengeParticipation | None:
        return self._session.get(ChallengeParticipation, participation_id)

    def participation(self, user_id: int, challenge_id: int) -> ChallengeParticipation | None:
        query = select(ChallengeParticipation).where(
            ChallengeParticipation.user_id == user_id,
            ChallengeParticipation.challenge_id == challenge_id,
        )
        return self._session.scalar(query)

    def participations_by_challenge(self, user_id: int) -> dict[int, ChallengeParticipation]:
        query = select(ChallengeParticipation).where(ChallengeParticipation.user_id == user_id)
        return {item.challenge_id: item for item in self._session.scalars(query)}

    def participants_count(self, challenge_id: int) -> int:
        query = select(func.count(ChallengeParticipation.id)).where(
            ChallengeParticipation.challenge_id == challenge_id
        )
        return self._session.scalar(query) or 0

    def open_participations(self, user_id: int, day: date) -> list[ChallengeParticipation]:
        query = (
            select(ChallengeParticipation)
            .join(ChallengeParticipation.challenge)
            .where(
                ChallengeParticipation.user_id == user_id,
                ChallengeParticipation.completed.is_(False),
                Challenge.start_date <= day,
                Challenge.end_date >= day,
            )
            .options(selectinload(ChallengeParticipation.challenge))
        )
        return list(self._session.scalars(query))
