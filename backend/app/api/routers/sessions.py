"""Completing workouts, history and personal statistics."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import CurrentUser, Services
from app.api.period import get_period
from app.domain.period import DatePeriod
from app.schemas.common import ErrorResponse, Page, PageParams
from app.schemas.session import SessionIn, SessionOut, StatsOut
from app.services.stats_service import present_session

router = APIRouter(tags=["sessions"])


@router.post(
    "/sessions",
    status_code=status.HTTP_201_CREATED,
    summary="Complete a workout (WorkoutSessionFacade): saves a log and publishes an event",
    responses={404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def complete_workout(data: SessionIn, user: CurrentUser, services: Services) -> SessionOut:
    log = services.sessions.complete_workout(
        user, data.workout_id, data.duration_min, data.completed_at
    )
    return present_session(log)


@router.get("/sessions", summary="My workout history (newest first, paginated)")
def list_sessions(
    user: CurrentUser, services: Services, page: Annotated[PageParams, Depends()]
) -> Page[SessionOut]:
    items, total = services.stats.history(user, page.limit, page.offset)
    return Page(items=items, total=total)


@router.get(
    "/stats/me",
    summary="My statistics for a period (?from=&to=, default: last 30 days)",
    responses={422: {"model": ErrorResponse}},
)
def my_stats(
    user: CurrentUser, services: Services, period: Annotated[DatePeriod, Depends(get_period)]
) -> StatsOut:
    return services.stats.stats(user, period)
