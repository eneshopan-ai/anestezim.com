import { useMemo, useState } from 'react';
import type { Db, Level } from '../lib/data';
import type { ItemView } from '../lib/brands';
import { checkList, formatDate, splitSameProduct, summaryText } from '../lib/check';
import { fdaTerms, findMentions, type Mention } from '../lib/fda';
import { LEVELS, LEVEL_ORDER } from '../lib/severity';
import type { LabelState } from '../lib/useLabels';
import { DrugName, evidenceCount, FdaEvidence, PairCard, type Evidence } from './PairCard';
import { Matrix } from './Matrix';
import { Icon } from './Icon';

interface Props {
  db: Db;
  list: number[];
  itemView: ItemView;
  labels: Map<number, LabelState>;
  fdaEnabled: boolean;
  onToggleFda: () => void;
  onOpen: (idx: number) => void;
  onShare: () => Promise<void>;
}

const HEADLINE: Record<Level, string> = {
  3: 'Majör etkileşim saptandı',
  2: 'Orta düzeyde etkileşim saptandı',
  1: 'Yalnızca minör etkileşim saptandı',
  0: 'Yalnızca sınıflandırılmamış kayıt var',
};

const pid = (i: number, j: number) => `pair-${Math.min(i, j)}-${Math.max(i, j)}`;

function mentionsIn(labels: Map<number, LabelState>, owner: number, terms: string[]): Mention[] {
  const s = labels.get(owner);
  return s?.status === 'ok' ? findMentions(s.label, terms) : [];
}

