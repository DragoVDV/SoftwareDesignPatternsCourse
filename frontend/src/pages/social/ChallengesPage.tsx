import type { MyChallenge } from "../../api/social";
import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { PageHeader, ProgressBar } from "../../components/widgets";
import { useChallenges, useJoinChallenge } from "../../queries/social";
import { formatDate } from "../../utils/format";
import { METRIC_UNITS, METRICS } from "../../utils/labels";

function ChallengeCard({ challenge }: { challenge: MyChallenge }) {
  const join = useJoinChallenge();
  return (
    <article className="card stack challenge-card">
      <div className="row">
        <h2>{challenge.title}</h2>
        {challenge.completed && <span className="badge badge--success">Виконано ✓</span>}
      </div>
      <p className="muted">{challenge.description}</p>
      <p>
        {METRICS[challenge.metric]}: ціль {challenge.target_value} {METRIC_UNITS[challenge.metric]}
        <br />
        {formatDate(challenge.start_date)} — {formatDate(challenge.end_date)} · учасників:{" "}
        {challenge.participants}
      </p>
      <div className="challenge-card__footer stack">
        {challenge.joined ? (
          <ProgressBar
            value={challenge.progress}
            max={challenge.target_value}
            label={challenge.title}
          />
        ) : (
          <button
            type="button"
            className="btn btn--primary"
            disabled={join.isPending || !challenge.is_active}
            onClick={() => join.mutate(challenge.id)}
          >
            {join.isPending ? "Приєднуємось…" : "Приєднатися"}
          </button>
        )}
        {join.isError && <ErrorMessage error={join.error} />}
      </div>
    </article>
  );
}

export function ChallengesPage() {
  const query = useChallenges();
  return (
    <section className="stack">
      <PageHeader title="Челенджі" />
      <QueryState
        query={query}
        empty={(items) => items.length === 0}
        emptyText="Активних челенджів зараз немає."
      >
        {(items) => (
          <div className="grid grid--wide">
            {items.map((challenge) => (
              <ChallengeCard key={challenge.id} challenge={challenge} />
            ))}
          </div>
        )}
      </QueryState>
    </section>
  );
}
