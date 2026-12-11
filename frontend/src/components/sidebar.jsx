import { NavLink } from 'react-router-dom';
import { useAuth } from '../context/auth-context.jsx';
import { roleLabel } from '../utils/format.js';
import Avatar from './avatar.jsx';
import Icon from './icons.jsx';
import { NAV_ITEMS } from './nav-items.js';

export default function Sidebar() {
  const { user, logout } = useAuth();

  return (
    <aside className="sidebar">
      <div className="brand">
        <span className="brand-mark">B</span>
        <span className="brand-text">
          <strong>Bakas Motor</strong>
          <small>Manajemen Stok</small>
        </span>
      </div>

      <nav aria-label="Menu utama">
        <p className="sidebar-section">Menu</p>
        <ul className="nav-list">
          {NAV_ITEMS.map((item) => (
            <li key={item.to}>
              <NavLink to={item.to} className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}>
                <Icon name={item.icon} size={18} />
                {item.label}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>

      <div className="sidebar-footer">
        <div className="user-box">
          <Avatar name={user?.name} />
          <span className="user-text">
            <strong>{user?.name}</strong>
            <small>{roleLabel(user?.role)}</small>
          </span>
        </div>
        <button type="button" className="nav-item logout" onClick={logout}>
          <Icon name="logout" size={18} />
          Keluar
        </button>
      </div>
    </aside>
  );
}
