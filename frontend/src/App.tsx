import { Route, Routes } from "react-router-dom";

import { AdminRoute, GuestRoute, ProtectedRoute } from "./auth/guards";
import { Layout } from "./components/Layout";
import { NotificationBell } from "./components/NotificationBell";
import { AchievementsAdminPage } from "./pages/admin/AchievementsAdminPage";
import { ChallengesAdminPage } from "./pages/admin/ChallengesAdminPage";
import { ExercisesAdminPage } from "./pages/admin/ExercisesAdminPage";
import { ReportsAdminPage } from "./pages/admin/ReportsAdminPage";
import { UsersAdminPage } from "./pages/admin/UsersAdminPage";
import { WorkoutEditorPage } from "./pages/admin/WorkoutEditorPage";
import { WorkoutsAdminPage } from "./pages/admin/WorkoutsAdminPage";
import { LoginPage } from "./pages/auth/LoginPage";
import { RegisterPage } from "./pages/auth/RegisterPage";
import { DashboardPage } from "./pages/DashboardPage";
import { ProfilePage } from "./pages/profile/ProfilePage";
import { ProgramPage } from "./pages/programs/ProgramPage";
import { ProgramsPage } from "./pages/programs/ProgramsPage";
import { ProgressPage } from "./pages/ProgressPage";
import { RemindersPage } from "./pages/RemindersPage";
import { AchievementsPage } from "./pages/social/AchievementsPage";
import { ChallengesPage } from "./pages/social/ChallengesPage";
import { LeaderboardPage } from "./pages/social/LeaderboardPage";
import { ForbiddenPage, NotFoundPage } from "./pages/StatusPages";
import { LibraryPage } from "./pages/workouts/LibraryPage";
import { WorkoutPage } from "./pages/workouts/WorkoutPage";

export function App() {
  return (
    <Routes>
      <Route element={<GuestRoute />}>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
      </Route>
      <Route element={<ProtectedRoute />}>
        <Route element={<Layout headerExtra={<NotificationBell />} />}>
          <Route index element={<DashboardPage />} />
          <Route path="profile" element={<ProfilePage />} />
          <Route path="workouts" element={<LibraryPage />} />
          <Route path="workouts/:id" element={<WorkoutPage />} />
          <Route path="programs" element={<ProgramsPage />} />
          <Route path="programs/:id" element={<ProgramPage />} />
          <Route path="progress" element={<ProgressPage />} />
          <Route path="achievements" element={<AchievementsPage />} />
          <Route path="leaderboard" element={<LeaderboardPage />} />
          <Route path="challenges" element={<ChallengesPage />} />
          <Route path="reminders" element={<RemindersPage />} />
          <Route path="forbidden" element={<ForbiddenPage />} />
          <Route path="admin" element={<AdminRoute />}>
            <Route path="exercises" element={<ExercisesAdminPage />} />
            <Route path="workouts" element={<WorkoutsAdminPage />} />
            <Route path="workouts/:id" element={<WorkoutEditorPage />} />
            <Route path="achievements" element={<AchievementsAdminPage />} />
            <Route path="challenges" element={<ChallengesAdminPage />} />
            <Route path="users" element={<UsersAdminPage />} />
            <Route path="reports" element={<ReportsAdminPage />} />
            <Route path="*" element={<NotFoundPage />} />
          </Route>
          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Route>
    </Routes>
  );
}
