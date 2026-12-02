from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.core.time import utc_now
from app.models import Notification
from app.scheduler import ReminderScheduler, send_due_reminders
from app.services.container import ServiceContainer
from tests.integration.helpers import ApiUser, create_user

MONDAY_8AM = datetime(2026, 11, 30, 8, 0, 30)


def create_reminder(client: TestClient, user: ApiUser, **fields: object) -> dict:
    body = {"day_of_week": 0, "time": "08:00", "channel": "IN_APP", **fields}
    response = client.post("/api/reminders", json=body, headers=user.headers)
    assert response.status_code == 201, response.text
    result: dict = response.json()
    return result


def test_reminder_crud(client: TestClient, user: ApiUser) -> None:
    reminder = create_reminder(client, user)

    updated = client.put(
        f"/api/reminders/{reminder['id']}",
        json={"day_of_week": 2, "time": "19:30", "channel": "EMAIL", "active": False},
        headers=user.headers,
    )
    listed = client.get("/api/reminders", headers=user.headers).json()
    deleted = client.delete(f"/api/reminders/{reminder['id']}", headers=user.headers)

    assert updated.json()["time"] == "19:30:00" and updated.json()["active"] is False
    assert [item["id"] for item in listed] == [reminder["id"]]
    assert deleted.status_code == 204
    assert client.get("/api/reminders", headers=user.headers).json() == []


def test_other_users_reminder_returns_404(client: TestClient, user: ApiUser) -> None:
    reminder = create_reminder(client, user)
    stranger = create_user(client, "stranger@example.com")

    update = client.put(
        f"/api/reminders/{reminder['id']}",
        json={"day_of_week": 1, "time": "07:00"},
        headers=stranger.headers,
    )
    delete = client.delete(f"/api/reminders/{reminder['id']}", headers=stranger.headers)

    assert (update.status_code, delete.status_code) == (404, 404)
    assert client.get("/api/reminders", headers=stranger.headers).json() == []


def test_invalid_day_of_week_returns_422(client: TestClient, user: ApiUser) -> None:
    response = client.post(
        "/api/reminders", json={"day_of_week": 7, "time": "08:00"}, headers=user.headers
    )

    assert response.status_code == 422


def test_send_due_sends_only_active_reminders_for_current_minute(
    client: TestClient, user: ApiUser, db_session: Session, caplog: pytest.LogCaptureFixture
) -> None:
    create_reminder(client, user)
    create_reminder(client, user, channel="EMAIL")
    create_reminder(client, user, active=False)
    create_reminder(client, user, time="08:01")
    create_reminder(client, user, day_of_week=1)
    caplog.set_level("INFO")

    sent = ServiceContainer(db_session, Settings()).reminders.send_due(MONDAY_8AM)

    assert sent == 2
    messages = db_session.scalars(select(Notification.message)).all()
    assert messages == ["Час тренуватися! Заплановане тренування чекає на вас."]
    assert "[dry-run] email to user@example.com" in caplog.text


def test_reminder_at_end_of_day_is_found(
    client: TestClient, user: ApiUser, db_session: Session
) -> None:
    create_reminder(client, user, time="23:59")

    sent = ServiceContainer(db_session, Settings()).reminders.send_due(
        datetime(2026, 11, 30, 23, 59, 10)
    )

    assert sent == 1


def test_scheduler_tick_uses_local_time(
    client: TestClient, user: ApiUser, session_factory: sessionmaker[Session]
) -> None:
    settings = Settings(reminder_timezone="UTC")
    now = utc_now()
    for moment in (now, now + timedelta(minutes=1)):
        create_reminder(client, user, day_of_week=moment.weekday(), time=moment.strftime("%H:%M"))

    sent = send_due_reminders(session_factory, settings)

    assert sent == 1


def test_scheduler_starts_and_stops(session_factory: sessionmaker[Session]) -> None:
    scheduler = ReminderScheduler(session_factory, Settings(reminder_timezone="UTC"))

    scheduler.start()
    scheduler.stop()
