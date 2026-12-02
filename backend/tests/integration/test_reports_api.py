from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from tests.integration.helpers import ApiUser, complete_workout, create_user

TODAY = date.today()
MONDAY = TODAY - timedelta(days=TODAY.weekday())


def at(day: date) -> str:
    return f"{day}T09:00:00"


def test_progress_report_has_common_format_and_numbers(
    client: TestClient, user: ApiUser, cardio_workout_id: int
) -> None:
    complete_workout(client, user, cardio_workout_id, completed_at=at(MONDAY), duration_min=30)
    complete_workout(client, user, cardio_workout_id, completed_at=at(MONDAY), duration_min=15)
    client.post("/api/me/weight", json={"weight_kg": 81, "date": str(MONDAY)}, headers=user.headers)

    response = client.get(
        f"/api/reports/progress/me?from={MONDAY}&to={MONDAY}", headers=user.headers
    )

    report = response.json()
    assert set(report) == {"title", "period", "columns", "rows", "chart"}
    assert report["period"] == {"from": str(MONDAY), "to": str(MONDAY)}
    row = report["rows"][0]
    assert (row["workouts"], row["minutes"], row["weight_kg"]) == (2, 45, 81)
    assert report["chart"]["x_key"] == "week"


def test_progress_report_defaults_to_last_30_days(client: TestClient, user: ApiUser) -> None:
    report = client.get("/api/reports/progress/me", headers=user.headers).json()

    assert report["period"]["to"] == str(TODAY)
    assert report["period"]["from"] == str(TODAY - timedelta(days=29))


def test_popular_workouts_report_for_admin(
    client: TestClient, admin: ApiUser, user: ApiUser, cardio_workout_id: int
) -> None:
    other = create_user(client, "other@example.com")
    complete_workout(client, user, cardio_workout_id)
    complete_workout(client, other, cardio_workout_id)

    report = client.get("/api/reports/popular-workouts", headers=admin.headers).json()

    assert report["rows"][0]["completions"] == 2
    assert report["rows"][0]["type"] == "CARDIO"


def test_average_activity_report_for_admin(
    client: TestClient, admin: ApiUser, user: ApiUser, cardio_workout_id: int
) -> None:
    other = create_user(client, "other@example.com")
    complete_workout(client, user, cardio_workout_id, completed_at=at(MONDAY), duration_min=20)
    complete_workout(client, user, cardio_workout_id, completed_at=at(MONDAY), duration_min=20)
    complete_workout(client, other, cardio_workout_id, completed_at=at(MONDAY), duration_min=50)

    report = client.get(
        f"/api/reports/average-activity?from={MONDAY}&to={MONDAY}", headers=admin.headers
    ).json()

    assert report["rows"] == [
        {
            "week": str(MONDAY),
            "active_users": 2,
            "workouts_per_user": 1.5,
            "minutes_per_user": 45.0,
        }
    ]


@pytest.mark.parametrize("path", ["popular-workouts", "average-activity"])
def test_admin_reports_are_forbidden_for_users(
    client: TestClient, user: ApiUser, path: str
) -> None:
    assert client.get(f"/api/reports/{path}", headers=user.headers).status_code == 403


def test_report_with_from_after_to_returns_422(client: TestClient, admin: ApiUser) -> None:
    response = client.get(
        "/api/reports/popular-workouts?from=2026-03-01&to=2026-02-01", headers=admin.headers
    )

    assert response.status_code == 422
