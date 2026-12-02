"""Fills an empty database with initial data. Safe to run many times (skips existing rows).

Run: python -m scripts.seed
"""

import logging
from typing import Any

from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import SessionLocal
from app.core.time import utc_now
from app.domain.enums import Role
from app.schemas.auth import RegisterRequest
from app.schemas.library import ExerciseIn, WorkoutIn
from app.services.container import ServiceContainer
from scripts.seed_library import EXERCISES, LEGACY_NAMES, WORKOUTS
from scripts.seed_social import ACHIEVEMENTS, challenges

logger = logging.getLogger("seed")


def seed_admin(services: ServiceContainer, settings: Settings) -> None:
    if services.users.get_by_email(settings.admin_email) is not None:
        return
    request = RegisterRequest(
        email=settings.admin_email, password=settings.admin_password, display_name="Admin"
    )
    services.auth.register(request, role=Role.ADMIN)
    logger.info("Created admin %s", settings.admin_email)


def seed_exercises(services: ServiceContainer) -> None:
    for name, muscle_group, workout_type, met_value, description in EXERCISES:
        if services.exercises.get_by_name(name) is not None:
            continue
        data = ExerciseIn(
            name=name,
            muscle_group=muscle_group,
            workout_type=workout_type,
            met_value=met_value,
            description=description,
        )
        services.library_admin.create_exercise(data)


def _resolve_exercises(items: list[dict[str, Any]], ids: dict[str, int]) -> list[dict[str, Any]]:
    resolved = []
    for item in items:
        item = dict(item)
        if "exercise" in item:
            item["exercise_id"] = ids[item.pop("exercise")]
        item["children"] = _resolve_exercises(item.get("children", []), ids)
        resolved.append(item)
    return resolved


def seed_workouts(services: ServiceContainer) -> None:
    ids = {exercise.name: exercise.id for exercise in services.exercises.find()}
    for raw in WORKOUTS:
        if services.workouts.get_by_name(raw["name"]) is not None:
            continue
        legacy = services.workouts.get_by_name(LEGACY_NAMES.get(raw["name"], ""))
        if legacy is not None:
            legacy.name = raw["name"]
            services.workouts.commit()
            continue
        data = WorkoutIn(**{**raw, "items": _resolve_exercises(raw["items"], ids)})
        services.library_admin.create_workout(data, author=None)


def seed_social(services: ServiceContainer) -> None:
    for achievement in ACHIEVEMENTS:
        if services.achievement_repo.get_by_code(achievement.code) is None:
            services.achievements.create(achievement)
    existing_titles = {challenge.title for challenge in services.challenges.list_all()}
    for challenge in challenges(utc_now().date()):
        if challenge.title not in existing_titles:
            services.challenges.create(challenge)


def seed(session: Session, settings: Settings) -> None:
    services = ServiceContainer(session, settings)
    seed_admin(services, settings)
    seed_exercises(services)
    seed_workouts(services)
    seed_social(services)


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    with SessionLocal() as session:
        seed(session, get_settings())
    logger.info("Seed finished")


if __name__ == "__main__":
    main()