export function Results({ db, list, itemView, labels, fdaEnabled, onToggleFda, onOpen, onShare }: Props) {
  const [view, setView] = useState<'list' | 'matrix'>('list');
  const [hidden, setHidden] = useState<Set<Level>>(new Set());
  const [showNone, setShowNone] = useState(false);
  const [showIntra, setShowIntra] = useState(false);
  const [toast, setToast] = useState('');
  // Aynı piyasa adının bileşenleri arasındaki çiftler ana sonuçtan ayrılır.
  const r = useMemo(() => splitSameProduct(checkList(db, list), itemView.sameProduct), [db, list, itemView.sameProduct]);
  const brandsOf = itemView.brandsOf;

  const evidence = useMemo(() => {
    const terms = new Map(list.map((i) => [i, fdaTerms(db.drugs[i])]));
    const ev = new Map<string, Evidence>();
    const add = (i: number, j: number) =>
      ev.set(pid(i, j), {
        la: labels.get(i),
        ma: fdaEnabled ? mentionsIn(labels, i, terms.get(j)!) : [],
        lb: labels.get(j),
        mb: fdaEnabled ? mentionsIn(labels, j, terms.get(i)!) : [],
      });
    for (const c of r.found) add(c.i, c.j);
    for (const [i, j] of r.none) add(i, j);
    return ev;
  }, [db, list, labels, r, fdaEnabled]);

  const labelOnly = r.none.filter(([i, j]) => evidenceCount(evidence.get(pid(i, j))!) > 0);
  const silent = r.none.filter(([i, j]) => evidenceCount(evidence.get(pid(i, j))!) === 0);

  const flash = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(''), 2200);
  };

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(
        summaryText(db, list, r, new Date(), { brandsOf, duplicates: itemView.duplicates, unchecked: itemView.unchecked }),
      );
      flash('Özet panoya kopyalandı');
    } catch {
      flash('Pano erişimi engellendi');
    }
  };

  const toggleLevel = (l: Level) =>
    setHidden((h) => {
      const n = new Set(h);
      if (n.has(l)) n.delete(l);
      else n.add(l);
      return n;
    });

  const jump = (i: number, j: number) => {
    setView('list');
    setHidden(new Set());
    requestAnimationFrame(() => {
      const el = document.getElementById(pid(i, j));
      el?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      el?.classList.add('flash');
      setTimeout(() => el?.classList.remove('flash'), 1400);
    });
  };

  const tone = r.highest == null ? 'clear' : LEVELS[r.highest].key;

  return (
    <section className="results" aria-labelledby="results-title">
      <div className={`summary card tone-${tone}`}>
        <div className="summary-head">
          <div>
            <p className="eyebrow">
              {list.length} etkin madde · {r.totalPairs} çift denetlendi · {formatDate(new Date())}
            </p>
            <h2 id="results-title">
              {r.highest == null ? 'DDInter 2.0’da kayıtlı etkileşim bulunmadı' : HEADLINE[r.highest]}
            </h2>
            {r.highest == null && (
              <p className="summary-note">
                Kayıt bulunmaması etkileşim olmadığı anlamına gelmez. Aşağıdaki FDA prospektüs taramasını ve güncel
                prospektüsleri kontrol edin.
              </p>
            )}
          </div>
          <div className="summary-tools no-print">
            <div className="seg" role="group" aria-label="Görünüm">
              <button aria-pressed={view === 'list'} onClick={() => setView('list')}>
                <Icon name="list" /> Liste
              </button>
              <button aria-pressed={view === 'matrix'} onClick={() => setView('matrix')}>
                <Icon name="grid" /> Matris
              </button>
            </div>
            <button className="icon-btn" onClick={copy} title="Özeti kopyala" aria-label="Özeti kopyala">
              <Icon name="copy" />
            </button>
            <button
              className="icon-btn"
              onClick={() => onShare().then(() => flash('Paylaşım bağlantısı kopyalandı'), () => flash('Bağlantı kopyalanamadı'))}
              title="Bağlantıyı paylaş"
              aria-label="Bağlantıyı paylaş"
            >
              <Icon name="share" />
            </button>
            <button className="icon-btn" onClick={() => window.print()} title="Yazdır / PDF" aria-label="Yazdır">
              <Icon name="print" />
            </button>
          </div>
        </div>

        <div className="tiles" role="group" aria-label="Şiddet düzeyine göre süz">
          {LEVEL_ORDER.map((l) => (
            <button
              key={l}
              className={`tile sev-${LEVELS[l].key}`}
              aria-pressed={!hidden.has(l)}
              disabled={r.counts[l] === 0}
              onClick={() => toggleLevel(l)}
              title={LEVELS[l].definition}
            >
              <span className="tile-n">{r.counts[l]}</span>
              <span className="tile-l">
                  <span className="lbl-long">{LEVELS[l].label}</span>
                  <span className="lbl-short">{LEVELS[l].short}</span>
                </span>
            </button>
          ))}
          <div className="tile sev-none" aria-label={`${r.none.length} çiftte kayıt yok`}>
            <span className="tile-n">{r.none.length}</span>
            <span className="tile-l">Kayıt yok</span>
          </div>
        </div>

        <label className="fda-switch no-print">
          <input type="checkbox" checked={fdaEnabled} onChange={onToggleFda} />
          <span className="switch" aria-hidden="true" />
          <span>
            FDA prospektüslerini de tara <span className="muted">(openFDA’ya yalnızca etken madde adları gönderilir)</span>
          </span>
        </label>
      </div>

      {view === 'matrix' ? (
        <div className="card matrix-card">
          <Matrix db={db} list={list} onCell={jump} />
          <ul className="legend">
            {LEVEL_ORDER.map((l) => (
              <li key={l} className={`sev-${LEVELS[l].key}`}>
                <span className="legend-sw" /> {LEVELS[l].label}
              </li>
            ))}
            <li className="sev-none">
              <span className="legend-sw" /> Kayıt yok
            </li>
          </ul>
        </div>
      ) : (
        <>
          {LEVEL_ORDER.filter((l) => !hidden.has(l) && r.counts[l] > 0).map((l) => (
            <div key={l} className="group">
              <header className={`group-head sev-${LEVELS[l].key}`}>
                <h3>
                  <span className="dot" aria-hidden="true" /> {LEVELS[l].label} <span className="muted">· {r.counts[l]}</span>
                </h3>
                <p>{LEVELS[l].definition}</p>
              </header>
              {r.found
                .filter((c) => c.pair.level === l)
                .map((c) => (
                  <PairCard
                    key={pid(c.i, c.j)}
                    id={pid(c.i, c.j)}
                    a={db.drugs[c.i]}
                    b={db.drugs[c.j]}
                    pair={c.pair}
                    ev={evidence.get(pid(c.i, c.j))!}
                    fdaEnabled={fdaEnabled}
                    brandsOf={brandsOf}
                    onOpen={onOpen}
                  />
                ))}
            </div>
          ))}

          {labelOnly.length > 0 && (
            <div className="group">
              <header className="group-head sev-label">
                <h3>
                  <span className="dot" aria-hidden="true" /> DDInter’de kayıt yok, FDA prospektüsünde geçiyor{' '}
                  <span className="muted">· {labelOnly.length}</span>
                </h3>
                <p>
                  Bu çiftler DDInter 2.0’da yer almıyor; ancak ilaçlardan birinin FDA prospektüsünde diğerinin adı geçiyor.
                  Alıntıyı okuyarak klinik önemini değerlendirin.
                </p>
              </header>
              {labelOnly.map(([i, j]) => (
                <article key={pid(i, j)} id={pid(i, j)} className="pair card sev-label">
                  <div className="pair-top">
                    <span className="badge sev-label">Prospektüs</span>
                  </div>
                  <h3 className="pair-names">
                    <DrugName d={db.drugs[i]} brands={brandsOf.get(i)} onOpen={onOpen} />
                    <span className="pair-x" aria-hidden="true">
                      ×
                    </span>
                    <DrugName d={db.drugs[j]} brands={brandsOf.get(j)} onOpen={onOpen} />
                  </h3>
                  <FdaEvidence a={db.drugs[i]} b={db.drugs[j]} ev={evidence.get(pid(i, j))!} />
                </article>
              ))}
            </div>
          )}

          {silent.length > 0 && (
            <div className="group">
              <button className="group-head sev-none as-btn" aria-expanded={showNone} onClick={() => setShowNone((s) => !s)}>
                <h3>
                  <span className="dot" aria-hidden="true" /> Kayıt bulunmayan çiftler <span className="muted">· {silent.length}</span>
                  <Icon name="down" size={16} />
                </h3>
                <p>
                  DDInter 2.0’da kayıt yok{fdaEnabled ? ' ve yüklenen FDA prospektüslerinde adıyla geçmiyor' : ''}. Bu durum
                  etkileşim olmadığını göstermez.
                </p>
              </button>
              {showNone && (
                <ul className="none-list">
                  {silent.map(([i, j]) => (
                    <li key={pid(i, j)} id={pid(i, j)}>
                      {db.drugs[i].name} <span className="muted">×</span> {db.drugs[j].name}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          )}
        </>
      )}

      {view === 'list' && r.intra.length > 0 && (
        <div className="group">
          <button className="group-head sev-none as-btn" aria-expanded={showIntra} onClick={() => setShowIntra((x) => !x)}>
            <h3>
              <span className="dot" aria-hidden="true" /> Aynı ürünün bileşenleri arasındaki kayıtlar{' '}
              <span className="muted">· {r.intra.length}</span>
              <Icon name="down" size={16} />
            </h3>
            <p>
              Bu etkin maddeler aynı piyasa adında bilerek birlikte formüle edilmiştir; aralarındaki DDInter kaydı yukarıdaki
              sayılara katılmaz.
            </p>
          </button>
          {showIntra && (
            <ul className="none-list">
              {r.intra.map((c) => (
                <li key={pid(c.i, c.j)}>
                  <span className={`dot sev-${LEVELS[c.pair.level].key}`} /> {db.drugs[c.i].name}{' '}
                  <span className="muted">×</span> {db.drugs[c.j].name}{' '}
                  <span className="muted">
                    ({LEVELS[c.pair.level].label}; {(brandsOf.get(c.i) ?? []).filter((x) => (brandsOf.get(c.j) ?? []).includes(x)).join(', ')})
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      <p className="print-only print-foot">
        Kaynak: DDInter 2.0 (Tian Y ve ark. Nucleic Acids Res. 2025;53(D1):D1356–D1362; doi:10.1093/nar/gkae726), veri{' '}
        {db.meta.source.retrieved} tarihinde alınmıştır; CC BY-NC-SA 4.0. FDA prospektüs alıntıları: openFDA. Klinik karar
        desteği yerine geçmez.
      </p>

      <div className={`toast ${toast ? 'show' : ''}`} role="status" aria-live="polite">
        {toast}
      </div>
    </section>
  );
}
