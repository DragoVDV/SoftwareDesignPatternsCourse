"""Exercise and workout schemas, including the recursive workout tree."""

from typing import Self

from pydantic import BaseModel, Field, model_validator

from app.domain.enums import FitnessLevel, WorkoutItemKind, WorkoutType
from app.schemas.common import OrmModel

MAX_MET_VALUE = 25.0


class ExerciseIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    muscle_group: str = Field(min_length=1, max_length=50)
    workout_type: WorkoutType
    met_value: float = Field(gt=0, le=MAX_MET_VALUE)
    description: str = ""


class ExerciseOut(OrmModel):
    id: int
    name: str
    muscle_group: str
    workout_type: WorkoutType
    met_value: float
    description: str


class WorkoutItemIn(BaseModel):
    kind: WorkoutItemKind
    exercise_id: int | None = None
    sets: int | None = Field(None, ge=1)
    reps: int | None = Field(None, ge=1)
    duration_min: float | None = Field(None, gt=0)
    name: str | None = Field(None, max_length=100)
    rounds: int | None = Field(None, ge=1)
    children: list["WorkoutItemIn"] = []

    @model_validator(mode="after")
    def check_kind(self) -> Self:
        if self.kind == WorkoutItemKind.EXERCISE and self.exercise_id is None:
            raise ValueError("an EXERCISE item needs exercise_id")
        if self.kind == WorkoutItemKind.EXERCISE and self.children:
            raise ValueError("an EXERCISE item cannot have children")
        if self.kind == WorkoutItemKind.BLOCK and not self.children:
            raise ValueError("a BLOCK needs at least one child")
        return self


class WorkoutIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str = ""
    type: WorkoutType
    difficulty: FitnessLevel
    is_public: bool = True
    items: list[WorkoutItemIn] = Field(min_length=1)


class ExerciseBrief(BaseModel):
    id: int
    name: str
    muscle_group: str
    met_value: float


class WorkoutNodeOut(BaseModel):
    kind: WorkoutItemKind
    name: str
    exercise: ExerciseBrief | None = None
    sets: int | None = None
    reps: int | None = None
    duration_min: float
    rounds: int | None = None
    calories: float
    children: list["WorkoutNodeOut"] = []


class WorkoutSummaryOut(BaseModel):
    id: int
    name: str
    description: str
    type: WorkoutType
    difficulty: FitnessLevel
    is_public: bool
    duration_min: float
    calories: float
    exercises_count: int


class WorkoutDetailOut(WorkoutSummaryOut):
    items: list[WorkoutNodeOut]
