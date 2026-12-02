from datetime import date
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, inspect, select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.database import Base, create_db_engine
from app.domain.enums import FitnessGoal, FitnessLevel, Gender
from app.models import User, UserProfile

BACKEND_DIR = Path(__file__).resolve().parents[2]
EXPECTED_TABLES = {
    "users",
    "user_profiles",
    "weight_entries",
    "exercises",
    "workouts",
    "workout_items",
    "training_programs",
    "program_days",
    "workout_logs",
    "achievements",
    "user_achievements",
    "challenges",
    "challenge_participations",
    "reminders",
    "notifications",
}


def test_metadata_defines_all_fifteen_tables(engine: Engine) -> None:
    table_names = set(inspect(engine).get_table_names())

    assert table_names == EXPECTED_TABLES


def test_alembic_migration_creates_same_tables_as_models(tmp_path: Path) -> None:
    database_url = f"sqlite:///{tmp_path / 'migrated.db'}"
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    config.set_main_option("sqlalchemy.url", database_url)

    command.upgrade(config, "head")

    migrated_engine = create_db_engine(database_url)
    migrated_tables = set(inspect(migrated_engine).get_table_names()) - {"alembic_version"}
    migrated_engine.dispose()
    assert migrated_tables == set(Base.metadata.tables)


def test_deleting_user_cascades_to_profile(db_session: Session) -> None:
    user = User(email="a@b.com", password_hash="x", display_name="A")
    user.profile = UserProfile(
        gender=Gender.MALE,
        birth_date=date(2000, 1, 1),
        height_cm=180,
        weight_kg=75,
        goal=FitnessGoal.ENDURANCE,
        level=FitnessLevel.BEGINNER,
    )
    db_session.add(user)
    db_session.commit()

    db_session.delete(user)
    db_session.commit()

    assert db_session.scalars(select(UserProfile)).all() == []


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("http://a, http://b", ["http://a", "http://b"]), ("", [])],
)
def test_cors_origins_are_split_by_comma(raw: str, expected: list[str]) -> None:
    settings = Settings(cors_origins=raw)

    assert settings.cors_origin_list == expected
