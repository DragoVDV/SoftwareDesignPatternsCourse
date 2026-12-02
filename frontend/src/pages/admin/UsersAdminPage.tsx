import { useState } from "react";

import type { Role } from "../../api/types";
import { useAuth } from "../../auth/useAuth";
import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useSetRole, useUsers } from "../../queries/admin";
import { formatDate } from "../../utils/format";

const PAGE_SIZE = 20;

export function UsersAdminPage() {
  const { user: me } = useAuth();
  const [offset, setOffset] = useState(0);
  const query = useUsers(PAGE_SIZE, offset);
  const setRole = useSetRole();

  return (
    <section className="stack">
      <PageHeader title="Користувачі" />
      {setRole.isError && <ErrorMessage error={setRole.error} />}
      <QueryState query={query}>
        {(page) => (
          <div className="card stack">
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Ім'я</th>
                    <th>Email</th>
                    <th>Зареєстровано</th>
                    <th>Роль</th>
                  </tr>
                </thead>
                <tbody>
                  {page.items.map((user) => (
                    <tr key={user.id}>
                      <td>{user.display_name}</td>
                      <td>{user.email}</td>
                      <td>{formatDate(user.created_at)}</td>
                      <td>
                        <select
                          aria-label={`Роль ${user.display_name}`}
                          value={user.role}
                          disabled={user.id === me?.id || setRole.isPending}
                          onChange={(event) =>
                            setRole.mutate({ id: user.id, role: event.target.value as Role })
                          }
                        >
                          <option value="USER">Користувач</option>
                          <option value="ADMIN">Адміністратор</option>
                        </select>
                      </td>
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
                ← Назад
              </button>
              <span className="muted">Усього: {page.total}</span>
              <button
                type="button"
                className="btn btn--ghost"
                disabled={offset + PAGE_SIZE >= page.total}
                onClick={() => setOffset(offset + PAGE_SIZE)}
              >
                Далі →
              </button>
            </div>
          </div>
        )}
      </QueryState>
    </section>
  );
}
