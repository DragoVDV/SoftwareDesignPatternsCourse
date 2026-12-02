"""Achievement, challenge and leaderboard schemas."""

from datetime import date, datetime
from typing import Literal, Self

from pydantic import BaseModel, Field, model_validator

from app.domain.enums import Metric
from app.schemas.common import OrmModel

RankingKey = Literal["calories", "workouts", "streak"]
RankingPeriod = Literal["week", "month", "all"]


class AchievementIn(BaseModel):
    code: str = Field(min_length=1, max_length=50, pattern=r"^[a-z0-9_]+$")
    title: str = Field(min_length=1, max_length=100)
    description: str = ""
    metric: Metric
    threshold: float = Field(gt=0)


class AchievementOut(OrmModel):
    id: int
    code: str
    title: str
    description: str
    metric: Metric
    threshold: float


class MyAchievementOut(AchievementOut):
    earned: bool
    earned_at: datetime | None
    progress: float


class ChallengeIn(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str = ""
    metric: Metric
    target_value: float = Field(gt=0)
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if self.end_date < self.start_date:
            raise ValueError("end_date must not be earlier than start_date")
        return self


class ChallengeOut(OrmModel):
    id: int
    title: str
    description: str
    metric: Metric
    target_value: float
    start_date: date
    end_date: date


class MyChallengeOut(ChallengeOut):
    is_active: bool
    participants: int
    joined: bool
    progress: float
    completed: bool


class RankEntryOut(BaseModel):
    rank: int
    user_id: int
    display_name: str
    score: float


class LeaderboardOut(BaseModel):
    by: RankingKey
    period: RankingPeriod
    entries: list[RankEntryOut]
    me: RankEntryOut | None
