from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import WorkoutLog
from tests.integration.helpers import ApiUser
from tests.integration.library_helpers import create_exercise, create_workout, workout_body


def test_regular_user_cannot_create_exercise(client: TestClient, user: ApiUser) -> None:
    body = {"name": "Run", "muscle_group": "legs", "workout_type": "CARDIO", "met_value": 9}

    response = client.post("/api/admin/exercises", json=body, headers=user.headers)

    assert response.status_code == 403


def test_duplicate_exercise_name_returns_409(client: TestClient, admin: ApiUser) -> None:
    create_exercise(client, admin, "Run")
    body = {"name": "Run", "muscle_group": "legs", "workout_type": "CARDIO", "met_value": 9}

    response = client.post("/api/admin/exercises", json=body, headers=admin.headers)

    assert response.status_code == 409


def test_update_exercise_changes_fields(client: TestClient, admin: ApiUser) -> None:
    run_id = create_exercise(client, admin, "Run")
    body = {"name": "Jog", "muscle_group": "legs", "workout_type": "CARDIO", "met_value": 7}

    response = client.put(f"/api/admin/exercises/{run_id}", json=body, headers=admin.headers)

    assert response.json()["name"] == "Jog"


def test_changing_type_of_used_exercise_returns_409(client: TestClient, admin: ApiUser) -> None:
    run_id = create_exercise(client, admin, "Run")
    create_workout(client, admin, workout_body(run_id))
    body = {"name": "Run", "muscle_group": "legs", "workout_type": "YOGA", "met_value": 3}

    response = client.put(f"/api/admin/exercises/{run_id}", json=body, headers=admin.headers)

    assert response.status_code == 409


def test_used_exercise_cannot_be_deleted(client: TestClient, admin: ApiUser) -> None:
    run_id = create_exercise(client, admin, "Run")
    create_workout(client, admin, workout_body(run_id))

    response = client.delete(f"/api/admin/exercises/{run_id}", headers=admin.headers)

    assert response.status_code == 409


def test_unused_exercise_is_deleted(client: TestClient, admin: ApiUser) -> None:
    run_id = create_exercise(client, admin, "Run")

    response = client.delete(f"/api/admin/exercises/{run_id}", headers=admin.headers)

    assert response.status_code == 204
    assert client.get("/api/exercises").json() == []


def test_update_workout_replaces_tree(client: TestClient, admin: ApiUser) -> None:
    run_id = create_exercise(client, admin, "Run")
    workout = create_workout(client, admin, workout_body(run_id))
    new_items = [{"kind": "EXERCISE", "exercise_id": run_id, "duration_min": 30}]

    response = client.put(
        f"/api/admin/workouts/{workout['id']}",
        json=workout_body(run_id, name="Long run", items=new_items),
        headers=admin.headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Long run"
    assert response.json()["duration_min"] == 30
    assert len(response.json()["items"]) == 1


def test_update_missing_workout_returns_404(client: TestClient, admin: ApiUser) -> None:
    run_id = create_exercise(client, admin, "Run")

    response = client.put(
        "/api/admin/workouts/999", json=workout_body(run_id), headers=admin.headers
    )

    assert response.status_code == 404


def test_workout_is_deleted(client: TestClient, admin: ApiUser) -> None:
    run_id = create_exercise(client, admin, "Run")
    workout = create_workout(client, admin, workout_body(run_id))

    response = client.delete(f"/api/admin/workouts/{workout['id']}", headers=admin.headers)

    assert response.status_code == 204
    assert client.get(f"/api/workouts/{workout['id']}").status_code == 404


def test_workout_with_history_cannot_be_deleted(
    client: TestClient, admin: ApiUser, db_session: Session
) -> None:
    run_id = create_exercise(client, admin, "Run")
    workout = create_workout(client, admin, workout_body(run_id))
    db_session.add(
        WorkoutLog(user_id=admin.id, workout_id=workout["id"], duration_min=16, calories_burned=1)
    )
    db_session.commit()

    response = client.delete(f"/api/admin/workouts/{workout['id']}", headers=admin.headers)

    assert response.status_code == 409


def test_delete_missing_exercise_returns_404(client: TestClient, admin: ApiUser) -> None:
    assert client.delete("/api/admin/exercises/999", headers=admin.headers).status_code == 404


def test_admin_lists_private_workouts(client: TestClient, admin: ApiUser, user: ApiUser) -> None:
    run_id = create_exercise(client, admin, "Run")
    create_workout(client, admin, workout_body(run_id, name="Hidden", is_public=False))

    admin_names = [
        w["name"] for w in client.get("/api/admin/workouts", headers=admin.headers).json()
    ]
    public_names = [w["name"] for w in client.get("/api/workouts").json()]

    assert admin_names == ["Hidden"]
    assert public_names == []
    assert client.get("/api/admin/workouts", headers=user.headers).status_code == 403
