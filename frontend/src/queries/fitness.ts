import { keepPreviousData, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  libraryApi,
  profileApi,
  programsApi,
  reportsApi,
  sessionsApi,
  type ProgramInput,
  type SessionInput,
  type WorkoutFilters,
} from "../api/fitness";
import type { Period, ProfileInput, WorkoutType } from "../api/types";
import { useAuth } from "../auth/useAuth";
import { AFTER_SESSION, keys } from "./keys";

export function useWeights() {
  return useQuery({ queryKey: keys.weights, queryFn: profileApi.weights });
}

export function useSaveProfile() {
  const { refresh } = useAuth();
  const client = useQueryClient();
  return useMutation({
    mutationFn: (data: ProfileInput) => profileApi.saveProfile(data),
    onSuccess: async () => {
      await refresh();
      await client.invalidateQueries({ queryKey: ["workouts"] });
    },
  });
}

export function useAddWeight() {
  const { refresh } = useAuth();
  const client = useQueryClient();
  return useMutation({
    mutationFn: (weightKg: number) => profileApi.addWeight(weightKg),
    onSuccess: async () => {
      await refresh();
      await client.invalidateQueries({ queryKey: keys.weights });
      await client.invalidateQueries({ queryKey: ["reports"] });
    },
  });
}

export function useExercises(type?: WorkoutType) {
  return useQuery({ queryKey: keys.exercises(type), queryFn: () => libraryApi.exercises(type) });
}

export function useWorkouts(filters: WorkoutFilters = {}) {
  return useQuery({
    queryKey: keys.workouts(filters),
    queryFn: () => libraryApi.workouts(filters),
  });
}

export function useWorkout(id: number) {
  return useQuery({ queryKey: keys.workout(id), queryFn: () => libraryApi.workout(id) });
}

export function usePrograms() {
  return useQuery({ queryKey: keys.programs, queryFn: programsApi.list });
}

export function useProgram(id: number | undefined) {
  return useQuery({
    queryKey: keys.program(id ?? 0),
    queryFn: () => programsApi.get(id ?? 0),
    enabled: id !== undefined,
  });
}

export function useCreateProgram() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (data: ProgramInput | null) =>
      data ? programsApi.create(data) : programsApi.generate(),
    onSuccess: () => client.invalidateQueries({ queryKey: keys.programs }),
  });
}

export function useDeleteProgram() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (id: number) => programsApi.remove(id),
    onSuccess: () => client.invalidateQueries({ queryKey: keys.programs }),
  });
}

export function useCompleteWorkout() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (data: SessionInput) => sessionsApi.complete(data),
    onSuccess: () =>
      Promise.all(AFTER_SESSION.map((queryKey) => client.invalidateQueries({ queryKey }))),
  });
}

export function useSessions(limit: number, offset: number) {
  return useQuery({
    queryKey: keys.sessions(limit, offset),
    queryFn: () => sessionsApi.history(limit, offset),
    placeholderData: keepPreviousData,
  });
}

export function useStats(period: Period) {
  return useQuery({ queryKey: keys.stats(period), queryFn: () => sessionsApi.stats(period) });
}

export type ReportName = keyof typeof reportsApi;

export function useReport(name: ReportName, period: Period) {
  return useQuery({
    queryKey: keys.report(name, period),
    queryFn: () => reportsApi[name](period),
  });
}
