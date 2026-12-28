import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import metaUrl from './data/drugs.json?url';
import pairsUrl from './data/pairs.bin?url';
import brandsUrl from './data/brands.json?url';
import { brandItem, itemKey, loadBrands, viewItems, type BrandDb, type Item } from './lib/brands';
import { loadDb, type Db, type Drug, type Level } from './lib/data';
import { buildIndex } from './lib/search';
import { checkList } from './lib/check';
import { parseHash, read, shareHash, write, type Route, type Shared } from './lib/storage';
import { useLabels } from './lib/useLabels';
import { EN, isoDate, L, num } from './lib/lang';
import { About } from './components/About';
import { DrugPicker } from './components/DrugPicker';
import { Results } from './components/Results';
import { DrugSheet } from './components/DrugSheet';
import { Icon, Logo } from './components/Icon';
import { Sources } from './pages/Sources';
import { SourcesEn } from './pages/SourcesEn';

type Theme = 'light' | 'dark' | null;

function useTheme(): [Theme, () => void] {
  const [theme, setTheme] = useState<Theme>(() => read<Theme>('ea:theme', null));
  useEffect(() => {
    if (theme) document.documentElement.dataset.theme = theme;
    else delete document.documentElement.dataset.theme;
  }, [theme]);
  const toggle = () => {
    const dark = theme ? theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    const next = dark ? 'light' : 'dark';
    setTheme(next);
    write('ea:theme', next);
  };
  return [theme, toggle];
}

function useRoute(): [Route, Shared | null] {
  const [state, setState] = useState(() => parseHash(location.hash));
  useEffect(() => {
    const on = () => setState(parseHash(location.hash));
    addEventListener('hashchange', on);
    return () => removeEventListener('hashchange', on);
  }, []);
  return [state.route, state.shared];
}

/** Sayfanın diğer dildeki adresi; <link rel="alternate"> yoksa (ör. Netlify yayını) dil düğmesi gösterilmez. */
const OTHER = EN ? 'tr' : 'en';
const otherUrl = () => document.querySelector<HTMLLinkElement>(`link[rel="alternate"][hreflang="${OTHER}"]`)?.href;

function LangLink() {
  const url = otherUrl();
  if (!url) return null;
  const go = (e: React.MouseEvent<HTMLAnchorElement>) => {
    try {
      localStorage.setItem('lang', OTHER); // sitenin ortak dil tercihi (assets/js/lang.js)
    } catch {
      /* depolama kapalı */
    }
    e.currentTarget.href = new URL(url).pathname + location.hash;
  };
  return (
    <a
      className="lang-link"
      href={new URL(url).pathname}
      hrefLang={OTHER}
      lang={OTHER}
      onClick={go}
      aria-label={EN ? 'TR – Türkçe' : 'EN – English'}
      title={EN ? 'Türkçe' : 'English'}
    >
      {OTHER.toUpperCase()}
    </a>
  );
}

