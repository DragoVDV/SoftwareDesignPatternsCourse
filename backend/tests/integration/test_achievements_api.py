from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Notification, UserAchievement
from tests.integration.helpers import ApiUser, complete_workout

ACHIEVEMENT_BODY = {
    "code": "marathon",
    "title": "Марафонець",
    "metric": "TOTAL_MINUTES",
    "threshold": 42,
}


def achievement(client: TestClient, user: ApiUser, code: str) -> dict:
    items = client.get("/api/achievements", headers=user.headers).json()
    found: dict = next(item for item in items if item["code"] == code)
    return found


def test_first_workout_awards_achievement(
    client: TestClient, user: ApiUser, cardio_workout_id: int
) -> None:
    assert achievement(client, user, "first_workout")["earned"] is False

    complete_workout(client, user, cardio_workout_id)

    first = achievement(client, user, "first_workout")
    assert first["earned"] is True and first["earned_at"] is not None
    assert achievement(client, user, "ten_workouts")["progress"] == 1


def test_achievement_is_awarded_only_once(
    client: TestClient, user: ApiUser, cardio_workout_id: int, db_session: Session
) -> None:
    complete_workout(client, user, cardio_workout_id)

    complete_workout(client, user, cardio_workout_id)

    awards = db_session.scalar(
        select(func.count(UserAchievement.id)).where(UserAchievement.user_id == user.id)
    )
    messages = db_session.scalars(
        select(Notification.message).where(Notification.message.like("Нове досягнення%"))
    ).all()
    assert awards == 1 and len(messages) == 1


def test_admin_manages_achievements(client: TestClient, admin: ApiUser) -> None:
    created = client.post("/api/admin/achievements", json=ACHIEVEMENT_BODY, headers=admin.headers)
    achievement_id = created.json()["id"]

    duplicate = client.post("/api/admin/achievements", json=ACHIEVEMENT_BODY, headers=admin.headers)
    updated = client.put(
        f"/api/admin/achievements/{achievement_id}",
        json={**ACHIEVEMENT_BODY, "threshold": 60},
        headers=admin.headers,
    )
    deleted = client.delete(f"/api/admin/achievements/{achievement_id}", headers=admin.headers)

    assert created.status_code == 201
    assert duplicate.status_code == 409
    assert updated.json()["threshold"] == 60
    assert deleted.status_code == 204
    assert client.get("/api/achievements", headers=admin.headers).json() == []


def test_regular_user_cannot_create_achievement(client: TestClient, user: ApiUser) -> None:
    response = client.post("/api/admin/achievements", json=ACHIEVEMENT_BODY, headers=user.headers)

    assert response.status_code == 403


def test_missing_achievement_returns_404(client: TestClient, admin: ApiUser) -> None:
    response = client.delete("/api/admin/achievements/999", headers=admin.headers)

    assert response.status_code == 404
