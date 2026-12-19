import { createContext, Fragment, useContext, useEffect, useState, type ReactNode } from 'react';
import { useLocation } from 'react-router-dom';
import { CITE, references, referenceHref } from '../data';
import { Icon } from './Icon';

/*
 * Atıflar: metindeki [[kaynak-id]] işaretçileri, bloğun kaynak sırasındaki
 * numarasıyla üst simge olarak gösterilir. Dokunulduğunda künye alttan açılan
 * bir panelde görünür; böylece okuyucu sayfadan ayrılmadan kaynağı doğrular.
 */

const SheetContext = createContext<(id: string, n: number) => void>(() => {});

export function CiteProvider({ children }: { children: ReactNode }) {
  const [open, setOpen] = useState<{ id: string; n: number } | null>(null);
  const { pathname } = useLocation();

  // Sayfa değişince panel kapanır; aksi halde arka plan yeni sayfayı örter.
  useEffect(() => setOpen(null), [pathname]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && setOpen(null);
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open]);

  const ref = open ? references[open.id] : undefined;

  return (
    <SheetContext.Provider value={(id, n) => setOpen({ id, n })}>
      {children}
      {ref && open && (
        <div className="sheet-backdrop" onClick={() => setOpen(null)}>
          <div
            className="sheet"
            role="dialog"
            aria-modal="true"
            aria-label={`Kaynak ${open.n}`}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="sheet-grip" />
            <div className="sheet-head">
              <span className="chip">Kaynak {open.n}</span>
              <span className="chip neutral">{ref.kind}</span>
              <button className="icon-btn sheet-close" onClick={() => setOpen(null)} aria-label="Kapat">
                <Icon name="close" size={20} />
              </button>
            </div>
            <p className="sheet-citation">{ref.citation}</p>
            <div className="chip-row">
              {ref.doi && <span className="chip neutral">DOI {ref.doi}</span>}
              {ref.pmid && <span className="chip neutral">PMID {ref.pmid}</span>}
            </div>
            <a className="btn primary sheet-cta" href={referenceHref(ref)} target="_blank" rel="noreferrer">
              Kaynağı doğrula <Icon name="external" size={18} />
            </a>
          </div>
        </div>
      )}
    </SheetContext.Provider>
  );
}

/** Atıf işaretçilerini içeren metni işler. */
export function Rich({ text, order }: { text: string; order: string[] }) {
  const openSheet = useContext(SheetContext);
  const parts: ReactNode[] = [];
  let last = 0;
  let pending: string[] = [];

  const flush = (key: string) => {
    if (!pending.length) return;
    const ids = pending;
    pending = [];
    parts.push(
      <sup className="cite" key={key}>
        {ids.map((id, i) => {
          const n = order.indexOf(id) + 1;
          return (
            <Fragment key={id}>
              {i > 0 && ','}
              <a
                href="#"
                onClick={(e) => {
                  e.preventDefault();
                  openSheet(id, n);
                }}
                aria-label={`Kaynak ${n}`}
              >
                {n}
              </a>
            </Fragment>
          );
        })}
      </sup>,
    );
  };

  for (const m of text.matchAll(CITE)) {
    const idx = m.index ?? 0;
    const between = text.slice(last, idx);
    if (between.trim()) {
      flush(`c${idx}`);
      parts.push(between.replace(/\s+$/, ''));
    }
    pending.push(m[1]);
    last = idx + m[0].length;
  }
  flush('end');
  const tail = text.slice(last);
  if (tail.trim()) parts.push(tail.replace(/^\s+(?=[.,;:])/, ''));

  return <>{parts}</>;
}
