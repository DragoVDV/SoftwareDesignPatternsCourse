import { api } from "./client";
import type { Achievement, Challenge } from "./social";
import type {
  Exercise,
  FitnessLevel,
  ItemKind,
  Page,
  Role,
  User,
  WorkoutDetail,
  WorkoutSummary,
  WorkoutType,
} from "./types";

export type ExerciseInput = Omit<Exercise, "id">;
export type AchievementInput = Omit<Achievement, "id">;
export type ChallengeInput = Omit<Challenge, "id">;

export interface WorkoutItemInput {
  kind: ItemKind;
  exercise_id?: number | null;
  sets?: number | null;
  reps?: number | null;
  duration_min?: number | null;
  name?: string | null;
  rounds?: number | null;
  children: WorkoutItemInput[];
}

export interface WorkoutInput {
  name: string;
  description: string;
  type: WorkoutType;
  difficulty: FitnessLevel;
  is_public: boolean;
  items: WorkoutItemInput[];
}

/** CRUD endpoints of one admin resource. */
function crud<In, Out>(path: string) {
  return {
    create: (data: In) => api.post<Out>(path, data),
    update: (id: number, data: In) => api.put<Out>(`${path}/${id}`, data),
    remove: (id: number) => api.delete(`${path}/${id}`),
  };
}

export const adminApi = {
  exercises: crud<ExerciseInput, Exercise>("/admin/exercises"),
  workouts: {
    ...crud<WorkoutInput, WorkoutDetail>("/admin/workouts"),
    list: () => api.get<WorkoutSummary[]>("/admin/workouts"),
  },
  achievements: crud<AchievementInput, Achievement>("/admin/achievements"),
  challenges: {
    ...crud<ChallengeInput, Challenge>("/admin/challenges"),
    list: () => api.get<Challenge[]>("/admin/challenges"),
  },
  users: {
    list: (limit: number, offset: number) => api.get<Page<User>>("/admin/users", { limit, offset }),
    setRole: (id: number, role: Role) => api.patch<User>(`/admin/users/${id}/role`, { role }),
  },
};
