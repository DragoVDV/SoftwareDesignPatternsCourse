# FitApp — Implementation Specification

Coursework for the course "Software Documentation and Design Patterns".
Variant 4 — **Fitness App**: a web application for planning workouts and tracking progress.

This document describes **what** to build. **How** to write the code is covered in [CODE_STYLE.md](CODE_STYLE.md).

---

## Contents

1. [Goal and scope](#1-goal-and-scope)
2. [Tech stack](#2-tech-stack)
3. [Architecture](#3-architecture)
4. [Repository structure](#4-repository-structure)
5. [GoF patterns: what and where](#5-gof-patterns-what-and-where)
6. [Database schema](#6-database-schema)
7. [Functional modules](#7-functional-modules)
8. [REST API](#8-rest-api)
9. [Frontend](#9-frontend)
10. [Non-functional requirements](#10-non-functional-requirements)
11. [Implementation plan (stages)](#11-implementation-plan-stages)
12. [Definition of Done](#12-definition-of-done)
13. [Report checklist](#13-report-checklist)

---

## 1. Goal and scope

### 1.1 Requirements from the assignment (all variants)

- A Use Case diagram and a UML class diagram of the whole system.
- Use of **GoF patterns**, designed so that they work together.
- Extra credit: architectural styles, GRASP, SOLID.
- Data is stored in a **database**.
- **REST API** + a web user interface.
- An **admin section** for managing the core entities.
- The project is on **GitHub** with **its own commit history**.

### 1.2 Variant 4 features

| # | Feature | Module (section 7) |
|---|---|---|
| F1 | Registration, profile (gender, age, weight, height) | 7.1 |
| F2 | Workout library (cardio, strength, yoga) | 7.2 |
| F3 | Personal training programs | 7.3 |
| F4 | Statistics: calories burned, exercises completed, weight change | 7.4 |
| F5 | Workout reminders | 7.6 |
| F6 | Achievements, leaderboards, challenges | 7.5 |
| R1 | Report: user progress chart | 7.7 |
| R2 | Report: most popular workouts | 7.7 |
| R3 | Report: average user activity over a period | 7.7 |

### 1.3 Out of scope

- A native mobile app (responsive web only).
- Real push notification delivery. The push adapter is implemented but only logs messages in dev mode.
- Payments, subscriptions.

---

## 2. Tech stack

| Layer | Technology | Purpose |
|---|---|---|
| Backend | Python 3.12, **FastAPI** | REST API |
| ORM | **SQLAlchemy 2.0** | models and database queries |
| Migrations | **Alembic** | database schema versioning |
| Validation | **Pydantic v2** | request and response schemas |
| Database | **PostgreSQL 16** (SQLite for tests) | data storage |
| Auth | JWT (PyJWT) + bcrypt | login, USER / ADMIN roles |
| Scheduler | APScheduler | scheduled reminders |
| Tests (backend) | pytest, pytest-cov, httpx | unit and integration tests |
| Quality (backend) | black, mypy | formatting, static typing |
| Frontend | **React 18 + TypeScript + Vite** | user interface |
| Routing / data | React Router, TanStack Query | pages, API requests |
| Charts | Recharts | progress, reports |
| Tests (frontend) | Vitest + React Testing Library | components, hooks |
| Quality (frontend) | Prettier, ESLint, `tsc --strict` | formatting, linting, types |
| Infrastructure | Docker Compose | PostgreSQL + backend + frontend with one command |

---

## 3. Architecture

### 3.1 Layered backend architecture

```
 HTTP request
     │
 ┌───▼────────────┐
 │ api/routers    │  accepts the request, validates via schemas, calls a service
 └───┬────────────┘
 ┌───▼────────────┐
 │ services       │  use cases, Facade
 └───┬────────────┘
 ┌───▼────────────┐
 │ domain         │  business logic, GoF patterns; knows nothing about HTTP or the DB
 └───┬────────────┘
 ┌───▼────────────┐
 │ repositories   │  all database queries
 └───┬────────────┘
 ┌───▼────────────┐
 │ models         │  ORM models = tables
 └────────────────┘
```

**Dependency rule:** a layer may only call layers **below** it. `domain` does not import `api`, `services`, or FastAPI.
Services receive repositories and domain objects through the constructor (Dependency Injection via `Depends`).

### 3.2 Principles to show in the report

| Principle | Where it shows up |
|---|---|
| **S** — Single Responsibility | each layer and each class has one responsibility; files ≤ 200 lines |
| **O** — Open/Closed | a new calorie formula / ranking / report / listener = a new class, no changes to existing code |
| **L** — Liskov Substitution | any strategy / factory / channel can replace its base type |
| **I** — Interface Segregation | narrow protocols: `CalorieStrategy`, `WorkoutEventListener`, `NotificationChannel` |
| **D** — Dependency Inversion | services depend on abstractions (`Protocol`/`ABC`); concrete implementations are injected |
| GRASP **Controller** | routers and `WorkoutSessionFacade` |
| GRASP **Information Expert** | `Workout` calculates its own calories and duration |
| GRASP **Creator** | factories and the Builder create objects because they have all the required data |
| GRASP **Pure Fabrication** | repositories, `WorkoutAssembler` (ORM → domain tree) |
| GRASP **Low Coupling / High Cohesion** | Observer decouples the event source from the reactions to it |

---

## 4. Repository structure

```
fitapp/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/                 # config, database, security (JWT, passwords)
│   │   ├── models/               # ORM models
│   │   ├── schemas/              # Pydantic schemas
│   │   ├── repositories/         # database access
│   │   ├── domain/
│   │   │   ├── workouts/         # Composite, Strategy (calories), Abstract Factory, Assembler
│   │   │   ├── programs/         # Builder, Director
│   │   │   ├── events/           # Observer
│   │   │   ├── ranking/          # Strategy (leaderboards)
│   │   │   ├── notifications/    # Adapter
│   │   │   └── reports/          # Template Method
│   │   ├── services/             # Facade, use cases
│   │   ├── api/
│   │   │   ├── deps.py           # dependencies: DB session, current user, role check
│   │   │   └── routers/
│   │   └── scheduler.py          # runs reminders
│   ├── alembic/
│   ├── scripts/seed.py           # initial data: exercises, workouts, achievements, admin
│   ├── tests/
│   │   ├── unit/                 # domain layer, no DB
│   │   └── integration/          # API + DB (SQLite)
│   ├── pyproject.toml            # black, mypy, pytest settings
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/                  # API client, one file per resource
│   │   ├── components/
│   │   ├── context/              # AuthContext
│   │   ├── hooks/
│   │   ├── pages/
│   │   ├── pages/admin/
│   │   └── types/
│   └── Dockerfile
├── docs/
│   ├── diagrams/                 # .puml + exported .png
│   └── report/                   # screenshots, report material
├── docker-compose.yml
├── SPEC.md                       # this file
├── CODE_STYLE.md
└── README.md                     # how to run the project
```

---

## 5. GoF patterns: what and where

| Pattern | Category | Classes (roles) | Location | Problem it solves |
|---|---|---|---|---|
| **Composite** | structural | `WorkoutComponent` (Component), `ExerciseItem` (Leaf), `Workout`, `CircuitBlock` (Composite) | `domain/workouts/` | a workout is a tree of exercises and blocks; duration and calories are computed the same way for any node |
| **Strategy** | behavioral | `CalorieStrategy` → `Cardio-`, `Strength-`, `YogaCalorieStrategy` | `domain/workouts/` | different calorie formulas without `if/else` on the type |
| **Strategy** | behavioral | `RankingStrategy` → `Calories-`, `WorkoutCount-`, `StreakRanking` | `domain/ranking/` | different kinds of leaderboard |
| **Abstract Factory** | creational | `WorkoutTypeFactory` → `Cardio-`, `Strength-`, `YogaWorkoutFactory`; `WorkoutFactoryProvider` | `domain/workouts/` | a workout and its calorie strategy always match by type |
| **Builder** | creational | `TrainingProgramBuilder` (Builder), `ProgramGenerator` (Director), `TrainingProgram` (Product) | `domain/programs/` | step-by-step construction of a program with validation in `build()` |
| **Observer** | behavioral | `WorkoutEventPublisher` (Subject), `WorkoutEventListener` (Observer); `StatisticsListener`, `AchievementListener`, `ChallengeListener` | `domain/events/` | one "workout completed" event → independent reactions |
| **Adapter** | structural | `NotificationChannel` (Target), `EmailChannelAdapter`, `PushChannelAdapter` (Adapter), SMTP client / push client (Adaptee); `InAppChannel` | `domain/notifications/` | external services are brought to a single interface |
| **Template Method** | behavioral | `ReportGenerator.generate()` → `UserProgressReport`, `PopularWorkoutsReport`, `AverageActivityReport` | `domain/reports/` | same report algorithm (collect → aggregate → format), different steps |
| **Facade** | structural | `WorkoutSessionFacade.complete_workout()` | `services/` | one simple entry point for a use case that touches several subsystems |

### 5.1 How the patterns work together ("complete a workout" scenario)

1. `POST /api/sessions` → the router calls the **Facade** `complete_workout()`.
2. The facade uses `WorkoutAssembler` to build the **Composite** tree from the DB. The concrete workout and its strategy were created earlier by the **Abstract Factory**.
3. `workout.calculate_calories(profile)` traverses the tree recursively; each leaf computes calories via a **Strategy**.
4. The facade saves a `WorkoutLog` and publishes an event to the **Observer**.
5. `AchievementListener` awards achievements and sends a notification through an **Adapter**. `ChallengeListener` updates challenge progress.
6. Leaderboards (**Strategy**) and reports (**Template Method**) later read `workout_logs`.

### 5.2 Implementation in Python

- Abstractions use `abc.ABC` (when there is shared logic, as in Template Method and Composite) or `typing.Protocol` (pure interfaces: strategies, listeners, channels).
- Domain classes **do not inherit** from ORM models. A separate assembler class converts ORM → domain.

### 5.3 What to update in the class diagram

- Add `WorkoutAssembler` (Pure Fabrication).
- Add `InAppChannel` as an implementation of `NotificationChannel` (not an adapter, since it writes to the `notifications` table).
- Rename listeners to `...Listener` to match the code; the leaderboard is computed by a service on request, not by a listener.
- Optionally, use Python notation for types (`list[...]`, `date`, `float`).

---

## 6. Database schema

15 tables. ER diagram — `docs/diagrams/er_diagram` (export a PNG for the report).

| Table | Key fields | Relationships |
|---|---|---|
| `users` | id, email (UK), password_hash, display_name, role, created_at | 1:0..1 `user_profiles`, 1:N most tables |
| `user_profiles` | user_id (FK, UK), gender, birth_date, height_cm, weight_kg, goal, level | → `users` |
| `weight_entries` | user_id, date, weight_kg | → `users` |
| `exercises` | name (UK), muscle_group, workout_type, met_value, description | 1:N `workout_items` |
| `workouts` | name, description, type, difficulty, is_public, created_by_id | 1:N `workout_items` |
| `workout_items` | workout_id, **parent_id (self FK)**, position, kind (EXERCISE/BLOCK), exercise_id, sets, reps, duration_min, name, rounds | tree for Composite |
| `training_programs` | owner_id, name, goal, weeks, created_at | 1:N `program_days` |
| `program_days` | program_id, week_number, day_of_week (0–6), workout_id | → `workouts` |
| `workout_logs` | user_id, workout_id, completed_at, duration_min, calories_burned | source for statistics, leaderboards, and reports |
| `achievements` | code (UK), title, description, metric, threshold | 1:N `user_achievements` |
| `user_achievements` | user_id, achievement_id, earned_at; UK(user_id, achievement_id) | M:N users–achievements |
| `challenges` | title, description, metric, target_value, start_date, end_date | 1:N `challenge_participations` |
| `challenge_participations` | user_id, challenge_id, progress, completed, joined_at; UK(user_id, challenge_id) | M:N users–challenges |
| `reminders` | user_id, day_of_week, time, channel, active | → `users` |
| `notifications` | user_id, message, is_read, created_at | → `users` |

**Enums:** `Role`, `Gender`, `FitnessGoal`, `FitnessLevel`, `WorkoutType`, `WorkoutItemKind`, `Metric` (WORKOUT_COUNT, TOTAL_CALORIES, TOTAL_MINUTES, STREAK_DAYS), `ChannelType` (EMAIL, PUSH, IN_APP).

**Indexes:** `users.email`, `workouts.type`, `workout_logs(user_id, completed_at)`, `workout_logs(workout_id)`.

---

## 7. Functional modules

Each module: scenarios → business rules → acceptance criteria. The acceptance criteria are the basis for tests.

### 7.1 Users and profile (F1)

**Scenarios**
- A guest registers (email, password, name) and logs in, receiving a JWT.
- A user fills in or edits their profile: gender, date of birth, height, weight, goal, level.
- A user records their current weight. The entry appears in the history and `user_profiles.weight_kg` is updated.

**Rules**
- Email is unique; password ≥ 8 characters; only the bcrypt hash is stored.
- Height 100–250 cm, weight 30–300 kg, age 12–100 years.
- Age and BMI are computed, not stored.

**Acceptance criteria**
- [ ] Registering again with the same email → 409.
- [ ] Login with a wrong password → 401.
- [ ] Request to a 👤 endpoint without a token → 401; to a 🔑 endpoint with a regular role → 403.
- [ ] Invalid profile values → 422 with a description of the field.

### 7.2 Workout library (F2)

**Scenarios**
- Anyone can browse workouts with filters by type and difficulty.
- The workout page shows the tree (blocks → exercises), total duration, and estimated calories. For a logged-in user, calories are computed from their profile; for a guest, from an average profile (70 kg).
- An admin creates, edits, and deletes exercises and workouts.

**Rules**
- A workout is created only through `WorkoutFactoryProvider` → the matching factory.
- An exercise in a workout has the same `workout_type` as the workout.
- A `BLOCK` has `rounds ≥ 1` and at least one child exercise.

**Calorie formulas (Strategy)**
- Cardio: `MET × weight_kg × hours`.
- Strength: `MET × weight_kg × (sets × reps × 3 s) / 3600 + 0.1 kcal per rep` (simplified, can be refined).
- Yoga: `MET × weight_kg × hours × 0.9`.
- A block's duration and calories = sum of its children × `rounds`.

**Acceptance criteria**
- [ ] Workout calories = sum of leaf calories, taking rounds into account (unit test on a tree with a nested block).
- [ ] Each factory returns a workout with the correct strategy.
- [ ] Adding an exercise of a different type → 422.

### 7.3 Training programs (F3)

**Scenarios**
- A user creates a program manually: name, goal, number of weeks, workouts per day.
- A user generates a program automatically from their profile.

**Generation rules (Director)**

| Goal | Weekly split |
|---|---|
| LOSE_WEIGHT | 3 cardio + 1 strength |
| BUILD_MUSCLE | 3 strength + 1 cardio |
| ENDURANCE | 3 cardio + 1 yoga |
| FLEXIBILITY | 3 yoga + 1 cardio |

- Workout difficulty = the user's level.
- BEGINNER: 3 days per week, INTERMEDIATE: 4, ADVANCED: 5.
- Duration: 4 weeks.

**Builder rules**
- `build()` raises an error if there is no name or owner, `weeks ∉ [1, 12]`, there are no days, or a day is outside `weeks`.
- At most one workout per day.

**Acceptance criteria**
- [ ] Generating without a profile → 400 with a hint to fill in the profile.
- [ ] The generated program matches the table for each goal (parametrized test).
- [ ] The Builder raises `ValueError` when required fields are missing.

### 7.4 Workout sessions and statistics (F4)

**Scenarios**
- A user completes a workout, optionally with the actual duration. The system calculates calories and saves a log.
- A user sees statistics for a period: number of workouts, minutes, calories, number of exercises completed, weight change.

**Rules**
- If the actual duration differs from the planned one, calories are scaled proportionally.
- After the log is saved, a `WorkoutCompletedEvent` is published.
- A streak is the number of consecutive days, ending today or yesterday, with at least one workout.

**Acceptance criteria**
- [ ] `POST /sessions` creates a log and calls all listeners (test with a fake listener).
- [ ] An error in one listener does not break the others and does not roll back the log (the error is logged).
- [ ] Statistics for an empty period return zeros, not an error.

### 7.5 Social features (F6)

**Achievements**
- The catalog is managed by the admin. Examples: "First workout" (WORKOUT_COUNT ≥ 1), "10 workouts", "5000 kcal", "7-day streak".
- After each workout, `AchievementListener` checks achievements not yet earned and awards those whose condition is met, plus a notification.

**Leaderboards**
- `GET /leaderboard?by=calories|workouts|streak&period=week|month|all`.
- Top 20 + the current user's position.

**Challenges**
- The admin creates a challenge: metric, target, dates.
- A user can join while the challenge is active.
- `ChallengeListener` adds the workout's contribution to progress (if it falls within the dates). When the target is reached, it sets `completed = true` and sends a notification.

**Acceptance criteria**
- [ ] An achievement is never awarded twice.
- [ ] A workout outside the challenge dates is not counted.
- [ ] Joining a finished challenge → 400; joining again → 409.
- [ ] The leaderboard orders users correctly for each strategy.

### 7.6 Reminders and notifications (F5)

**Scenarios**
- A user creates a reminder: day of week, time, channel (EMAIL / PUSH / IN_APP).
- Every minute the scheduler finds active reminders for the current day and minute and sends them through `NotificationService`.
- IN_APP notifications are visible in the UI with an unread counter.

**Rules**
- `NotificationService` picks the channel by `ChannelType`; channels are registered at application startup.
- In dev mode, the Email and Push adapters write to the log instead of actually sending (setting `NOTIFICATIONS_DRY_RUN=true`).

**Acceptance criteria**
- [ ] Each adapter calls its Adaptee with correctly converted arguments (test with a mock).
- [ ] An inactive reminder is not sent.
- [ ] A user cannot see or edit other users' reminders (→ 404).

### 7.7 Reports (R1–R3)

| Report | Visible to | Data | Presentation |
|---|---|---|---|
| User progress | the user themselves | weight by date, calories and minutes by week | line + bar chart |
| Most popular workouts | admin | top 10 by number of completions over the period, with type and average calories | table + bar chart |
| Average activity | admin | for each week of the period: active users, workouts per user, minutes per user | line chart + table |

**Rules**
- All reports inherit from `ReportGenerator`; the `generate()` method is not overridden.
- The response has a single format: `{ title, period, columns, rows, chart }`.
- Default period is the last 30 days; maximum is 1 year.

**Acceptance criteria**
- [ ] Each report has a test on prepared data that checks the numbers.
- [ ] Period with `from > to` → 422.

### 7.8 Admin panel

- CRUD for exercises, workouts (with a block tree editor), achievements, challenges.
- A list of users with role management.
- Reports R2 and R3.
- An admin cannot remove the ADMIN role from themselves.

---

## 8. REST API

Prefix `/api`. Access: 🌐 everyone, 👤 authenticated user, 🔑 admin. Documentation is generated automatically (`/docs`, Swagger UI).

### Auth and profile
| Method | Path | Description | Access |
|---|---|---|---|
| POST | `/auth/register` | Register | 🌐 |
| POST | `/auth/login` | Log in → JWT | 🌐 |
| GET | `/me` | Current user + profile | 👤 |
| PUT | `/me/profile` | Create / update profile | 👤 |
| GET | `/me/weight` | Weight history | 👤 |
| POST | `/me/weight` | Record weight | 👤 |

### Library
| Method | Path | Description | Access |
|---|---|---|---|
| GET | `/exercises` | Exercises (`?type=`) | 🌐 |
| GET | `/workouts` | Workouts (`?type=&difficulty=`) | 🌐 |
| GET | `/workouts/{id}` | Workout with tree, duration, calories | 🌐 |

### Programs
| Method | Path | Description | Access |
|---|---|---|---|
| GET | `/programs` | My programs | 👤 |
| POST | `/programs` | Create manually | 👤 |
| POST | `/programs/generate` | Generate from profile | 👤 |
| GET | `/programs/{id}` | Program with schedule | 👤 |
| DELETE | `/programs/{id}` | Delete | 👤 |

### Sessions and statistics
| Method | Path | Description | Access |
|---|---|---|---|
| POST | `/sessions` | Complete a workout | 👤 |
| GET | `/sessions` | Workout history (paginated) | 👤 |
| GET | `/stats/me` | Statistics for a period | 👤 |

### Social
| Method | Path | Description | Access |
|---|---|---|---|
| GET | `/achievements` | All achievements + those I earned | 👤 |
| GET | `/leaderboard` | Leaderboard (`?by=&period=`) | 👤 |
| GET | `/challenges` | Active challenges | 👤 |
| GET | `/challenges/{id}` | Challenge + my progress | 👤 |
| POST | `/challenges/{id}/join` | Join | 👤 |

### Reminders and notifications
| Method | Path | Description | Access |
|---|---|---|---|
| GET / POST | `/reminders` | List / create | 👤 |
| PUT / DELETE | `/reminders/{id}` | Update / delete | 👤 |
| GET | `/notifications` | My notifications | 👤 |
| PATCH | `/notifications/{id}/read` | Mark as read | 👤 |

### Reports
| Method | Path | Description | Access |
|---|---|---|---|
| GET | `/reports/progress/me` | User progress | 👤 |
| GET | `/reports/popular-workouts` | Most popular workouts (`?from=&to=`) | 🔑 |
| GET | `/reports/average-activity` | Average activity (`?from=&to=`) | 🔑 |

### Admin
| Method | Path | Description | Access |
|---|---|---|---|
| POST / PUT / DELETE | `/admin/exercises[/{id}]` | Exercises | 🔑 |
| POST / PUT / DELETE | `/admin/workouts[/{id}]` | Workouts | 🔑 |
| POST / PUT / DELETE | `/admin/achievements[/{id}]` | Achievements | 🔑 |
| POST / PUT / DELETE | `/admin/challenges[/{id}]` | Challenges | 🔑 |
| GET | `/admin/users` | Users | 🔑 |
| PATCH | `/admin/users/{id}/role` | Change role | 🔑 |

### General API rules
- JSON, `snake_case` field names.
- Errors in the format `{ "detail": "message" }`; codes: 400 business error, 401, 403, 404, 409 conflict, 422 validation.
- Paginated lists: `?limit=20&offset=0`, response `{ items, total }`.
- Dates in ISO 8601.

---

## 9. Frontend

### 9.1 User pages
| Page | Path | Content |
|---|---|---|
| Login / Register | `/login`, `/register` | forms |
| Dashboard | `/` | this week's stats, next workout from the program, streak, latest achievements |
| Profile | `/profile` | profile form, weight entry, BMI |
| Library | `/workouts` | cards with filters |
| Workout | `/workouts/:id` | exercise tree, duration, calories, "Complete" button |
| My programs | `/programs` | list, "Create", "Generate" |
| Program | `/programs/:id` | calendar of weeks and days |
| Progress | `/progress` | charts (report R1), workout history |
| Achievements | `/achievements` | earned and locked |
| Leaderboard | `/leaderboard` | metric and period switcher |
| Challenges | `/challenges` | list, progress bar, "Join" |
| Reminders | `/reminders` | list and form |
| Notifications | bell in the header | dropdown list, counter |

### 9.2 Admin (`/admin/*`, ADMIN only)
Exercises, Workouts (with block editor), Achievements, Challenges, Users, Reports (R2, R3).

### 9.3 Rules
- Protected routes: no token → `/login`; admin section without the role → 403 page.
- Every request goes through a TanStack Query hook; loading and error states are always shown.
- Responsive layout (mobile widths from 360 px).

---

## 10. Non-functional requirements

- **One-command startup:** `docker compose up --build`; initial data from `scripts/seed.py`.
- **Security:** passwords hashed with bcrypt; secrets via environment variables; users only see their own data.
- **Tests:** backend coverage ≥ 80 %, domain layer ≥ 90 %.
- **Code quality:** black, mypy, ESLint, Prettier pass with no errors (see CODE_STYLE.md).
- **API documentation:** Swagger at `/docs` with endpoint descriptions.

---

## 11. Implementation plan (stages)

Each stage ends with green tests and linters, then a **commit** (or several). This is how the commit history on GitHub is built.

| # | Stage | Result |
|---|---|---|
| 0 | Initialization | repository, structure, pyproject, black/mypy/pytest, pre-commit, docker-compose, README stub |
| 1 | Core | config, DB, Alembic, models for all tables, first migration |
| 2 | Auth | registration, login, JWT, roles, `/me`, profile, weight |
| 3 | Library | Composite, calorie Strategy, Abstract Factory, Assembler; library endpoints; admin CRUD; seed |
| 4 | Programs | Builder, Director, program endpoints |
| 5 | Sessions | Facade, Observer, `/sessions`, statistics |
| 6 | Social | achievements, challenges, leaderboard (Strategy) |
| 7 | Notifications | Adapters, NotificationService, reminders, scheduler |
| 8 | Reports | Template Method, 3 reports |
| 9 | Frontend: base | Vite, routing, auth, layout, API client |
| 10 | Frontend: user | all pages from section 9.1 |
| 11 | Frontend: admin | section 9.2 |
| 12 | Final | README, updated diagrams (PNG), screenshots, report |

---

## 12. Definition of Done

A task is done when:

- [ ] The functionality meets the acceptance criteria from section 7.
- [ ] Tests are written for the functionality (happy path + error cases) and all pass.
- [ ] `black --check`, `mypy` (frontend: `eslint`, `prettier --check`, `tsc`) — no errors.
- [ ] No file exceeds 200 lines.
- [ ] A new endpoint is visible in Swagger with a description.
- [ ] If a pattern or domain class was added, the class diagram is updated.
- [ ] A commit with a meaningful message has been made.

---

## 13. Report checklist

1. [ ] Title page
2. [ ] Assignment (section 1.2 of this file)
3. [ ] Use Case diagram with explanations
4. [ ] Class diagram with color-coded GoF patterns + explanation of each pattern (section 5)
5. [ ] Additional diagrams: layered architecture (3.1), ER diagram (6), pattern interaction scenario (5.1)
6. [ ] Tech stack (section 2)
7. [ ] Code with an explanation of the main modules (one snippet per pattern)
8. [ ] Screenshots: user interface, admin panel, Swagger, database, test results
9. [ ] GitHub link + README with setup instructions
