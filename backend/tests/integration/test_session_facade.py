from datetime import datetime, timedelta

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.time import utc_now
from app.domain.errors import NotFoundError, ValidationError
from app.domain.events import WorkoutCompletedEvent
from app.models import Notification, User, WorkoutLog
from app.services.container import ServiceContainer
from app.services.listener_support import TransactionalListener
from app.services.workout_session_facade import scaled_calories
from scripts.seed import seed


class RecordingListener:
    def __init__(self) -> None:
        self.events: list[WorkoutCompletedEvent] = []

    def on_workout_completed(self, event: WorkoutCompletedEvent) -> None:
        self.events.append(event)


class BrokenDbListener:
    """Writes something, then fails before committing."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def on_workout_completed(self, event: WorkoutCompletedEvent) -> None:
        self._session.add(Notification(user_id=event.user_id, message="half-done"))
        self._session.flush()
        raise RuntimeError("listener crashed")


@pytest.fixture
def services(db_session: Session) -> ServiceContainer:
    settings = Settings(admin_email="seed@example.com")
    seed(db_session, settings)
    return ServiceContainer(db_session, settings)


@pytest.fixture
def athlete(db_session: Session) -> User:
    user = User(email="athlete@example.com", password_hash="x", display_name="Athlete")
    db_session.add(user)
    db_session.commit()
    return user


def first_workout_id(services: ServiceContainer) -> int:
    return services.workouts.find()[0].id


def test_complete_workout_saves_log_and_notifies_listeners(
    services: ServiceContainer, athlete: User
) -> None:
    listener = RecordingListener()
    services.publisher.subscribe(listener)

    log = services.sessions.complete_workout(athlete, first_workout_id(services))

    assert log.id is not None and log.calories_burned > 0
    assert [event.log_id for event in listener.events] == [log.id]
    assert listener.events[0].exercises_count == log.exercises_count


def test_listener_error_does_not_roll_back_log_or_stop_others(
    services: ServiceContainer, athlete: User, db_session: Session
) -> None:
    after = RecordingListener()
    services.publisher.subscribe(services_wrapped(services, BrokenDbListener(db_session)))
    services.publisher.subscribe(after)

    log = services.sessions.complete_workout(athlete, first_workout_id(services))

    assert db_session.get(WorkoutLog, log.id) is not None
    assert len(after.events) == 1
    messages = db_session.scalars(select(Notification.message)).all()
    assert "half-done" not in messages


def services_wrapped(
    services: ServiceContainer, listener: BrokenDbListener
) -> TransactionalListener:
    return TransactionalListener(listener, services.users.rollback)


def test_actual_duration_scales_calories(services: ServiceContainer, athlete: User) -> None:
    workout_id = first_workout_id(services)
    full = services.sessions.complete_workout(athlete, workout_id)

    half = services.sessions.complete_workout(athlete, workout_id, full.duration_min / 2)

    assert half.calories_burned == pytest.approx(full.calories_burned / 2, abs=0.1)


def test_future_completion_time_is_rejected(services: ServiceContainer, athlete: User) -> None:
    tomorrow = utc_now() + timedelta(days=1)

    with pytest.raises(ValidationError):
        services.sessions.complete_workout(athlete, first_workout_id(services), None, tomorrow)


def test_aware_completion_time_is_stored_as_utc(services: ServiceContainer, athlete: User) -> None:
    aware = datetime.fromisoformat("2026-01-10T12:00:00+02:00")

    log = services.sessions.complete_workout(athlete, first_workout_id(services), None, aware)

    assert log.completed_at == datetime(2026, 1, 10, 10, 0)


def test_unknown_workout_raises_not_found(services: ServiceContainer, athlete: User) -> None:
    with pytest.raises(NotFoundError):
        services.sessions.complete_workout(athlete, 999)


def test_scaled_calories_keeps_value_when_plan_is_empty() -> None:
    assert scaled_calories(100, 0, 30) == 100
