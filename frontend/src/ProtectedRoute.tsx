import { Navigate, Outlet, useLocation } from "react-router";
import { useAuth, type User } from "./auth";

export default function ProtectedRoute({ role }: { role?: User["role"] }) {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) return <p>Yüklənir...</p>;
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  if (role && user.role !== role) return <p className="error">Bu səhifə yalnız admin üçündür.</p>;
  return <Outlet />;
}
