import { Navigate, Outlet } from 'react-router-dom';
import { useAuthStore } from '../stores/authStore';

export function ProtectedRoute({ requiredPerm }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  const hasPermission = useAuthStore((s) => s.hasPermission);

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  if (requiredPerm && !hasPermission(requiredPerm)) {
    return <Navigate to="/dashboard" replace />;
  }
  return <Outlet />;
}
