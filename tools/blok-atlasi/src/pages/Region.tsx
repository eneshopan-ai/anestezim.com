import { Link, useParams } from 'react-router-dom';
import { catalogInRegion, noteById, regionById, regionIndex, type RegionId } from '../data';
import { BlockBadge } from '../components/Art';
import { TopBar } from '../components/Chrome';
import { Icon } from '../components/Icon';
import { NotFound } from './NotFound';

export function RegionPage() {
  const { id } = useParams();
  const region = regionById[id as RegionId];
  if (!region) return <NotFound />;
  const list = catalogInRegion(region.id);

  return (
    <div>
      <TopBar title={region.name} chip={`${list.length} blok`} />
      <p className="lede" style={{ margin: '4px 2px 18px' }}>
        {region.description}
      </p>
      <div className="list">
        {list.map((b) => (
          <Link key={b.id} to={`/blok/${b.id}`} className="block-row">
            <BlockBadge region={b.region} name={b.name} />
            <div style={{ minWidth: 0 }}>
              <h3>{b.name}</h3>
              <p>{b.nameEn}</p>
              <div className="chip-row" style={{ marginTop: 8 }}>
                <span className="chip">NYSORA · {b.links.length} kaynak</span>
                {noteById[b.id] && <span className="chip neutral">+ Türkçe özet</span>}
              </div>
            </div>
            <Icon name="chevron" className="chev" />
          </Link>
        ))}
      </div>

      <h2 className="h2">NYSORA'da bu bölüm</h2>
      <div className="list">
        {regionIndex[region.id].map((l) => (
          <a key={l.url} className="ext-link" href={l.url} target="_blank" rel="noreferrer">
            <span className="ico">
              <Icon name="external" size={20} />
            </span>
            <span style={{ minWidth: 0 }}>
              <strong>{l.title}</strong>
              <span>nysora.com</span>
            </span>
          </a>
        ))}
      </div>
    </div>
  );
}
