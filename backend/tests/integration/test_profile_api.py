from datetime import date

import pytest
from fastapi.testclient import TestClient

from tests.integration.helpers import DEFAULT_PROFILE, ApiUser, fill_profile


def test_me_returns_user_without_profile(client: TestClient, user: ApiUser) -> None:
    response = client.get("/api/me", headers=user.headers)

    assert response.status_code == 200
    assert response.json()["profile"] is None


def test_put_profile_returns_computed_bmi_and_age(client: TestClient, user: ApiUser) -> None:
    profile = fill_profile(client, user, height_cm=180, weight_kg=81)

    assert profile["bmi"] == 25.0
    assert profile["age"] >= 30


def test_put_profile_twice_updates_existing_profile(client: TestClient, user: ApiUser) -> None:
    fill_profile(client, user)

    fill_profile(client, user, goal="BUILD_MUSCLE")

    me = client.get("/api/me", headers=user.headers).json()
    assert me["profile"]["goal"] == "BUILD_MUSCLE"


@pytest.mark.parametrize(
    ("field", "value"),
    [("height_cm", 99), ("height_cm", 251), ("weight_kg", 29), ("weight_kg", 301)],
)
def test_profile_out_of_range_returns_422_naming_field(
    client: TestClient, user: ApiUser, field: str, value: int
) -> None:
    response = client.put(
        "/api/me/profile", json={**DEFAULT_PROFILE, field: value}, headers=user.headers
    )

    assert response.status_code == 422
    assert field in str(response.json()["detail"])


@pytest.mark.parametrize("years_ago", [5, 120])
def test_profile_with_invalid_age_returns_422(
    client: TestClient, user: ApiUser, years_ago: int
) -> None:
    birth_date = date(date.today().year - years_ago, 1, 1).isoformat()

    response = client.put(
        "/api/me/profile",
        json={**DEFAULT_PROFILE, "birth_date": birth_date},
        headers=user.headers,
    )

    assert response.status_code == 422
    assert "birth_date" in str(response.json()["detail"])


def test_record_weight_updates_profile_and_history(client: TestClient, user: ApiUser) -> None:
    fill_profile(client, user, weight_kg=80)

    response = client.post("/api/me/weight", json={"weight_kg": 78.5}, headers=user.headers)

    assert response.status_code == 201
    history = client.get("/api/me/weight", headers=user.headers).json()
    assert [entry["weight_kg"] for entry in history] == [78.5]
    me = client.get("/api/me", headers=user.headers).json()
    assert me["profile"]["weight_kg"] == 78.5


def test_record_weight_without_profile_only_adds_history(client: TestClient, user: ApiUser) -> None:
    client.post("/api/me/weight", json={"weight_kg": 70}, headers=user.headers)

    history = client.get("/api/me/weight", headers=user.headers).json()

    assert len(history) == 1
