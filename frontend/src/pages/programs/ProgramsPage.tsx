import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { useAuth } from "../../auth/useAuth";
import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useCreateProgram, usePrograms } from "../../queries/fitness";
import { formatDate } from "../../utils/format";
import { GOALS } from "../../utils/labels";
import { ProgramForm } from "./ProgramForm";

export function ProgramsPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [showForm, setShowForm] = useState(false);
  const query = usePrograms();
  const generate = useCreateProgram();
  const openProgram = (id: number) => navigate(`/programs/${id}`);

  return (
    <section className="stack">
      <PageHeader
        title="Мої програми"
        actions={
          <>
            <button type="button" className="btn btn--ghost" onClick={() => setShowForm((v) => !v)}>
              {showForm ? "Скасувати" : "Створити"}
            </button>
            <button
              type="button"
              className="btn btn--primary"
              disabled={generate.isPending || !user?.profile}
              title={user?.profile ? undefined : "Спочатку заповніть профіль"}
              onClick={() => generate.mutate(null, { onSuccess: (p) => openProgram(p.id) })}
            >
              {generate.isPending ? "Генеруємо…" : "Згенерувати"}
            </button>
          </>
        }
      />
      {!user?.profile && (
        <p className="muted">
          Для генерації програми під вашу мету й рівень заповніть <Link to="/profile">профіль</Link>
          .
        </p>
      )}
      {generate.isError && <ErrorMessage error={generate.error} />}
      {showForm && <ProgramForm onCreated={openProgram} />}
      <QueryState
        query={query}
        empty={(items) => items.length === 0}
        emptyText="Програм поки немає."
      >
        {(programs) => (
          <div className="grid">
            {programs.map((program) => (
              <Link key={program.id} to={`/programs/${program.id}`} className="card card--link">
                <h2>{program.name}</h2>
                <p>
                  <span className="badge">{GOALS[program.goal]}</span> · {program.weeks} тиж.
                </p>
                <p className="muted">Створено {formatDate(program.created_at)}</p>
              </Link>
            ))}
          </div>
        )}
      </QueryState>
    </section>
  );
}
