import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";

import { ErrorMessage } from "../../components/ErrorMessage";
import { useCompleteWorkout } from "../../queries/fitness";
import { formatNumber } from "../../utils/format";

const MAX_MINUTES = 600;

interface Props {
  workoutId: number;
  plannedMinutes: number;
}

/** "Complete" goes through WorkoutSessionFacade on the backend (POST /sessions). */
export function CompleteWorkout({ workoutId, plannedMinutes }: Props) {
  const [minutes, setMinutes] = useState("");
  const complete = useCompleteWorkout();

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    complete.mutate({
      workout_id: workoutId,
      duration_min: minutes ? Number(minutes) : undefined,
    });
  };

  if (complete.isSuccess) {
    const session = complete.data;
    return (
      <div className="card alert--success stack" role="status">
        <h2>Тренування завершено! 💪</h2>
        <p>
          {formatNumber(session.duration_min)} хв · спалено{" "}
          <strong>{formatNumber(session.calories_burned)} ккал</strong>
        </p>
        <div className="row">
          <Link className="btn btn--primary" to="/progress">
            Мій прогрес
          </Link>
          <button type="button" className="btn btn--ghost" onClick={() => complete.reset()}>
            Ще раз
          </button>
        </div>
      </div>
    );
  }

  return (
    <form className="card row" onSubmit={handleSubmit}>
      <label className="field">
        Фактична тривалість, хв
        <input
          type="number"
          min={1}
          max={MAX_MINUTES}
          step="1"
          placeholder={formatNumber(plannedMinutes)}
          value={minutes}
          onChange={(event) => setMinutes(event.target.value)}
        />
      </label>
      <button type="submit" className="btn btn--primary" disabled={complete.isPending}>
        {complete.isPending ? "Зберігаємо…" : "Завершити тренування"}
      </button>
      {complete.isError && <ErrorMessage error={complete.error} />}
    </form>
  );
}
