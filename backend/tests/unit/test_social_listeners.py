from dataclasses import replace
from datetime import date, datetime

import pytest

from app.domain.enums import Metric, WorkoutType
from app.domain.events import (
    AchievementInfo,
    AchievementListener,
    ChallengeListener,
    ChallengeProgress,
    WorkoutCompletedEvent,
)
from app.domain.stats import UserTotals

EVENT = WorkoutCompletedEvent(
    user_id=1,
    log_id=1,
    workout_id=1,
    workout_name="Run",
    workout_type=WorkoutType.CARDIO,
    completed_at=datetime(2026, 12, 2, 9, 0),
    duration_min=30,
    calories=250,
    exercises_count=3,
)
FIRST = AchievementInfo(1, "first", "Перше тренування", Metric.WORKOUT_COUNT, 1)
TEN = AchievementInfo(2, "ten", "10 тренувань", Metric.WORKOUT_COUNT, 10)


class FakeMetrics:
    def __init__(self, totals: UserTotals) -> None:
        self._totals = totals

    def totals(
        self, user_id: int, start: date | None = None, end: date | None = None
    ) -> UserTotals:
        return self._totals


class FakeNotifier:
    def __init__(self) -> None:
        self.messages: list[str] = []

    def notify(self, user_id: int, message: str) -> None:
        self.messages.append(message)


class FakeAchievementStore:
    def __init__(self, available: list[AchievementInfo]) -> None:
        self.available = available
        self.awarded: list[int] = []

    def not_earned(self, user_id: int) -> list[AchievementInfo]:
        return [item for item in self.available if item.id not in self.awarded]

    def award(self, user_id: int, achievement_id: int) -> None:
        self.awarded.append(achievement_id)


def test_achievement_listener_awards_only_reached_thresholds() -> None:
    store, notifier = FakeAchievementStore([FIRST, TEN]), FakeNotifier()
    listener = AchievementListener(store, FakeMetrics(UserTotals(workouts=1)), notifier)

    listener.on_workout_completed(EVENT)

    assert store.awarded == [FIRST.id]
    assert notifier.messages == ["Нове досягнення: «Перше тренування»!"]


def test_achievement_is_never_awarded_twice() -> None:
    store = FakeAchievementStore([FIRST])
    listener = AchievementListener(store, FakeMetrics(UserTotals(workouts=5)), FakeNotifier())

    listener.on_workout_completed(EVENT)
    listener.on_workout_completed(EVENT)

    assert store.awarded == [FIRST.id]


class FakeChallengeStore:
    def __init__(self, challenge: ChallengeProgress) -> None:
        self.challenge = challenge
        self.saved: list[tuple[float, bool]] = []

    def open_participations(self, user_id: int, day: date) -> list[ChallengeProgress]:
        return [self.challenge]

    def save_progress(self, participation_id: int, progress: float, completed: bool) -> None:
        self.saved.append((progress, completed))


def challenge(metric: Metric, target: float, progress: float = 0) -> ChallengeProgress:
    return ChallengeProgress(
        7, "Марафон", metric, target, date(2026, 12, 1), date(2026, 12, 31), progress
    )


@pytest.mark.parametrize(
    ("metric", "expected"),
    [(Metric.WORKOUT_COUNT, 11), (Metric.TOTAL_CALORIES, 260), (Metric.TOTAL_MINUTES, 40)],
)
def test_challenge_listener_adds_workout_contribution(metric: Metric, expected: float) -> None:
    store = FakeChallengeStore(challenge(metric, target=1000, progress=10))
    listener = ChallengeListener(store, FakeMetrics(UserTotals()), FakeNotifier())

    listener.on_workout_completed(EVENT)

    assert store.saved == [(expected, False)]


def test_streak_challenge_takes_streak_inside_window() -> None:
    store = FakeChallengeStore(challenge(Metric.STREAK_DAYS, target=7, progress=2))
    listener = ChallengeListener(store, FakeMetrics(UserTotals(streak_days=3)), FakeNotifier())

    listener.on_workout_completed(EVENT)

    assert store.saved == [(3.0, False)]


def test_reaching_target_completes_challenge_and_notifies() -> None:
    store = FakeChallengeStore(challenge(Metric.WORKOUT_COUNT, target=3, progress=2))
    notifier = FakeNotifier()

    ChallengeListener(store, FakeMetrics(UserTotals()), notifier).on_workout_completed(EVENT)

    assert store.saved == [(3.0, True)]
    assert notifier.messages == ["Челендж «Марафон» виконано! Вітаємо!"]


def test_challenge_progress_is_immutable_snapshot() -> None:
    original = challenge(Metric.WORKOUT_COUNT, 3)

    updated = replace(original, progress=1)

    assert original.progress == 0 and updated.progress == 1
