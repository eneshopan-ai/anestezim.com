import { L } from '../lib/lang';
import { useEffect, useMemo, useRef, useState } from 'react';
import { brandItem, FLAG_SUSPENDED, FLAG_TR, type Brand, type BrandDb, type Item } from '../lib/brands';
import type { Db, Drug, Level } from '../lib/data';
import { ddinterDrugUrl, ddinterPairUrl, drugbankUrl, mechanismsOf } from '../lib/data';
import { profile } from '../lib/check';
import { fold } from '../lib/search';
import { LEVELS, LEVEL_ORDER, MECH } from '../lib/severity';
import { Icon } from './Icon';

const ATC_CUTS = [1, 3, 4, 5, 7];

function AtcChain({ db, code }: { db: Db; code: string }) {
  const parts = ATC_CUTS.filter((n) => n <= code.length).map((n) => code.slice(0, n));
  return (
    <li className="atc">
      <code>{code}</code>
      <span className="atc-chain">
        {parts.map((p, k) => (
          <span key={p}>
            {k > 0 && <span className="atc-sep"> › </span>}
            {db.meta.atc[p] ?? p}
          </span>
        ))}
      </span>
    </li>
  );
}

interface Props {
  db: Db;
  drug: Drug;
  list: number[];
  brands: BrandDb | null;
  onAdd: (items: Item[]) => void;
  onOpen: (idx: number) => void;
  onClose: () => void;
}

const PAGE = 120;

const drugItem = (d: Drug): Item => ({ kind: 'drug', id: d.id });

function BrandList({ title, list, drug, onAdd }: { title: string; list: Brand[]; drug: Drug; onAdd: (i: Item[]) => void }) {
  const [all, setAll] = useState(false);
  if (!list.length) return null;
  const shown = all ? list : list.slice(0, 24);
  return (
    <div className="brand-group">
      <h4>
        {title} <span className="muted">· {list.length}</span>
      </h4>
      <ul className="brand-list">
        {shown.map((b) => {
          const others = b.drugs.filter((d) => d.idx !== drug.idx).map((d) => d.name);
          return (
            <li key={`${b.flags}:${b.name}`}>
              <button
                className="brand-pill"
                onClick={() => onAdd([brandItem(b)])}
                title={`${b.example}${b.products > 1 ? ` (+${b.products - 1} ${L('ürün', 'products')})` : ''} — ${L('listeye ekle', 'add to list')}`}
              >
                <span className="brand-pill-name">{b.name}</span>
                {(others.length > 0 || b.missing.length > 0) && (
                  <span className="brand-pill-plus">+ {[...others, ...b.missing].join(', ')}</span>
                )}
                {b.flags & FLAG_SUSPENDED ? <span className="tag tag-warn">{L('askıda', 'suspended')}</span> : null}
              </button>
            </li>
          );
        })}
      </ul>
      {list.length > shown.length && (
        <button className="btn ghost block" onClick={() => setAll(true)}>
          {L('Tümünü göster', 'Show all')} ({list.length})
        </button>
      )}
    </div>
  );
}

