import { useState } from 'react';
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom';
import { catalogById, kindLabel } from '../data';
import { Icon } from '../components/Icon';
import { NotFound } from './NotFound';

/*
 * NYSORA okuyucu: seçilen NYSORA sayfasını uygulama içinde, NYSORA'nın kendi
 * sunucusundan açar. Çerçeve kısıtlaması uygulanmaz (sandbox yok): NYSORA
 * sayfanın başka sitelerde gösterilmesini engelliyorsa tarayıcı bu tercihe
 * uyar ve kullanıcı "Tarayıcıda aç" ile sayfaya yönlendirilir.
 */
export function ReaderPage() {
  const { id = '', n = '0' } = useParams();
  const block = catalogById[id];
  const index = Number(n);
  const link = block?.links[index];
  const navigate = useNavigate();
  const location = useLocation();
  const [loaded, setLoaded] = useState(false);

  if (!block || !link) return <NotFound />;
  const close = () => (location.key === 'default' ? navigate(`/blok/${block.id}`) : navigate(-1));

  return (
    <div className="reader">
      <header className="reader-bar">
        <button className="icon-btn" onClick={close} aria-label="Kapat">
          <Icon name="back" />
        </button>
        <div className="reader-title">
          <strong>{link.title}</strong>
          <span>NYSORA · {kindLabel[link.kind]}</span>
        </div>
        <a className="icon-btn" href={link.url} target="_blank" rel="noreferrer" aria-label="Tarayıcıda aç">
          <Icon name="external" />
        </a>
      </header>

      {block.links.length > 1 && (
        <nav className="reader-tabs" aria-label="NYSORA kaynakları">
          {block.links.map((l, i) => (
            <Link key={l.url} to={`/blok/${block.id}/oku/${i}`} replace className={`chip ${i === index ? '' : 'neutral'}`}>
              {kindLabel[l.kind]}
            </Link>
          ))}
        </nav>
      )}

      <div className="reader-frame">
        {!loaded && <div className="reader-loading">nysora.com yükleniyor…</div>}
        <iframe
          key={link.url}
          title={link.title}
          src={link.url}
          referrerPolicy="strict-origin-when-cross-origin"
          onLoad={() => setLoaded(true)}
        />
      </div>

      <div className="reader-foot">
        Sayfa görünmüyorsa NYSORA bu sayfanın başka sitelerde gösterilmesine izin vermiyor olabilir.{' '}
        <a href={link.url} target="_blank" rel="noreferrer">
          nysora.com'da aç →
        </a>
      </div>
    </div>
  );
}
