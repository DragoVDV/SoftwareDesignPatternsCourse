import type { WorkoutInput, WorkoutItemInput } from "../api/admin";
import type { WorkoutDetail, WorkoutNode, WorkoutType } from "../api/types";

export function newExercise(exerciseId: number | null = null): WorkoutItemInput {
  return {
    kind: "EXERCISE",
    exercise_id: exerciseId,
    duration_min: 5,
    sets: 3,
    reps: 10,
    children: [],
  };
}

export function newBlock(): WorkoutItemInput {
  return { kind: "BLOCK", name: "Блок", rounds: 2, children: [newExercise()] };
}

/** Converts the API's presentation tree back to the editable input tree. */
export function toItemInput(node: WorkoutNode): WorkoutItemInput {
  if (node.kind === "BLOCK") {
    return {
      kind: "BLOCK",
      name: node.name,
      rounds: node.rounds,
      children: node.children.map(toItemInput),
    };
  }
  return {
    kind: "EXERCISE",
    exercise_id: node.exercise?.id ?? null,
    sets: node.sets,
    reps: node.reps,
    duration_min: node.duration_min,
    children: [],
  };
}

export function toWorkoutInput(workout: WorkoutDetail): WorkoutInput {
  const { name, description, type, difficulty, is_public } = workout;
  return { name, description, type, difficulty, is_public, items: workout.items.map(toItemInput) };
}

/** Keeps only the fields the chosen workout type needs (strength: sets × reps, others: minutes). */
export function cleanItems(items: WorkoutItemInput[], type: WorkoutType): WorkoutItemInput[] {
  return items.map((item) => {
    if (item.kind === "BLOCK") {
      return {
        kind: "BLOCK",
        name: item.name,
        rounds: item.rounds,
        children: cleanItems(item.children, type),
      };
    }
    const volume =
      type === "STRENGTH"
        ? { sets: item.sets, reps: item.reps }
        : { duration_min: item.duration_min };
    return { kind: "EXERCISE", exercise_id: item.exercise_id, ...volume, children: [] };
  });
}
