from datetime import date, timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.integration.helpers import ApiUser, complete_workout

TODAY = date.today()


def create_challenge(client: TestClient, admin: ApiUser, **overrides: Any) -> int:
    body = {
        "title": "Тест",
        "metric": "WORKOUT_COUNT",
        "target_value": 2,
        "start_date": str(TODAY - timedelta(days=5)),
        "end_date": str(TODAY + timedelta(days=5)),
        **overrides,
    }
    response = client.post("/api/admin/challenges", json=body, headers=admin.headers)
    assert response.status_code == 201, response.text
    challenge_id: int = response.json()["id"]
    return challenge_id


def test_active_challenges_are_listed_with_my_state(
    client: TestClient, admin: ApiUser, user: ApiUser
) -> None:
    active = create_challenge(client, admin)
    create_challenge(client, admin, title="Past", end_date=str(TODAY - timedelta(days=1)))

    challenges = client.get("/api/challenges", headers=user.headers).json()

    assert [item["id"] for item in challenges] == [active]
    assert challenges[0]["joined"] is False and challenges[0]["is_active"] is True


def test_join_then_join_again_returns_409(
    client: TestClient, admin: ApiUser, user: ApiUser
) -> None:
    challenge_id = create_challenge(client, admin)

    joined = client.post(f"/api/challenges/{challenge_id}/join", headers=user.headers)
    again = client.post(f"/api/challenges/{challenge_id}/join", headers=user.headers)

    assert joined.status_code == 201 and joined.json()["participants"] == 1
    assert again.status_code == 409


@pytest.mark.parametrize(
    "dates",
    [
        {"start_date": str(TODAY - timedelta(days=9)), "end_date": str(TODAY - timedelta(1))},
        {"start_date": str(TODAY + timedelta(days=1)), "end_date": str(TODAY + timedelta(9))},
    ],
)
def test_joining_inactive_challenge_returns_400(
    client: TestClient, admin: ApiUser, user: ApiUser, dates: dict[str, str]
) -> None:
    challenge_id = create_challenge(client, admin, **dates)

    response = client.post(f"/api/challenges/{challenge_id}/join", headers=user.headers)

    assert response.status_code == 400


def test_workouts_inside_dates_count_and_complete_challenge(
    client: TestClient, admin: ApiUser, user: ApiUser, cardio_workout_id: int
) -> None:
    challenge_id = create_challenge(client, admin, target_value=2)
    client.post(f"/api/challenges/{challenge_id}/join", headers=user.headers)
    outside = TODAY - timedelta(days=10)

    complete_workout(client, user, cardio_workout_id, completed_at=f"{outside}T10:00:00")
    complete_workout(client, user, cardio_workout_id)
    halfway = client.get(f"/api/challenges/{challenge_id}", headers=user.headers).json()
    complete_workout(client, user, cardio_workout_id)

    done = client.get(f"/api/challenges/{challenge_id}", headers=user.headers).json()
    assert halfway["progress"] == 1 and halfway["completed"] is False
    assert done["progress"] == 2 and done["completed"] is True
    notifications = client.get("/api/notifications", headers=user.headers)
    if notifications.status_code == 200:
        assert any("виконано" in item["message"] for item in notifications.json()["items"])


def test_missing_challenge_returns_404(client: TestClient, user: ApiUser) -> None:
    assert client.get("/api/challenges/999", headers=user.headers).status_code == 404


def test_admin_lists_updates_and_deletes_challenges(client: TestClient, admin: ApiUser) -> None:
    challenge_id = create_challenge(client, admin, end_date=str(TODAY - timedelta(days=1)))
    body = {
        "title": "Оновлено",
        "metric": "TOTAL_MINUTES",
        "target_value": 100,
        "start_date": str(TODAY),
        "end_date": str(TODAY),
    }

    listed = client.get("/api/admin/challenges", headers=admin.headers).json()
    updated = client.put(f"/api/admin/challenges/{challenge_id}", json=body, headers=admin.headers)
    deleted = client.delete(f"/api/admin/challenges/{challenge_id}", headers=admin.headers)

    assert [item["id"] for item in listed] == [challenge_id]
    assert updated.json()["title"] == "Оновлено"
    assert deleted.status_code == 204


def test_challenge_with_end_before_start_returns_422(client: TestClient, admin: ApiUser) -> None:
    body = {
        "title": "Bad",
        "metric": "WORKOUT_COUNT",
        "target_value": 1,
        "start_date": str(TODAY),
        "end_date": str(TODAY - timedelta(days=1)),
    }

    response = client.post("/api/admin/challenges", json=body, headers=admin.headers)

    assert response.status_code == 422
