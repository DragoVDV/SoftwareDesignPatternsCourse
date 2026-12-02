import { useState } from "react";

import type { RankingKey, RankingPeriod } from "../../api/social";
import { useAuth } from "../../auth/useAuth";
import { QueryState } from "../../components/QueryState";
import { PageHeader, Segmented } from "../../components/widgets";
import { useLeaderboard } from "../../queries/social";
import { formatNumber } from "../../utils/format";

const METRIC_OPTIONS: { value: RankingKey; label: string; unit: string }[] = [
  { value: "calories", label: "Калорії", unit: "ккал" },
  { value: "workouts", label: "Тренування", unit: "трен." },
  { value: "streak", label: "Серія", unit: "дн." },
];

const PERIOD_OPTIONS: { value: RankingPeriod; label: string }[] = [
  { value: "week", label: "Тиждень" },
  { value: "month", label: "Місяць" },
  { value: "all", label: "Увесь час" },
];

export function LeaderboardPage() {
  const { user } = useAuth();
  const [by, setBy] = useState<RankingKey>("calories");
  const [period, setPeriod] = useState<RankingPeriod>("week");
  const query = useLeaderboard(by, period);
  const unit = METRIC_OPTIONS.find((option) => option.value === by)?.unit ?? "";

  return (
    <section className="stack">
      <PageHeader title="Рейтинг" />
      <div className="row">
        <Segmented label="Метрика" options={METRIC_OPTIONS} value={by} onChange={setBy} />
        <Segmented label="Період" options={PERIOD_OPTIONS} value={period} onChange={setPeriod} />
      </div>
      <QueryState query={query}>
        {(board) => (
          <div className="card stack">
            {board.me ? (
              <p>
                Ваше місце: <strong>#{board.me.rank}</strong> ({formatNumber(board.me.score)} {unit}
                )
              </p>
            ) : (
              <p className="muted">Ви ще не в рейтингу за цей період.</p>
            )}
            {board.entries.length === 0 ? (
              <p className="muted">Рейтинг порожній.</p>
            ) : (
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>#</th>
                      <th>Учасник</th>
                      <th>Результат</th>
                    </tr>
                  </thead>
                  <tbody>
                    {board.entries.map((entry) => (
                      <tr
                        key={entry.user_id}
                        className={entry.user_id === user?.id ? "row--highlight" : ""}
                      >
                        <td>{entry.rank}</td>
                        <td>{entry.display_name}</td>
                        <td>
                          {formatNumber(entry.score)} {unit}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </QueryState>
    </section>
  );
}
