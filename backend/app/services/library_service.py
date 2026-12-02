"""Read-only workout library use cases."""

from app.domain.enums import FitnessLevel, WorkoutType
from app.domain.errors import NotFoundError
from app.domain.profile import ProfileData
from app.domain.workouts import Workout, WorkoutAssembler
from app.models import Exercise
from app.models import Workout as WorkoutModel
from app.repositories.workout_repository import ExerciseRepository, WorkoutRepository
from app.schemas.library import WorkoutDetailOut, WorkoutSummaryOut
from app.services.records import as_workout_record
from app.services.workout_presenter import present_detail, present_summary


class LibraryService:
    def __init__(
        self,
        exercises: ExerciseRepository,
        workouts: WorkoutRepository,
        assembler: WorkoutAssembler,
    ) -> None:
        self._exercises = exercises
        self._workouts = workouts
        self._assembler = assembler

    def list_exercises(self, workout_type: WorkoutType | None) -> list[Exercise]:
        return self._exercises.find(workout_type)

    def list_workouts(
        self,
        profile: ProfileData,
        workout_type: WorkoutType | None = None,
        difficulty: FitnessLevel | None = None,
        include_private: bool = False,
    ) -> list[WorkoutSummaryOut]:
        records = self._workouts.find(workout_type, difficulty, include_private)
        return [
            present_summary(record, self._assembler.assemble(as_workout_record(record)), profile)
            for record in records
        ]

    def get_workout(
        self, workout_id: int, profile: ProfileData, include_private: bool = False
    ) -> WorkoutDetailOut:
        record = self._get_record(workout_id, include_private)
        return present_detail(record, self._assembler.assemble(as_workout_record(record)), profile)

    def load_workout(self, workout_id: int) -> tuple[WorkoutModel, Workout]:
        """Returns the stored record together with its domain Composite tree."""
        record = self._get_record(workout_id, include_private=True)
        return record, self._assembler.assemble(as_workout_record(record))

    def _get_record(self, workout_id: int, include_private: bool) -> WorkoutModel:
        record = self._workouts.get(workout_id)
        if record is None or not (record.is_public or include_private):
            raise NotFoundError("Workout", workout_id)
        return record
