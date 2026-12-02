import { useState } from "react";

import { PeriodPicker } from "../components/PeriodPicker";
import { QueryState } from "../components/QueryState";
import { ReportView } from "../components/ReportView";
import { PageHeader, StatCard } from "../components/widgets";
import { useReport, useSessions, useStats } from "../queries/fitness";
import { defaultPeriod, formatDateTime, formatNumber } from "../utils/format";
import { WORKOUT_TYPES } from "../utils/labels";

const PAGE_SIZE = 10;

function History() {
  const [offset, setOffset] = useState(0);
  const query = useSessions(PAGE_SIZE, offset);
  return (
    <div className="card stack">
      <h2>Історія тренувань</h2>
      <QueryState
        query={query}
        empty={(page) => page.total === 0}
        emptyText="Ви ще не завершили жодного тренування."
      >
        {(page) => (
          <>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Дата</th>
                    <th>Тренування</th>
                    <th>Тип</th>
                    <th>Хв</th>
                    <th>Ккал</th>
                  </tr>
                </thead>
                <tbody>
                  {page.items.map((session) => (
                    <tr key={session.id}>
                      <td>{formatDateTime(session.completed_at)}</td>
                      <td>{session.workout_name}</td>
                      <td>{WORKOUT_TYPES[session.workout_type]}</td>
                      <td>{formatNumber(session.duration_min)}</td>
                      <td>{formatNumber(session.calories_burned)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="row pager">
              <button
                type="button"
                className="btn btn--ghost"
                disabled={offset === 0}
                onClick={() => setOffset(offset - PAGE_SIZE)}
              >
                ← Новіші
              </button>
              <span className="muted">
                {offset + 1}–{Math.min(offset + PAGE_SIZE, page.total)} з {page.total}
              </span>
              <button
                type="button"
                className="btn btn--ghost"
                disabled={offset + PAGE_SIZE >= page.total}
                onClick={() => setOffset(offset + PAGE_SIZE)}
              >
                Старіші →
              </button>
            </div>
          </>
        )}
      </QueryState>
    </div>
  );
}

export function ProgressPage() {
  const [period, setPeriod] = useState(() => defaultPeriod());
  const stats = useStats(period);
  const report = useReport("progress", period);

  return (
    <section className="stack">
      <PageHeader
        title="Мій прогрес"
        actions={<PeriodPicker value={period} onChange={setPeriod} />}
      />
      <QueryState query={stats}>
        {(data) => (
          <div className="grid grid--stats">
            <StatCard label="Тренувань" value={data.workouts} />
            <StatCard label="Хвилин" value={formatNumber(data.minutes)} />
            <StatCard label="Ккал" value={formatNumber(data.calories)} />
            <StatCard label="Вправ" value={data.exercises} />
            <StatCard
              label="Зміна ваги"
              value={
                data.weight_change_kg === null
                  ? "—"
                  : `${data.weight_change_kg > 0 ? "+" : ""}${formatNumber(data.weight_change_kg)} кг`
              }
            />
          </div>
        )}
      </QueryState>
      <QueryState query={report}>{(data) => <ReportView report={data} />}</QueryState>
      <History />
    </section>
  );
}
