import { Link, useParams } from "react-router-dom";

import { QueryState } from "../../components/QueryState";
import { WorkoutTree } from "../../components/WorkoutTree";
import { PageHeader, StatCard } from "../../components/widgets";
import { useWorkout } from "../../queries/fitness";
import { formatNumber } from "../../utils/format";
import { LEVELS, WORKOUT_TYPES } from "../../utils/labels";
import { CompleteWorkout } from "./CompleteWorkout";

export function WorkoutPage() {
  const id = Number(useParams().id);
  const query = useWorkout(id);

  return (
    <section className="stack">
      <Link to="/workouts">← До бібліотеки</Link>
      <QueryState query={query}>
        {(workout) => (
          <>
            <PageHeader title={workout.name} />
            <div className="row">
              <span className="badge">{WORKOUT_TYPES[workout.type]}</span>
              <span className="badge">{LEVELS[workout.difficulty]}</span>
            </div>
            {workout.description && <p>{workout.description}</p>}
            <div className="grid grid--stats">
              <StatCard label="Тривалість" value={`${formatNumber(workout.duration_min)} хв`} />
              <StatCard
                label="Калорії"
                value={`${formatNumber(workout.calories)} ккал`}
                hint="для вашого профілю"
              />
              <StatCard label="Вправ" value={workout.exercises_count} />
            </div>
            <div className="card">
              <h2>Структура</h2>
              <WorkoutTree items={workout.items} />
            </div>
            <CompleteWorkout workoutId={workout.id} plannedMinutes={workout.duration_min} />
          </>
        )}
      </QueryState>
    </section>
  );
}
