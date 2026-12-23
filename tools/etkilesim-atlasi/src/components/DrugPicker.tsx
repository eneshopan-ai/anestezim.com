import { L } from '../lib/lang';
import { useId, useMemo, useRef, useState } from 'react';
import { brandCountries, brandItem, FLAG_SUSPENDED, itemKey, type Item, type ItemView } from '../lib/brands';
import type { Db, Level } from '../lib/data';
import { parseList, search, type Hit, type SearchIndex } from '../lib/search';
import { LEVELS } from '../lib/severity';
import { Icon } from './Icon';

export const EXAMPLE = ['Warfarin', 'Amiodarone', 'Simvastatin', 'Clarithromycin', 'Omeprazole', 'Sertraline', 'Tramadol'];

interface Props {
  db: Db;
  index: SearchIndex;
  items: Item[];
  view: ItemView;
  highest: Map<number, Level>;
  brandsReady: boolean;
  onAdd: (items: Item[]) => void;
  onRemove: (key: string) => void;
  onClear: () => void;
  onOpen: (idx: number) => void;
}

/** Arama sonucunu listeye eklenecek kalemlere çevirir. */
export function itemsOfHit(h: Hit): Item[] {
  return h.brand ? [brandItem(h.brand)] : h.drugs.map((d) => ({ kind: 'drug' as const, id: d.id }));
}

function CountryTags({ flags }: { flags: number }) {
  return (
    <>
      {brandCountries(flags).map((c) => (
        <span key={c} className={`tag ${c === 'TR' ? 'tag-tr' : 'tag-us'}`} title={c === 'TR' ? L('TİTCK ruhsatlı ürün', 'Product licensed in Türkiye (TİTCK)') : L('RxNorm (ABD)', 'RxNorm (USA)')}>
          {c === 'TR' ? c : L('ABD', 'US')}
        </span>
      ))}
    </>
  );
}

const sevKey = (l: Level | undefined) => (l != null ? `sev-${LEVELS[l].key}` : '');

