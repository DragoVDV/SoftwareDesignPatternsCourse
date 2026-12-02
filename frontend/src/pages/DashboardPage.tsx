import { useAuth } from "../auth/useAuth";

export function DashboardPage() {
  const { user } = useAuth();
  return (
    <section>
      <h1>Вітаємо, {user?.display_name}!</h1>
    </section>
  );
}
