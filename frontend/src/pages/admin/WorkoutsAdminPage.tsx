import { Link } from "react-router-dom";

import { adminApi } from "../../api/admin";
import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { adminKeys, useAdminWorkouts, useCrud } from "../../queries/admin";
import { formatNumber } from "../../utils/format";
import { LEVELS, WORKOUT_TYPES } from "../../utils/labels";

export function WorkoutsAdminPage() {
  const query = useAdminWorkouts();
  const { remove } = useCrud(adminApi.workouts, [adminKeys.workouts, ["workouts"]]);

  return (
    <section className="stack">
      <PageHeader
        title="Тренування"
        actions={
          <Link className="btn btn--primary" to="/admin/workouts/new">
            Нове тренування
          </Link>
        }
      />
      {remove.isError && <ErrorMessage error={remove.error} />}
      <QueryState query={query} empty={(items) => items.length === 0}>
        {(workouts) => (
          <div className="card table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Назва</th>
                  <th>Тип</th>
                  <th>Складність</th>
                  <th>Хв</th>
                  <th>Доступ</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {workouts.map((workout) => (
                  <tr key={workout.id}>
                    <td>{workout.name}</td>
                    <td>{WORKOUT_TYPES[workout.type]}</td>
                    <td>{LEVELS[workout.difficulty]}</td>
                    <td>{formatNumber(workout.duration_min)}</td>
                    <td>{workout.is_public ? "Публічне" : "Приватне"}</td>
                    <td className="row">
                      <Link className="btn btn--ghost" to={`/admin/workouts/${workout.id}`}>
                        Редагувати
                      </Link>
                      <button
                        type="button"
                        className="btn btn--ghost"
                        onClick={() => remove.mutate(workout.id)}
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
