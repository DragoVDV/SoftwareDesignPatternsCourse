"""Helpers that create library data through the admin API."""

from typing import Any

from fastapi.testclient import TestClient

from tests.integration.helpers import ApiUser


def create_exercise(
    client: TestClient,
    admin: ApiUser,
    name: str,
    workout_type: str = "CARDIO",
    met_value: float = 10.0,
) -> int:
    body = {
        "name": name,
        "muscle_group": "full body",
        "workout_type": workout_type,
        "met_value": met_value,
    }
    response = client.post("/api/admin/exercises", json=body, headers=admin.headers)
    assert response.status_code == 201, response.text
    exercise_id: int = response.json()["id"]
    return exercise_id


def workout_body(
    exercise_id: int,
    name: str = "Intervals",
    workout_type: str = "CARDIO",
    difficulty: str = "BEGINNER",
    **overrides: Any,
) -> dict[str, Any]:
    """A workout: 10 min warm-up + block of 3 rounds x 2 min."""
    return {
        "name": name,
        "type": workout_type,
        "difficulty": difficulty,
        "items": [
            {"kind": "EXERCISE", "exercise_id": exercise_id, "duration_min": 10},
            {
                "kind": "BLOCK",
                "name": "Main set",
                "rounds": 3,
                "children": [{"kind": "EXERCISE", "exercise_id": exercise_id, "duration_min": 2}],
            },
        ],
        **overrides,
    }


def create_workout(client: TestClient, admin: ApiUser, body: dict[str, Any]) -> dict[str, Any]:
    response = client.post("/api/admin/workouts", json=body, headers=admin.headers)
    assert response.status_code == 201, response.text
    result: dict[str, Any] = response.json()
    return result
