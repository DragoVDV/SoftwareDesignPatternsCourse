"""Reports R1-R3, all produced by ReportGenerator subclasses (Template Method)."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends

from app.api.deps import AdminUser, CurrentUser, Services
from app.api.period import get_period
from app.domain.period import DatePeriod
from app.schemas.common import ErrorResponse
from app.schemas.report import ReportOut

router = APIRouter(prefix="/reports", tags=["reports"])

Period = Annotated[DatePeriod, Depends(get_period)]
BAD_PERIOD: dict[int | str, dict[str, Any]] = {
    422: {"model": ErrorResponse, "description": "from > to or longer than 1 year"}
}


@router.get(
    "/progress/me",
    summary="R1: my progress — weight, calories and minutes by week",
    responses=BAD_PERIOD,
)
def my_progress(user: CurrentUser, services: Services, period: Period) -> ReportOut:
    return services.reports.user_progress(user, period)


@router.get(
    "/popular-workouts",
    summary="R2: top 10 workouts by completions (?from=&to=)",
    responses=BAD_PERIOD,
)
def popular_workouts(_admin: AdminUser, services: Services, period: Period) -> ReportOut:
    return services.reports.popular_workouts(period)


@router.get(
    "/average-activity",
    summary="R3: average activity per week (?from=&to=)",
    responses=BAD_PERIOD,
)
def average_activity(_admin: AdminUser, services: Services, period: Period) -> ReportOut:
    return services.reports.average_activity(period)