export function App({ intro = '' }: { intro?: string }) {
  const [db, setDb] = useState<Db | null>(null);
  const [error, setError] = useState('');
  const [route, shared] = useRoute();
  const [theme, toggleTheme] = useTheme();
  // Liste kalemleri: tek etkin madde ya da piyasa adı. Eski sürümün kaydı ('ea:list') taşınır.
  const [items, setItems] = useState<Item[]>(
    () => read<Item[] | null>('ea:items', null) ?? read<number[]>('ea:list', []).map((id) => ({ kind: 'drug' as const, id })),
  );
  const [fdaEnabled, setFdaEnabled] = useState(() => read<boolean>('ea:fda', true));
  const [brands, setBrands] = useState<BrandDb | null>(null);
  const [brandsFailed, setBrandsFailed] = useState(false);

  useEffect(() => {
    loadDb(metaUrl, pairsUrl).then(setDb, (e) => setError(String(e?.message ?? e)));
  }, []);

  // Piyasa adları ana veriden sonra, arka planda yüklenir.
  useEffect(() => {
    if (db) loadBrands(db, brandsUrl).then(setBrands, () => setBrandsFailed(true));
  }, [db]);

  // Paylaşım bağlantısıyla gelen liste kayıtlı listenin yerine geçer. Piyasa adı
  // içeriyorsa piyasa adları yüklenene kadar beklenir.
  useEffect(() => {
    if (!shared || !db || (shared.brands.length && !brands && !brandsFailed)) return;
    const next: Item[] = shared.ids.map((id) => ({ kind: 'drug' as const, id }));
    for (const code of shared.brands) {
      const [country, ...rest] = code.split(':');
      const name = rest.join(':');
      const b = brands?.brands.find((x) => x.name === name && (country === 'TR' ? x.flags & 1 : !(x.flags & 1)));
      if (b) next.push(brandItem(b));
    }
    setItems(next);
    history.replaceState(null, '', '#/');
  }, [shared, db, brands, brandsFailed]);

  useEffect(() => write('ea:items', items), [items]);
  useEffect(() => write('ea:fda', fdaEnabled), [fdaEnabled]);

  const index = useMemo(() => (db ? buildIndex(db, brands) : null), [db, brands]);
  const itemView = useMemo(() => (db ? viewItems(db, items) : null), [db, items]);
  const list = useMemo(() => itemView?.list ?? [], [itemView]);
  const listDrugs = useMemo(() => (db ? list.map((i) => db.drugs[i]) : []), [db, list]);
  const labels = useLabels(listDrugs, fdaEnabled && list.length >= 2);

  const highest = useMemo(() => {
    const m = new Map<number, Level>();
    if (!db) return m;
    for (const c of checkList(db, list).found) {
      for (const x of [c.i, c.j]) {
        const prev = m.get(x);
        if (prev == null || c.pair.level > prev) m.set(x, c.pair.level);
      }
    }
    return m;
  }, [db, list]);

  const add = useCallback(
    (next: Item[]) =>
      setItems((cur) => {
        const have = new Set(cur.map(itemKey));
        return [...cur, ...next.filter((it) => !have.has(itemKey(it)) && have.add(itemKey(it)))];
      }),
    [],
  );
  const remove = useCallback((key: string) => setItems((cur) => cur.filter((it) => itemKey(it) !== key)), []);
  // Sayfa uygulama içinden açıldıysa kapatmak geri gitmektir; doğrudan bağlantıyla
  // gelindiyse geçmişte uygulama dışına çıkmamak için ana sayfaya dönülür.
  const sheetDepth = useRef(0);
  const open = useCallback(
    (idx: number) => {
      if (!db) return;
      sheetDepth.current++;
      location.hash = `#/ilac/${db.drugs[idx].id}`;
    },
    [db],
  );
  useEffect(() => {
    if (route.page !== 'drug') sheetDepth.current = 0;
  }, [route]);
  const closeSheet = useCallback(() => {
    if (sheetDepth.current > 0) {
      history.go(-sheetDepth.current);
      sheetDepth.current = 0;
    } else location.hash = '#/';
  }, []);
  const share = useCallback(async () => {
    const ids = items.flatMap((it) => (it.kind === 'drug' ? [it.id] : []));
    const codes = items.flatMap((it) => (it.kind === 'brand' ? [`${it.flags & 1 ? 'TR' : 'US'}:${it.name}`] : []));
    const url = `${location.origin}${location.pathname}${shareHash(ids, codes)}`;
    if (navigator.share) {
      try {
        await navigator.share({ title: L('İlaç etkileşim denetimi', 'Drug interaction check'), url });
        return;
      } catch {
        /* kullanıcı vazgeçti; panoya kopyalanır */
      }
    }
    await navigator.clipboard.writeText(url);
  }, [items]);

  const sheetDrug = db && route.page === 'drug' ? db.drugs[db.byDdinterId.get(route.id) ?? -1] : undefined;
  const page = route.page === 'sources' ? 'sources' : 'check';
  const dark = theme ? theme === 'dark' : typeof matchMedia !== 'undefined' && matchMedia('(prefers-color-scheme: dark)').matches;

  return (
    <div className="app">
      <aside className="credit" aria-label="Site">
        <a className="site-back" href="../">
          ← Anestezim.com
        </a>
        <span>
          {L('', 'Developed by ')}
          <strong>Enes Hopan</strong>
          {L(' tarafından geliştirilmiştir', '')}
        </span>
      </aside>
      <header className="topbar">
        <a className="brand" href="#/">
          <Logo />
          <span className="brand-text">
            <strong>{L('Etkileşim Atlası', 'Interaction Atlas')}</strong>
            <span>{L('İlaç-ilaç etkileşim denetimi', 'Drug–drug interaction checker')}</span>
          </span>
        </a>
        <nav className="nav" aria-label={L('Bölümler', 'Sections')}>
          <a href="#/" aria-label={L('Denetle', 'Check')} aria-current={page === 'check' ? 'page' : undefined}>
            <Icon name="pill" /> <span>{L('Denetle', 'Check')}</span>
          </a>
          <a href="#/kaynaklar" aria-label={L('Kaynaklar', 'Sources')} aria-current={page === 'sources' ? 'page' : undefined}>
            <Icon name="book" /> <span>{L('Kaynaklar', 'Sources')}</span>
          </a>
          <LangLink />
          <button
            className="icon-btn"
            onClick={toggleTheme}
            aria-label={dark ? L('Açık temaya geç', 'Switch to light theme') : L('Koyu temaya geç', 'Switch to dark theme')}
          >
            <Icon name={dark ? 'sun' : 'moon'} />
          </button>
        </nav>
      </header>

      <main className="main">
        {error && (
          <div className="card error" role="alert">
            <Icon name="alert" /> {L('Veriler yüklenemedi', 'The data could not be loaded')}: {error}. {L('Sayfayı yenileyin.', 'Please reload the page.')}
          </div>
        )}
        {!db &&
          !error &&
          (intro && route.page === 'check' && !shared && items.length === 0 ? (
            <div className="layout">
              <aside className="side">
                <Loading />
              </aside>
              <div className="content" dangerouslySetInnerHTML={{ __html: intro }} />
            </div>
          ) : (
            <Loading />
          ))}
        {db && index && page === 'sources' && (EN ? <SourcesEn db={db} brands={brands} /> : <Sources db={db} brands={brands} />)}
        {db && index && itemView && page === 'check' && (
          <div className="layout">
            <aside className="side">
              <DrugPicker
                db={db}
                index={index}
                items={items}
                view={itemView}
                highest={highest}
                brandsReady={!!brands}
                onAdd={add}
                onRemove={remove}
                onClear={() => setItems([])}
                onOpen={open}
              />
              <p className="side-note no-print">
                <Icon name="info" size={16} />
                <span>
                  {L(
                    'Eğitim ve bilgi amaçlıdır; klinik karar desteği yerine geçmez. Etkileşim: DDInter 2.0',
                    'For education and information; not a substitute for clinical decision support. Interactions: DDInter 2.0',
                  )}{' '}
                  ({isoDate(db.meta.source.retrieved)}) · {L('Piyasa adları: TİTCK, RxNorm', 'Brand names: TİTCK, RxNorm')} ·{' '}
                  <a href="#/kaynaklar">{L('yöntem', 'methods')}</a>
                </span>
              </p>
            </aside>
            <div className="content">
              {list.length >= 2 ? (
                <Results
                  db={db}
                  list={list}
                  itemView={itemView}
                  labels={labels}
                  fdaEnabled={fdaEnabled}
                  onToggleFda={() => setFdaEnabled((v) => !v)}
                  onOpen={open}
                  onShare={share}
                />
              ) : (
                <>
                  <Welcome db={db} single={list.length === 1 ? db.drugs[list[0]] : null} onOpen={open} />
                  <About db={db} />
                </>
              )}
            </div>
          </div>
        )}
      </main>

      {db && sheetDrug && (
        <DrugSheet db={db} brands={brands} drug={sheetDrug} list={list} onAdd={add} onOpen={open} onClose={closeSheet} />
      )}

      <footer className="footer no-print">
        <p>
          {L('Etkileşim verisi', 'Interaction data')}:{' '}
          <a href="https://ddinter2.scbdd.com/" target="_blank" rel="noreferrer">
            DDInter 2.0
          </a>{' '}
          (CC BY-NC-SA 4.0) · {L('Prospektüs metinleri', 'Label texts')}:{' '}
          <a href="https://open.fda.gov/" target="_blank" rel="noreferrer">
            openFDA
          </a>{' '}
          · <a href="#/kaynaklar">{L('Yöntem ve kaynakça', 'Methods and references')}</a>
        </p>
        <p className="muted">{L('DDInter ve FDA ile bağlantılı değildir. Ticari olmayan kullanım içindir.', 'Not affiliated with DDInter or the FDA. For non-commercial use.')}</p>
        <p>
          <a href="../hakkinda/">{L('Hakkında', 'About')}</a> · <a href="../iletisim/">{L('İletişim', 'Contact')}</a> ·{' '}
          <a href="../gizlilik/">{L('Gizlilik', 'Privacy')}</a> · <a href="../kullanim-kosullari/">{L('Kullanım Koşulları', 'Terms of Use')}</a>
        </p>
      </footer>
    </div>
  );
}

