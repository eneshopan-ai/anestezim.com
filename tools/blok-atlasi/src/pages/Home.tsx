import { Link, useNavigate } from 'react-router-dom';
import { catalog, catalogById, catalogInRegion, regions } from '../data';
import { BlockBadge, RegionArt } from '../components/Art';
import { Icon } from '../components/Icon';
import { NysoraCredit } from '../components/NysoraCredit';
import { useRecent, useStored } from '../lib/storage';
import { currentStreak, dayKey, emptyStreak, type StreakState } from '../lib/daily';

export function Home() {
  const navigate = useNavigate();
  const { recent } = useRecent();
  const [streak] = useStored<StreakState>('streak', emptyStreak);
  const today = dayKey();
  const answeredToday = streak.answers[today] !== undefined;
  const count = currentStreak(streak, today);
  const recentBlocks = recent.map((id) => catalogById[id]).filter(Boolean).slice(0, 6);

  return (
    <div>
      <header style={{ padding: '14px 2px 4px' }}>
        <a className="site-back" href="../">
          <Icon name="back" size={16} />
          Anestezim.com
        </a>
        <span className="eyebrow">NYSORA blok rehberi</span>
        <h1 className="display">Blok Atlası</h1>
      </header>

      <NysoraCredit compact />

      <button className="search-field" style={{ marginTop: 14 }} onClick={() => navigate('/ara')}>
        <Icon name="search" size={22} />
        <span>{catalog.length} blok içinde ara…</span>
      </button>

      <Link to="/gunluk" className="daily">
        <div>
          <span className={`chip ${answeredToday ? 'ok' : ''}`}>
            <Icon name={answeredToday ? 'check' : 'sparkle'} size={16} />
            {answeredToday ? 'Bugün tamamlandı' : 'Yeni'}
          </span>
          <h3>Günün sorusu</h3>
          <span className="muted" style={{ fontSize: 15 }}>
            Her gün bir soru yanıtla, serini sürdür.
          </span>
        </div>
        <div style={{ textAlign: 'center' }}>
          <span className="streak" aria-label={`${count} günlük seri`}>
            <Icon name="flame" size={22} filled />
            {count}
          </span>
          <div className="muted" style={{ fontSize: 12, fontWeight: 600 }}>
            gün
          </div>
        </div>
      </Link>

      <h2 className="h2">Kategoriler</h2>
      <div className="grid-2">
        {regions.map((r) => (
          <Link key={r.id} to={`/bolge/${r.id}`} className="region-card">
            <RegionArt region={r} />
            <span className="chip">{catalogInRegion(r.id).length} blok</span>
            <h3>{r.name}</h3>
          </Link>
        ))}
      </div>

      {recentBlocks.length > 0 && (
        <>
          <h2 className="h2">Kaldığın yerden</h2>
          <div className="hscroll">
            {recentBlocks.map((b) => (
              <Link key={b.id} to={`/blok/${b.id}`} className="mini-card">
                <BlockBadge region={b.region} name={b.name} />
                <h4>{b.name}</h4>
                <p>{b.nameEn}</p>
              </Link>
            ))}
          </div>
        </>
      )}

      <h2 className="h2">Güvenlik</h2>
      <Link to="/araclar/last" className="ext-link">
        <span className="ico" style={{ background: 'var(--danger-soft)', color: 'var(--danger)' }}>
          <Icon name="alert" size={22} />
        </span>
        <span style={{ flex: 1 }}>
          <strong>LAST protokolü</strong>
          <span>Lokal anestezik sistemik toksisitesi — ASRA kontrol listesi</span>
        </span>
        <Icon name="chevron" className="chev" />
      </Link>

      <p className="footer-note">
        Blok içerikleri NYSORA'nın (nysora.com) sayfalarından, NYSORA'nın kendi sunucusu üzerinden açılır; bu uygulama içerikleri
        kopyalamaz. Bağımsız bir rehberdir, NYSORA ile bağlantılı değildir.{' '}
        <Link to="/hakkinda" style={{ color: 'var(--brand)' }}>
          Ayrıntılar
        </Link>
      </p>
    </div>
  );
}
