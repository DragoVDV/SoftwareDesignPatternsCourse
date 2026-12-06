import type { MyAchievement } from "../../api/social";
import { QueryState } from "../../components/QueryState";
import { IconChip, PageHeader, ProgressBar } from "../../components/widgets";
import { useAchievements } from "../../queries/social";
import { formatDate } from "../../utils/format";
import { METRICS } from "../../utils/labels";

function AchievementCard({ item }: { item: MyAchievement }) {
  return (
    <article className={`card achievement${item.earned ? "" : " achievement--locked"}`}>
      {item.earned ? (
        <IconChip icon="trophy" tone="yellow" />
      ) : (
        <IconChip icon="lock" tone="muted" />
      )}
      <h3>{item.title}</h3>
      <p className="muted">{item.description}</p>
      {item.earned && item.earned_at ? (
        <p className="badge">Отримано {formatDate(item.earned_at)}</p>
      ) : (
        <ProgressBar value={item.progress} max={item.threshold} label={METRICS[item.metric]} />
      )}
    </article>
  );
}

export function AchievementsPage() {
  const query = useAchievements();
  return (
    <section className="stack">
      <PageHeader title="Досягнення" />
      <QueryState query={query} empty={(items) => items.length === 0}>
        {(items) => {
          const earned = items.filter((item) => item.earned);
          const locked = items.filter((item) => !item.earned);
          return (
            <>
              <h2>
                Отримані ({earned.length} з {items.length})
              </h2>
              {earned.length === 0 && <p className="muted">Поки жодного — усе попереду!</p>}
              <div className="grid">
                {earned.map((item) => (
                  <AchievementCard key={item.id} item={item} />
                ))}
              </div>
              <h2>Заблоковані</h2>
              <div className="grid">
                {locked.map((item) => (
                  <AchievementCard key={item.id} item={item} />
                ))}
              </div>
            </>
          );
        }}
      </QueryState>
    </section>
  );
}