export function DrugPicker({ db, index, items, view, highest, brandsReady, onAdd, onRemove, onClear, onOpen }: Props) {
  const [q, setQ] = useState('');
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(0);
  const [paste, setPaste] = useState(false);
  const [pasteText, setPasteText] = useState('');
  const [pasteReport, setPasteReport] = useState<{ added: number; unmatched: string[] } | null>(null);
  const input = useRef<HTMLInputElement>(null);
  const listboxId = useId();
  const keys = useMemo(() => new Set(items.map(itemKey)), [items]);

  const hits = useMemo(() => (q.trim() ? search(index, q, 10) : []), [index, q]);

  const choose = (k: number) => {
    const h = hits[k];
    if (!h) return;
    onAdd(itemsOfHit(h));
    setQ('');
    setActive(0);
    input.current?.focus();
  };

  const onKey = (e: React.KeyboardEvent) => {
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setOpen(true);
      setActive((a) => Math.min(a + 1, hits.length - 1));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setActive((a) => Math.max(a - 1, 0));
    } else if (e.key === 'Enter') {
      e.preventDefault();
      choose(active);
    } else if (e.key === 'Escape') {
      setOpen(false);
    } else if (e.key === 'Backspace' && !q && items.length) {
      onRemove(itemKey(items[items.length - 1]));
    }
  };

  const submitPaste = () => {
    const { found, unmatched } = parseList(index, pasteText);
    const fresh = found.flatMap(itemsOfHit).filter((it, k, a) => !keys.has(itemKey(it)) && a.findIndex((x) => itemKey(x) === itemKey(it)) === k);
    onAdd(fresh);
    setPasteReport({ added: fresh.length, unmatched });
    if (!unmatched.length) {
      setPasteText('');
      setPaste(false);
    }
  };

  const loadExample = () => {
    const byName = new Map(db.drugs.map((d) => [d.name, d]));
    onAdd(EXAMPLE.map((n) => byName.get(n)).flatMap((d) => (d ? [{ kind: 'drug' as const, id: d.id }] : [])));
  };

  const showList = open && q.trim().length > 0;
  const toIdx = (id: number) => db.byDdinterId.get(id);
  const worst = (ids: number[]) =>
    ids.reduce<Level | undefined>((m, id) => {
      const l = highest.get(toIdx(id) ?? -1);
      return l != null && (m == null || l > m) ? l : m;
    }, undefined);

  return (
    <section className="picker card" aria-labelledby="picker-title">
      <div className="picker-head">
        <h2 id="picker-title">{L('Hastanın ilaçları', 'The patient’s medications')}</h2>
        <span className="count-pill" aria-label={L(`${items.length} kalem, ${view.list.length} etkin madde`, `${items.length} items, ${view.list.length} active ingredients`)}>
          {items.length}
        </span>
      </div>

      <div className={`combo ${showList ? 'is-open' : ''}`}>
        <Icon name="search" />
        <input
          ref={input}
          type="search"
          inputMode="search"
          autoComplete="off"
          spellCheck={false}
          placeholder={L('Etkin madde ya da piyasa adı (ör. varfarin, Augmentin)', 'Active ingredient or brand name (e.g. warfarin, Augmentin)')}
          role="combobox"
          aria-expanded={showList}
          aria-controls={listboxId}
          aria-autocomplete="list"
          aria-activedescendant={showList && hits[active] ? `${listboxId}-${active}` : undefined}
          value={q}
          onChange={(e) => {
            setQ(e.target.value);
            setActive(0);
            setOpen(true);
          }}
          onFocus={() => setOpen(true)}
          onBlur={() => setTimeout(() => setOpen(false), 120)}
          onKeyDown={onKey}
        />
        {showList && (
          <ul className="combo-list" role="listbox" id={listboxId}>
            {hits.length === 0 && (
              <li className="combo-empty" role="presentation">
                <strong>{L(`“${q.trim()}” bulunamadı.`, `“${q.trim()}” not found.`)}</strong>
                <span>
                  {L('Etkin madde DDInter 2.0’da, piyasa adı TİTCK ruhsatlı ürün listesinde ya da RxNorm’da yok. Bazı ülkelere özgü etkin maddeler (ör. metamizol, deksketoprofen) DDInter’de yer almaz.', 'The active ingredient is not in DDInter 2.0, or the brand name is not in the TİTCK licensed product list or RxNorm. Active ingredients used only in some countries (e.g. metamizole, dexketoprofen) are not in DDInter.')}
                  {!brandsReady && L(' Piyasa adları hâlâ yükleniyor.', ' Brand names are still loading.')}
                </span>
              </li>
            )}
            {hits.map((h, k) => {
              const its = itemsOfHit(h);
              const already = its.length > 0 && its.every((it) => keys.has(itemKey(it)));
              const b = h.brand;
              return (
                <li
                  key={b ? `b:${b.flags}:${b.name}` : h.drugs.map((d) => d.idx).join('+')}
                  id={`${listboxId}-${k}`}
                  role="option"
                  aria-selected={k === active}
                  aria-disabled={already}
                  className={`combo-opt ${k === active ? 'is-active' : ''}`}
                  onMouseDown={(e) => e.preventDefault()}
                  onMouseEnter={() => setActive(k)}
                  onClick={() => choose(k)}
                >
                  <span className="opt-main">
                    <span className="opt-name">
                      {b ? b.name : h.drugs.map((d) => d.name).join(' + ')}
                      {b && <CountryTags flags={b.flags} />}
                      {b && b.flags & FLAG_SUSPENDED ? <span className="tag tag-warn">{L('ruhsatı askıda', 'licence suspended')}</span> : null}
                    </span>
                    {b ? (
                      <span className="opt-via">
                        {b.drugs.length ? b.drugs.map((d) => d.name).join(' + ') : L('Denetlenebilir etkin madde yok', 'No ingredient that can be checked')}
                        {b.missing.length > 0 && <span className="warn-text"> · {L('denetlenemez', 'cannot be checked')}: {b.missing.join(', ')}</span>}
                      </span>
                    ) : (
                      h.via && <span className="opt-via">{L(`“${h.via}” adıyla`, `as “${h.via}”`)}</span>
                    )}
                  </span>
                  <span className="opt-meta">
                    {already ? (
                      <span className="opt-in">
                        <Icon name="check" size={14} /> {L('listede', 'in list')}
                      </span>
                    ) : b ? (
                      b.products > 1 && <span className="opt-count">{b.products} {L('ürün', 'products')}</span>
                    ) : (
                      h.drugs[0]?.atc[0] && <code>{h.drugs[0].atc[0]}</code>
                    )}
                  </span>
                </li>
              );
            })}
          </ul>
        )}
      </div>

      {items.length > 0 ? (
        <ul className="chips" aria-label={L('Seçili ilaçlar', 'Selected drugs')}>
          {items.map((it) => {
            const key = itemKey(it);
            if (it.kind === 'drug') {
              const idx = toIdx(it.id);
              if (idx === undefined) return null;
              const d = db.drugs[idx];
              return (
                <li key={key} className={`chip ${sevKey(highest.get(idx))}`}>
                  <button className="chip-main" onClick={() => onOpen(idx)} title={`${d.name} — ${L('ayrıntılar', 'details')}`}>
                    <span className="chip-dot" aria-hidden="true" />
                    <span className="chip-name">{d.name}</span>
                    {d.atc[0] && <code className="chip-atc">{d.atc[0]}</code>}
                  </button>
                  <button className="chip-x" onClick={() => onRemove(key)} aria-label={L(`${d.name} ilacını çıkar`, `Remove ${d.name}`)}>
                    <Icon name="close" size={14} />
                  </button>
                </li>
              );
            }
            return (
              <li key={key} className={`chip chip-brand ${sevKey(worst(it.ids))}`}>
                <div className="chip-body">
                  <span className="chip-title">
                    <span className="chip-dot" aria-hidden="true" />
                    <span className="chip-name">{it.name}</span>
                    <CountryTags flags={it.flags} />
                  </span>
                  <span className="chip-ings">
                    {it.ids.map((id) => {
                      const idx = toIdx(id);
                      return idx === undefined ? null : (
                        <button key={id} className="link-btn" onClick={() => onOpen(idx)}>
                          {db.drugs[idx].name}
                        </button>
                      );
                    })}
                    {it.missing.map((m) => (
                      <span key={m} className="chip-missing" title={L('DDInter 2.0’da yok; etkileşimleri denetlenemez', 'Not in DDInter 2.0; its interactions cannot be checked')}>
                        <Icon name="alert" size={12} /> {m}
                      </span>
                    ))}
                  </span>
                </div>
                <button className="chip-x" onClick={() => onRemove(key)} aria-label={L(`${it.name} ürününü çıkar`, `Remove ${it.name}`)}>
                  <Icon name="close" size={14} />
                </button>
              </li>
            );
          })}
        </ul>
      ) : (
        <p className="picker-empty">
          {L('Etkin maddeyi Türkçe ya da İngilizce yazın (siprofloksasin → Ciprofloxacin) ya da piyasa adını girin (Augmentin → Amoxicillin + Clavulanic acid).', 'Type the active ingredient (e.g. ciprofloxacin) or a brand name (Augmentin → Amoxicillin + Clavulanic acid).')}
        </p>
      )}

      {(view.duplicates.length > 0 || view.unchecked.length > 0) && (
        <div className="alerts" role="status">
          {view.duplicates.length > 0 && (
            <div className="alert alert-dup">
              <strong>
                <Icon name="alert" size={15} /> {L('Aynı etkin madde birden fazla üründe', 'Same active ingredient in more than one product')}
              </strong>
              <ul>
                {view.duplicates.map((d) => (
                  <li key={d.idx}>
                    <button className="link-btn" onClick={() => onOpen(d.idx)}>
                      {db.drugs[d.idx].name}
                    </button>
                    : {d.sources.join(', ')}
                  </li>
                ))}
              </ul>
            </div>
          )}
          {view.unchecked.length > 0 && (
            <div className="alert alert-miss">
              <strong>
                <Icon name="info" size={15} /> {L('Denetlenemeyen bileşenler', 'Ingredients that cannot be checked')}
              </strong>
              <p>{L('DDInter 2.0’da karşılığı olmadığı için bu bileşenlerin etkileşimleri gösterilemiyor.', 'The interactions of these ingredients cannot be shown because they are not in DDInter 2.0.')}</p>
              <ul>
                {view.unchecked.map((u, k) => (
                  <li key={k}>
                    {u.ingredient} <span className="muted">({u.brand})</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      <div className="picker-actions">
        <button className="btn ghost" onClick={() => setPaste((p) => !p)} aria-expanded={paste}>
          <Icon name="paste" /> {L('Liste yapıştır', 'Paste a list')}
        </button>
        {items.length === 0 ? (
          <button className="btn ghost" onClick={loadExample}>
            <Icon name="flask" /> {L('Örnek liste', 'Example list')}
          </button>
        ) : (
          <button className="btn ghost danger" onClick={onClear}>
            <Icon name="trash" /> {L('Temizle', 'Clear')}
          </button>
        )}
      </div>

      {paste && (
        <div className="paste">
          <label htmlFor="paste-area">
            {L('Her satıra ya da virgülle ayırarak bir ilaç yazın; etkin madde ya da piyasa adı olabilir. Doz ve form bilgisi yok sayılır.', 'Enter one drug per line or separate them with commas; active ingredients and brand names both work. Dose and form are ignored.')}
          </label>
          <textarea
            id="paste-area"
            rows={5}
            value={pasteText}
            placeholder={L('Beloc Durules 50 mg 1x1\nCoraspin 100 mg\nAtorvastatin 40 mg', 'Metoprolol 50 mg\nAspirin 100 mg\nAtorvastatin 40 mg')}
            onChange={(e) => {
              setPasteText(e.target.value);
              setPasteReport(null);
            }}
          />
          <div className="paste-row">
            <button className="btn primary" onClick={submitPaste} disabled={!pasteText.trim()}>
              <Icon name="plus" /> {L('Listeye ekle', 'Add to list')}
            </button>
            {pasteReport && (
              <span className="paste-report" role="status">
                {pasteReport.added} {L('kalem eklendi', 'items added')}
                {pasteReport.unmatched.length > 0 && (
                  <>
                    {' · '}
                    <span className="warn-text">{L('eşleşmeyen', 'not matched')}: {pasteReport.unmatched.join(', ')}</span>
                  </>
                )}
              </span>
            )}
          </div>
        </div>
      )}
    </section>
  );
}
