import type {
  ChannelType,
  FitnessGoal,
  FitnessLevel,
  Gender,
  Metric,
  WorkoutType,
} from "../api/types";

export const WORKOUT_TYPES: Record<WorkoutType, string> = {
  CARDIO: "Кардіо",
  STRENGTH: "Силове",
  YOGA: "Йога",
};

export const LEVELS: Record<FitnessLevel, string> = {
  BEGINNER: "Початковий",
  INTERMEDIATE: "Середній",
  ADVANCED: "Просунутий",
};

export const GOALS: Record<FitnessGoal, string> = {
  LOSE_WEIGHT: "Схуднення",
  BUILD_MUSCLE: "Набір м'язової маси",
  ENDURANCE: "Витривалість",
  FLEXIBILITY: "Гнучкість",
};

export const GENDERS: Record<Gender, string> = {
  MALE: "Чоловіча",
  FEMALE: "Жіноча",
};

export const METRICS: Record<Metric, string> = {
  WORKOUT_COUNT: "Кількість тренувань",
  TOTAL_CALORIES: "Спалені ккал",
  TOTAL_MINUTES: "Хвилини тренувань",
  STREAK_DAYS: "Серія днів",
};

export const METRIC_UNITS: Record<Metric, string> = {
  WORKOUT_COUNT: "трен.",
  TOTAL_CALORIES: "ккал",
  TOTAL_MINUTES: "хв",
  STREAK_DAYS: "дн.",
};

export const CHANNELS: Record<ChannelType, string> = {
  IN_APP: "У застосунку",
  EMAIL: "Email",
  PUSH: "Push",
};

/** Index 0 = Monday, as in the API. */
export const WEEKDAYS = [
  "Понеділок",
  "Вівторок",
  "Середа",
  "Четвер",
  "П'ятниця",
  "Субота",
  "Неділя",
];
export const WEEKDAYS_SHORT = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Нд"];

/** Turns a label map into <select> options. */
export function optionsOf<K extends string>(labels: Record<K, string>): [K, string][] {
  return Object.entries(labels) as [K, string][];
}

const BMI_CATEGORIES: [number, string][] = [
  [18.5, "Недостатня вага"],
  [25, "Норма"],
  [30, "Надлишкова вага"],
  [Infinity, "Ожиріння"],
];

export function bmiCategory(bmi: number): string {
  return BMI_CATEGORIES.find(([limit]) => bmi < limit)?.[1] ?? "";
}
