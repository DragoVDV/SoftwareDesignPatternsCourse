import type { IconName } from "./icons";

export interface NavItem {
  to: string;
  label: string;
  icon: IconName;
}

export const USER_NAV: NavItem[] = [
  { to: "/", label: "Головна", icon: "home" },
  { to: "/workouts", label: "Бібліотека", icon: "book" },
  { to: "/programs", label: "Програми", icon: "calendar" },
  { to: "/progress", label: "Прогрес", icon: "chart" },
  { to: "/achievements", label: "Досягнення", icon: "trophy" },
  { to: "/leaderboard", label: "Рейтинг", icon: "podium" },
  { to: "/challenges", label: "Челенджі", icon: "flag" },
  { to: "/reminders", label: "Нагадування", icon: "clock" },
  { to: "/profile", label: "Профіль", icon: "user" },
];

export const ADMIN_NAV: NavItem[] = [
  { to: "/admin/exercises", label: "Вправи", icon: "dumbbell" },
  { to: "/admin/workouts", label: "Тренування", icon: "list" },
  { to: "/admin/achievements", label: "Досягнення", icon: "trophy" },
  { to: "/admin/challenges", label: "Челенджі", icon: "flag" },
  { to: "/admin/users", label: "Користувачі", icon: "users" },
  { to: "/admin/reports", label: "Звіти", icon: "report" },
];
