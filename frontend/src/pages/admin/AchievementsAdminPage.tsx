import { useState, type FormEvent } from "react";

import { adminApi, type AchievementInput } from "../../api/admin";
import type { Achievement } from "../../api/social";
import type { Metric } from "../../api/types";
import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useCrud } from "../../queries/admin";
import { keys } from "../../queries/keys";
import { useAchievements } from "../../queries/social";
import { METRIC_UNITS, METRICS, optionsOf } from "../../utils/labels";

const EMPTY: AchievementInput = {
  code: "",
  title: "",
  description: "",
  metric: "WORKOUT_COUNT",
  threshold: 1,
};

function toInput({ code, title, description, metric, threshold }: Achievement): AchievementInput {
  return { code, title, description, metric, threshold };
}

export function AchievementsAdminPage() {
  const query = useAchievements();
  const { save, remove } = useCrud(adminApi.achievements, [keys.achievements]);
  const [editing, setEditing] = useState<number | undefined>();
  const [form, setForm] = useState<AchievementInput>(EMPTY);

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
      <PageHeader title="Досягнення" />
      <form className="card form-grid" onSubmit={handleSubmit}>
        <h2 className="form-grid__full">{editing ? "Редагування" : "Нове досягнення"}</h2>
        <label className="field">
          Код (латиниця, _)
          <input
            required
            pattern="[a-z0-9_]+"
            maxLength={50}
            value={form.code}
            onChange={(e) => setForm({ ...form, code: e.target.value })}
          />
        </label>
        <label className="field">
          Назва
          <input
            required
            maxLength={100}
            value={form.title}
            onChange={(e) => setForm({ ...form, title: e.target.value })}
          />
        </label>
        <label className="field">
          Метрика
          <select
            value={form.metric}
            onChange={(e) => setForm({ ...form, metric: e.target.value as Metric })}
          >
            {optionsOf(METRICS).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label className="field">
          Поріг ({METRIC_UNITS[form.metric]})
          <input
            type="number"
            required
            min={0.1}
            step="any"
            value={form.threshold}
            onChange={(e) => setForm({ ...form, threshold: Number(e.target.value) })}
          />
        </label>
        <label className="field form-grid__full">
          Опис
          <input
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
        {(items) => (
          <div className="card table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Код</th>
                  <th>Назва</th>
                  <th>Умова</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {items.map((item) => (
                  <tr key={item.id}>
                    <td>
                      <code>{item.code}</code>
                    </td>
                    <td>{item.title}</td>
                    <td>
                      {METRICS[item.metric]} ≥ {item.threshold}
                    </td>
                    <td className="row">
                      <button
                        type="button"
                        className="btn btn--ghost"
                        onClick={() => {
                          setEditing(item.id);
                          setForm(toInput(item));
                        }}
                      >
                        Редагувати
                      </button>
                      <button
                        type="button"
                        className="btn btn--ghost"
                        onClick={() => remove.mutate(item.id)}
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
