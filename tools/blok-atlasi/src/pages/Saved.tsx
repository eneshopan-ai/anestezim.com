import { Link } from 'react-router-dom';
import { catalogById } from '../data';
import { BlockBadge } from '../components/Art';
import { Icon } from '../components/Icon';
import { useSaved } from '../lib/storage';

export function SavedPage() {
  const { saved, toggle } = useSaved();
  const list = saved.map((id) => catalogById[id]).filter(Boolean);

  return (
    <div>
      <header style={{ padding: '14px 2px 12px' }}>
        <span className="eyebrow">Koleksiyonun</span>
        <h1 className="display">Kayıtlı</h1>
      </header>

      {list.length === 0 ? (
        <div className="empty">
          <Icon name="bookmark" size={40} />
          <h2>Henüz kayıtlı blok yok</h2>
          <p>Bir blok sayfasında sağ üstteki yer imi simgesine dokunarak hızlı erişim listene ekle.</p>
        </div>
      ) : (
        <div className="list">
          {list.map((b) => (
            <div key={b.id} className="block-row">
              <BlockBadge region={b.region} name={b.name} />
              <Link to={`/blok/${b.id}`} style={{ minWidth: 0 }}>
                <h3>{b.name}</h3>
                <p>{b.nameEn}</p>
              </Link>
              <button className="icon-btn active" onClick={() => toggle(b.id)} aria-label={`${b.name} kaydını kaldır`}>
                <Icon name="bookmark" filled />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
