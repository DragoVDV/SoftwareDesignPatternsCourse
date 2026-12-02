import { useState, type FormEvent } from "react";

import type { FitnessGoal } from "../../api/types";
import { ErrorMessage } from "../../components/ErrorMessage";
import { useCreateProgram, useWorkouts } from "../../queries/fitness";
import { GOALS, optionsOf, WEEKDAYS } from "../../utils/labels";
import { expandTemplate } from "../../utils/program";

const MAX_WEEKS = 12;

export function ProgramForm({ onCreated }: { onCreated: (id: number) => void }) {
  const [name, setName] = useState("");
  const [goal, setGoal] = useState<FitnessGoal>("ENDURANCE");
  const [weeks, setWeeks] = useState(4);
  const [template, setTemplate] = useState<(number | null)[]>(Array(7).fill(null));
  const workouts = useWorkouts();
  const create = useCreateProgram();

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    const days = expandTemplate(weeks, template);
    create.mutate({ name, goal, weeks, days }, { onSuccess: (program) => onCreated(program.id) });
  };

  return (
    <form className="card form-grid" onSubmit={handleSubmit}>
      <h2 className="form-grid__full">Нова програма</h2>
      <label className="field">
        Назва
        <input required maxLength={100} value={name} onChange={(e) => setName(e.target.value)} />
      </label>
      <label className="field">
        Мета
        <select value={goal} onChange={(event) => setGoal(event.target.value as FitnessGoal)}>
          {optionsOf(GOALS).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
      </label>
      <label className="field">
        Тижнів
        <input
          type="number"
          min={1}
          max={MAX_WEEKS}
          required
          value={weeks}
          onChange={(event) => setWeeks(Number(event.target.value))}
        />
      </label>
      <fieldset className="form-grid__full week-template">
        <legend>Розклад на тиждень (повторюється щотижня)</legend>
        {WEEKDAYS.map((dayName, day) => (
          <label key={dayName} className="field">
            {dayName}
            <select
              value={template[day] ?? ""}
              onChange={(event) =>
                setTemplate(
                  template.map((value, index) =>
                    index === day ? Number(event.target.value) || null : value,
                  ),
                )
              }
            >
              <option value="">Відпочинок</option>
              {workouts.data?.map((workout) => (
                <option key={workout.id} value={workout.id}>
                  {workout.name}
                </option>
              ))}
            </select>
          </label>
        ))}
      </fieldset>
      <div className="form-grid__full stack">
        {workouts.isError && <ErrorMessage error={workouts.error} />}
        {create.isError && <ErrorMessage error={create.error} />}
        <button
          type="submit"
          className="btn btn--primary"
          disabled={create.isPending || template.every((value) => value === null)}
        >
          Створити програму
        </button>
      </div>
    </form>
  );
}
