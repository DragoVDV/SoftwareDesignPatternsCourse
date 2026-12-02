"""WorkoutAssembler (GRASP Pure Fabrication): turns stored records into a Composite tree.

Records are described with Protocols, so the domain reads ORM objects without importing
SQLAlchemy (Dependency Inversion). Every node is created through the type's factory.
"""

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Protocol

from app.domain.enums import FitnessLevel, WorkoutItemKind, WorkoutType
from app.domain.errors import ValidationError
from app.domain.workouts.components import (
    CircuitBlock,
    ExerciseInfo,
    Workout,
    WorkoutComponent,
)
from app.domain.workouts.factories import WorkoutFactoryProvider, WorkoutTypeFactory


class ExerciseRecord(Protocol):
    @property
    def id(self) -> int: ...
    @property
    def name(self) -> str: ...
    @property
    def muscle_group(self) -> str: ...
    @property
    def workout_type(self) -> WorkoutType: ...
    @property
    def met_value(self) -> float: ...


class WorkoutItemRecord(Protocol):
    @property
    def id(self) -> int: ...
    @property
    def parent_id(self) -> int | None: ...
    @property
    def position(self) -> int: ...
    @property
    def kind(self) -> WorkoutItemKind: ...
    @property
    def exercise(self) -> ExerciseRecord | None: ...
    @property
    def sets(self) -> int | None: ...
    @property
    def reps(self) -> int | None: ...
    @property
    def duration_min(self) -> float | None: ...
    @property
    def name(self) -> str | None: ...
    @property
    def rounds(self) -> int | None: ...


class WorkoutRecord(Protocol):
    @property
    def id(self) -> int: ...
    @property
    def name(self) -> str: ...
    @property
    def type(self) -> WorkoutType: ...
    @property
    def difficulty(self) -> FitnessLevel: ...
    @property
    def items(self) -> Sequence[WorkoutItemRecord]: ...


@dataclass(frozen=True)
class ItemNode:
    """Storage-independent description of one tree node."""

    kind: WorkoutItemKind
    exercise: ExerciseInfo | None = None
    sets: int | None = None
    reps: int | None = None
    duration_min: float | None = None
    name: str | None = None
    rounds: int | None = None
    children: tuple["ItemNode", ...] = field(default_factory=tuple)


def to_exercise_info(record: ExerciseRecord) -> ExerciseInfo:
    return ExerciseInfo(
        record.id, record.name, record.muscle_group, record.workout_type, record.met_value
    )


class WorkoutAssembler:
    def __init__(self, provider: WorkoutFactoryProvider) -> None:
        self._provider = provider

    def assemble(self, record: WorkoutRecord) -> Workout:
        nodes = self._nodes_from_records(record.items)
        return self.build(record.name, record.type, record.difficulty, nodes, record.id)

    def build(
        self,
        name: str,
        workout_type: WorkoutType,
        difficulty: FitnessLevel,
        nodes: Sequence[ItemNode],
        workout_id: int | None = None,
    ) -> Workout:
        factory = self._provider.get_factory(workout_type)
        workout = factory.create_workout(name, difficulty, workout_id)
        for node in nodes:
            workout.add(self._build_node(factory, node))
        return workout

    def _build_node(self, factory: WorkoutTypeFactory, node: ItemNode) -> WorkoutComponent:
        if node.kind == WorkoutItemKind.EXERCISE:
            if node.exercise is None:
                raise ValidationError("An EXERCISE item must reference an exercise")
            return factory.create_exercise_item(
                node.exercise, node.sets, node.reps, node.duration_min
            )
        if not node.children:
            raise ValidationError(f"Block '{node.name}' must contain at least one exercise")
        block = CircuitBlock(node.name or "Block", node.rounds or 1)
        for child in node.children:
            block.add(self._build_node(factory, child))
        return block

    def _nodes_from_records(self, items: Sequence[WorkoutItemRecord]) -> list[ItemNode]:
        by_parent: dict[int | None, list[WorkoutItemRecord]] = defaultdict(list)
        for item in sorted(items, key=lambda record: (record.position, record.id)):
            by_parent[item.parent_id].append(item)
        return [self._node_from_record(item, by_parent) for item in by_parent[None]]

    def _node_from_record(
        self,
        item: WorkoutItemRecord,
        by_parent: dict[int | None, list[WorkoutItemRecord]],
    ) -> ItemNode:
        children = tuple(self._node_from_record(child, by_parent) for child in by_parent[item.id])
        return ItemNode(
            kind=item.kind,
            exercise=to_exercise_info(item.exercise) if item.exercise else None,
            sets=item.sets,
            reps=item.reps,
            duration_min=item.duration_min,
            name=item.name,
            rounds=item.rounds,
            children=children,
        )
