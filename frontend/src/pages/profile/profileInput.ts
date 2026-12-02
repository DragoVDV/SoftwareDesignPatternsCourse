import type { Profile, ProfileInput } from "../../api/types";

const EMPTY: ProfileInput = {
  gender: "FEMALE",
  birth_date: "",
  height_cm: 170,
  weight_kg: 65,
  goal: "LOSE_WEIGHT",
  level: "BEGINNER",
};

export function toInput(profile: Profile | null): ProfileInput {
  if (!profile) return EMPTY;
  const { gender, birth_date, height_cm, weight_kg, goal, level } = profile;
  return { gender, birth_date, height_cm, weight_kg, goal, level };
}

/** Changes whenever the saved profile changes, so the form can be re-created with fresh values. */
export function profileKey(profile: Profile | null): string {
  return JSON.stringify(toInput(profile));
}
