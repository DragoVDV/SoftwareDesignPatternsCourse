# Матеріали для пояснювальної записки

Тут зібрано все, що потрібно для звіту за чеклистом із розділу 13 [SPEC.md](../../SPEC.md): діаграми, пояснення патернів із фрагментами коду, скриншоти та результати перевірок.

## 1. Завдання

Варіант 4 — фітнес-застосунок. Формулювання завдання наведено в розділі 1.2 [SPEC.md](../../SPEC.md).

## 2. Діаграми

| Діаграма | PNG | Джерело |
|---|---|---|
| Варіанти використання | [use_case.png](../diagrams/use_case.png) | [use_case.puml](../diagrams/use_case.puml) |
| Класи доменного шару (кольорами — GoF-патерни) | [class_diagram.png](../diagrams/class_diagram.png) | [class_diagram.puml](../diagrams/class_diagram.puml) |
| Шарова архітектура | [architecture.png](../diagrams/architecture.png) | [architecture.puml](../diagrams/architecture.puml) |
| ER-діаграма БД (15 таблиць) | [er_diagram.png](../diagrams/er_diagram.png) | [er_diagram.puml](../diagrams/er_diagram.puml) |
| Послідовність «Завершити тренування» | [sequence_complete_workout.png](../diagrams/sequence_complete_workout.png) | [sequence_complete_workout.puml](../diagrams/sequence_complete_workout.puml) |

Щоб перегенерувати PNG (потрібен лише Docker), виконайте в корені репозиторію:

```bash
MSYS_NO_PATHCONV=1 docker run --rm -e PLANTUML_LIMIT_SIZE=16384 \
  -v "$(pwd)/docs/diagrams:/data" plantuml/plantuml -tpng -charset UTF-8 /data/*.puml
```

### 2.1 Діаграма варіантів використання

Актори утворюють ієрархію: Гість → Користувач → Адміністратор, і кожен наступний успадковує можливості попереднього. Окремий актор «Планувальник» — системний: щохвилини він надсилає нагадування.

Зв'язки між варіантами використання:
- `<<include>>`: «Виконати тренування» завжди містить розрахунок калорій, а «Переглянути статистику» — звіт R1.
- `<<extend>>`: досягнення та прогрес челенджу з'являються лише за виконання умов.

### 2.2 Діаграма класів

Відповідно до розділу 5.3 специфікації діаграму оновлено:
- додано `WorkoutAssembler` (GRASP Pure Fabrication) і `InAppChannel`. Останній реалізує `NotificationChannel`, але не є адаптером, бо пише в таблицю `notifications`;
- слухачі мають назви `StatisticsListener`, `AchievementListener`, `ChallengeListener`. Рейтинг рахується сервісом на запит, тому окремого слухача для нього немає;
- типи записано в нотації Python (`list[...]`, `float | None`, `Self`);
- додатково показано Decorator `TransactionalListener`.

### 2.3 Шарова архітектура

Залежності спрямовані всередину: `api → services → domain`, а `services → repositories → models`. Шар `domain` імпортує лише стандартну бібліотеку. Порти домену (`typing.Protocol`, наприклад `WorkoutCatalog`, `ReportDataSource`, `MetricsProvider`) реалізуються в `services`, тобто дотримано принципу DIP. Збирає залежності `ServiceContainer`, який слугує composition root.

## 3. Стек технологій

