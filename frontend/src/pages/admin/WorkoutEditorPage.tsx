import { useState, type FormEvent } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { adminApi, type WorkoutInput } from "../../api/admin";
import type { FitnessLevel, WorkoutType } from "../../api/types";
import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { adminKeys, useCrud } from "../../queries/admin";
import { useExercises, useWorkout } from "../../queries/fitness";
import { LEVELS, optionsOf, WORKOUT_TYPES } from "../../utils/labels";
import { cleanItems, newBlock, newExercise, toWorkoutInput } from "../../utils/workoutTree";
import { ItemEditor } from "./ItemEditor";

const NEW_WORKOUT: WorkoutInput = {
  name: "",
  description: "",
  type: "CARDIO",
  difficulty: "BEGINNER",
  is_public: true,
  items: [newExercise()],
};

function Editor({ id, initial }: { id?: number; initial: WorkoutInput }) {
  const navigate = useNavigate();
  const [form, setForm] = useState<WorkoutInput>(initial);
  const exercises = useExercises(form.type);
  const { save } = useCrud(adminApi.workouts, [adminKeys.workouts, ["workouts"]]);

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    const data = { ...form, items: cleanItems(form.items, form.type) };
    save.mutate({ id, data }, { onSuccess: () => navigate("/admin/workouts") });
  };
  const setItem = (index: number, item: WorkoutInput["items"][number] | null) =>
    setForm({
      ...form,
      items: item
        ? form.items.map((current, i) => (i === index ? item : current))
        : form.items.filter((_, i) => i !== index),
    });

  return (
    <form className="stack" onSubmit={handleSubmit}>
      <div className="card form-grid">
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
          Тип (визначає фабрику та стратегію калорій)
          <select
            value={form.type}
            onChange={(e) => setForm({ ...form, type: e.target.value as WorkoutType })}
          >
            {optionsOf(WORKOUT_TYPES).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label className="field">
          Складність
          <select
            value={form.difficulty}
            onChange={(e) => setForm({ ...form, difficulty: e.target.value as FitnessLevel })}
          >
            {optionsOf(LEVELS).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label className="switch">
          <input
            type="checkbox"
            checked={form.is_public}
            onChange={(e) => setForm({ ...form, is_public: e.target.checked })}
          />
          Публічне
        </label>
        <label className="field form-grid__full">
          Опис
          <textarea
            rows={2}
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
          />
        </label>
      </div>
      <div className="card stack">
        <h2>Структура</h2>
        {exercises.isError && <ErrorMessage error={exercises.error} />}
        {form.items.map((item, index) => (
          <ItemEditor
            key={index}
            item={item}
            type={form.type}
            exercises={exercises.data ?? []}
            onChange={(updated) => setItem(index, updated)}
            onRemove={() => setItem(index, null)}
          />
        ))}
        <div className="row">
          <button
            type="button"
            className="btn btn--ghost"
            onClick={() => setForm({ ...form, items: [...form.items, newExercise()] })}
          >
            + Вправа
          </button>
          <button
            type="button"
            className="btn btn--ghost"
            onClick={() => setForm({ ...form, items: [...form.items, newBlock()] })}
          >
            + Блок
          </button>
        </div>
      </div>
      {save.isError && <ErrorMessage error={save.error} />}
      <button
        type="submit"
        className="btn btn--primary"
        disabled={save.isPending || form.items.length === 0}
      >
        {save.isPending ? "Збереження…" : "Зберегти тренування"}
      </button>
    </form>
  );
}

export function WorkoutEditorPage() {
  const param = useParams().id;
  const id = param && param !== "new" ? Number(param) : undefined;

  return (
    <section className="stack">
      <Link to="/admin/workouts">← До списку</Link>
      <PageHeader title={id ? "Редагування тренування" : "Нове тренування"} />
      {id ? <ExistingWorkout id={id} /> : <Editor initial={NEW_WORKOUT} />}
    </section>
  );
}

function ExistingWorkout({ id }: { id: number }) {
  const query = useWorkout(id);
  return (
    <QueryState query={query}>
      {(workout) => <Editor id={id} initial={toWorkoutInput(workout)} />}
    </QueryState>
  );
}