function Loading() {
  return (
    <div className="loading" role="status" aria-live="polite">
      <div className="spinner" aria-hidden="true" />
      <p>{L('Etkileşim veritabanı yükleniyor…', 'Loading the interaction database…')}</p>
    </div>
  );
}

function Welcome({ db, single, onOpen }: { db: Db; single: Drug | null; onOpen: (i: number) => void }) {
  const c = db.meta.counts;
  return (
    <section className="welcome card">
      <p className="eyebrow">{L('İlaç etkileşimleri kontrolü · hasta güvenliği', 'Drug interaction checker · patient safety')}</p>
      <h1>
        {L('Hastanın ilaçlarını girin,', 'Enter the patient’s drugs,')}
        <br />
        <span className="grad">{L('her çifti tek bakışta görün.', 'see every pair at a glance.')}</span>
      </h1>
      <p className="lead">
        {L('Listeye eklenen her ilaç diğerleriyle tek tek karşılaştırılır. Sonuçlar DDInter 2.0’ın şiddet ve mekanizma sınıflandırmasıyla, FDA prospektüslerinden alıntılarla ve her kaydın kaynağına bağlantıyla gösterilir.', 'Every drug added to the list is compared with each of the others. Results are shown with the DDInter 2.0 severity and mechanism classification, quotations from FDA labels, and a link to the source of every record.')}
      </p>
      {single && (
        <p className="hint">
          <strong>{single.name}</strong>{' '}
          {L('eklendi. Karşılaştırma için en az bir ilaç daha ekleyin ya da', 'added. Add at least one more drug to compare, or view')}{' '}
          <button className="link-btn" onClick={() => onOpen(single.idx)}>
            {L('bu ilacın tüm etkileşimlerini', 'all interactions of this drug')}
          </button>
          {L(' inceleyin.', '.')}
        </p>
      )}
      <dl className="facts">
        <div>
          <dt>{L('İlaç', 'Drugs')}</dt>
          <dd>{num(c.drugs)}</dd>
        </div>
        <div>
          <dt>{L('Etkileşim çifti', 'Interacting pairs')}</dt>
          <dd>{num(c.pairs)}</dd>
        </div>
        <div>
          <dt>{L('Majör', 'Major')}</dt>
          <dd>{num(c.levels.Major)}</dd>
        </div>
        <div>
          <dt>{L('Orta', 'Moderate')}</dt>
          <dd>{num(c.levels.Moderate)}</dd>
        </div>
      </dl>
      <ol className="steps">
        <li>
          <strong>{L('Ekleyin.', 'Add.')}</strong>{' '}
          {L(
            'Etkin madde ya da piyasa adını yazın (varfarin, Augmentin, Majezik Duo) veya reçeteyi yapıştırın; kombinasyon ürünlerin tüm bileşenleri eklenir.',
            'Type an active ingredient or brand name (warfarin, Augmentin) or paste the medication list; all ingredients of combination products are added.',
          )}
        </li>
        <li>
          <strong>{L('Değerlendirin.', 'Review.')}</strong>{' '}
          {L(
            'Çiftler majörden minöre sıralanır; matris görünümü tüm listeyi tek ekranda gösterir.',
            'Pairs are sorted from major to minor; the matrix view shows the whole list on one screen.',
          )}
        </li>
        <li>
          <strong>{L('Doğrulayın.', 'Verify.')}</strong>{' '}
          {L(
            'Her kartta DDInter kaydı (mekanizma, yönetim, literatür) ve FDA prospektüs alıntısı vardır.',
            'Every card has the DDInter record (mechanism, management, literature) and FDA label quotations.',
          )}
        </li>
      </ol>
    </section>
  );
}