Стек описано в розділі «Технології» кореневого [README](../../README.md#технології).

## 4. Патерни: пояснення та код

### Composite — `domain/workouts/components.py`

Тренування — це дерево. Листки `ExerciseItem` — окремі вправи, композити `CircuitBlock` — блоки, що повторюються `rounds` разів, а корінь — `Workout`. Клієнтський код викликає `duration_min()` чи `calculate_calories()` однаково для будь-якого вузла.

```python
class CircuitBlock(CompositeComponent):
    def duration_min(self) -> float:
        return super().duration_min() * self.rounds

    def calculate_calories(self, profile: ProfileData) -> float:
        return super().calculate_calories(profile) * self.rounds
```

### Strategy — `domain/workouts/calorie_strategies.py`, `domain/ranking/strategies.py`

Формула калорій залежить від типу тренування. Кожна формула є окремим класом зі спільним протоколом `CalorieStrategy`, тому в коді немає `if/else` на тип. Так само `RankingStrategy` визначає, за чим будується рейтинг: калорії, кількість тренувань чи серія днів.

```python
class StrengthCalorieStrategy:
    def calculate(self, item: ExerciseItem, profile: ProfileData) -> float:
        load_hours = item.total_reps * SECONDS_PER_REP / SECONDS_IN_HOUR
        return item.exercise.met_value * profile.weight_kg * load_hours + (
            KCAL_PER_REP * item.total_reps
        )
```

### Abstract Factory — `domain/workouts/factories.py`

Фабрика типу (`CardioWorkoutFactory`, `StrengthWorkoutFactory`, `YogaWorkoutFactory`) створює сімейство узгоджених об'єктів: тренування, його вправи й відповідну стратегію калорій. Вона ж перевіряє, що вправа належить до того ж типу. `WorkoutFactoryProvider` повертає потрібну фабрику за `WorkoutType`.

```python
def create_exercise_item(self, exercise, sets=None, reps=None, duration_min=None) -> ExerciseItem:
    if exercise.workout_type != self.workout_type:
        raise ValidationError(f"Exercise '{exercise.name}' is {exercise.workout_type}, ...")
    self._validate_volume(exercise.name, sets, reps, duration_min)
    return ExerciseItem(exercise, self.create_calorie_strategy(), sets, reps, duration_min)
```

### Builder + Director — `domain/programs/builder.py`, `domain/programs/generator.py`

`TrainingProgramBuilder` збирає програму покроково через fluent API. Перевірки (тривалість 1–12 тижнів, дні в межах програми, без дублікатів) виконуються в `build()`. `ProgramGenerator` у ролі Director'а визначає послідовність кроків для автогенерації за ціллю й рівнем.

```python
builder = (
    TrainingProgramBuilder()
    .name(name)
    .for_owner(owner_id)
    .goal(profile.goal)
    .duration_weeks(GENERATED_PROGRAM_WEEKS)
)
...
builder.add_workout(week, day, options[index % len(options)])
return builder.build()
```

### Observer — `domain/events/`

`WorkoutEventPublisher` розсилає `WorkoutCompletedEvent` незалежним слухачам. Помилка одного слухача не зупиняє інших і не скасовує вже збережене тренування.

```python
def publish(self, event: WorkoutCompletedEvent) -> list[Exception]:
    errors: list[Exception] = []
    for listener in self._listeners:
        try:
            listener.on_workout_completed(event)
        except Exception as error:
            logger.exception("Listener %s failed", type(listener).__name__)
            errors.append(error)
    return errors
```

### Adapter — `domain/notifications/adapters.py`, `core/clients.py`

Зовнішні клієнти мають різні інтерфейси: `SmtpMailClient.send_mail(to, subject, html)` і `PushMessagingClient.send_to_token(token, payload)`. Адаптери зводять їх до єдиного `NotificationChannel.send(recipient, message)`, з яким працює `NotificationService`.

```python
class EmailChannelAdapter:
    def send(self, recipient: Recipient, message: str) -> None:
        html = f"<p>Привіт, {escape(recipient.display_name)}!</p><p>{escape(message)}</p>"
        self._client.send_mail(to=recipient.email, subject=EMAIL_SUBJECT, html=html)
```

### Template Method — `domain/reports/base.py`

Метод `generate()` фіксує алгоритм «зібрати → агрегувати → оформити». Підкласи R1–R3 реалізують лише кроки. Перевизначити сам шаблонний метод не можна: це забороняє `__init_subclass__`.

```python
@final
def generate(self, period: DatePeriod) -> Report:
    data = self.collect_data(period)
    rows = self.aggregate(data, period)
    return self.format(rows, period)
```

### Facade — `services/workout_session_facade.py`

Один виклик `complete_workout()` приховує роботу кількох підсистем: бібліотеки та Assembler'а, розрахунку калорій, збереження журналу й публікації події. Роутер `POST /api/sessions` складається з одного рядка.

```python
record, workout = self._library.load_workout(workout_id)
duration, calories = self._measure(user, workout, actual_duration_min)
log = WorkoutLog(user_id=user.id, workout_id=record.id, ...)
self._logs.add(log)
self._logs.commit()
self._publisher.publish(WorkoutCompletedEvent(...))
```

### Decorator (додатково) — `services/listener_support.py`

`TransactionalListener` обгортає будь-якого слухача з тим самим інтерфейсом. Якщо слухач падає, декоратор відкочує його незавершені зміни в БД, тож наступні слухачі отримують чисту сесію.

## 5. Скриншоти

Знято автоматично Playwright зі стеку `docker compose up` (PostgreSQL, nginx). Файли лежать у [screenshots/](screenshots).

| Файл | Що показано |
|---|---|
| `01_login.png` | вхід |
| `02_dashboard.png` | головна: статистика тижня, наступне тренування, досягнення |
| `03_profile.png` | профіль, ІМТ, історія ваги |
| `04_library.png`, `05_workout.png` | бібліотека з фільтрами, дерево тренування (Composite) |
| `06_workout_completed.png` | результат «Завершити тренування» (Facade) |
| `07_programs.png`, `08_program_calendar.png` | програми та календар тижнів (Builder) |
| `09_progress.png` | звіт R1 із графіком та історія тренувань |
| `10_achievements.png` … `13_reminders.png` | досягнення, рейтинг, челенджі, нагадування |
| `14_notifications.png` | дзвіночок сповіщень (Observer → InAppChannel) |
| `15_forbidden_for_user.png` | сторінка 403 для користувача в адмін-розділі |
| `16_mobile_dashboard.png`, `17_mobile_menu.png` | адаптивна верстка, ширина 360 px |
| `20_…` – `27_…` | адмін-панель: вправи, тренування, редактор блоків, досягнення, челенджі, користувачі, звіти R2/R3 |
| `30_swagger.png` | Swagger UI |

## 6. Результати перевірок

- [backend_tests.txt](backend_tests.txt): 215 тестів pytest, загальне покриття 99,4 %, доменного шару — 100 % (вимоги: ≥ 80 % і ≥ 90 %).
- [frontend_tests.txt](frontend_tests.txt): 44 тести Vitest.
- [database.txt](database.txt): таблиці PostgreSQL після міграцій і seed-дані.
- `black --check`, `mypy --strict`, `eslint`, `prettier --check`, `tsc` проходять без помилок; їх запускає pre-commit на кожен коміт.
