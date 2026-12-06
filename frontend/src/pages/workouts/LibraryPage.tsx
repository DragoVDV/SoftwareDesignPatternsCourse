import { useState } from "react";
import { Link } from "react-router-dom";

import type { WorkoutFilters } from "../../api/fitness";
import type { FitnessLevel, WorkoutType } from "../../api/types";
import { Icon } from "../../components/Icon";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useWorkouts } from "../../queries/fitness";
import { formatNumber } from "../../utils/format";
import { LEVELS, optionsOf, WORKOUT_TYPES } from "../../utils/labels";

export function LibraryPage() {
  const [filters, setFilters] = useState<WorkoutFilters>({ type: "", difficulty: "" });
  const query = useWorkouts(filters);

  return (
    <section className="stack">
      <PageHeader title="Бібліотека тренувань" />
      <div className="row filters">
        <label className="field">
          Тип
          <select
            value={filters.type}
            onChange={(event) =>
              setFilters({ ...filters, type: event.target.value as WorkoutType | "" })
            }
          >
            <option value="">Усі типи</option>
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
            value={filters.difficulty}
            onChange={(event) =>
              setFilters({ ...filters, difficulty: event.target.value as FitnessLevel | "" })
            }
          >
            <option value="">Будь-яка</option>
            {optionsOf(LEVELS).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
      </div>
      <QueryState
        query={query}
        empty={(items) => items.length === 0}
        emptyText="За цими фільтрами тренувань немає."
      >
        {(workouts) => (
          <div className="grid">
            {workouts.map((workout) => (
              <article key={workout.id} className="card workout-card">
                <div className="row">
                  <span className="badge">{WORKOUT_TYPES[workout.type]}</span>
                  <span className="badge">{LEVELS[workout.difficulty]}</span>
                </div>
                <h2>{workout.name}</h2>
                <p className="muted">{workout.description}</p>
                <p className="meta-line">
                  <span>
                    <Icon name="clock" size={16} /> {formatNumber(workout.duration_min)} хв
                  </span>
                  <span>
                    <Icon name="flame" size={16} /> {formatNumber(workout.calories)} ккал
                  </span>
                  <span>
                    <Icon name="list" size={16} /> {workout.exercises_count} вправ
                  </span>
                </p>
                <Link className="btn btn--primary" to={`/workouts/${workout.id}`}>
                  Детальніше
                </Link>
              </article>
            ))}
          </div>
        )}
      </QueryState>
    </section>
  );
}
