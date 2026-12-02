import { keepPreviousData, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { adminApi } from "../api/admin";
import type { Role } from "../api/types";

export const adminKeys = {
  workouts: ["admin", "workouts"] as const,
  challenges: ["admin", "challenges"] as const,
  users: (limit: number, offset: number) => ["admin", "users", limit, offset] as const,
};

interface Crud<In> {
  create: (data: In) => Promise<unknown>;
  update: (id: number, data: In) => Promise<unknown>;
  remove: (id: number) => Promise<unknown>;
}

/** Save (create or update) and delete mutations that refresh the given query prefixes. */
export function useCrud<In>(resource: Crud<In>, invalidate: readonly (readonly string[])[]) {
  const client = useQueryClient();
  const refresh = () =>
    Promise.all(invalidate.map((queryKey) => client.invalidateQueries({ queryKey })));
  const save = useMutation({
    mutationFn: ({ id, data }: { id?: number; data: In }) =>
      id ? resource.update(id, data) : resource.create(data),
    onSuccess: refresh,
  });
  const remove = useMutation({ mutationFn: resource.remove, onSuccess: refresh });
  return { save, remove };
}

export function useAdminWorkouts() {
  return useQuery({ queryKey: adminKeys.workouts, queryFn: adminApi.workouts.list });
}

export function useAdminChallenges() {
  return useQuery({ queryKey: adminKeys.challenges, queryFn: adminApi.challenges.list });
}

export function useUsers(limit: number, offset: number) {
  return useQuery({
    queryKey: adminKeys.users(limit, offset),
    queryFn: () => adminApi.users.list(limit, offset),
    placeholderData: keepPreviousData,
  });
}

export function useSetRole() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: ({ id, role }: { id: number; role: Role }) => adminApi.users.setRole(id, role),
    onSuccess: () => client.invalidateQueries({ queryKey: ["admin", "users"] }),
  });
}
