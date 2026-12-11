import { Navigate, Outlet } from 'react-router-dom';
import { useAuth } from '../context/auth-context.jsx';

export default function ProtectedRoute() {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  return <Outlet />;
}
