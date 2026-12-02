import { api } from "./client";
import type {
  Exercise,
  FitnessGoal,
  FitnessLevel,
  Page,
  Period,
  Profile,
  ProfileInput,
  Report,
  Session,
  Stats,
  WeightEntry,
  WorkoutDetail,
  WorkoutSummary,
  WorkoutType,
} from "./types";

export interface WorkoutFilters {
  type?: WorkoutType | "";
  difficulty?: FitnessLevel | "";
}

export interface ProgramDayInput {
  week_number: number;
  day_of_week: number;
  workout_id: number;
}

export interface ProgramInput {
  name: string;
  goal: FitnessGoal;
  weeks: number;
  days: ProgramDayInput[];
}

export interface ProgramSummary {
  id: number;
  name: string;
  goal: FitnessGoal;
  weeks: number;
  created_at: string;
}

export interface ProgramDay {
  week_number: number;
  day_of_week: number;
  workout: { id: number; name: string; type: WorkoutType; difficulty: FitnessLevel };
}

export interface Program extends ProgramSummary {
  days: ProgramDay[];
}

export interface SessionInput {
  workout_id: number;
  duration_min?: number;
}

export const profileApi = {
  saveProfile: (data: ProfileInput) => api.put<Profile>("/me/profile", data),
  weights: () => api.get<WeightEntry[]>("/me/weight"),
  addWeight: (weight_kg: number) => api.post<WeightEntry>("/me/weight", { weight_kg }),
};

export const libraryApi = {
  exercises: (type?: WorkoutType) => api.get<Exercise[]>("/exercises", { type }),
  workouts: (filters: WorkoutFilters = {}) =>
    api.get<WorkoutSummary[]>("/workouts", { ...filters }),
  workout: (id: number) => api.get<WorkoutDetail>(`/workouts/${id}`),
};

export const programsApi = {
  list: () => api.get<ProgramSummary[]>("/programs"),
  get: (id: number) => api.get<Program>(`/programs/${id}`),
  create: (data: ProgramInput) => api.post<Program>("/programs", data),
  generate: () => api.post<Program>("/programs/generate"),
  remove: (id: number) => api.delete(`/programs/${id}`),
};

export const sessionsApi = {
  complete: (data: SessionInput) => api.post<Session>("/sessions", data),
  history: (limit: number, offset: number) =>
    api.get<Page<Session>>("/sessions", { limit, offset }),
  stats: (period: Period) => api.get<Stats>("/stats/me", { ...period }),
};

export const reportsApi = {
  progress: (period: Period) => api.get<Report>("/reports/progress/me", { ...period }),
  popularWorkouts: (period: Period) => api.get<Report>("/reports/popular-workouts", { ...period }),
  averageActivity: (period: Period) => api.get<Report>("/reports/average-activity", { ...period }),
};
