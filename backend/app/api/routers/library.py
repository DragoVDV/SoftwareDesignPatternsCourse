"""Public workout library: exercises and workouts with their computed tree."""

from fastapi import APIRouter

from app.api.deps import OptionalUser, Services
from app.domain.enums import FitnessLevel, Role, WorkoutType
from app.schemas.common import ErrorResponse
from app.schemas.library import ExerciseOut, WorkoutDetailOut, WorkoutSummaryOut
from app.services.profile_service import to_profile_data

router = APIRouter(tags=["library"])


@router.get("/exercises", summary="Exercise catalog (optionally filtered by type)")
def list_exercises(services: Services, type: WorkoutType | None = None) -> list[ExerciseOut]:
    return [ExerciseOut.model_validate(item) for item in services.library.list_exercises(type)]


@router.get(
    "/workouts",
    summary="Public workouts with duration and calories for the caller's profile",
)
def list_workouts(
    services: Services,
    user: OptionalUser,
    type: WorkoutType | None = None,
    difficulty: FitnessLevel | None = None,
) -> list[WorkoutSummaryOut]:
    return services.library.list_workouts(to_profile_data(user), type, difficulty)


@router.get(
    "/workouts/{workout_id}",
    summary="Workout tree (blocks -> exercises), duration and calories",
    responses={404: {"model": ErrorResponse}},
)
def get_workout(workout_id: int, services: Services, user: OptionalUser) -> WorkoutDetailOut:
    is_admin = user is not None and user.role == Role.ADMIN
    return services.library.get_workout(workout_id, to_profile_data(user), is_admin)
