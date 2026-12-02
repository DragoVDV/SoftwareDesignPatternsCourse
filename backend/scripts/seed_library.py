"""Initial exercise catalog and workouts (content is in Ukrainian, like the UI)."""

from typing import Any

from app.domain.enums import FitnessLevel, WorkoutType

CARDIO, STRENGTH, YOGA = WorkoutType.CARDIO, WorkoutType.STRENGTH, WorkoutType.YOGA
BEGINNER = FitnessLevel.BEGINNER
INTERMEDIATE = FitnessLevel.INTERMEDIATE
ADVANCED = FitnessLevel.ADVANCED

LEVEL_NAMES = {BEGINNER: "початковий", INTERMEDIATE: "середній", ADVANCED: "просунутий"}

# New workout name -> name used by earlier seeds (English level suffix), for renaming.
LEGACY_NAMES: dict[str, str] = {}


def workout_name(title: str, level: FitnessLevel) -> str:
    name = f"{title} ({LEVEL_NAMES[level]})"
    LEGACY_NAMES[name] = f"{title} ({level.value.lower()})"
    return name


# name, muscle group, type, MET, description
EXERCISES: list[tuple[str, str, WorkoutType, float, str]] = [
    ("Біг", "ноги", CARDIO, 9.8, "Біг у помірному темпі"),
    ("Швидка ходьба", "ноги", CARDIO, 4.3, "Ходьба зі швидкістю 6 км/год"),
    ("Велотренажер", "ноги", CARDIO, 7.5, "Педалювання із середнім навантаженням"),
    ("Скакалка", "все тіло", CARDIO, 12.3, "Стрибки через скакалку"),
    ("Веслування", "спина", CARDIO, 7.0, "Гребний тренажер"),
    ("Берпі", "все тіло", CARDIO, 8.0, "Присід, планка, віджимання, стрибок"),
    ("Джампінг джек", "все тіло", CARDIO, 8.0, "Стрибки з розведенням рук і ніг"),
    ("Віджимання", "груди", STRENGTH, 8.0, "Класичні віджимання від підлоги"),
    ("Присідання", "ноги", STRENGTH, 5.0, "Присідання з власною вагою"),
    ("Станова тяга", "спина", STRENGTH, 6.0, "Тяга штанги з підлоги"),
    ("Жим лежачи", "груди", STRENGTH, 6.0, "Жим штанги на горизонтальній лаві"),
    ("Підтягування", "спина", STRENGTH, 8.0, "Підтягування на перекладині"),
    ("Випади", "ноги", STRENGTH, 4.0, "Почергові випади вперед"),
    ("Скручування", "прес", STRENGTH, 3.8, "Скручування лежачи на спині"),
    ("Привітання сонцю", "все тіло", YOGA, 3.3, "Сур'я намаскар"),
    ("Поза воїна", "ноги", YOGA, 2.5, "Вірабхадрасана"),
    ("Поза дерева", "баланс", YOGA, 2.5, "Врікшасана"),
    ("Собака мордою вниз", "спина", YOGA, 2.5, "Адхо мукха шванасана"),
    ("Поза дитини", "спина", YOGA, 2.0, "Баласана, відновлення"),
]


def exercise(name: str, **volume: float) -> dict[str, Any]:
    return {"kind": "EXERCISE", "exercise": name, **volume}


def block(name: str, rounds: int, *children: dict[str, Any]) -> dict[str, Any]:
    return {"kind": "BLOCK", "name": name, "rounds": rounds, "children": list(children)}


def _cardio(level: FitnessLevel, rounds: int, run_min: float) -> dict[str, Any]:
    return {
        "name": workout_name("Кардіо-інтервали", level),
        "description": "Розминка, інтервали бігу та ходьби, заминка",
        "type": CARDIO,
        "difficulty": level,
        "items": [
            exercise("Швидка ходьба", duration_min=5),
            block(
                "Інтервали",
                rounds,
                exercise("Біг", duration_min=run_min),
                exercise("Швидка ходьба", duration_min=2),
            ),
            exercise("Скакалка", duration_min=rounds),
        ],
    }


def _strength(level: FitnessLevel, rounds: int, reps: int) -> dict[str, Any]:
    return {
        "name": workout_name("Силове коло", level),
        "description": "Колове тренування з власною вагою",
        "type": STRENGTH,
        "difficulty": level,
        "items": [
            block(
                "Коло",
                rounds,
                exercise("Віджимання", sets=1, reps=reps, duration_min=2),
                exercise("Присідання", sets=1, reps=reps + 5, duration_min=2),
                exercise("Випади", sets=1, reps=reps, duration_min=2),
            ),
            exercise("Скручування", sets=3, reps=reps, duration_min=5),
        ],
    }


def _yoga(level: FitnessLevel, rounds: int, hold_min: float) -> dict[str, Any]:
    return {
        "name": workout_name("Йога-потік", level),
        "description": "Плавна послідовність асан",
        "type": YOGA,
        "difficulty": level,
        "items": [
            exercise("Привітання сонцю", duration_min=5),
            block(
                "Потік",
                rounds,
                exercise("Поза воїна", duration_min=hold_min),
                exercise("Поза дерева", duration_min=hold_min),
                exercise("Собака мордою вниз", duration_min=hold_min),
            ),
            exercise("Поза дитини", duration_min=5),
        ],
    }


WORKOUTS: list[dict[str, Any]] = [
    _cardio(BEGINNER, rounds=4, run_min=2),
    _cardio(INTERMEDIATE, rounds=6, run_min=3),
    _cardio(ADVANCED, rounds=8, run_min=4),
    _strength(BEGINNER, rounds=2, reps=8),
    _strength(INTERMEDIATE, rounds=3, reps=12),
    _strength(ADVANCED, rounds=4, reps=15),
    _yoga(BEGINNER, rounds=2, hold_min=2),
    _yoga(INTERMEDIATE, rounds=3, hold_min=3),
    _yoga(ADVANCED, rounds=4, hold_min=4),
]
