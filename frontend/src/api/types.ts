/** Response shapes shared by several API modules. */

export type Role = "USER" | "ADMIN";
export type Gender = "MALE" | "FEMALE";
export type FitnessGoal = "LOSE_WEIGHT" | "BUILD_MUSCLE" | "ENDURANCE" | "FLEXIBILITY";
export type FitnessLevel = "BEGINNER" | "INTERMEDIATE" | "ADVANCED";
export type WorkoutType = "CARDIO" | "STRENGTH" | "YOGA";
export type Metric = "WORKOUT_COUNT" | "TOTAL_CALORIES" | "TOTAL_MINUTES" | "STREAK_DAYS";
export type ChannelType = "EMAIL" | "PUSH" | "IN_APP";

export interface User {
  id: number;
  email: string;
  display_name: string;
  role: Role;
  created_at: string;
}

export interface Profile {
  gender: Gender;
  birth_date: string;
  height_cm: number;
  weight_kg: number;
  goal: FitnessGoal;
  level: FitnessLevel;
  age: number;
  bmi: number;
}

export interface Me extends User {
  profile: Profile | null;
}

export interface Page<T> {
  items: T[];
  total: number;
}
