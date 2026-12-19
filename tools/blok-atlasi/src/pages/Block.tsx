import { useEffect } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { catalogById, citationOrder, kindLabel, noteById, regionById } from '../data';
import { TopBar } from '../components/Chrome';
import { Icon } from '../components/Icon';
import { NysoraEmbed } from '../components/NysoraEmbed';
import { NysoraCredit } from '../components/NysoraCredit';
import { sections } from '../components/sections';
import { SonoView } from '../components/SonoView';
import { useProgress, useRecent, useSaved } from '../lib/storage';
import { NotFound } from './NotFound';

export function SaveButton({ id }: { id: string }) {
  const { isSaved, toggle } = useSaved();
  const saved = isSaved(id);
  return (
    <button
      className={`icon-btn${saved ? ' active' : ''}`}
      onClick={() => toggle(id)}
      aria-pressed={saved}
      aria-label={saved ? 'Kayıtlılardan çıkar' : 'Kaydet'}
    >
      <Icon name="bookmark" filled={saved} />
    </button>
  );
}

/** Bloğun ana sayfası: içerik NYSORA'dan gelir. */
export function BlockPage() {
  const { id = '' } = useParams();
  const block = catalogById[id];
  const note = noteById[id];
  const navigate = useNavigate();
  const { push } = useRecent();

  useEffect(() => {
    if (block) push(block.id);
  }, [block, push]);

  if (!block) return <NotFound />;
  const main = block.links[0];

  return (
    <div>
      <TopBar chip={regionById[block.region].short} right={<SaveButton id={block.id} />} />

      <h1 className="display" style={{ fontSize: 'clamp(28px, 7.4vw, 36px)' }}>
        {block.name}
      </h1>
      <p className="muted" style={{ margin: '6px 0 0', fontSize: 15 }}>
        {block.nameEn}
      </p>

      <NysoraCredit />

      <div className="hero-actions">
        <button className="btn primary" onClick={() => navigate(`/blok/${block.id}/oku/0`)}>
          <Icon name="book" size={18} /> Uygulamada oku
        </button>
        <a className="btn secondary" href={main.url} target="_blank" rel="noreferrer">
          NYSORA <Icon name="external" size={18} />
        </a>
      </div>

      <h2 className="h2">Önizleme</h2>
      <NysoraEmbed url={main.url} title={main.title} />
      <p className="caption">Önizleme nysora.com tarafından sunulur.</p>

      <h2 className="h2">NYSORA kaynakları</h2>
      <div className="list">
        {block.links.map((l, i) => (
          <div key={l.url} className="ext-link">
            <Link to={`/blok/${block.id}/oku/${i}`} style={{ flex: 1, minWidth: 0, display: 'flex', alignItems: 'center', gap: 14 }}>
              <span className="ico">
                <Icon name={l.kind === 'video' ? 'play' : 'book'} size={20} />
              </span>
              <span style={{ minWidth: 0 }}>
                <span className="chip neutral" style={{ fontSize: 12, padding: '2px 8px', marginBottom: 4 }}>
                  {kindLabel[l.kind]}
                </span>
                <strong>{l.title}</strong>
              </span>
            </Link>
            <a className="icon-btn" href={l.url} target="_blank" rel="noreferrer" aria-label={`${l.title} — nysora.com'da aç`}>
              <Icon name="external" size={18} />
            </a>
          </div>
        ))}
      </div>

      {note && (
        <>
          <h2 className="h2">Ek: Türkçe literatür özeti</h2>
          <Link to={`/blok/${block.id}/ozet`} className="card" style={{ display: 'block' }}>
            <span className="chip warn">NYSORA içeriği değildir</span>
            <p style={{ margin: '10px 0 12px', fontSize: 15, color: 'var(--text-2)' }}>
              Hakemli makale ve kılavuzlardan derlenmiş, her cümlesi kaynakçaya bağlı Türkçe çalışma notu ve şematik sono-anatomi.{' '}
              {citationOrder(note).length} kaynak.
            </p>
            <SonoView sono={note.sono} compact />
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6, marginTop: 12, color: 'var(--brand)', fontWeight: 650 }}>
              Özeti aç <Icon name="chevron" size={18} />
            </span>
          </Link>
        </>
      )}
    </div>
  );
}

/** Ek Türkçe literatür özetinin bölüm listesi. */
export function NotesPage() {
  const { id = '' } = useParams();
  const block = catalogById[id];
  const note = noteById[id];
  const navigate = useNavigate();
  const { progress } = useProgress();

  if (!block || !note) return <NotFound />;
  const done = new Set(progress[note.id] ?? []);

  return (
    <div>
      <TopBar title={block.name} chip="Türkçe literatür özeti" right={<SaveButton id={block.id} />} />

      <div className="callout warn" style={{ marginTop: 4 }}>
        <strong>Bu bölüm NYSORA içeriği değildir</strong>
        Hakemli makale, kılavuz ve ders kitaplarından derlenmiş ek çalışma notudur; her ifade numaralı kaynağa bağlıdır. Ana içerik için{' '}
        <Link to={`/blok/${block.id}`} style={{ textDecoration: 'underline' }}>
          NYSORA sayfasına
        </Link>{' '}
        dönün.
      </div>

      <p className="lede">{note.summary}</p>

      <div className="chip-row" style={{ marginTop: 14 }}>
        <span className={`chip ${note.level === 'Temel' ? 'ok' : note.level === 'Orta' ? 'neutral' : 'warn'}`}>{note.level}</span>
        <span className="chip neutral">{citationOrder(note).length} kaynak</span>
        <span className="chip neutral">
          {done.size}/{sections.length} bölüm okundu
        </span>
      </div>

      <div className="hero-actions">
        <button
          className="btn primary"
          onClick={() => navigate(`/blok/${block.id}/ozet/${(sections.find((s) => !done.has(s.key)) ?? sections[0]).key}`)}
        >
          <Icon name="play" size={18} filled /> {done.size ? 'Devam et' : 'Başla'}
        </button>
        <button className="btn secondary" onClick={() => navigate(`/blok/${block.id}/ozet/sono-anatomi`)}>
          Sono-şema
        </button>
      </div>

      <nav className="section-list" aria-label="Bölümler">
        {sections.map((s) => (
          <Link key={s.key} to={`/blok/${block.id}/ozet/${s.key}`} className="section-link">
            <span className="title">{s.title}</span>
            {done.has(s.key) && <Icon name="check" size={20} className="done" />}
            <Icon name="chevron" className="chev" />
          </Link>
        ))}
      </nav>
    </div>
  );
}
