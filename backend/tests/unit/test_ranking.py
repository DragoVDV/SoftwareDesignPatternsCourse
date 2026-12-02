import pytest

from app.domain.ranking import (
    RANKING_STRATEGIES,
    CaloriesRanking,
    RankingStrategy,
    StreakRanking,
    UserActivity,
    WorkoutCountRanking,
    build_leaderboard,
)

ANNA = UserActivity(1, "Anna", workouts=5, calories=900, streak_days=1)
BOHDAN = UserActivity(2, "Bohdan", workouts=2, calories=1500, streak_days=4)
CHRIS = UserActivity(3, "Chris", workouts=8, calories=300, streak_days=2)
IDLE = UserActivity(4, "Idle", workouts=0, calories=0, streak_days=0)
ALL = [ANNA, BOHDAN, CHRIS, IDLE]


@pytest.mark.parametrize(
    ("strategy", "expected_order"),
    [
        (CaloriesRanking(), [2, 1, 3]),
        (WorkoutCountRanking(), [3, 1, 2]),
        (StreakRanking(), [2, 3, 1]),
    ],
)
def test_leaderboard_orders_users_by_strategy(
    strategy: RankingStrategy, expected_order: list[int]
) -> None:
    board = build_leaderboard(ALL, strategy, current_user_id=1)

    assert [entry.user_id for entry in board.entries] == expected_order
    assert [entry.rank for entry in board.entries] == [1, 2, 3]


def test_users_without_activity_are_not_ranked() -> None:
    board = build_leaderboard(ALL, CaloriesRanking(), current_user_id=4)

    assert 4 not in [entry.user_id for entry in board.entries]
    assert board.me is None


def test_equal_scores_share_rank() -> None:
    twin = UserActivity(5, "Ann", workouts=5, calories=0, streak_days=0)

    board = build_leaderboard([ANNA, twin, CHRIS], WorkoutCountRanking(), current_user_id=1)

    assert [(entry.display_name, entry.rank) for entry in board.entries] == [
        ("Chris", 1),
        ("Ann", 2),
        ("Anna", 2),
    ]


def test_current_user_position_is_reported_outside_top() -> None:
    board = build_leaderboard(ALL, CaloriesRanking(), current_user_id=3, size=2)

    assert len(board.entries) == 2
    assert board.me is not None and board.me.rank == 3


def test_strategies_are_registered_by_key() -> None:
    assert set(RANKING_STRATEGIES) == {"calories", "workouts", "streak"}
