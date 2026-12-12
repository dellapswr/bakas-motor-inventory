import { NavLink } from 'react-router-dom';
import Icon from './icons.jsx';
import { NAV_ITEMS } from './nav-items.js';

export default function BottomNav() {
  return (
    <nav className="bottom-nav" aria-label="Menu utama">
      {NAV_ITEMS.map((item) => (
        <NavLink key={item.to} to={item.to} className={({ isActive }) => `bottom-nav-item${isActive ? ' active' : ''}`}>
          <Icon name={item.icon} size={20} />
          <span>{item.mobileLabel}</span>
        </NavLink>
      ))}
    </nav>
  );
}
