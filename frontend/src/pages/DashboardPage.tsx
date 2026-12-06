import { Link } from "react-router-dom";

import { useAuth } from "../auth/useAuth";
import { QueryState } from "../components/QueryState";
import { IconChip, PageHeader, StatCard } from "../components/widgets";
import { useProgram, usePrograms, useStats } from "../queries/fitness";
import { useAchievements } from "../queries/social";
import { formatDate, formatNumber, isoDate, startOfWeek } from "../utils/format";
import { WEEKDAYS, WORKOUT_TYPES } from "../utils/labels";
import { isToday, nextProgramDay } from "../utils/program";

const LATEST_ACHIEVEMENTS = 3;

function WeekStats() {
  const today = new Date();
  const query = useStats({ from: isoDate(startOfWeek(today)), to: isoDate(today) });
  return (
    <QueryState query={query}>
      {(stats) => (
        <div className="grid grid--stats">
          <StatCard
            label="Тренувань цього тижня"
            value={stats.workouts}
            icon="dumbbell"
            tone="indigo"
          />
          <StatCard label="Хвилин" value={formatNumber(stats.minutes)} icon="clock" tone="sky" />
          <StatCard
            label="Спалено ккал"
            value={formatNumber(stats.calories)}
            icon="flame"
            tone="orange"
          />
          <StatCard
            label="Серія"
            value={`${stats.streak_days} дн.`}
            hint="днів поспіль"
            icon="bolt"
            tone="yellow"
          />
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
          <>
            <span className="hero__eyebrow">
              Наступне тренування ·{" "}
              {isToday(next.date) ? "сьогодні" : WEEKDAYS[next.day_of_week].toLowerCase()},{" "}
              {formatDate(isoDate(next.date))}
            </span>
            <h2>{next.workout.name}</h2>
            <div className="row">
              <span className="chip">{WORKOUT_TYPES[next.workout.type]}</span>
              <span className="chip">
                «{data.name}», тиждень {next.week_number}
              </span>
            </div>
            <Link className="btn" to={`/workouts/${next.workout.id}`}>
              Почати тренування
            </Link>
          </>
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
              <li key={item.id} className="achievement-row">
                <IconChip icon="trophy" tone="yellow" />
                <span className="achievement-row__text">
                  <strong>{item.title}</strong>
                  <span className="muted">
                    {item.earned_at && `отримано ${formatDate(item.earned_at)}`}
                  </span>
                </span>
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
        <div className="card hero">
          <NextWorkout />
        </div>
        <div className="card">
          <div className="card-head">
            <h2>Останні досягнення</h2>
            <Link to="/achievements">Усі →</Link>
          </div>
          <LatestAchievements />
        </div>
      </div>
    </section>
  );
}
