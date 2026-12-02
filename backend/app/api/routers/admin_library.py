"""Admin CRUD for exercises and workouts."""

from typing import Any

from fastapi import APIRouter, Response, status

from app.api.deps import AdminUser, Services
from app.schemas.common import ErrorResponse
from app.schemas.library import (
    ExerciseIn,
    ExerciseOut,
    WorkoutDetailOut,
    WorkoutIn,
    WorkoutSummaryOut,
)
from app.services.profile_service import to_profile_data

router = APIRouter(prefix="/admin", tags=["admin"])

CONFLICT: dict[int | str, dict[str, Any]] = {
    409: {"model": ErrorResponse, "description": "Entity is in use or duplicated"}
}
NOT_FOUND: dict[int | str, dict[str, Any]] = {404: {"model": ErrorResponse}}


@router.post(
    "/exercises", status_code=status.HTTP_201_CREATED, summary="Create exercise", responses=CONFLICT
)
def create_exercise(data: ExerciseIn, _admin: AdminUser, services: Services) -> ExerciseOut:
    return ExerciseOut.model_validate(services.library_admin.create_exercise(data))


@router.put(
    "/exercises/{exercise_id}", summary="Update exercise", responses={**CONFLICT, **NOT_FOUND}
)
def update_exercise(
    exercise_id: int, data: ExerciseIn, _admin: AdminUser, services: Services
) -> ExerciseOut:
    return ExerciseOut.model_validate(services.library_admin.update_exercise(exercise_id, data))


@router.delete(
    "/exercises/{exercise_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete exercise (only if unused)",
    responses={**CONFLICT, **NOT_FOUND},
)
def delete_exercise(exercise_id: int, _admin: AdminUser, services: Services) -> Response:
    services.library_admin.delete_exercise(exercise_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/workouts", summary="All workouts, including private ones")
def list_all_workouts(admin: AdminUser, services: Services) -> list[WorkoutSummaryOut]:
    return services.library.list_workouts(to_profile_data(admin), include_private=True)


@router.post(
    "/workouts",
    status_code=status.HTTP_201_CREATED,
    summary="Create workout with its block tree (validated by the type's factory)",
)
def create_workout(data: WorkoutIn, admin: AdminUser, services: Services) -> WorkoutDetailOut:
    workout = services.library_admin.create_workout(data, admin)
    return services.library.get_workout(workout.id, to_profile_data(admin), True)


@router.put("/workouts/{workout_id}", summary="Replace workout and its tree", responses=NOT_FOUND)
def update_workout(
    workout_id: int, data: WorkoutIn, admin: AdminUser, services: Services
) -> WorkoutDetailOut:
    services.library_admin.update_workout(workout_id, data)
    return services.library.get_workout(workout_id, to_profile_data(admin), True)


@router.delete(
    "/workouts/{workout_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete workout (only if it has no completed sessions)",
    responses={**CONFLICT, **NOT_FOUND},
)
def delete_workout(workout_id: int, _admin: AdminUser, services: Services) -> Response:
    services.library_admin.delete_workout(workout_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
