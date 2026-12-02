import { useState, type FormEvent } from "react";

import type { Profile, ProfileInput } from "../../api/types";
import { ErrorMessage } from "../../components/ErrorMessage";
import { useSaveProfile } from "../../queries/fitness";
import { GENDERS, GOALS, LEVELS, optionsOf } from "../../utils/labels";
import { toInput } from "./profileInput";

interface Props {
  profile: Profile | null;
  /** Kept by the parent: the form is re-created after saving, which would lose its own state. */
  saved: boolean;
  onSavedChange: (saved: boolean) => void;
}

export function ProfileForm({ profile, saved, onSavedChange }: Props) {
  const [form, setForm] = useState<ProfileInput>(() => toInput(profile));
  const save = useSaveProfile();

  const set = <K extends keyof ProfileInput>(key: K, value: ProfileInput[K]) => {
    onSavedChange(false);
    setForm((current) => ({ ...current, [key]: value }));
  };

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    // mutateAsync, not mutate(..., { onSuccess }): saving re-creates this form, and per-call
    // callbacks of an unmounted observer never run. The error is shown through save.isError.
    save.mutateAsync(form).then(
      () => onSavedChange(true),
      () => undefined,
    );
  };

  return (
    <form className="card form-grid" onSubmit={handleSubmit}>
      <h2 className="form-grid__full">Дані профілю</h2>
      <label className="field">
        Стать
        <select
          value={form.gender}
          onChange={(event) => set("gender", event.target.value as ProfileInput["gender"])}
        >
          {optionsOf(GENDERS).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
      </label>
      <label className="field">
        Дата народження
        <input
          type="date"
          required
          value={form.birth_date}
          onChange={(event) => set("birth_date", event.target.value)}
        />
      </label>
      <label className="field">
        Зріст, см
        <input
          type="number"
          required
          min={100}
          max={250}
          value={form.height_cm}
          onChange={(event) => set("height_cm", Number(event.target.value))}
        />
      </label>
      <label className="field">
        Вага, кг
        <input
          type="number"
          required
          step="0.1"
          min={30}
          max={300}
          value={form.weight_kg}
          onChange={(event) => set("weight_kg", Number(event.target.value))}
        />
      </label>
      <label className="field">
        Мета
        <select
          value={form.goal}
          onChange={(event) => set("goal", event.target.value as ProfileInput["goal"])}
        >
          {optionsOf(GOALS).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
      </label>
      <label className="field">
        Рівень підготовки
        <select
          value={form.level}
          onChange={(event) => set("level", event.target.value as ProfileInput["level"])}
        >
          {optionsOf(LEVELS).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
      </label>
      <div className="form-grid__full stack">
        {save.isError && <ErrorMessage error={save.error} />}
        {saved && (
          <p className="alert alert--success" role="status">
            Профіль збережено.
          </p>
        )}
        <button type="submit" className="btn btn--primary" disabled={save.isPending}>
          {save.isPending ? "Збереження…" : "Зберегти"}
        </button>
      </div>
    </form>
  );
}
