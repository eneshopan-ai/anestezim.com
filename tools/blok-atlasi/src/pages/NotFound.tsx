import { Link } from 'react-router-dom';
import { TopBar } from '../components/Chrome';
import { Icon } from '../components/Icon';

export function NotFound() {
  return (
    <div>
      <TopBar />
      <div className="empty">
        <Icon name="search" size={40} />
        <h2>Sayfa bulunamadı</h2>
        <p>Aradığın blok ya da bölüm mevcut değil.</p>
        <Link to="/" className="btn primary" style={{ display: 'inline-flex', marginTop: 12 }}>
          Ana sayfaya dön
        </Link>
      </div>
    </div>
  );
}
