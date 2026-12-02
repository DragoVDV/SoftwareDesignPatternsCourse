/** Response and request shapes of the FitApp API. */

export type Role = "USER" | "ADMIN";
export type Gender = "MALE" | "FEMALE";
export type FitnessGoal = "LOSE_WEIGHT" | "BUILD_MUSCLE" | "ENDURANCE" | "FLEXIBILITY";
export type FitnessLevel = "BEGINNER" | "INTERMEDIATE" | "ADVANCED";
export type WorkoutType = "CARDIO" | "STRENGTH" | "YOGA";
export type Metric = "WORKOUT_COUNT" | "TOTAL_CALORIES" | "TOTAL_MINUTES" | "STREAK_DAYS";
export type ChannelType = "EMAIL" | "PUSH" | "IN_APP";
export type ItemKind = "EXERCISE" | "BLOCK";

export interface User {
  id: number;
  email: string;
  display_name: string;
  role: Role;
  created_at: string;
}

export interface ProfileInput {
  gender: Gender;
  birth_date: string;
  height_cm: number;
  weight_kg: number;
  goal: FitnessGoal;
  level: FitnessLevel;
}

export interface Profile extends ProfileInput {
  age: number;
  bmi: number;
}

export interface Me extends User {
  profile: Profile | null;
}

export interface WeightEntry {
  id: number;
  date: string;
  weight_kg: number;
}

export interface Page<T> {
  items: T[];
  total: number;
}

export interface Period {
  from?: string;
  to?: string;
}

export interface Exercise {
  id: number;
  name: string;
  muscle_group: string;
  workout_type: WorkoutType;
  met_value: number;
  description: string;
}

export interface WorkoutSummary {
  id: number;
  name: string;
  description: string;
  type: WorkoutType;
  difficulty: FitnessLevel;
  is_public: boolean;
  duration_min: number;
  calories: number;
  exercises_count: number;
}

export interface WorkoutNode {
  kind: ItemKind;
  name: string;
  exercise: Pick<Exercise, "id" | "name" | "muscle_group" | "met_value"> | null;
  sets: number | null;
  reps: number | null;
  duration_min: number;
  rounds: number | null;
  calories: number;
  children: WorkoutNode[];
}

export interface WorkoutDetail extends WorkoutSummary {
  items: WorkoutNode[];
}

export interface Session {
  id: number;
  workout_id: number;
  workout_name: string;
  workout_type: WorkoutType;
  completed_at: string;
  duration_min: number;
  calories_burned: number;
  exercises_count: number;
}

export interface Stats {
  period_from: string;
  period_to: string;
  workouts: number;
  minutes: number;
  calories: number;
  exercises: number;
  weight_change_kg: number | null;
  streak_days: number;
}

export type Cell = string | number | null;

export interface Report {
  title: string;
  period: { from: string; to: string };
  columns: { key: string; title: string }[];
  rows: Record<string, Cell>[];
  chart: {
    x_key: string;
    series: { key: string; title: string; kind: "line" | "bar" }[];
    points: Record<string, Cell>[];
  };
}
