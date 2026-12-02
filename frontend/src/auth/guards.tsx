import { Navigate, Outlet, useLocation } from "react-router-dom";

import { Loader } from "../components/Loader";
import { useAuth } from "./useAuth";

/** Lets only authenticated users through; others go to the login page. */
export function ProtectedRoute() {
  const { user, isLoading } = useAuth();
  const location = useLocation();
  if (isLoading) return <Loader />;
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  return <Outlet />;
}

/** Lets only administrators through; other users see the 403 page. */
export function AdminRoute() {
  const { isAdmin } = useAuth();
  if (!isAdmin) return <Navigate to="/forbidden" replace />;
  return <Outlet />;
}

/** Keeps logged-in users away from login and register pages. */
export function GuestRoute() {
  const { user, isLoading } = useAuth();
  if (isLoading) return <Loader />;
  if (user) return <Navigate to="/" replace />;
  return <Outlet />;
}
