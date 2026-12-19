import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { references, referenceHref, type Block } from '../data';
import { Rich } from './Cite';
import { Icon } from './Icon';
import { SonoView } from './SonoView';

export interface SectionDef {
  key: string;
  title: string;
  render: (b: Block, order: string[]) => ReactNode;
}

const Bullets = ({ items, order }: { items: string[]; order: string[] }) => (
  <ul>
    {items.map((t, i) => (
      <li key={i}>
        <Rich text={t} order={order} />
      </li>
    ))}
  </ul>
);

function srcLabel(src: string | undefined, order: string[]) {
  if (!src) return null;
  if (src === 'nysora') return <span className="src">NYSORA</span>;
  return <span className="src">[{order.indexOf(src) + 1}]</span>;
}

export const sections: SectionDef[] = [
  {
    key: 'hizli-bilgiler',
    title: 'Endikasyonlar & hızlı bilgiler',
    render: (b, order) => (
      <>
        <dl className="facts">
          {b.quick.map((q) => (
            <div className="fact" key={q.label}>
              <dt>{q.label}</dt>
              <dd>
                {q.value}
                {srcLabel(q.src, order)}
              </dd>
            </div>
          ))}
        </dl>
        <h3 className="h2">Endikasyonlar</h3>
        <Bullets items={b.indications} order={order} />
        <h3 className="h2">Kontrendikasyonlar ve dikkat</h3>
        <Bullets items={b.contraindications} order={order} />
        <div className="callout info">
          <strong>Genel ilkeler</strong>
          Tüm bloklarda aydınlatılmış onam, monitörizasyon, resüsitasyon ekipmanı ve lipid emülsiyonuna erişim, iğne ucunun sürekli
          görüntülenmesi, aspirasyon ve fraksiyone enjeksiyon temel güvenlik ilkeleridir.
        </div>
      </>
    ),
  },
  {
    key: 'anatomi',
    title: 'Anatomi',
    render: (b, order) => (
      <>
        {b.anatomy.map((t, i) => (
          <p key={i}>
            <Rich text={t} order={order} />
          </p>
        ))}
      </>
    ),
  },
  {
    key: 'sono-anatomi',
    title: 'Sono-anatomi şeması',
    render: (b) => (
      <>
        <SonoView sono={b.sono} />
        <p style={{ marginTop: 18 }}>
          <strong>Hedef görüntü: </strong>
          {b.position.view}
        </p>
      </>
    ),
  },
  {
    key: 'duyusal-motor',
    title: 'Duyusal & motor blok',
    render: (b, order) => (
      <>
        <div className="coverage">
          <div className="card">
            <h4>
              <span className="dot" style={{ background: 'var(--brand)' }} /> Duyusal
            </h4>
            <Bullets items={b.coverage.sensory} order={order} />
          </div>
          <div className="card">
            <h4>
              <span className="dot" style={{ background: 'var(--ok)' }} /> Motor
            </h4>
            <Bullets items={b.coverage.motor} order={order} />
          </div>
          <div className="card">
            <h4>
              <span className="dot" style={{ background: 'var(--warn)' }} /> Kapsanmayan
            </h4>
            <Bullets items={b.coverage.notCovered} order={order} />
          </div>
        </div>
        {b.coverage.note && (
          <p>
            <Rich text={b.coverage.note} order={order} />
          </p>
        )}
      </>
    ),
  },
  {
    key: 'pozisyon',
    title: 'Landmark & hasta pozisyonu',
    render: (b) => (
      <>
        <h3 className="h2" style={{ marginTop: 0 }}>
          Hasta pozisyonu
        </h3>
        <p>{b.position.patient}</p>
        <h3 className="h2">Prob yerleşimi</h3>
        <p>{b.position.probe}</p>
        <h3 className="h2">Hedef görüntü</h3>
        <p>{b.position.view}</p>
      </>
    ),
  },
  {
    key: 'teknik',
    title: 'Teknik',
    render: (b, order) => (
      <ol className="steps">
        {b.steps.map((s) => (
          <li key={s.title}>
            <h4>{s.title}</h4>
            <p>
              <Rich text={s.text} order={order} />
            </p>
          </li>
        ))}
      </ol>
    ),
  },
  {
    key: 'lokal-anestezik',
    title: 'Lokal anestezik seçimi',
    render: (b, order) => (
      <>
        <Bullets items={b.localAnesthetic} order={order} />
        <div className="callout warn">
          <strong>Doz güvenliği</strong>
          Toplam dozu hastanın ağırlığına, yaşına, organ fonksiyonlarına ve bloğun yerine göre hesaplayın; bilateral ve ardışık
          bloklarda dozlar toplanır. <Link to="/araclar">Doz hesaplayıcıya git →</Link>
        </div>
      </>
    ),
  },
  {
    key: 'ipuclari',
    title: 'Uzman ipuçları',
    render: (b, order) => <Bullets items={b.pearls} order={order} />,
  },
  {
    key: 'komplikasyonlar',
    title: 'Komplikasyonlar & güvenlik',
    render: (b, order) => (
      <>
        {b.complications.map((c) => (
          <div className="card" key={c.title} style={{ marginBottom: 12 }}>
            <h4 style={{ margin: '0 0 6px', fontSize: 17 }}>{c.title}</h4>
            <p style={{ margin: 0, color: 'var(--text-2)' }}>
              <Rich text={c.text} order={order} />
            </p>
          </div>
        ))}
        <Link to="/araclar/last" className="callout danger" style={{ display: 'block' }}>
          <strong>LAST şüphesinde</strong>
          ASRA kontrol listesine dayalı LAST protokolünü aç →
        </Link>
      </>
    ),
  },
  {
    key: 'kanit',
    title: 'Kanıt özeti',
    render: (b, order) => <Bullets items={b.evidence} order={order} />,
  },
  {
    key: 'kaynakca',
    title: 'Kaynakça',
    render: (_b, order) => (
      <>
        <p className="muted" style={{ fontSize: 15 }}>
          Her künye PubMed, dergi ya da yayınevi kaydıyla kontrol edilmiştir. DOI/PMID yalnızca kayıtta teyit edildiyse gösterilir.
        </p>
        <ol className="ref-list">
          {order.map((id, i) => {
            const r = references[id];
            return (
              <li key={id} id={`ref-${id}`}>
                <span className="n">{i + 1}</span>
                <span>
                  {r.citation}
                  {r.doi && <> doi:{r.doi}</>}
                  {r.pmid && <> PMID: {r.pmid}</>}
                  <br />
                  <a className="verify" href={referenceHref(r)} target="_blank" rel="noreferrer">
                    Doğrula <Icon name="external" size={14} />
                  </a>
                </span>
              </li>
            );
          })}
        </ol>
      </>
    ),
  },
];

export const sectionByKey = Object.fromEntries(sections.map((s) => [s.key, s]));