export function DrugSheet({ db, brands, drug, list, onAdd, onOpen, onClose }: Props) {
  const [filter, setFilter] = useState<Level | null>(null);
  const [q, setQ] = useState('');
  const [limit, setLimit] = useState(PAGE);
  const panel = useRef<HTMLDivElement>(null);
  const inList = new Set(list);
  const counts = useMemo(() => profile(db, drug.idx), [db, drug.idx]);

  const rows = useMemo(() => {
    const rank = (l: Level) => LEVEL_ORDER.indexOf(l);
    return Array.from(db.pairsOf(drug.idx), (p) => {
      const pair = db.pairAt(p);
      const other = db.drugs[pair.a === drug.idx ? pair.b : pair.a];
      return { pair, other };
    }).sort((x, y) => rank(x.pair.level) - rank(y.pair.level) || x.other.name.localeCompare(y.other.name));
  }, [db, drug.idx]);

  const fq = fold(q);
  const shown = rows.filter((r) => (filter == null || r.pair.level === filter) && (!fq || fold(r.other.name).includes(fq)));

  useEffect(() => {
    setFilter(null);
    setQ('');
    setLimit(PAGE);
    panel.current?.focus();
    panel.current?.scrollTo({ top: 0 });
  }, [drug.idx]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && onClose();
    document.addEventListener('keydown', onKey);
    document.body.classList.add('no-scroll');
    return () => {
      document.removeEventListener('keydown', onKey);
      document.body.classList.remove('no-scroll');
    };
  }, [onClose]);

  return (
    <div className="sheet-backdrop" onClick={onClose}>
      <div
        className="sheet"
        role="dialog"
        aria-modal="true"
        aria-labelledby="sheet-title"
        tabIndex={-1}
        ref={panel}
        onClick={(e) => e.stopPropagation()}
      >
        <header className="sheet-head">
          <div>
            <p className="eyebrow">
              DDInter{drug.id}
              {drug.type && drug.type !== 'None' ? ` · ${drug.type}` : ''}
            </p>
            <h2 id="sheet-title">{drug.name}</h2>
          </div>
          <button className="icon-btn" onClick={onClose} aria-label={L('Kapat', 'Close')}>
            <Icon name="close" />
          </button>
        </header>

        <div className="sheet-links">
          {!inList.has(drug.idx) && (
            <button className="btn primary" onClick={() => onAdd([drugItem(drug)])}>
              <Icon name="plus" /> {L('Listeye ekle', 'Add to list')}
            </button>
          )}
          <a className="btn soft" href={ddinterDrugUrl(drug)} target="_blank" rel="noreferrer">
            DDInter <Icon name="external" size={14} />
          </a>
          {drug.drugbank && (
            <a className="btn soft" href={drugbankUrl(drug)} target="_blank" rel="noreferrer">
              DrugBank {drug.drugbank} <Icon name="external" size={14} />
            </a>
          )}
        </div>

        {drug.atc.length > 0 && (
          <section className="sheet-sec">
            <h3>{L('ATC sınıflandırması', 'ATC classification')}</h3>
            <ul className="atc-list">
              {drug.atc.map((c) => (
                <AtcChain key={c} db={db} code={c} />
              ))}
            </ul>
          </section>
        )}

        {brands && (
          <section className="sheet-sec">
            <h3>{L('Piyasa adları', 'Brand names')}</h3>
            {(() => {
              const all = brands.byDrug.get(drug.idx) ?? [];
              const tr = all.filter((b) => b.flags & FLAG_TR).sort((a, b) => a.drugs.length - b.drugs.length || a.name.localeCompare(b.name, 'tr'));
              const us = all.filter((b) => !(b.flags & FLAG_TR)).sort((a, b) => a.drugs.length - b.drugs.length || a.name.localeCompare(b.name));
              if (!all.length) return <p className="muted">{L('TİTCK ruhsatlı ürün listesinde ve RxNorm’da bu etkin maddeyi içeren piyasa adı bulunamadı.', 'No brand name containing this active ingredient was found in the TİTCK licensed product list or RxNorm.')}</p>;
              return (
                <>
                  <BrandList title={L('Türkiye (TİTCK)', 'Türkiye (TİTCK)')} list={tr} drug={drug} onAdd={onAdd} />
                  <BrandList title={L('ABD (RxNorm)', 'USA (RxNorm)')} list={us} drug={drug} onAdd={onAdd} />
                  <p className="muted small">{L('“+” ile gösterilenler kombinasyon ürünün diğer bileşenleridir. Bir ada dokunmak ürünü listeye ekler.', 'Names after “+” are the other ingredients of a combination product. Tapping a name adds the product to the list.')}</p>
                </>
              );
            })()}
          </section>
        )}

        <section className="sheet-sec">
          <h3>
            {L('Etkileşim profili', 'Interaction profile')}{' '}
            <span className="muted">
              · {rows.length} {L('kayıt', 'records')}
            </span>
          </h3>
          <div className={`tiles small ${filter != null ? 'filtering' : ''}`} role="group" aria-label={L('Düzeye göre süz', 'Filter by level')}>
            {LEVEL_ORDER.map((l) => (
              <button
                key={l}
                className={`tile sev-${LEVELS[l].key}`}
                aria-pressed={filter === l}
                disabled={!counts[l]}
                onClick={() => {
                  setFilter((f) => (f === l ? null : l));
                  setLimit(PAGE);
                }}
              >
                <span className="tile-n">{counts[l]}</span>
                <span className="tile-l">
                  <span className="lbl-long">{LEVELS[l].label}</span>
                  <span className="lbl-short">{LEVELS[l].short}</span>
                </span>
              </button>
            ))}
          </div>
          <div className="combo slim">
            <Icon name="search" />
            <input
              type="search"
              placeholder={L('Etkileşen ilaçlarda ara', 'Search interacting drugs')}
              value={q}
              onChange={(e) => {
                setQ(e.target.value);
                setLimit(PAGE);
              }}
            />
          </div>
          <ul className="inter-list">
            {shown.slice(0, limit).map(({ pair, other }) => (
              <li key={other.idx} className={`sev-${LEVELS[pair.level].key}`}>
                <span className="dot" title={LEVELS[pair.level].label} aria-label={LEVELS[pair.level].label} />
                <button className="link-btn inter-name" onClick={() => onOpen(other.idx)}>
                  {other.name}
                </button>
                <span className="inter-mech">
                  {mechanismsOf(pair.mech)
                    .map((m) => MECH[m].label)
                    .join(', ')}
                </span>
                <a
                  className="icon-btn sm"
                  href={ddinterPairUrl(pair)}
                  target="_blank"
                  rel="noreferrer"
                  title={L('DDInter kaydı', 'DDInter record')}
                  aria-label={L(`${drug.name} ve ${other.name} DDInter kaydı`, `DDInter record of ${drug.name} and ${other.name}`)}
                >
                  <Icon name="external" size={14} />
                </a>
                {inList.has(other.idx) ? (
                  <span className="icon-btn sm in" title={L('Listede', 'In list')}>
                    <Icon name="check" size={14} />
                  </span>
                ) : (
                  <button
                    className="icon-btn sm"
                    onClick={() => onAdd([drugItem(other)])}
                    title={L('Listeye ekle', 'Add to list')}
                    aria-label={L(`${other.name} ilacını listeye ekle`, `Add ${other.name} to the list`)}
                  >
                    <Icon name="plus" size={14} />
                  </button>
                )}
              </li>
            ))}
          </ul>
          {shown.length > limit && (
            <button className="btn ghost block" onClick={() => setLimit((n) => n + PAGE)}>
              {L(`${shown.length - limit} kayıt daha göster`, `Show ${shown.length - limit} more records`)}
            </button>
          )}
          {shown.length === 0 && <p className="muted">{L('Eşleşen kayıt yok.', 'No matching records.')}</p>}
        </section>
      </div>
    </div>
  );
}
