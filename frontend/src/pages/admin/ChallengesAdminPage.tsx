import { useState, type FormEvent } from "react";

import { adminApi, type ChallengeInput } from "../../api/admin";
import type { Metric } from "../../api/types";
import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { adminKeys, useAdminChallenges, useCrud } from "../../queries/admin";
import { keys } from "../../queries/keys";
import { addDays, formatDate, isoDate } from "../../utils/format";
import { METRIC_UNITS, METRICS, optionsOf } from "../../utils/labels";

function emptyChallenge(): ChallengeInput {
  const today = new Date();
  return {
    title: "",
    description: "",
    metric: "WORKOUT_COUNT",
    target_value: 10,
    start_date: isoDate(today),
    end_date: isoDate(addDays(today, 30)),
  };
}

export function ChallengesAdminPage() {
  const query = useAdminChallenges();
  const { save, remove } = useCrud(adminApi.challenges, [adminKeys.challenges, keys.challenges]);
  const [editing, setEditing] = useState<number | undefined>();
  const [form, setForm] = useState<ChallengeInput>(emptyChallenge);

  const reset = () => {
    setEditing(undefined);
    setForm(emptyChallenge());
  };
  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    save.mutate({ id: editing, data: form }, { onSuccess: reset });
  };

  return (
    <section className="stack">
      <PageHeader title="Челенджі" />
      <form className="card form-grid" onSubmit={handleSubmit}>
        <h2 className="form-grid__full">{editing ? "Редагування" : "Новий челендж"}</h2>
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
          Ціль ({METRIC_UNITS[form.metric]})
          <input
            type="number"
            required
            min={0.1}
            step="any"
            value={form.target_value}
            onChange={(e) => setForm({ ...form, target_value: Number(e.target.value) })}
          />
        </label>
        <label className="field">
          Початок
          <input
            type="date"
            required
            value={form.start_date}
            onChange={(e) => setForm({ ...form, start_date: e.target.value })}
          />
        </label>
        <label className="field">
          Кінець
          <input
            type="date"
            required
            min={form.start_date}
            value={form.end_date}
            onChange={(e) => setForm({ ...form, end_date: e.target.value })}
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
                  <th>Назва</th>
                  <th>Ціль</th>
                  <th>Період</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {items.map(({ id, ...data }) => (
                  <tr key={id}>
                    <td>{data.title}</td>
                    <td>
                      {METRICS[data.metric]}: {data.target_value} {METRIC_UNITS[data.metric]}
                    </td>
                    <td>
                      {formatDate(data.start_date)} — {formatDate(data.end_date)}
                    </td>
                    <td className="row">
                      <button
                        type="button"
                        className="btn btn--ghost"
                        onClick={() => {
                          setEditing(id);
                          setForm(data);
                        }}
                      >
                        Редагувати
                      </button>
                      <button
                        type="button"
                        className="btn btn--ghost"
                        onClick={() => remove.mutate(id)}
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
