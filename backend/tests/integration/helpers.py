"""Helpers for API tests: create users, log in, fill profiles."""

from dataclasses import dataclass
from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.domain.enums import Role
from app.models import User

DEFAULT_PASSWORD = "password123"
DEFAULT_PROFILE: dict[str, Any] = {
    "gender": "MALE",
    "birth_date": "1995-05-20",
    "height_cm": 180,
    "weight_kg": 80,
    "goal": "LOSE_WEIGHT",
    "level": "BEGINNER",
}


@dataclass(frozen=True)
class ApiUser:
    id: int
    email: str
    headers: dict[str, str]


def login(client: TestClient, email: str, password: str = DEFAULT_PASSWORD) -> dict[str, str]:
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def create_user(
    client: TestClient,
    email: str,
    db_session: Session | None = None,
    is_admin: bool = False,
) -> ApiUser:
    body = {"email": email, "password": DEFAULT_PASSWORD, "display_name": email.split("@")[0]}
    response = client.post("/api/auth/register", json=body)
    assert response.status_code == 201, response.text
    user_id = response.json()["id"]
    if is_admin:
        assert db_session is not None
        db_session.execute(update(User).where(User.id == user_id).values(role=Role.ADMIN))
        db_session.commit()
    return ApiUser(id=user_id, email=email, headers=login(client, email))


def fill_profile(client: TestClient, user: ApiUser, **overrides: Any) -> dict[str, Any]:
    response = client.put(
        "/api/me/profile", json={**DEFAULT_PROFILE, **overrides}, headers=user.headers
    )
    assert response.status_code == 200, response.text
    result: dict[str, Any] = response.json()
    return result


def complete_workout(
    client: TestClient, user: ApiUser, workout_id: int, **extra: Any
) -> dict[str, Any]:
    response = client.post(
        "/api/sessions", json={"workout_id": workout_id, **extra}, headers=user.headers
    )
    assert response.status_code == 201, response.text
    result: dict[str, Any] = response.json()
    return result
