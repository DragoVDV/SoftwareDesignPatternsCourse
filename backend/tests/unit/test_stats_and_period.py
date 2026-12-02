from datetime import date, datetime

import pytest

from app.domain.enums import Metric
from app.domain.errors import ValidationError
from app.domain.period import DatePeriod
from app.domain.stats import UserTotals, calculate_streak, metric_value

TODAY = date(2026, 12, 2)


@pytest.mark.parametrize(
    ("days", "expected"),
    [
        ([], 0),
        ([date(2026, 12, 2), date(2026, 12, 1), date(2026, 11, 30)], 3),
        ([date(2026, 12, 1), date(2026, 11, 30)], 2),
        ([date(2026, 11, 30)], 0),
        ([date(2026, 12, 2), date(2026, 11, 30)], 1),
    ],
)
def test_streak_ends_today_or_yesterday(days: list[date], expected: int) -> None:
    assert calculate_streak(days, TODAY) == expected


@pytest.mark.parametrize(
    ("metric", "expected"),
    [
        (Metric.WORKOUT_COUNT, 2),
        (Metric.TOTAL_CALORIES, 500.0),
        (Metric.TOTAL_MINUTES, 60.0),
        (Metric.STREAK_DAYS, 3),
    ],
)
def test_metric_value_reads_matching_total(metric: Metric, expected: float) -> None:
    totals = UserTotals(workouts=2, calories=500, minutes=60, exercises=9, streak_days=3)

    assert metric_value(totals, metric) == expected


def test_period_rejects_start_after_end() -> None:
    with pytest.raises(ValidationError):
        DatePeriod(date(2026, 2, 1), date(2026, 1, 1))


def test_period_rejects_more_than_a_year() -> None:
    with pytest.raises(ValidationError):
        DatePeriod(date(2024, 1, 1), date(2026, 1, 1))


def test_last_days_period_includes_today() -> None:
    period = DatePeriod.last_days(30, TODAY)

    assert period.start == date(2026, 11, 3)
    assert period.contains(TODAY) and not period.contains(date(2026, 11, 2))
    assert period.end_datetime == datetime(2026, 12, 3)


def test_weeks_yields_mondays_overlapping_period() -> None:
    period = DatePeriod(date(2026, 12, 2), date(2026, 12, 14))

    assert list(period.weeks()) == [date(2026, 11, 30), date(2026, 12, 7), date(2026, 12, 14)]
