import { api } from "./client";
import type { ChannelType, Metric, Page } from "./types";

export type RankingKey = "calories" | "workouts" | "streak";
export type RankingPeriod = "week" | "month" | "all";

export interface Achievement {
  id: number;
  code: string;
  title: string;
  description: string;
  metric: Metric;
  threshold: number;
}

export interface MyAchievement extends Achievement {
  earned: boolean;
  earned_at: string | null;
  progress: number;
}

export interface Challenge {
  id: number;
  title: string;
  description: string;
  metric: Metric;
  target_value: number;
  start_date: string;
  end_date: string;
}

export interface MyChallenge extends Challenge {
  is_active: boolean;
  participants: number;
  joined: boolean;
  progress: number;
  completed: boolean;
}

export interface RankEntry {
  rank: number;
  user_id: number;
  display_name: string;
  score: number;
}

export interface Leaderboard {
  by: RankingKey;
  period: RankingPeriod;
  entries: RankEntry[];
  me: RankEntry | null;
}

export interface ReminderInput {
  day_of_week: number;
  time: string;
  channel: ChannelType;
  active: boolean;
}

export interface Reminder extends ReminderInput {
  id: number;
}

export interface Notification {
  id: number;
  message: string;
  is_read: boolean;
  created_at: string;
}

export interface NotificationPage extends Page<Notification> {
  unread: number;
}

export const socialApi = {
  achievements: () => api.get<MyAchievement[]>("/achievements"),
  leaderboard: (by: RankingKey, period: RankingPeriod) =>
    api.get<Leaderboard>("/leaderboard", { by, period }),
  challenges: () => api.get<MyChallenge[]>("/challenges"),
  joinChallenge: (id: number) => api.post<MyChallenge>(`/challenges/${id}/join`),
};

export const notificationsApi = {
  reminders: () => api.get<Reminder[]>("/reminders"),
  createReminder: (data: ReminderInput) => api.post<Reminder>("/reminders", data),
  updateReminder: (id: number, data: ReminderInput) => api.put<Reminder>(`/reminders/${id}`, data),
  deleteReminder: (id: number) => api.delete(`/reminders/${id}`),
  notifications: (limit = 10) => api.get<NotificationPage>("/notifications", { limit }),
  markRead: (id: number) => api.patch<Notification>(`/notifications/${id}/read`, {}),
  markAllRead: () => api.patch<{ updated: number }>("/notifications/read-all", {}),
};
