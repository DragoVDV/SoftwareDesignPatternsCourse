"""Achievement catalog: the user's view with progress, and admin CRUD."""

from app.domain.events import MetricsProvider
from app.domain.errors import ConflictError, NotFoundError
from app.domain.stats import metric_value
from app.models import Achievement, User
from app.repositories.social_repository import AchievementRepository
from app.schemas.social import AchievementIn, MyAchievementOut


class AchievementService:
    def __init__(self, achievements: AchievementRepository, metrics: MetricsProvider) -> None:
        self._achievements = achievements
        self._metrics = metrics

    def list_for_user(self, user: User) -> list[MyAchievementOut]:
        earned = self._achievements.earned_by_user(user.id)
        totals = self._metrics.totals(user.id)
        result = []
        for achievement in self._achievements.find_all():
            award = earned.get(achievement.id)
            result.append(
                MyAchievementOut(
                    id=achievement.id,
                    code=achievement.code,
                    title=achievement.title,
                    description=achievement.description,
                    metric=achievement.metric,
                    threshold=achievement.threshold,
                    earned=award is not None,
                    earned_at=award.earned_at if award else None,
                    progress=min(metric_value(totals, achievement.metric), achievement.threshold),
                )
            )
        return result

    def create(self, data: AchievementIn) -> Achievement:
        self._ensure_code_free(data.code)
        achievement = Achievement(**data.model_dump())
        self._achievements.add(achievement)
        self._achievements.commit()
        return achievement

    def update(self, achievement_id: int, data: AchievementIn) -> Achievement:
        achievement = self._get(achievement_id)
        self._ensure_code_free(data.code, achievement_id)
        for field, value in data.model_dump().items():
            setattr(achievement, field, value)
        self._achievements.commit()
        return achievement

    def delete(self, achievement_id: int) -> None:
        self._achievements.delete(self._get(achievement_id))
        self._achievements.commit()

    def _get(self, achievement_id: int) -> Achievement:
        achievement = self._achievements.get(achievement_id)
        if achievement is None:
            raise NotFoundError("Achievement", achievement_id)
        return achievement

    def _ensure_code_free(self, code: str, own_id: int | None = None) -> None:
        existing = self._achievements.get_by_code(code)
        if existing is not None and existing.id != own_id:
            raise ConflictError(f"Achievement code '{code}' already exists")
