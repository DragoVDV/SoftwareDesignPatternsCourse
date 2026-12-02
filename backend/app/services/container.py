"""Composition root: wires repositories and domain objects into services for one request."""

from functools import cached_property

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import TokenService
from app.domain.workouts import WorkoutAssembler, WorkoutFactoryProvider
from app.repositories.program_repository import ProgramRepository
from app.repositories.user_repository import UserRepository, WeightRepository
from app.repositories.workout_repository import ExerciseRepository, WorkoutRepository
from app.services.auth_service import AuthService
from app.services.library_admin_service import LibraryAdminService
from app.services.library_service import LibraryService
from app.services.profile_service import ProfileService
from app.services.program_service import ProgramService
from app.services.user_admin_service import UserAdminService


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
