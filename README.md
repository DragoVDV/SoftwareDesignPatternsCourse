# FitApp — фітнес-застосунок

Курсова робота з дисципліни «Документування та патерни проєктування програмного забезпечення», варіант 4.

FitApp допомагає складати програми тренувань, рахувати спалені калорії, відстежувати прогрес і вагу, отримувати досягнення, змагатися в рейтингу й челенджах та отримувати нагадування. Адміністратор керує бібліотекою вправ і тренувань, досягненнями, челенджами, користувачами та переглядає звіти.

- Специфікація: [SPEC.md](SPEC.md)
- Правила коду: [CODE_STYLE.md](CODE_STYLE.md)
- Діаграми (PlantUML + PNG): [docs/diagrams](docs/diagrams)
- Матеріали для звіту: [docs/report](docs/report/README.md)

## Технології

| Частина | Стек |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2, Alembic, Pydantic v2, PyJWT, bcrypt, APScheduler |
| База даних | PostgreSQL 16 (у тестах — SQLite in-memory) |
| Frontend | React 18, TypeScript, Vite, React Router, TanStack Query, Recharts |
| Якість | pytest + coverage, black, mypy (strict), ESLint, Prettier, Vitest + Testing Library, pre-commit |
| Інфраструктура | Docker Compose: `db`, `backend`, `frontend` (nginx) |

## Швидкий старт (Docker)

Потрібен лише Docker Desktop.

```bash
docker compose up --build
```

| Сервіс | Адреса |
|---|---|
| Веб-застосунок | http://localhost:3000 |
| Swagger (документація API) | http://localhost:8000/docs |
| API напряму | http://localhost:8000/api |
| PostgreSQL | `localhost:5432`, БД/користувач/пароль `fitapp` |

Під час старту backend застосовує міграції (`alembic upgrade head`) і запускає `scripts/seed.py`. Скрипт створює адміністратора, 19 вправ, 9 тренувань (усі типи × рівні), 5 досягнень і 3 челенджі.

**Обліковий запис адміністратора:** `admin@fitapp.dev` / `admin12345`. Змінити його можна змінними `ADMIN_EMAIL` і `ADMIN_PASSWORD`. Звичайного користувача створіть через сторінку «Реєстрація».

Змінні оточення backend (див. `backend/app/core/config.py`):

| Змінна | Призначення | За замовчуванням |
|---|---|---|
| `DATABASE_URL` | рядок підключення SQLAlchemy | SQLite-файл |
| `JWT_SECRET` | ключ підпису токенів | `change-me-in-production` |
| `JWT_EXPIRE_MINUTES` | час життя токена | 1440 |
| `NOTIFICATIONS_DRY_RUN` | лише логувати email/push замість відправлення | `true` |
| `SCHEDULER_ENABLED` | запускати планувальник нагадувань | `false` (у compose `true`) |
| `REMINDER_TIMEZONE` | часовий пояс нагадувань | `Europe/Kyiv` |
| `CORS_ORIGINS` | дозволені origin через кому | `http://localhost:5173` |

## Локальна розробка

### Backend

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate        # Windows (Git Bash); Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
alembic upgrade head                 # за замовчуванням — SQLite-файл fitapp.db
python -m scripts.seed
uvicorn app.main:app --reload        # http://localhost:8000/docs
```

Для PostgreSQL достатньо запустити `docker compose up db` і задати `DATABASE_URL=postgresql+psycopg://fitapp:fitapp@localhost:5432/fitapp`.

### Frontend

```bash
cd frontend
npm install
npm run dev                          # http://localhost:5173, /api проксується на :8000
```

### Перевірки якості

```bash
# backend
cd backend
python -m pytest                     # 215 тестів, покриття ≥ 80 % (фактично 99 %, domain — 100 %)
black --check .
python -m mypy app

# frontend
cd frontend
npm test                             # 44 тести (Vitest + Testing Library)
npm run lint && npm run typecheck && npm run format:check
npm run build

# усе разом перед комітом
pre-commit install
pre-commit run --all-files
```

Хук pre-commit також перевіряє, що жоден `.py`/`.ts`/`.tsx` файл не перевищує 200 рядків.

## Структура репозиторію

```
backend/
  app/
    api/            роутери FastAPI, залежності, мапінг доменних помилок у HTTP-статуси
    services/       сценарії використання, Facade, ServiceContainer, адаптери портів домену
    domain/         бізнес-логіка та GoF-патерни (лише стандартна бібліотека)
    repositories/   доступ до даних (SQLAlchemy)
    models/         ORM-моделі 15 таблиць
    schemas/        Pydantic-схеми запитів і відповідей
    core/           конфігурація, БД, JWT, bcrypt, SMTP/push клієнти
    scheduler.py    APScheduler: щохвилинна перевірка нагадувань
  alembic/          міграції
  scripts/          seed-дані
  tests/            unit (domain) та integration (API) тести
frontend/
  src/api/          типізований API-клієнт
  src/queries/      хуки TanStack Query
  src/pages/        сторінки користувача та адміністратора
  src/components/   спільні компоненти (графік звіту, дерево тренування, дзвіночок)
docs/diagrams/      UML-діаграми (.puml + .png)
docs/report/        скриншоти, результати тестів, матеріал для пояснювальної записки
```

## GoF-патерни

| Патерн | Де в коді | Навіщо |
|---|---|---|
| Composite | `domain/workouts/components.py` | тренування — дерево вправ і блоків; тривалість і калорії рахуються однаково для будь-якого вузла |
| Strategy (калорії) | `domain/workouts/calorie_strategies.py` | окремі формули для кардіо, силових і йоги без `if/else` |
| Abstract Factory | `domain/workouts/factories.py` | тренування і його стратегія калорій завжди узгоджені за типом |
| Builder + Director | `domain/programs/builder.py`, `generator.py` | покрокова побудова програми з валідацією в `build()` та автогенерація за ціллю |
| Observer | `domain/events/` | подія «тренування завершено» → статистика, досягнення, челенджі |
| Strategy (рейтинг) | `domain/ranking/strategies.py` | рейтинг за калоріями, кількістю тренувань або серією днів |
| Adapter | `domain/notifications/adapters.py` + `core/clients.py` | SMTP і push-клієнти приведено до єдиного `NotificationChannel` |
| Template Method | `domain/reports/base.py` | звіти R1–R3: спільний алгоритм `generate()`, різні кроки |
| Facade | `services/workout_session_facade.py` | одна точка входу для сценарію «завершити тренування» |
| Decorator (додатково) | `services/listener_support.py` | `TransactionalListener` ізолює збій слухача відкатом транзакції |

Сценарій взаємодії патернів показано на діаграмі [sequence_complete_workout.png](docs/diagrams/sequence_complete_workout.png).

## Ролі та доступ

- **Гість** може зареєструватися, увійти й переглянути публічну бібліотеку через API.
- **Користувач** має доступ до профілю, програм, тренувань, прогресу, досягнень, рейтингу, челенджів, нагадувань і сповіщень. Він бачить лише власні дані.
- **Адміністратор** має все те саме, плюс розділ `/admin/*`: вправи, тренування з редактором блоків, досягнення, челенджі, користувачі та звіти R2/R3. Звичайний користувач на цих сторінках отримує сторінку 403.
