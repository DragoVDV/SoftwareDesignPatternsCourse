import { Link, useNavigate, useParams } from "react-router-dom";

import type { Program } from "../../api/fitness";
import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useDeleteProgram, useProgram } from "../../queries/fitness";
import { formatDate, isoDate } from "../../utils/format";
import { GOALS, WEEKDAYS_SHORT, WORKOUT_TYPES } from "../../utils/labels";
import { currentWeek, isToday, programDate, programGrid } from "../../utils/program";

function Calendar({ program }: { program: Program }) {
  const thisWeek = currentWeek(program);
  return (
    <div className="calendar table-wrap">
      <table>
        <thead>
          <tr>
            <th>Тиждень</th>
            {WEEKDAYS_SHORT.map((day) => (
              <th key={day}>{day}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {programGrid(program).map((week, index) => (
            <tr key={index} className={index + 1 === thisWeek ? "calendar__current" : ""}>
              <th scope="row">{index + 1}</th>
              {week.map((day, dayIndex) => {
                if (!day) return <td key={dayIndex} className="calendar__rest" />;
                const date = programDate(program, day);
                return (
                  <td key={dayIndex} className={isToday(date) ? "calendar__today" : ""}>
                    <Link to={`/workouts/${day.workout.id}`} className="calendar__workout">
                      {day.workout.name}
                    </Link>
                    <span className="muted calendar__meta">
                      {WORKOUT_TYPES[day.workout.type]} · {formatDate(isoDate(date))}
                    </span>
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function ProgramPage() {
  const id = Number(useParams().id);
  const navigate = useNavigate();
  const query = useProgram(id);
  const remove = useDeleteProgram();

  const handleDelete = () => {
    if (!window.confirm("Видалити програму?")) return;
    remove.mutate(id, { onSuccess: () => navigate("/programs") });
  };

  return (
    <section className="stack">
      <Link to="/programs">← До програм</Link>
      <QueryState query={query}>
        {(program) => (
          <>
            <PageHeader
              title={program.name}
              actions={
                <button type="button" className="btn btn--danger" onClick={handleDelete}>
                  Видалити
                </button>
              }
            />
            <p>
              <span className="badge">{GOALS[program.goal]}</span> · {program.weeks} тиж. ·{" "}
              {program.days.length} тренувань
            </p>
            {remove.isError && <ErrorMessage error={remove.error} />}
            <Calendar program={program} />
          </>
        )}
      </QueryState>
    </section>
  );
}
