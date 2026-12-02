"""User body data used by calorie formulas and the program generator."""

from dataclasses import dataclass
from datetime import date

from app.domain.enums import FitnessGoal, FitnessLevel, Gender

MIN_HEIGHT_CM = 100
MAX_HEIGHT_CM = 250
MIN_WEIGHT_KG = 30.0
MAX_WEIGHT_KG = 300.0
MIN_AGE_YEARS = 12
MAX_AGE_YEARS = 100
AVERAGE_WEIGHT_KG = 70.0
CM_IN_METER = 100


def calculate_age(birth_date: date, today: date) -> int:
    had_birthday_this_year = (today.month, today.day) >= (birth_date.month, birth_date.day)
    return today.year - birth_date.year - (0 if had_birthday_this_year else 1)


def calculate_bmi(weight_kg: float, height_cm: int) -> float:
    height_m = height_cm / CM_IN_METER
    return round(weight_kg / (height_m * height_m), 1)


@dataclass(frozen=True)
class ProfileData:
    """Immutable snapshot of a profile; the domain never touches ORM objects."""

    weight_kg: float
    height_cm: int = 170
    gender: Gender = Gender.MALE
    birth_date: date | None = None
    goal: FitnessGoal = FitnessGoal.ENDURANCE
    level: FitnessLevel = FitnessLevel.BEGINNER


AVERAGE_PROFILE = ProfileData(weight_kg=AVERAGE_WEIGHT_KG)
