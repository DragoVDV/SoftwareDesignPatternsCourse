from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.domain.enums import FitnessLevel, WorkoutType
from scripts.seed import seed
from scripts.seed_library import EXERCISES, WORKOUTS

SETTINGS = Settings(admin_email="admin@example.com", admin_password="admin12345")


def test_seed_creates_admin_exercises_and_workouts(client: TestClient, db_session: Session) -> None:
    seed(db_session, SETTINGS)

    login = client.post(
        "/api/auth/login", json={"email": "admin@example.com", "password": "admin12345"}
    )
    assert login.status_code == 200
    assert len(client.get("/api/exercises").json()) == len(EXERCISES)
    assert len(client.get("/api/workouts").json()) == len(WORKOUTS)


def test_seed_is_idempotent(client: TestClient, db_session: Session) -> None:
    seed(db_session, SETTINGS)

    seed(db_session, SETTINGS)

    assert len(client.get("/api/workouts").json()) == len(WORKOUTS)


def test_seed_has_workout_for_every_type_and_level(client: TestClient, db_session: Session) -> None:
    seed(db_session, SETTINGS)

    workouts = client.get("/api/workouts").json()

    combos = {(item["type"], item["difficulty"]) for item in workouts}
    assert combos == {(t.value, level.value) for t in WorkoutType for level in FitnessLevel}
