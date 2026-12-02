"""User, profile and weight schemas."""

import datetime as dt
from datetime import date, datetime

from pydantic import BaseModel, Field, computed_field, field_validator

from app.domain.enums import FitnessGoal, FitnessLevel, Gender, Role
from app.domain.profile import (
    MAX_AGE_YEARS,
    MAX_HEIGHT_CM,
    MAX_WEIGHT_KG,
    MIN_AGE_YEARS,
    MIN_HEIGHT_CM,
    MIN_WEIGHT_KG,
    calculate_age,
    calculate_bmi,
)
from app.schemas.common import OrmModel


class ProfileIn(BaseModel):
    gender: Gender
    birth_date: date
    height_cm: int = Field(ge=MIN_HEIGHT_CM, le=MAX_HEIGHT_CM)
    weight_kg: float = Field(ge=MIN_WEIGHT_KG, le=MAX_WEIGHT_KG)
    goal: FitnessGoal
    level: FitnessLevel

    @field_validator("birth_date")
    @classmethod
    def check_age(cls, birth_date: date) -> date:
        age = calculate_age(birth_date, date.today())
        if not MIN_AGE_YEARS <= age <= MAX_AGE_YEARS:
            raise ValueError(f"age must be between {MIN_AGE_YEARS} and {MAX_AGE_YEARS} years")
        return birth_date


class ProfileOut(OrmModel):
    gender: Gender
    birth_date: date
    height_cm: int
    weight_kg: float
    goal: FitnessGoal
    level: FitnessLevel

    @computed_field  # type: ignore[prop-decorator]
    @property
    def age(self) -> int:
        return calculate_age(self.birth_date, date.today())

    @computed_field  # type: ignore[prop-decorator]
    @property
    def bmi(self) -> float:
        return calculate_bmi(self.weight_kg, self.height_cm)


class UserOut(OrmModel):
    id: int
    email: str
    display_name: str
    role: Role
    created_at: datetime


class MeOut(UserOut):
    profile: ProfileOut | None


class WeightEntryIn(BaseModel):
    weight_kg: float = Field(ge=MIN_WEIGHT_KG, le=MAX_WEIGHT_KG)
    date: dt.date = Field(default_factory=dt.date.today)


class WeightEntryOut(OrmModel):
    id: int
    date: dt.date
    weight_kg: float


class RoleUpdate(BaseModel):
    role: Role
