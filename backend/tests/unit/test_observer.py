from datetime import date, datetime

import pytest

from app.domain.enums import WorkoutType
from app.domain.events import StatisticsListener, WorkoutCompletedEvent, WorkoutEventPublisher
from app.domain.stats import UserTotals

EVENT = WorkoutCompletedEvent(
    user_id=1,
    log_id=10,
    workout_id=5,
    workout_name="Run",
    workout_type=WorkoutType.CARDIO,
    completed_at=datetime(2026, 12, 2, 18, 0),
    duration_min=30,
    calories=300,
    exercises_count=3,
)


class RecordingListener:
    def __init__(self) -> None:
        self.events: list[WorkoutCompletedEvent] = []

    def on_workout_completed(self, event: WorkoutCompletedEvent) -> None:
        self.events.append(event)


class FailingListener:
    def on_workout_completed(self, event: WorkoutCompletedEvent) -> None:
        raise RuntimeError("boom")


def test_publisher_notifies_all_listeners() -> None:
    publisher = WorkoutEventPublisher()
    first, second = RecordingListener(), RecordingListener()
    publisher.subscribe(first)
    publisher.subscribe(second)

    publisher.publish(EVENT)

    assert first.events == [EVENT] and second.events == [EVENT]


def test_failing_listener_does_not_stop_others(caplog: pytest.LogCaptureFixture) -> None:
    publisher = WorkoutEventPublisher()
    after_failure = RecordingListener()
    publisher.subscribe(FailingListener())
    publisher.subscribe(after_failure)

    errors = publisher.publish(EVENT)

    assert after_failure.events == [EVENT]
    assert len(errors) == 1
    assert "FailingListener failed" in caplog.text


def test_unsubscribed_listener_is_not_called() -> None:
    publisher = WorkoutEventPublisher()
    listener = RecordingListener()
    publisher.subscribe(listener)
    publisher.subscribe(listener)

    publisher.unsubscribe(listener)
    publisher.publish(EVENT)

    assert listener.events == [] and publisher.listeners == []


class FakeMetrics:
    def __init__(self) -> None:
        self.calls: list[tuple[date | None, date | None]] = []

    def totals(
        self, user_id: int, start: date | None = None, end: date | None = None
    ) -> UserTotals:
        self.calls.append((start, end))
        if start is None:
            return UserTotals(workouts=20, streak_days=4)
        return UserTotals(workouts=3, calories=900)


class FakeNotifier:
    def __init__(self) -> None:
        self.messages: list[tuple[int, str]] = []

    def notify(self, user_id: int, message: str) -> None:
        self.messages.append((user_id, message))


def test_statistics_listener_sends_weekly_summary() -> None:
    metrics, notifier = FakeMetrics(), FakeNotifier()

    StatisticsListener(metrics, notifier).on_workout_completed(EVENT)

    assert metrics.calls[0] == (date(2026, 11, 30), date(2026, 12, 2))
    user_id, message = notifier.messages[0]
    assert user_id == 1
    assert "Тренувань цього тижня: 3" in message and "900 ккал" in message and "Серія: 4" in message
