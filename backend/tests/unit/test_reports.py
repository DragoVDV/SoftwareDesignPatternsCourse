from datetime import date, datetime

import pytest

from app.domain.enums import WorkoutType
from app.domain.period import DatePeriod
from app.domain.reports import (
    AverageActivityReport,
    LogRecord,
    PopularWorkoutsReport,
    Report,
    ReportGenerator,
    UserProgressReport,
)

PERIOD = DatePeriod(date(2026, 11, 30), date(2026, 12, 13))  # two weeks, Monday to Sunday


def log(user: int, workout: int, day: date, minutes: float, kcal: float) -> LogRecord:
    names = {1: "Run", 2: "Yoga", 3: "Squats"}
    types = {1: WorkoutType.CARDIO, 2: WorkoutType.YOGA, 3: WorkoutType.STRENGTH}
    when = datetime.combine(day, datetime.min.time()).replace(hour=9)
    return LogRecord(user, workout, names[workout], types[workout], when, minutes, kcal)


LOGS = [
    log(1, 1, date(2026, 11, 30), 30, 300),
    log(1, 2, date(2026, 12, 2), 60, 150),
    log(2, 1, date(2026, 12, 3), 20, 100),
    log(2, 1, date(2026, 12, 8), 40, 500),
    log(2, 3, date(2026, 12, 9), 10, 50),
]


class FakeSource:
    def logs(self, period: DatePeriod, user_id: int | None = None) -> list[LogRecord]:
        return [item for item in LOGS if user_id is None or item.user_id == user_id]

    def weights(self, period: DatePeriod, user_id: int) -> list[tuple[date, float]]:
        return [(date(2026, 11, 30), 80.0), (date(2026, 12, 4), 79.4)]


def test_user_progress_groups_by_week_with_last_weight() -> None:
    report = UserProgressReport(FakeSource(), user_id=1).generate(PERIOD)

    assert report.rows == [
        {
            "week": "2026-11-30",
            "workouts": 2,
            "minutes": 90.0,
            "calories": 450.0,
            "weight_kg": 79.4,
        },
        {"week": "2026-12-07", "workouts": 0, "minutes": 0.0, "calories": 0.0, "weight_kg": None},
    ]
    assert [series.kind for series in report.chart.series] == ["bar", "bar", "line"]


def test_popular_workouts_sorted_by_completions_with_average_calories() -> None:
    report = PopularWorkoutsReport(FakeSource()).generate(PERIOD)

    assert report.rows[0] == {
        "workout": "Run",
        "type": "CARDIO",
        "completions": 3,
        "avg_calories": 300.0,
    }
    assert [row["workout"] for row in report.rows] == ["Run", "Squats", "Yoga"]


def test_popular_workouts_keeps_top_ten() -> None:
    many = [log(1, 1, date(2026, 12, 1), 10, 10)] * 3

    class ManySource(FakeSource):
        def logs(self, period: DatePeriod, user_id: int | None = None) -> list[LogRecord]:
            records = [
                LogRecord(
                    1, number, f"W{number:02}", WorkoutType.CARDIO, many[0].completed_at, 1, 1
                )
                for number in range(10, 25)
            ]
            return records + many

    report = PopularWorkoutsReport(ManySource()).generate(PERIOD)

    assert len(report.rows) == 10 and report.rows[0]["workout"] == "Run"


def test_average_activity_per_week() -> None:
    report = AverageActivityReport(FakeSource()).generate(PERIOD)

    assert report.rows == [
        {
            "week": "2026-11-30",
            "active_users": 2,
            "workouts_per_user": 1.5,
            "minutes_per_user": 55.0,
        },
        {
            "week": "2026-12-07",
            "active_users": 1,
            "workouts_per_user": 2.0,
            "minutes_per_user": 50.0,
        },
    ]


def test_report_has_common_format() -> None:
    report = AverageActivityReport(FakeSource()).generate(PERIOD)

    assert isinstance(report, Report)
    assert report.period == PERIOD
    assert report.chart.points == report.rows
    assert [column.key for column in report.columns][0] == "week"


def test_empty_period_gives_zero_rows_not_errors() -> None:
    class EmptySource(FakeSource):
        def logs(self, period: DatePeriod, user_id: int | None = None) -> list[LogRecord]:
            return []

    report = AverageActivityReport(EmptySource()).generate(PERIOD)

    assert {row["active_users"] for row in report.rows} == {0}


def test_subclass_cannot_override_template_method() -> None:
    with pytest.raises(TypeError, match="must not override"):

        class BrokenReport(PopularWorkoutsReport):
            def generate(self, period: DatePeriod) -> Report:  # type: ignore[misc]
                raise NotImplementedError

    assert issubclass(PopularWorkoutsReport, ReportGenerator)
