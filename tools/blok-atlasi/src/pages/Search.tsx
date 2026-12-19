import { useEffect, useMemo, useRef } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { catalog } from '../data';
import { BlockBadge } from '../components/Art';
import { Icon } from '../components/Icon';
import { highlight, search } from '../lib/search';

const suggestions = ['omuz', 'kalça kırığı', 'diz', 'frenik', 'meme', 'kosta kırığı', 'sezaryen', 'el cerrahisi'];

export function SearchPage() {
  const [params, setParams] = useSearchParams();
  const q = params.get('q') ?? '';
  const input = useRef<HTMLInputElement>(null);
  const hits = useMemo(() => search(q), [q]);

  useEffect(() => {
    input.current?.focus();
  }, []);

  const setQ = (v: string) => setParams(v ? { q: v } : {}, { replace: true });

  return (
    <div>
      <header style={{ padding: '14px 2px 12px' }}>
        <span className="eyebrow">{catalog.length} blok içinde</span>
        <h1 className="display">Ara</h1>
      </header>

      <label className="search-field">
        <Icon name="search" size={22} />
        <span className="sr-only">Arama</span>
        <input
          ref={input}
          type="search"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="ör. frenik, kalça kırığı, PENG"
          autoComplete="off"
          enterKeyHint="search"
        />
        {q && (
          <button onClick={() => setQ('')} aria-label="Temizle">
            <Icon name="close" size={20} />
          </button>
        )}
      </label>

      {!q && (
        <>
          <h2 className="h2">Öneriler</h2>
          <div className="chip-row">
            {suggestions.map((s) => (
              <button key={s} className="chip neutral" onClick={() => setQ(s)}>
                {s}
              </button>
            ))}
          </div>
        </>
      )}

      {q && (
        <p className="muted" style={{ margin: '18px 2px 10px', fontSize: 14 }} aria-live="polite">
          {hits.length ? `${hits.length} sonuç` : 'Sonuç bulunamadı'}
        </p>
      )}

      <div className="list">
        {hits.map(({ block, snippet }) => (
          <Link key={block.id} to={`/blok/${block.id}`} className="block-row">
            <BlockBadge region={block.region} name={block.name} />
            <div style={{ minWidth: 0 }}>
              <h3>
                {highlight(block.name, q).map((p, i) => (p.hit ? <mark key={i}>{p.text}</mark> : p.text))}
              </h3>
              {snippet && (
                <p>
                  {highlight(snippet, q).map((p, i) => (p.hit ? <mark key={i}>{p.text}</mark> : p.text))}
                </p>
              )}
            </div>
            <Icon name="chevron" className="chev" />
          </Link>
        ))}
      </div>
    </div>
  );
}
