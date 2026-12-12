import { Outlet } from 'react-router-dom';
import BottomNav from './bottom-nav.jsx';
import Sidebar from './sidebar.jsx';

export default function AppLayout() {
  return (
    <div className="app-shell">
      <Sidebar />
      <main className="app-main">
        <Outlet />
      </main>
      <BottomNav />
    </div>
  );
}
