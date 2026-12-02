"""Report use cases and the repository-backed ReportDataSource."""

from dataclasses import asdict
from datetime import date

from app.domain.period import DatePeriod
from app.domain.reports import (
    AverageActivityReport,
    LogRecord,
    PopularWorkoutsReport,
    Report,
    ReportDataSource,
    ReportGenerator,
    UserProgressReport,
)
from app.models import User
from app.repositories.user_repository import WeightRepository
from app.repositories.workout_log_repository import WorkoutLogRepository
from app.schemas.report import ChartOut, ColumnOut, PeriodOut, ReportOut, SeriesOut


class RepositoryReportSource:
    """Implements domain.reports.ReportDataSource."""

    def __init__(self, logs: WorkoutLogRepository, weights: WeightRepository) -> None:
        self._logs = logs
        self._weights = weights

    def logs(self, period: DatePeriod, user_id: int | None = None) -> list[LogRecord]:
        records = self._logs.list_between(period.start_datetime, period.end_datetime, user_id)
        return [
            LogRecord(
                user_id=log.user_id,
                workout_id=log.workout_id,
                workout_name=log.workout.name,
                workout_type=log.workout.type,
                completed_at=log.completed_at,
                duration_min=log.duration_min,
                calories=log.calories_burned,
            )
            for log in records
        ]

    def weights(self, period: DatePeriod, user_id: int) -> list[tuple[date, float]]:
        entries = self._weights.list_in_period(user_id, period.start, period.end)
        return [(entry.date, entry.weight_kg) for entry in entries]


def present_report(report: Report) -> ReportOut:
    return ReportOut(
        title=report.title,
        period=PeriodOut(start=report.period.start, end=report.period.end),
        columns=[ColumnOut(**asdict(column)) for column in report.columns],
        rows=report.rows,
        chart=ChartOut(
            x_key=report.chart.x_key,
            series=[SeriesOut(**asdict(series)) for series in report.chart.series],
            points=report.chart.points,
        ),
    )


class ReportService:
    def __init__(self, source: ReportDataSource) -> None:
        self._source = source

    def user_progress(self, user: User, period: DatePeriod) -> ReportOut:
        return self._run(UserProgressReport(self._source, user.id), period)

    def popular_workouts(self, period: DatePeriod) -> ReportOut:
        return self._run(PopularWorkoutsReport(self._source), period)

    def average_activity(self, period: DatePeriod) -> ReportOut:
        return self._run(AverageActivityReport(self._source), period)

    @staticmethod
    def _run(generator: ReportGenerator, period: DatePeriod) -> ReportOut:
        return present_report(generator.generate(period))
