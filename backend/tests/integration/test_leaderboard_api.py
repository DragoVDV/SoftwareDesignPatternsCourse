from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from tests.integration.helpers import ApiUser, complete_workout, create_user

TODAY = date.today()


def at(days_ago: int) -> str:
    return f"{TODAY - timedelta(days=days_ago)}T09:00:00"


@pytest.fixture
def athletes(client: TestClient, cardio_workout_id: int) -> dict[str, ApiUser]:
    """anna: 3 workouts in a row; bohdan: 1 long workout; chris: 2 workouts 40 days ago."""
    anna = create_user(client, "anna@example.com")
    bohdan = create_user(client, "bohdan@example.com")
    chris = create_user(client, "chris@example.com")
    for days_ago in (0, 1, 2):
        complete_workout(client, anna, cardio_workout_id, completed_at=at(days_ago), duration_min=5)
    complete_workout(client, bohdan, cardio_workout_id, completed_at=at(0), duration_min=200)
    for days_ago in (40, 41):
        complete_workout(client, chris, cardio_workout_id, completed_at=at(days_ago))
    return {"anna": anna, "bohdan": bohdan, "chris": chris}


def names(client: TestClient, user: ApiUser, query: str) -> list[str]:
    board = client.get(f"/api/leaderboard?{query}", headers=user.headers).json()
    return [entry["display_name"] for entry in board["entries"]]


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("by=calories&period=week", ["bohdan", "anna"]),
        ("by=workouts&period=week", ["anna", "bohdan"]),
        ("by=streak&period=week", ["anna", "bohdan"]),
        ("by=workouts&period=all", ["anna", "chris", "bohdan"]),
    ],
)
def test_leaderboard_orders_users_for_each_strategy(
    client: TestClient, athletes: dict[str, ApiUser], query: str, expected: list[str]
) -> None:
    assert names(client, athletes["anna"], query) == expected


def test_leaderboard_reports_my_position(client: TestClient, athletes: dict[str, ApiUser]) -> None:
    board = client.get(
        "/api/leaderboard?by=calories&period=week", headers=athletes["anna"].headers
    ).json()

    assert board["me"]["rank"] == 2
    assert board["by"] == "calories" and board["period"] == "week"


def test_inactive_user_has_no_position(client: TestClient, athletes: dict[str, ApiUser]) -> None:
    board = client.get("/api/leaderboard?period=month", headers=athletes["chris"].headers).json()

    assert board["me"] is None


def test_unknown_ranking_returns_422(client: TestClient, user: ApiUser) -> None:
    response = client.get("/api/leaderboard?by=likes", headers=user.headers)

    assert response.status_code == 422
