import type { WorkoutFilters } from "../api/fitness";
import type { RankingKey, RankingPeriod } from "../api/social";
import type { Period } from "../api/types";

/** Query keys in one place so mutations can invalidate exactly what they change. */
export const keys = {
  me: ["me"] as const,
  weights: ["me", "weights"] as const,
  exercises: (type?: string) => ["exercises", type ?? "all"] as const,
  workouts: (filters: WorkoutFilters) => ["workouts", filters] as const,
  workout: (id: number) => ["workouts", "detail", id] as const,
  programs: ["programs"] as const,
  program: (id: number) => ["programs", id] as const,
  sessions: (limit: number, offset: number) => ["sessions", limit, offset] as const,
  stats: (period: Period) => ["stats", period] as const,
  report: (name: string, period: Period) => ["reports", name, period] as const,
  achievements: ["achievements"] as const,
  leaderboard: (by: RankingKey, period: RankingPeriod) => ["leaderboard", by, period] as const,
  challenges: ["challenges"] as const,
  reminders: ["reminders"] as const,
  notifications: ["notifications"] as const,
};

/** Everything that changes after a workout is completed (Observer listeners on the backend). */
export const AFTER_SESSION = [
  ["sessions"],
  ["stats"],
  ["reports"],
  ["achievements"],
  ["leaderboard"],
  ["challenges"],
  ["notifications"],
] as const;
