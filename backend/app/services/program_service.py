"""Training program use cases: manual creation (Builder) and generation (Director)."""

from app.domain.enums import FitnessGoal, FitnessLevel, WorkoutType
from app.domain.errors import NotFoundError, ProfileRequiredError, ValidationError
from app.domain.programs import (
    ProgramGenerator,
    TrainingProgram,
    TrainingProgramBuilder,
    WorkoutRef,
)
from app.models import ProgramDay as ProgramDayModel
from app.models import TrainingProgram as ProgramModel
from app.models import User, Workout
from app.repositories.program_repository import ProgramRepository
from app.repositories.workout_repository import WorkoutRepository
from app.schemas.program import ProgramIn
from app.services.profile_service import to_profile_data

GOAL_TITLES = {
    FitnessGoal.LOSE_WEIGHT: "Схуднення",
    FitnessGoal.BUILD_MUSCLE: "Набір м'язової маси",
    FitnessGoal.ENDURANCE: "Витривалість",
    FitnessGoal.FLEXIBILITY: "Гнучкість",
}


def to_workout_ref(workout: Workout) -> WorkoutRef:
    return WorkoutRef(workout.id, workout.name, workout.type, workout.difficulty)


class RepositoryWorkoutCatalog:
    """Implements the Director's WorkoutCatalog on top of the workout repository."""

    def __init__(self, workouts: WorkoutRepository) -> None:
        self._workouts = workouts

    def find(self, workout_type: WorkoutType, difficulty: FitnessLevel) -> list[WorkoutRef]:
        return [to_workout_ref(item) for item in self._workouts.find(workout_type, difficulty)]


class ProgramService:
    def __init__(self, programs: ProgramRepository, workouts: WorkoutRepository) -> None:
        self._programs = programs
        self._workouts = workouts
        self._generator = ProgramGenerator(RepositoryWorkoutCatalog(workouts))

    def list_programs(self, user: User) -> list[ProgramModel]:
        return self._programs.list_for_owner(user.id)

    def get_program(self, user: User, program_id: int) -> ProgramModel:
        return self._get(program_id, user.id)

    def create_program(self, user: User, data: ProgramIn) -> ProgramModel:
        workouts = self._load_workouts({day.workout_id for day in data.days})
        builder = (
            TrainingProgramBuilder()
            .name(data.name)
            .for_owner(user.id)
            .goal(data.goal)
            .duration_weeks(data.weeks)
        )
        for day in data.days:
            builder.add_workout(day.week_number, day.day_of_week, workouts[day.workout_id])
        return self._save(builder.build())

    def generate_program(self, user: User) -> ProgramModel:
        if user.profile is None:
            raise ProfileRequiredError()
        profile = to_profile_data(user)
        name = f"Автопрограма: {GOAL_TITLES[profile.goal]}"
        return self._save(self._generator.generate(user.id, profile, name))

    def delete_program(self, user: User, program_id: int) -> None:
        self._programs.delete(self.get_program(user, program_id))
        self._programs.commit()

    def _load_workouts(self, workout_ids: set[int]) -> dict[int, WorkoutRef]:
        found = {item.id: to_workout_ref(item) for item in self._workouts.get_many(workout_ids)}
        missing = workout_ids - found.keys()
        if missing:
            raise ValidationError(f"Workouts not found: {sorted(missing)}")
        return found

    def _save(self, program: TrainingProgram) -> ProgramModel:
        model = ProgramModel(
            owner_id=program.owner_id, name=program.name, goal=program.goal, weeks=program.weeks
        )
        model.days = [
            ProgramDayModel(
                week_number=day.week_number,
                day_of_week=day.day_of_week,
                workout_id=day.workout.id,
            )
            for day in program.days
        ]
        self._programs.add(model)
        self._programs.commit()
        return self._get(model.id, program.owner_id)

    def _get(self, program_id: int, owner_id: int) -> ProgramModel:
        program = self._programs.get_for_owner(program_id, owner_id)
        if program is None:
            raise NotFoundError("Program", program_id)
        return program
