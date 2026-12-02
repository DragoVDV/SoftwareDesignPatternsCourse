import { useState, type FormEvent } from "react";

import { adminApi, type ExerciseInput } from "../../api/admin";
import type { Exercise, WorkoutType } from "../../api/types";
import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useCrud } from "../../queries/admin";
import { useExercises } from "../../queries/fitness";
import { formatNumber } from "../../utils/format";
import { optionsOf, WORKOUT_TYPES } from "../../utils/labels";

const EMPTY: ExerciseInput = {
  name: "",
  muscle_group: "",
  workout_type: "CARDIO",
  met_value: 5,
  description: "",
};

export function ExercisesAdminPage() {
  const query = useExercises();
  const { save, remove } = useCrud(adminApi.exercises, [["exercises"], ["workouts"]]);
  const [editing, setEditing] = useState<number | undefined>();
  const [form, setForm] = useState<ExerciseInput>(EMPTY);

  const startEdit = ({ id, ...data }: Exercise) => {
    setEditing(id);
    setForm(data);
  };
  const reset = () => {
    setEditing(undefined);
    setForm(EMPTY);
  };
  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    save.mutate({ id: editing, data: form }, { onSuccess: reset });
  };

  return (
    <section className="stack">
      <PageHeader title="Вправи" />
      <form className="card form-grid" onSubmit={handleSubmit}>
        <h2 className="form-grid__full">{editing ? "Редагування вправи" : "Нова вправа"}</h2>
        <label className="field">
          Назва
          <input
            required
            maxLength={100}
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
          />
        </label>
        <label className="field">
          Група м'язів
          <input
            required
            maxLength={50}
            value={form.muscle_group}
            onChange={(e) => setForm({ ...form, muscle_group: e.target.value })}
          />
        </label>
        <label className="field">
          Тип
          <select
            value={form.workout_type}
            onChange={(e) => setForm({ ...form, workout_type: e.target.value as WorkoutType })}
          >
            {optionsOf(WORKOUT_TYPES).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label className="field">
          MET
          <input
            type="number"
            required
            step="0.1"
            min={0.1}
            max={25}
            value={form.met_value}
            onChange={(e) => setForm({ ...form, met_value: Number(e.target.value) })}
          />
        </label>
        <label className="field form-grid__full">
          Опис
          <textarea
            rows={2}
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
          />
        </label>
        <div className="form-grid__full row">
          <button type="submit" className="btn btn--primary" disabled={save.isPending}>
            {editing ? "Зберегти" : "Додати"}
          </button>
          {editing && (
            <button type="button" className="btn btn--ghost" onClick={reset}>
              Скасувати
            </button>
          )}
        </div>
        {save.isError && <ErrorMessage error={save.error} />}
      </form>
      {remove.isError && <ErrorMessage error={remove.error} />}
      <QueryState query={query} empty={(items) => items.length === 0}>
        {(exercises) => (
          <div className="card table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Назва</th>
                  <th>Група м'язів</th>
                  <th>Тип</th>
                  <th>MET</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {exercises.map((exercise) => (
                  <tr key={exercise.id}>
                    <td>{exercise.name}</td>
                    <td>{exercise.muscle_group}</td>
                    <td>{WORKOUT_TYPES[exercise.workout_type]}</td>
                    <td>{formatNumber(exercise.met_value)}</td>
                    <td className="row">
                      <button
                        type="button"
                        className="btn btn--ghost"
                        onClick={() => startEdit(exercise)}
                      >
                        Редагувати
                      </button>
                      <button
                        type="button"
                        className="btn btn--ghost"
                        onClick={() => remove.mutate(exercise.id)}
                      >
                        Видалити
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </QueryState>
    </section>
  );
}
