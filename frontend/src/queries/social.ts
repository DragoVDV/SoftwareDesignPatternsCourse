import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  notificationsApi,
  socialApi,
  type RankingKey,
  type RankingPeriod,
  type ReminderInput,
} from "../api/social";
import { keys } from "./keys";

const NOTIFICATIONS_POLL_MS = 60_000;

export function useAchievements() {
  return useQuery({ queryKey: keys.achievements, queryFn: socialApi.achievements });
}

export function useLeaderboard(by: RankingKey, period: RankingPeriod) {
  return useQuery({
    queryKey: keys.leaderboard(by, period),
    queryFn: () => socialApi.leaderboard(by, period),
  });
}

export function useChallenges() {
  return useQuery({ queryKey: keys.challenges, queryFn: socialApi.challenges });
}

export function useJoinChallenge() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (id: number) => socialApi.joinChallenge(id),
    onSuccess: () => client.invalidateQueries({ queryKey: keys.challenges }),
  });
}

export function useReminders() {
  return useQuery({ queryKey: keys.reminders, queryFn: notificationsApi.reminders });
}

export function useSaveReminder() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id?: number; data: ReminderInput }) =>
      id ? notificationsApi.updateReminder(id, data) : notificationsApi.createReminder(data),
    onSuccess: () => client.invalidateQueries({ queryKey: keys.reminders }),
  });
}

export function useDeleteReminder() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (id: number) => notificationsApi.deleteReminder(id),
    onSuccess: () => client.invalidateQueries({ queryKey: keys.reminders }),
  });
}

export function useNotifications() {
  return useQuery({
    queryKey: keys.notifications,
    queryFn: () => notificationsApi.notifications(),
    refetchInterval: NOTIFICATIONS_POLL_MS,
  });
}

export function useMarkRead() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: async (id: number | "all") => {
      if (id === "all") await notificationsApi.markAllRead();
      else await notificationsApi.markRead(id);
    },
    onSuccess: () => client.invalidateQueries({ queryKey: keys.notifications }),
  });
}
