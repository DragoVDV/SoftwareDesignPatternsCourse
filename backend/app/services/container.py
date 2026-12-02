"""Composition root: wires repositories and domain objects into services for one request."""

from datetime import date
from functools import cached_property

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import TokenService
from app.core.time import utc_now
from app.domain.notifications import NotificationService
from app.domain.events import (
    AchievementListener,
    ChallengeListener,
    StatisticsListener,
    WorkoutEventListener,
    WorkoutEventPublisher,
)
from app.domain.workouts import WorkoutAssembler, WorkoutFactoryProvider
from app.repositories.notification_repository import NotificationRepository
from app.repositories.program_repository import ProgramRepository
from app.repositories.reminder_repository import ReminderRepository
from app.repositories.social_repository import AchievementRepository, ChallengeRepository
from app.repositories.user_repository import UserRepository, WeightRepository
from app.repositories.workout_log_repository import WorkoutLogRepository
from app.repositories.workout_repository import ExerciseRepository, WorkoutRepository
from app.services.achievement_service import AchievementService
from app.services.auth_service import AuthService
from app.services.challenge_service import ChallengeService
from app.services.library_admin_service import LibraryAdminService
from app.services.leaderboard_service import LeaderboardService
from app.services.inbox_service import InboxService
from app.services.library_service import LibraryService
from app.services.listener_support import TransactionalListener
from app.services.metrics_service import RepositoryMetricsProvider
from app.services.notification_support import UserNotifier, build_notification_service
from app.services.profile_service import ProfileService
from app.services.social_stores import RepositoryAchievementStore, RepositoryChallengeStore
from app.services.program_service import ProgramService
from app.services.reminder_service import ReminderService
from app.services.report_service import ReportService, RepositoryReportSource
from app.services.stats_service import StatsService
from app.services.user_admin_service import UserAdminService
from app.services.workout_session_facade import WorkoutSessionFacade


def today_utc() -> date:
    return utc_now().date()


class ServiceContainer:
    """Creates each service on first use; all of them share one DB session (DIP)."""

    def __init__(self, session: Session, settings: Settings) -> None:
        self._session = session
        self._settings = settings

    @cached_property
    def users(self) -> UserRepository:
        return UserRepository(self._session)

    @cached_property
    def weights(self) -> WeightRepository:
        return WeightRepository(self._session)

    @cached_property
    def auth(self) -> AuthService:
        return AuthService(self.users, TokenService(self._settings))

    @cached_property
    def profiles(self) -> ProfileService:
        return ProfileService(self.users, self.weights)

    @cached_property
    def user_admin(self) -> UserAdminService:
        return UserAdminService(self.users)

    @cached_property
    def exercises(self) -> ExerciseRepository:
        return ExerciseRepository(self._session)

    @cached_property
    def workouts(self) -> WorkoutRepository:
        return WorkoutRepository(self._session)

    @cached_property
    def assembler(self) -> WorkoutAssembler:
        return WorkoutAssembler(WorkoutFactoryProvider())

    @cached_property
    def library(self) -> LibraryService:
        return LibraryService(self.exercises, self.workouts, self.assembler)

    @cached_property
    def library_admin(self) -> LibraryAdminService:
        return LibraryAdminService(self.exercises, self.workouts, self.assembler)

    @cached_property
    def programs(self) -> ProgramService:
        return ProgramService(ProgramRepository(self._session), self.workouts)

    @cached_property
    def logs(self) -> WorkoutLogRepository:
        return WorkoutLogRepository(self._session)

    @cached_property
    def notifications(self) -> NotificationRepository:
        return NotificationRepository(self._session)

    @cached_property
    def metrics(self) -> RepositoryMetricsProvider:
        return RepositoryMetricsProvider(self.logs, today_utc)

    @cached_property
    def notification_service(self) -> NotificationService:
        return build_notification_service(self._settings, self.notifications)

    @cached_property
    def notifier(self) -> UserNotifier:
        return UserNotifier(self.users, self.notification_service)

    def workout_listeners(self) -> list[WorkoutEventListener]:
        """Observers of WorkoutCompletedEvent; a new reaction is one more line here."""
        return [
            StatisticsListener(self.metrics, self.notifier),
            AchievementListener(
                RepositoryAchievementStore(self.achievement_repo), self.metrics, self.notifier
            ),
            ChallengeListener(
                RepositoryChallengeStore(self.challenge_repo), self.metrics, self.notifier
            ),
        ]

    @cached_property
    def publisher(self) -> WorkoutEventPublisher:
        publisher = WorkoutEventPublisher()
        for listener in self.workout_listeners():
            publisher.subscribe(TransactionalListener(listener, self._session.rollback))
        return publisher

    @cached_property
    def sessions(self) -> WorkoutSessionFacade:
        return WorkoutSessionFacade(self.library, self.logs, self.publisher, utc_now)

    @cached_property
    def stats(self) -> StatsService:
        return StatsService(self.metrics, self.logs, self.weights, today_utc)

    @cached_property
    def achievement_repo(self) -> AchievementRepository:
        return AchievementRepository(self._session)

    @cached_property
    def challenge_repo(self) -> ChallengeRepository:
        return ChallengeRepository(self._session)

    @cached_property
    def achievements(self) -> AchievementService:
        return AchievementService(self.achievement_repo, self.metrics)

    @cached_property
    def challenges(self) -> ChallengeService:
        return ChallengeService(self.challenge_repo, today_utc)

    @cached_property
    def leaderboard(self) -> LeaderboardService:
        return LeaderboardService(self.logs, today_utc)

    @cached_property
    def reminders(self) -> ReminderService:
        return ReminderService(ReminderRepository(self._session), self.notification_service)

    @cached_property
    def inbox(self) -> InboxService:
        return InboxService(self.notifications)

    @cached_property
    def reports(self) -> ReportService:
        return ReportService(RepositoryReportSource(self.logs, self.weights))
