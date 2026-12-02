"""Composition root: wires repositories and domain objects into services for one request."""

from datetime import date
from functools import cached_property

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import TokenService
from app.core.time import utc_now
from app.domain.events import StatisticsListener, WorkoutEventListener, WorkoutEventPublisher
from app.domain.workouts import WorkoutAssembler, WorkoutFactoryProvider
from app.repositories.notification_repository import NotificationRepository
from app.repositories.program_repository import ProgramRepository
from app.repositories.user_repository import UserRepository, WeightRepository
from app.repositories.workout_log_repository import WorkoutLogRepository
from app.repositories.workout_repository import ExerciseRepository, WorkoutRepository
from app.services.auth_service import AuthService
from app.services.library_admin_service import LibraryAdminService
from app.services.library_service import LibraryService
from app.services.listener_support import InAppNotifier, TransactionalListener
from app.services.metrics_service import RepositoryMetricsProvider
from app.services.profile_service import ProfileService
from app.services.program_service import ProgramService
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
    def notifier(self) -> InAppNotifier:
        return InAppNotifier(self.notifications)

    def workout_listeners(self) -> list[WorkoutEventListener]:
        """Observers of WorkoutCompletedEvent; a new reaction is one more line here."""
        return [StatisticsListener(self.metrics, self.notifier)]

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
