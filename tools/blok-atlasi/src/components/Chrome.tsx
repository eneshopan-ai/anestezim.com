import type { ReactNode } from 'react';
import { NavLink, useLocation, useNavigate } from 'react-router-dom';
import { Icon, type IconName } from './Icon';

export function TopBar({
  title,
  chip,
  right,
  back = true,
}: {
  title?: string;
  chip?: string;
  right?: ReactNode;
  back?: boolean;
}) {
  const navigate = useNavigate();
  const location = useLocation();
  // Doğrudan bağlantıyla açılan sayfada geçmiş yoksa ana sayfaya dön.
  const goBack = () => (location.key === 'default' ? navigate('/') : navigate(-1));

  return (
    <header className="topbar">
      {back ? (
        <button className="icon-btn" onClick={goBack} aria-label="Geri">
          <Icon name="back" />
        </button>
      ) : (
        <span />
      )}
      <div className="topbar-title">
        {title && <strong>{title}</strong>}
        {chip && (
          <span className="chip neutral" style={{ marginTop: 6 }}>
            {chip}
          </span>
        )}
      </div>
      {right ?? <span />}
    </header>
  );
}

const tabs: { to: string; label: string; icon: IconName }[] = [
  { to: '/', label: 'Ana Sayfa', icon: 'home' },
  { to: '/kayitli', label: 'Kayıtlı', icon: 'bookmark' },
  { to: '/ara', label: 'Ara', icon: 'search' },
  { to: '/araclar', label: 'Araçlar', icon: 'tools' },
  { to: '/hakkinda', label: 'Hakkında', icon: 'info' },
];

export function TabBar() {
  return (
    <nav className="tabbar" aria-label="Ana gezinme">
      {tabs.map((t) => (
        <NavLink key={t.to} to={t.to} end={t.to === '/'} className={({ isActive }) => `tab${isActive ? ' active' : ''}`}>
          {({ isActive }) => (
            <>
              <Icon name={t.icon} size={24} filled={isActive && t.icon === 'bookmark'} />
              <span>{t.label}</span>
            </>
          )}
        </NavLink>
      ))}
    </nav>
  );
}
