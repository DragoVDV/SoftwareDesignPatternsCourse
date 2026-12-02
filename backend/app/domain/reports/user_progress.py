"""R1: a user's progress — weight by date, calories and minutes by week."""

from dataclasses import dataclass
from datetime import date, timedelta

from app.domain.period import DatePeriod
from app.domain.reports.base import (
    Cell,
    Chart,
    Column,
    LogRecord,
    ReportDataSource,
    ReportGenerator,
    Series,
)

DECIMALS = 1


@dataclass(frozen=True)
class ProgressData:
    logs: list[LogRecord]
    weights: list[tuple[date, float]]


def week_start(day: date) -> date:
    return day - timedelta(days=day.weekday())


class UserProgressReport(ReportGenerator):
    """Template Method: ConcreteClass."""

    title = "Мій прогрес"
    columns = [
        Column("week", "Тиждень"),
        Column("workouts", "Тренувань"),
        Column("minutes", "Хвилин"),
        Column("calories", "Ккал"),
        Column("weight_kg", "Вага, кг"),
    ]

    def __init__(self, source: ReportDataSource, user_id: int) -> None:
        super().__init__(source)
        self._user_id = user_id

    def collect_data(self, period: DatePeriod) -> ProgressData:
        return ProgressData(
            logs=self._source.logs(period, self._user_id),
            weights=self._source.weights(period, self._user_id),
        )

    def aggregate(self, data: ProgressData, period: DatePeriod) -> list[dict[str, Cell]]:
        rows: dict[date, dict[str, Cell]] = {
            monday: {"week": monday.isoformat(), "workouts": 0, "minutes": 0.0, "calories": 0.0}
            for monday in period.weeks()
        }
        for log in data.logs:
            row = rows[week_start(log.completed_at.date())]
            row["workouts"] = int(row["workouts"] or 0) + 1
            row["minutes"] = round(float(row["minutes"] or 0) + log.duration_min, DECIMALS)
            row["calories"] = round(float(row["calories"] or 0) + log.calories, DECIMALS)
        for monday, row in rows.items():
            row["weight_kg"] = self._last_weight_in_week(data.weights, monday)
        return list(rows.values())

    def chart_spec(self) -> Chart:
        return Chart(
            x_key="week",
            series=[
                Series("calories", "Ккал", "bar"),
                Series("minutes", "Хвилин", "bar"),
                Series("weight_kg", "Вага, кг", "line"),
            ],
        )

    @staticmethod
    def _last_weight_in_week(weights: list[tuple[date, float]], monday: date) -> float | None:
        in_week = [kg for day, kg in weights if week_start(day) == monday]
        return in_week[-1] if in_week else None
