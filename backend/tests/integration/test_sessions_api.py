from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models import Notification
from scripts.seed import seed
from tests.integration.helpers import ApiUser, fill_profile


@pytest.fixture
def workout_id(client: TestClient, db_session: Session) -> int:
    seed(db_session, Settings(admin_email="seed@example.com"))
    workout: int = client.get("/api/workouts?type=CARDIO&difficulty=BEGINNER").json()[0]["id"]
    return workout


def complete(client: TestClient, user: ApiUser, workout_id: int, **extra: object) -> dict:
    response = client.post(
        "/api/sessions", json={"workout_id": workout_id, **extra}, headers=user.headers
    )
    assert response.status_code == 201, response.text
    result: dict = response.json()
    return result


def test_complete_workout_uses_profile_weight(
    client: TestClient, user: ApiUser, workout_id: int, db_session: Session
) -> None:
    fill_profile(client, user, weight_kg=140)
    guest_calories = client.get(f"/api/workouts/{workout_id}").json()["calories"]

    session = complete(client, user, workout_id)

    assert session["calories_burned"] == pytest.approx(guest_calories * 2, abs=0.2)
    assert session["workout_type"] == "CARDIO"
    messages = db_session.scalars(select(Notification.message)).all()
    assert any("зараховано" in message for message in messages)


def test_history_is_paginated_newest_first(
    client: TestClient, user: ApiUser, workout_id: int
) -> None:
    complete(client, user, workout_id, completed_at="2026-01-01T08:00:00")
    complete(client, user, workout_id, completed_at="2026-01-03T08:00:00")
    complete(client, user, workout_id, completed_at="2026-01-02T08:00:00")

    page = client.get("/api/sessions?limit=2", headers=user.headers).json()

    assert page["total"] == 3
    assert [item["completed_at"][:10] for item in page["items"]] == ["2026-01-03", "2026-01-02"]


def test_unknown_workout_returns_404(client: TestClient, user: ApiUser) -> None:
    response = client.post("/api/sessions", json={"workout_id": 999}, headers=user.headers)

    assert response.status_code == 404


def test_stats_for_empty_period_are_zeros(client: TestClient, user: ApiUser) -> None:
    response = client.get("/api/stats/me", headers=user.headers)

    assert response.status_code == 200
    stats = response.json()
    assert (stats["workouts"], stats["minutes"], stats["calories"], stats["exercises"]) == (
        0,
        0,
        0,
        0,
    )
    assert stats["weight_change_kg"] is None and stats["streak_days"] == 0


def test_stats_sum_period_and_weight_change(
    client: TestClient, user: ApiUser, workout_id: int
) -> None:
    today = date.today()
    yesterday = today - timedelta(days=1)
    first = complete(client, user, workout_id, completed_at=f"{yesterday}T07:00:00")
    complete(client, user, workout_id, completed_at=f"{today - timedelta(days=60)}T07:00:00")
    complete(client, user, workout_id, duration_min=10)
    client.post(
        "/api/me/weight", json={"weight_kg": 80, "date": str(yesterday)}, headers=user.headers
    )
    client.post("/api/me/weight", json={"weight_kg": 78.5}, headers=user.headers)

    stats = client.get(f"/api/stats/me?from={yesterday}&to={today}", headers=user.headers).json()

    assert stats["workouts"] == 2
    assert stats["minutes"] == pytest.approx(first["duration_min"] + 10)
    assert stats["exercises"] == first["exercises_count"] * 2
    assert stats["weight_change_kg"] == -1.5
    assert stats["streak_days"] == 2


@pytest.mark.parametrize(
    "query", ["from=2026-02-01&to=2026-01-01", "from=2024-01-01&to=2026-01-01"]
)
def test_invalid_period_returns_422(client: TestClient, user: ApiUser, query: str) -> None:
    response = client.get(f"/api/stats/me?{query}", headers=user.headers)

    assert response.status_code == 422
