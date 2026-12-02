export interface NavItem {
  to: string;
  label: string;
}

export const USER_NAV: NavItem[] = [
  { to: "/", label: "Головна" },
  { to: "/workouts", label: "Бібліотека" },
  { to: "/programs", label: "Програми" },
  { to: "/progress", label: "Прогрес" },
  { to: "/achievements", label: "Досягнення" },
  { to: "/leaderboard", label: "Рейтинг" },
  { to: "/challenges", label: "Челенджі" },
  { to: "/reminders", label: "Нагадування" },
  { to: "/profile", label: "Профіль" },
];

export const ADMIN_NAV: NavItem[] = [
  { to: "/admin/exercises", label: "Вправи" },
  { to: "/admin/workouts", label: "Тренування" },
  { to: "/admin/achievements", label: "Досягнення" },
  { to: "/admin/challenges", label: "Челенджі" },
  { to: "/admin/users", label: "Користувачі" },
  { to: "/admin/reports", label: "Звіти" },
];
