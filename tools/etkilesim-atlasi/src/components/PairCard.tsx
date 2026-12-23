import { L } from '../lib/lang';
import { useState } from 'react';
import type { Drug, Pair } from '../lib/data';
import { ddinterPairUrl, mechanismsOf } from '../lib/data';
import { dailymedUrl, formatFdaDate, SECTION_LABEL, type Mention } from '../lib/fda';
import { LEVELS, MECH } from '../lib/severity';
import type { LabelState } from '../lib/useLabels';
import { Explain } from './Explain';
import { Icon } from './Icon';

export interface Evidence {
  /** a ilacının prospektüsü ve orada b'nin geçtiği yerler */
  la: LabelState | undefined;
  ma: Mention[];
  lb: LabelState | undefined;
  mb: Mention[];
}

export function evidenceCount(e: Evidence) {
  return e.ma.length + e.mb.length;
}

function evidenceStatus(e: Evidence): { text: string; tone: 'loading' | 'hit' | 'none' | 'muted' } {
  const states = [e.la?.status, e.lb?.status];
  const n = evidenceCount(e);
  if (n > 0) return { text: L(`FDA prospektüsünde ${n} atıf`, `${n} mention${n > 1 ? 's' : ''} in FDA labels`), tone: 'hit' };
  if (states.some((s) => s === 'loading' || s === undefined)) return { text: L('FDA prospektüsleri yükleniyor…', 'Loading FDA labels…'), tone: 'loading' };
  if (states.every((s) => s === 'error')) return { text: L('openFDA’ya ulaşılamadı', 'openFDA could not be reached'), tone: 'muted' };
  if (states.every((s) => s === 'none')) return { text: L('FDA prospektüsü bulunamadı', 'No FDA label found'), tone: 'muted' };
  return { text: L('Prospektüslerde adıyla geçmiyor', 'Not named in the labels'), tone: 'none' };
}

function LabelBlock({ owner, other, state, mentions }: { owner: Drug; other: Drug; state?: LabelState; mentions: Mention[] }) {
  if (!state || state.status === 'loading') return <p className="ev-line muted">{L(`${owner.name} prospektüsü yükleniyor…`, `Loading the ${owner.name} label…`)}</p>;
  if (state.status === 'error') return <p className="ev-line muted">{owner.name}: {L('openFDA’ya şu an ulaşılamıyor.', 'openFDA cannot be reached right now.')}</p>;
  if (state.status === 'none') return <p className="ev-line muted">{owner.name}: {L('openFDA’da prospektüs bulunamadı.', 'no label found in openFDA.')}</p>;
  const l = state.label;
  return (
    <div className="ev-block">
      <p className="ev-line">
        <strong>{owner.name}</strong> {L('prospektüsü', 'label')} ({l.title}
        {l.effective && `, ${formatFdaDate(l.effective)}`}):{' '}
        {mentions.length ? (
          <span>
            <strong>{other.name}</strong>{' '}
            {L(`${mentions.length} yerde geçiyor`, `is mentioned in ${mentions.length} place${mentions.length > 1 ? 's' : ''}`)}
          </span>
        ) : (
          <span className="muted">{other.name} {L('adıyla geçmiyor', 'is not named')}</span>
        )}
        {l.setId && (
          <>
            {' · '}
            <a href={dailymedUrl(l)} target="_blank" rel="noreferrer">
              DailyMed <Icon name="external" size={12} />
            </a>
          </>
        )}
      </p>
      {mentions.map((m, k) => (
        <blockquote key={k} className="ev-quote" lang="en">
          <span className="ev-sec" lang={L('tr', 'en')}>
            {SECTION_LABEL[m.section]}
          </span>
          {m.before}
          <mark>{m.match}</mark>
          {m.after}
        </blockquote>
      ))}
    </div>
  );
}

export function FdaEvidence({ a, b, ev }: { a: Drug; b: Drug; ev: Evidence }) {
  return (
    <div className="evidence">
      <LabelBlock owner={a} other={b} state={ev.la} mentions={ev.ma} />
      <LabelBlock owner={b} other={a} state={ev.lb} mentions={ev.mb} />
      <p className="ev-note">
        {L('Alıntılar FDA onaylı prospektüslerden (openFDA) otomatik olarak, ilacın adıyla eşleştirilerek seçilir. Prospektüste yalnızca sınıf adıyla (ör. “nitratlar”, “güçlü CYP3A4 inhibitörleri”) geçen etkileşimler bu eşleşmede görünmez.', 'Quotations are selected automatically from FDA-approved labels (openFDA) by matching the drug name. Interactions that a label mentions only by class (e.g. “nitrates”, “strong CYP3A4 inhibitors”) do not appear in this match.')}
      </p>
    </div>
  );
}

/** Etkin madde adı; listeye bir piyasa adıyla girdiyse ürün adı altında gösterilir. */
export function DrugName({ d, brands, onOpen }: { d: Drug; brands?: string[]; onOpen: (idx: number) => void }) {
  return (
    <span className="pair-drug">
      <button className="link-btn" onClick={() => onOpen(d.idx)}>
        {d.name}
      </button>
      {brands?.length ? <span className="pair-brand">{brands.join(' · ')}</span> : null}
    </span>
  );
}

interface Props {
  id: string;
  a: Drug;
  b: Drug;
  pair: Pair;
  ev: Evidence;
  fdaEnabled: boolean;
  brandsOf?: Map<number, string[]>;
  onOpen: (idx: number) => void;
}

export function PairCard({ id, a, b, pair, ev, fdaEnabled, brandsOf, onOpen }: Props) {
  const [open, setOpen] = useState(false);
  const [explain, setExplain] = useState(false);
  const info = LEVELS[pair.level];
  const mech = mechanismsOf(pair.mech);
  const st = evidenceStatus(ev);
  return (
    <article id={id} className={`pair card sev-${info.key}`} aria-label={`${a.name} ${L('ve', 'and')} ${b.name}: ${info.label}`}>
      <div className="pair-top">
        <span className={`badge sev-${info.key}`}>{info.label}</span>
        <ul className="mechs" aria-label={L('Mekanizma', 'Mechanism')}>
          {mech.map((m) => (
            <li key={m} title={MECH[m].definition}>
              {MECH[m].label}
            </li>
          ))}
        </ul>
      </div>
      <h3 className="pair-names">
        <DrugName d={a} brands={brandsOf?.get(a.idx)} onOpen={onOpen} />
        <span className="pair-x" aria-hidden="true">
          ×
        </span>
        <DrugName d={b} brands={brandsOf?.get(b.idx)} onOpen={onOpen} />
      </h3>
      <div className="pair-actions">
        <button className="btn soft explain-toggle" aria-expanded={explain} onClick={() => setExplain((x) => !x)}>
          <Icon name="book" /> {L('Ne olur? Açıklama ve yönetim', 'What happens? Description and management')}
          <Icon name="down" size={14} />
        </button>
        <a className="btn ghost" href={ddinterPairUrl(pair)} target="_blank" rel="noreferrer">
          {L('DDInter kaydı', 'DDInter record')} <Icon name="external" size={14} />
        </a>
        {fdaEnabled && (
          <button className={`btn ghost ev-toggle tone-${st.tone}`} aria-expanded={open} onClick={() => setOpen((o) => !o)}>
            <Icon name="doc" /> {st.text}
            <Icon name="down" size={14} />
          </button>
        )}
      </div>
      {explain && <Explain a={a} b={b} pair={pair} />}
      {open && fdaEnabled && <FdaEvidence a={a} b={b} ev={ev} />}
    </article>
  );
}
