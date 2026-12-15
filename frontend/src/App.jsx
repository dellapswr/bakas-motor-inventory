import { Navigate, Route, Routes } from 'react-router-dom';
import AppLayout from './components/app-layout.jsx';
import ProtectedRoute from './components/protected-route.jsx';
import DashboardPage from './pages/dashboard-page.jsx';
import LoginPage from './pages/login-page.jsx';
import InventoryPage from './pages/inventory-page.jsx';
import TransactionsPage from './pages/transactions-page.jsx';
import RecommendationsPage from './pages/recommendations-page.jsx';

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/inventaris" element={<InventoryPage />} />
          <Route path="/transaksi" element={<TransactionsPage />} />
          <Route path="/rekomendasi" element={<RecommendationsPage />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/inventaris" replace />} />
    </Routes>
  );
}
