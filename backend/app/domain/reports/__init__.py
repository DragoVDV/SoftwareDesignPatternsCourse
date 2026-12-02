"""Reports: the ReportGenerator template method and its three concrete reports."""

from app.domain.reports.average_activity import AverageActivityReport
from app.domain.reports.base import (
    Cell,
    Chart,
    Column,
    LogRecord,
    Report,
    ReportDataSource,
    ReportGenerator,
    Series,
)
from app.domain.reports.popular_workouts import PopularWorkoutsReport
from app.domain.reports.user_progress import UserProgressReport

__all__ = [
    "AverageActivityReport",
    "Cell",
    "Chart",
    "Column",
    "LogRecord",
    "PopularWorkoutsReport",
    "Report",
    "ReportDataSource",
    "ReportGenerator",
    "Series",
    "UserProgressReport",
]
