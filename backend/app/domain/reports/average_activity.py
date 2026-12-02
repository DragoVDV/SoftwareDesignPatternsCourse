"""R3: average user activity for each week of the period."""

from collections import defaultdict
from datetime import date

from app.domain.period import DatePeriod
from app.domain.reports.base import Cell, Chart, Column, LogRecord, ReportGenerator, Series
from app.domain.reports.user_progress import week_start

DECIMALS = 2


class AverageActivityReport(ReportGenerator):
    """Template Method: ConcreteClass. Averages are per active user of that week."""

    title = "Середня активність користувачів"
    columns = [
        Column("week", "Тиждень"),
        Column("active_users", "Активних користувачів"),
        Column("workouts_per_user", "Тренувань на користувача"),
        Column("minutes_per_user", "Хвилин на користувача"),
    ]

    def collect_data(self, period: DatePeriod) -> list[LogRecord]:
        return self._source.logs(period)

    def aggregate(self, data: list[LogRecord], period: DatePeriod) -> list[dict[str, Cell]]:
        logs_by_week: dict[date, list[LogRecord]] = defaultdict(list)
        for log in data:
            logs_by_week[week_start(log.completed_at.date())].append(log)
        return [self._row(monday, logs_by_week[monday]) for monday in period.weeks()]

    def chart_spec(self) -> Chart:
        return Chart(
            x_key="week",
            series=[
                Series("active_users", "Активних користувачів", "line"),
                Series("workouts_per_user", "Тренувань на користувача", "line"),
                Series("minutes_per_user", "Хвилин на користувача", "line"),
            ],
        )

    @staticmethod
    def _row(monday: date, logs: list[LogRecord]) -> dict[str, Cell]:
        users = {log.user_id for log in logs}
        active = len(users)
        minutes = sum(log.duration_min for log in logs)
        return {
            "week": monday.isoformat(),
            "active_users": active,
            "workouts_per_user": round(len(logs) / active, DECIMALS) if active else 0.0,
            "minutes_per_user": round(minutes / active, DECIMALS) if active else 0.0,
        }
