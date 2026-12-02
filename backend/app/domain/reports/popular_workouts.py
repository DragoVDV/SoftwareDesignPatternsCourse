"""R2: the most popular workouts by number of completions."""

from collections import defaultdict

from app.domain.period import DatePeriod
from app.domain.reports.base import Cell, Chart, Column, LogRecord, ReportGenerator, Series

TOP_SIZE = 10
DECIMALS = 1


class PopularWorkoutsReport(ReportGenerator):
    """Template Method: ConcreteClass."""

    title = "Найпопулярніші тренування"
    columns = [
        Column("workout", "Тренування"),
        Column("type", "Тип"),
        Column("completions", "Виконань"),
        Column("avg_calories", "Середні ккал"),
    ]

    def collect_data(self, period: DatePeriod) -> list[LogRecord]:
        return self._source.logs(period)

    def aggregate(self, data: list[LogRecord], period: DatePeriod) -> list[dict[str, Cell]]:
        by_workout: dict[int, list[LogRecord]] = defaultdict(list)
        for log in data:
            by_workout[log.workout_id].append(log)
        ranked = sorted(by_workout.values(), key=lambda logs: (-len(logs), logs[0].workout_name))
        return [self._row(logs) for logs in ranked[:TOP_SIZE]]

    def chart_spec(self) -> Chart:
        return Chart(x_key="workout", series=[Series("completions", "Виконань", "bar")])

    @staticmethod
    def _row(logs: list[LogRecord]) -> dict[str, Cell]:
        average = sum(log.calories for log in logs) / len(logs)
        return {
            "workout": logs[0].workout_name,
            "type": logs[0].workout_type.value,
            "completions": len(logs),
            "avg_calories": round(average, DECIMALS),
        }
