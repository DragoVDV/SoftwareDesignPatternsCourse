import { Link } from "react-router-dom";

import { useAuth } from "../auth/useAuth";
import { QueryState } from "../components/QueryState";
import { PageHeader, StatCard } from "../components/widgets";
import { useProgram, usePrograms, useStats } from "../queries/fitness";
import { useAchievements } from "../queries/social";
import { formatDate, formatNumber, isoDate, startOfWeek } from "../utils/format";
import { WEEKDAYS } from "../utils/labels";
import { isToday, nextProgramDay } from "../utils/program";

const LATEST_ACHIEVEMENTS = 3;

function WeekStats() {
  const today = new Date();
  const query = useStats({ from: isoDate(startOfWeek(today)), to: isoDate(today) });
  return (
    <QueryState query={query}>
      {(stats) => (
        <div className="grid grid--stats">
          <StatCard label="Тренувань цього тижня" value={stats.workouts} />
          <StatCard label="Хвилин" value={formatNumber(stats.minutes)} />
          <StatCard label="Спалено ккал" value={formatNumber(stats.calories)} />
          <StatCard label="Серія" value={`${stats.streak_days} дн.`} hint="днів поспіль" />
        </div>
      )}
    </QueryState>
  );
}

function NextWorkout() {
  const programs = usePrograms();
  const latestId = programs.data?.reduce((max, item) => Math.max(max, item.id), 0) || undefined;
  const program = useProgram(latestId);

  if (programs.data && programs.data.length === 0) {
    return (
      <p className="muted">
        У вас ще немає програми. <Link to="/programs">Створіть або згенеруйте її</Link>.
      </p>
    );
  }
  if (!latestId) return <QueryState query={programs}>{() => null}</QueryState>;
  return (
    <QueryState query={program}>
      {(data) => {
        const next = nextProgramDay(data);
        if (!next) return <p className="muted">Програму «{data.name}» завершено. Вітаємо!</p>;
        return (
          <div>
            <p>
              <strong>{isToday(next.date) ? "Сьогодні" : WEEKDAYS[next.day_of_week]}</strong>,{" "}
              {formatDate(isoDate(next.date))} — тиждень {next.week_number} програми «{data.name}»
            </p>
            <Link className="btn btn--primary" to={`/workouts/${next.workout.id}`}>
              {next.workout.name}
            </Link>
          </div>
        );
      }}
    </QueryState>
  );
}

function LatestAchievements() {
  const query = useAchievements();
  return (
    <QueryState
      query={query}
      empty={(items) => !items.some((item) => item.earned)}
      emptyText="Досягнень поки немає — завершіть перше тренування!"
    >
      {(items) => (
        <ul className="list">
          {items
            .filter((item) => item.earned)
            .sort((a, b) => (b.earned_at ?? "").localeCompare(a.earned_at ?? ""))
            .slice(0, LATEST_ACHIEVEMENTS)
            .map((item) => (
              <li key={item.id}>
                🏆 <strong>{item.title}</strong>{" "}
                <span className="muted">{item.earned_at && formatDate(item.earned_at)}</span>
              </li>
            ))}
        </ul>
      )}
    </QueryState>
  );
}

export function DashboardPage() {
  const { user } = useAuth();
  return (
    <section className="stack">
      <PageHeader title={`Вітаємо, ${user?.display_name ?? ""}!`} />
      {!user?.profile && (
        <p className="alert alert--warning">
          Заповніть <Link to="/profile">профіль</Link>, щоб калорії рахувались точно.
        </p>
      )}
      <WeekStats />
      <div className="grid grid--wide">
        <div className="card">
          <h2>Наступне тренування</h2>
          <NextWorkout />
        </div>
        <div className="card">
          <h2>Останні досягнення</h2>
          <LatestAchievements />
          <Link to="/achievements">Усі досягнення →</Link>
        </div>
      </div>
    </section>
  );
}
