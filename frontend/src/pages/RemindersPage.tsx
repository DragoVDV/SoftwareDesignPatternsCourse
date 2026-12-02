import { useState, type FormEvent } from "react";

import type { Reminder, ReminderInput } from "../api/social";
import type { ChannelType } from "../api/types";
import { ErrorMessage } from "../components/ErrorMessage";
import { QueryState } from "../components/QueryState";
import { PageHeader } from "../components/widgets";
import { useDeleteReminder, useReminders, useSaveReminder } from "../queries/social";
import { CHANNELS, optionsOf, WEEKDAYS } from "../utils/labels";

const NEW_REMINDER: ReminderInput = {
  day_of_week: 0,
  time: "08:00",
  channel: "IN_APP",
  active: true,
};

function ReminderForm() {
  const [form, setForm] = useState<ReminderInput>(NEW_REMINDER);
  const save = useSaveReminder();

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    save.mutate({ data: form }, { onSuccess: () => setForm(NEW_REMINDER) });
  };

  return (
    <form className="card row" onSubmit={handleSubmit}>
      <label className="field">
        День
        <select
          value={form.day_of_week}
          onChange={(event) => setForm({ ...form, day_of_week: Number(event.target.value) })}
        >
          {WEEKDAYS.map((day, index) => (
            <option key={day} value={index}>
              {day}
            </option>
          ))}
        </select>
      </label>
      <label className="field">
        Час
        <input
          type="time"
          required
          value={form.time}
          onChange={(event) => setForm({ ...form, time: event.target.value })}
        />
      </label>
      <label className="field">
        Канал
        <select
          value={form.channel}
          onChange={(event) => setForm({ ...form, channel: event.target.value as ChannelType })}
        >
          {optionsOf(CHANNELS).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
      </label>
      <button type="submit" className="btn btn--primary" disabled={save.isPending}>
        Додати нагадування
      </button>
      {save.isError && <ErrorMessage error={save.error} />}
    </form>
  );
}

function ReminderRow({ reminder }: { reminder: Reminder }) {
  const save = useSaveReminder();
  const remove = useDeleteReminder();
  const { id, ...data } = reminder;
  return (
    <tr>
      <td>{WEEKDAYS[reminder.day_of_week]}</td>
      <td>{reminder.time.slice(0, 5)}</td>
      <td>{CHANNELS[reminder.channel]}</td>
      <td>
        <label className="switch">
          <input
            type="checkbox"
            checked={reminder.active}
            disabled={save.isPending}
            onChange={() => save.mutate({ id, data: { ...data, active: !data.active } })}
          />
          {reminder.active ? "Увімкнено" : "Вимкнено"}
        </label>
      </td>
      <td>
        <button
          type="button"
          className="btn btn--ghost"
          disabled={remove.isPending}
          onClick={() => remove.mutate(id)}
        >
          Видалити
        </button>
      </td>
    </tr>
  );
}

export function RemindersPage() {
  const query = useReminders();
  return (
    <section className="stack">
      <PageHeader title="Нагадування про тренування" />
      <ReminderForm />
      <QueryState
        query={query}
        empty={(items) => items.length === 0}
        emptyText="Нагадувань ще немає."
      >
        {(items) => (
          <div className="card table-wrap">
            <table>
              <thead>
                <tr>
                  <th>День</th>
                  <th>Час</th>
                  <th>Канал</th>
                  <th>Стан</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {items.map((reminder) => (
                  <ReminderRow key={reminder.id} reminder={reminder} />
                ))}
              </tbody>
            </table>
          </div>
        )}
      </QueryState>
    </section>
  );
}
