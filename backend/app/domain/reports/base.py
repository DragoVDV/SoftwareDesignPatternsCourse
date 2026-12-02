"""Template Method (GoF): every report runs the same algorithm collect -> aggregate -> format.

ReportGenerator.generate() is the template method and must not be overridden; subclasses
only fill in the steps. A new report is a new subclass (Open/Closed).
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any, Literal, Protocol, final

from app.domain.enums import WorkoutType
from app.domain.period import DatePeriod

ChartKind = Literal["line", "bar"]
Cell = str | int | float | None


@dataclass(frozen=True)
class LogRecord:
    user_id: int
    workout_id: int
    workout_name: str
    workout_type: WorkoutType
    completed_at: datetime
    duration_min: float
    calories: float


class ReportDataSource(Protocol):
    def logs(self, period: DatePeriod, user_id: int | None = None) -> list[LogRecord]: ...

    def weights(self, period: DatePeriod, user_id: int) -> list[tuple[date, float]]: ...


@dataclass(frozen=True)
class Column:
    key: str
    title: str


@dataclass(frozen=True)
class Series:
    key: str
    title: str
    kind: ChartKind


@dataclass(frozen=True)
class Chart:
    x_key: str
    series: list[Series]
    points: list[dict[str, Cell]] = field(default_factory=list)


@dataclass(frozen=True)
class Report:
    """The single response format of every report: { title, period, columns, rows, chart }."""

    title: str
    period: DatePeriod
    columns: list[Column]
    rows: list[dict[str, Cell]]
    chart: Chart


class ReportGenerator(ABC):
    """Template Method: AbstractClass."""

    title: str
    columns: list[Column]

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if "generate" in cls.__dict__:
            raise TypeError(f"{cls.__name__} must not override the template method generate()")

    def __init__(self, source: ReportDataSource) -> None:
        self._source = source

    @final
    def generate(self, period: DatePeriod) -> Report:
        """The template method: the order of steps is fixed here."""
        data = self.collect_data(period)
        rows = self.aggregate(data, period)
        return self.format(rows, period)

    @abstractmethod
    def collect_data(self, period: DatePeriod) -> Any:
        """Step 1: read raw data from the source."""

    @abstractmethod
    def aggregate(self, data: Any, period: DatePeriod) -> list[dict[str, Cell]]:
        """Step 2: turn raw data into table rows."""

    @abstractmethod
    def chart_spec(self) -> Chart:
        """Which columns are plotted and how."""

    def format(self, rows: list[dict[str, Cell]], period: DatePeriod) -> Report:
        """Step 3 (hook with a default): package rows into the common report format."""
        spec = self.chart_spec()
        chart = Chart(spec.x_key, spec.series, [dict(row) for row in rows])
        return Report(self.title, period, self.columns, rows, chart)
