import pytest
from fastapi.testclient import TestClient

from tests.integration.helpers import ApiUser, fill_profile
from tests.integration.library_helpers import create_exercise, create_workout, workout_body

CARDIO_KCAL_PER_MIN_70KG = 10.0 * 70 / 60


def test_exercises_can_be_filtered_by_type(client: TestClient, admin: ApiUser) -> None:
    create_exercise(client, admin, "Run", "CARDIO")
    create_exercise(client, admin, "Squat", "STRENGTH")

    response = client.get("/api/exercises?type=STRENGTH")

    assert [item["name"] for item in response.json()] == ["Squat"]


def test_workout_detail_shows_tree_duration_and_guest_calories(
    client: TestClient, admin: ApiUser
) -> None:
    run_id = create_exercise(client, admin, "Run")
    workout = create_workout(client, admin, workout_body(run_id))

    detail = client.get(f"/api/workouts/{workout['id']}").json()

    assert detail["duration_min"] == 16
    assert detail["exercises_count"] == 4
    assert detail["calories"] == pytest.approx(round(CARDIO_KCAL_PER_MIN_70KG * 16, 1))
    block = detail["items"][1]
    assert block["kind"] == "BLOCK" and block["rounds"] == 3
    assert block["children"][0]["exercise"]["name"] == "Run"


def test_logged_in_user_gets_calories_for_own_weight(
    client: TestClient, admin: ApiUser, user: ApiUser
) -> None:
    run_id = create_exercise(client, admin, "Run")
    workout = create_workout(client, admin, workout_body(run_id))
    fill_profile(client, user, weight_kg=140)

    detail = client.get(f"/api/workouts/{workout['id']}", headers=user.headers).json()

    assert detail["calories"] == pytest.approx(round(CARDIO_KCAL_PER_MIN_70KG * 2 * 16, 1))


def test_workouts_are_filtered_and_private_ones_hidden(client: TestClient, admin: ApiUser) -> None:
    run_id = create_exercise(client, admin, "Run")
    create_workout(client, admin, workout_body(run_id, name="Easy"))
    create_workout(client, admin, workout_body(run_id, name="Hard", difficulty="ADVANCED"))
    create_workout(client, admin, workout_body(run_id, name="Secret", is_public=False))

    all_public = client.get("/api/workouts").json()
    advanced = client.get("/api/workouts?type=CARDIO&difficulty=ADVANCED").json()

    assert {item["name"] for item in all_public} == {"Easy", "Hard"}
    assert [item["name"] for item in advanced] == ["Hard"]


def test_private_workout_is_visible_only_to_admin(client: TestClient, admin: ApiUser) -> None:
    run_id = create_exercise(client, admin, "Run")
    workout = create_workout(client, admin, workout_body(run_id, is_public=False))

    assert client.get(f"/api/workouts/{workout['id']}").status_code == 404
    assert client.get(f"/api/workouts/{workout['id']}", headers=admin.headers).status_code == 200


def test_missing_workout_returns_404(client: TestClient) -> None:
    assert client.get("/api/workouts/999").status_code == 404


def test_adding_exercise_of_other_type_returns_422(client: TestClient, admin: ApiUser) -> None:
    squat_id = create_exercise(client, admin, "Squat", "STRENGTH")

    response = client.post(
        "/api/admin/workouts", json=workout_body(squat_id), headers=admin.headers
    )

    assert response.status_code == 422
    assert "STRENGTH" in response.json()["detail"]


def test_unknown_exercise_returns_422(client: TestClient, admin: ApiUser) -> None:
    response = client.post("/api/admin/workouts", json=workout_body(999), headers=admin.headers)

    assert response.status_code == 422


def test_block_without_children_returns_422(client: TestClient, admin: ApiUser) -> None:
    body = workout_body(1, items=[{"kind": "BLOCK", "name": "Empty", "rounds": 2}])

    response = client.post("/api/admin/workouts", json=body, headers=admin.headers)

    assert response.status_code == 422
