import type { Program } from "../api/fitness";
import type { MyAchievement, MyChallenge } from "../api/social";
import type { Profile, Report, Session, Stats, WorkoutDetail } from "../api/types";

export const PROFILE: Profile = {
  gender: "FEMALE",
  birth_date: "1996-05-10",
  height_cm: 168,
  weight_kg: 62,
  goal: "LOSE_WEIGHT",
  level: "BEGINNER",
  age: 30,
  bmi: 22,
};

export const STATS: Stats = {
  period_from: "2026-11-30",
  period_to: "2026-12-02",
  workouts: 3,
  minutes: 95,
  calories: 640.5,
  exercises: 12,
  weight_change_kg: -1.2,
  streak_days: 2,
};

export const WORKOUT: WorkoutDetail = {
  id: 7,
  name: "Кардіо-старт",
  description: "Легке кардіо",
  type: "CARDIO",
  difficulty: "BEGINNER",
  is_public: true,
  duration_min: 30,
  calories: 250,
  exercises_count: 2,
  items: [
    {
      kind: "BLOCK",
      name: "Розминка",
      exercise: null,
      sets: null,
      reps: null,
      duration_min: 10,
      rounds: 2,
      calories: 60,
      children: [
        {
          kind: "EXERCISE",
          name: "Стрибки",
          exercise: { id: 1, name: "Стрибки", muscle_group: "Ноги", met_value: 8 },
          sets: 2,
          reps: 20,
          duration_min: 5,
          rounds: null,
          calories: 30,
          children: [],
        },
      ],
    },
  ],
};

export const SESSION: Session = {
  id: 11,
  workout_id: 7,
  workout_name: "Кардіо-старт",
  workout_type: "CARDIO",
  completed_at: "2026-12-01T08:00:00",
  duration_min: 35,
  calories_burned: 291.7,
  exercises_count: 2,
};

export const ACHIEVEMENTS: MyAchievement[] = [
  {
    id: 1,
    code: "first_workout",
    title: "Перше тренування",
    description: "Завершіть одне тренування",
    metric: "WORKOUT_COUNT",
    threshold: 1,
    earned: true,
    earned_at: "2026-11-20T10:00:00",
    progress: 1,
  },
  {
    id: 2,
    code: "kcal_1000",
    title: "Тисяча калорій",
    description: "Спаліть 1000 ккал",
    metric: "TOTAL_CALORIES",
    threshold: 1000,
    earned: false,
    earned_at: null,
    progress: 640,
  },
];

export const CHALLENGE: MyChallenge = {
  id: 3,
  title: "10 тренувань за місяць",
  description: "Тренуйтесь регулярно",
  metric: "WORKOUT_COUNT",
  target_value: 10,
  start_date: "2026-12-01",
  end_date: "2026-12-31",
  is_active: true,
  participants: 4,
  joined: false,
  progress: 0,
  completed: false,
};

export function programStartingThisWeek(): Program {
  return {
    id: 5,
    name: "Моя програма",
    goal: "ENDURANCE",
    weeks: 2,
    created_at: new Date().toISOString().slice(0, 19),
    days: [
      { week_number: 2, day_of_week: 0, workout: { ...WORKOUT, id: 7 } },
      { week_number: 2, day_of_week: 2, workout: { ...WORKOUT, id: 8, name: "Силове" } },
    ],
  };
}

export const REPORT: Report = {
  title: "Мій прогрес",
  period: { from: "2026-11-03", to: "2026-12-02" },
  columns: [
    { key: "week", title: "Тиждень" },
    { key: "calories", title: "Ккал" },
    { key: "weight_kg", title: "Вага, кг" },
  ],
  rows: [{ week: "2026-11-30", calories: 640.5, weight_kg: null }],
  chart: {
    x_key: "week",
    series: [
      { key: "calories", title: "Ккал", kind: "bar" },
      { key: "weight_kg", title: "Вага, кг", kind: "line" },
    ],
    points: [{ week: "2026-11-30", calories: 640.5, weight_kg: null }],
  },
};
