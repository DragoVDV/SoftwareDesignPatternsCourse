from types import SimpleNamespace
from typing import Any

import pytest

from app.domain.enums import FitnessLevel, WorkoutItemKind, WorkoutType
from app.domain.errors import ValidationError
from app.domain.workouts import CircuitBlock, ExerciseItem, WorkoutAssembler, WorkoutFactoryProvider
from app.domain.workouts.assembler import ItemNode
from tests.unit.conftest import RUNNING

RUNNING_RECORD = SimpleNamespace(**RUNNING.__dict__)


def item_record(item_id: int, **fields: Any) -> SimpleNamespace:
    defaults: dict[str, Any] = {
        "parent_id": None,
        "position": 0,
        "kind": WorkoutItemKind.EXERCISE,
        "exercise": RUNNING_RECORD,
        "sets": None,
        "reps": None,
        "duration_min": 5.0,
        "name": None,
        "rounds": None,
    }
    return SimpleNamespace(id=item_id, **{**defaults, **fields})


def workout_record(items: list[SimpleNamespace]) -> SimpleNamespace:
    return SimpleNamespace(
        id=7,
        name="Intervals",
        type=WorkoutType.CARDIO,
        difficulty=FitnessLevel.BEGINNER,
        items=items,
    )


@pytest.fixture
def assembler() -> WorkoutAssembler:
    return WorkoutAssembler(WorkoutFactoryProvider())


def test_assembles_flat_records_into_ordered_tree(assembler: WorkoutAssembler) -> None:
    records = [
        item_record(2, position=1, kind=WorkoutItemKind.BLOCK, exercise=None, rounds=3),
        item_record(3, parent_id=2, duration_min=2.0),
        item_record(1, position=0, duration_min=10.0),
    ]

    workout = assembler.assemble(workout_record(records))

    first, second = workout.children
    assert workout.id == 7
    assert isinstance(first, ExerciseItem) and first.duration_min() == 10
    assert isinstance(second, CircuitBlock) and second.rounds == 3
    assert workout.duration_min() == pytest.approx(10 + 3 * 2)


def test_exercise_node_without_exercise_is_rejected(assembler: WorkoutAssembler) -> None:
    nodes = [ItemNode(kind=WorkoutItemKind.EXERCISE)]

    with pytest.raises(ValidationError):
        assembler.build("W", WorkoutType.CARDIO, FitnessLevel.BEGINNER, nodes)


def test_empty_block_is_rejected(assembler: WorkoutAssembler) -> None:
    nodes = [ItemNode(kind=WorkoutItemKind.BLOCK, name="Empty", rounds=2)]

    with pytest.raises(ValidationError, match="at least one exercise"):
        assembler.build("W", WorkoutType.CARDIO, FitnessLevel.BEGINNER, nodes)
