"""Repository-backed implementations of the stores used by the social listeners."""

from datetime import date

from app.domain.events import AchievementInfo, ChallengeProgress
from app.models import UserAchievement
from app.repositories.social_repository import AchievementRepository, ChallengeRepository


class RepositoryAchievementStore:
    """Implements domain.events.AchievementStore."""

    def __init__(self, achievements: AchievementRepository) -> None:
        self._achievements = achievements

    def not_earned(self, user_id: int) -> list[AchievementInfo]:
        return [
            AchievementInfo(item.id, item.code, item.title, item.metric, item.threshold)
            for item in self._achievements.not_earned(user_id)
        ]

    def award(self, user_id: int, achievement_id: int) -> None:
        self._achievements.add(UserAchievement(user_id=user_id, achievement_id=achievement_id))
        self._achievements.commit()


class RepositoryChallengeStore:
    """Implements domain.events.ChallengeStore."""

    def __init__(self, challenges: ChallengeRepository) -> None:
        self._challenges = challenges

    def open_participations(self, user_id: int, day: date) -> list[ChallengeProgress]:
        return [
            ChallengeProgress(
                participation_id=item.id,
                title=item.challenge.title,
                metric=item.challenge.metric,
                target_value=item.challenge.target_value,
                start_date=item.challenge.start_date,
                end_date=item.challenge.end_date,
                progress=item.progress,
            )
            for item in self._challenges.open_participations(user_id, day)
        ]

    def save_progress(self, participation_id: int, progress: float, completed: bool) -> None:
        participation = self._challenges.get_participation(participation_id)
        if participation is None:
            return
        participation.progress = progress
        participation.completed = completed
        self._challenges.commit()
