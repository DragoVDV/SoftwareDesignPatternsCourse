from collections import Counter
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import Settings
from scripts.seed import seed
from tests.integration.helpers import ApiUser, create_user, fill_profile


@pytest.fixture
def workout_ids(client: TestClient, db_session: Session) -> dict[str, int]:
    seed(db_session, Settings(admin_email="seed@example.com"))
    workouts = client.get("/api/workouts?difficulty=BEGINNER").json()
    return {item["type"]: item["id"] for item in workouts}


def manual_body(workout_id: int, **overrides: Any) -> dict[str, Any]:
    days = [
        {"week_number": 2, "day_of_week": 0, "workout_id": workout_id},
        {"week_number": 1, "day_of_week": 3, "workout_id": workout_id},
    ]
    return {"name": "Мій план", "goal": "ENDURANCE", "weeks": 2, "days": days, **overrides}


def test_generate_without_profile_returns_400_with_hint(
    client: TestClient, user: ApiUser, workout_ids: dict[str, int]
) -> None:
    response = client.post("/api/programs/generate", headers=user.headers)

    assert response.status_code == 400
    assert "profile" in response.json()["detail"]


def test_generated_program_follows_goal_and_level(
    client: TestClient, user: ApiUser, workout_ids: dict[str, int]
) -> None:
    fill_profile(client, user, goal="LOSE_WEIGHT", level="INTERMEDIATE")

    response = client.post("/api/programs/generate", headers=user.headers)

    assert response.status_code == 201
    program = response.json()
    assert program["weeks"] == 4 and len(program["days"]) == 16
    week_one = [day["workout"] for day in program["days"] if day["week_number"] == 1]
    assert Counter(workout["type"] for workout in week_one) == {"CARDIO": 3, "STRENGTH": 1}
    assert {workout["difficulty"] for workout in week_one} == {"INTERMEDIATE"}


def test_manual_program_is_created_with_sorted_schedule(
    client: TestClient, user: ApiUser, workout_ids: dict[str, int]
) -> None:
    response = client.post(
        "/api/programs", json=manual_body(workout_ids["YOGA"]), headers=user.headers
    )

    assert response.status_code == 201
    days = response.json()["days"]
    assert [(day["week_number"], day["day_of_week"]) for day in days] == [(1, 3), (2, 0)]
    listed = client.get("/api/programs", headers=user.headers).json()
    assert [program["name"] for program in listed] == ["Мій план"]


@pytest.mark.parametrize(
    "overrides",
    [
        {"weeks": 13},
        {"weeks": 1},
        {"days": []},
        {"days": [{"week_number": 1, "day_of_week": 9, "workout_id": 0}]},
    ],
)
def test_invalid_manual_program_returns_422(
    client: TestClient, user: ApiUser, workout_ids: dict[str, int], overrides: dict[str, Any]
) -> None:
    body = manual_body(workout_ids["YOGA"], **overrides)
    for day in body["days"]:
        day["workout_id"] = day["workout_id"] or workout_ids["YOGA"]

    response = client.post("/api/programs", json=body, headers=user.headers)

    assert response.status_code == 422


def test_two_workouts_on_same_day_returns_422(
    client: TestClient, user: ApiUser, workout_ids: dict[str, int]
) -> None:
    day = {"week_number": 1, "day_of_week": 0, "workout_id": workout_ids["YOGA"]}

    response = client.post(
        "/api/programs", json=manual_body(0, days=[day, day]), headers=user.headers
    )

    assert response.status_code == 422
    assert "already has a workout" in response.json()["detail"]


def test_unknown_workout_returns_422(client: TestClient, user: ApiUser) -> None:
    response = client.post("/api/programs", json=manual_body(999), headers=user.headers)

    assert response.status_code == 422


def test_other_users_program_is_not_visible(
    client: TestClient, user: ApiUser, workout_ids: dict[str, int]
) -> None:
    created = client.post(
        "/api/programs", json=manual_body(workout_ids["YOGA"]), headers=user.headers
    ).json()
    stranger = create_user(client, "stranger@example.com")

    response = client.get(f"/api/programs/{created['id']}", headers=stranger.headers)

    assert response.status_code == 404


def test_program_is_deleted(client: TestClient, user: ApiUser, workout_ids: dict[str, int]) -> None:
    created = client.post(
        "/api/programs", json=manual_body(workout_ids["YOGA"]), headers=user.headers
    ).json()

    response = client.delete(f"/api/programs/{created['id']}", headers=user.headers)

    assert response.status_code == 204
    assert client.get(f"/api/programs/{created['id']}", headers=user.headers).status_code == 404
