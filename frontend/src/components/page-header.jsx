import { useAuth } from '../context/auth-context.jsx';
import Avatar from './avatar.jsx';

export default function PageHeader({ title, mobileTitle, subtitle, mobileSubtitle, actions }) {
  const { user } = useAuth();
  return (
    <header className="page-header">
      <div className="page-header-text">
        <h1 className="page-title">
          <span className="desktop-only">{title}</span>
          <span className="mobile-only">{mobileTitle ?? title}</span>
        </h1>
        <p className="page-subtitle">
          <span className="desktop-only">{subtitle}</span>
          <span className="mobile-only">{mobileSubtitle ?? subtitle}</span>
        </p>
      </div>
      {actions && <div className="page-actions">{actions}</div>}
      <Avatar name={user?.name} className="mobile-only page-avatar" />
    </header>
  );
}
