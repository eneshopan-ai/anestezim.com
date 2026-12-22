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
import { DrugPicker } from './components/DrugPicker';
import { Results } from './components/Results';
import { DrugSheet } from './components/DrugSheet';
import { Icon, Logo } from './components/Icon';
import { Sources } from './pages/Sources';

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

export function App() {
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
        await navigator.share({ title: 'İlaç etkileşim denetimi', url });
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
          <strong>Enes Hopan</strong> tarafından geliştirilmiştir
        </span>
      </aside>
      <header className="topbar">
        <a className="brand" href="#/">
          <Logo />
          <span className="brand-text">
            <strong>Etkileşim Atlası</strong>
            <span>İlaç-ilaç etkileşim denetimi</span>
          </span>
        </a>
        <nav className="nav" aria-label="Bölümler">
          <a href="#/" aria-label="Denetle" aria-current={page === 'check' ? 'page' : undefined}>
            <Icon name="pill" /> <span>Denetle</span>
          </a>
          <a href="#/kaynaklar" aria-label="Kaynaklar" aria-current={page === 'sources' ? 'page' : undefined}>
            <Icon name="book" /> <span>Kaynaklar</span>
          </a>
          <button className="icon-btn" onClick={toggleTheme} aria-label={dark ? 'Açık temaya geç' : 'Koyu temaya geç'}>
            <Icon name={dark ? 'sun' : 'moon'} />
          </button>
        </nav>
      </header>

      <main className="main">
        {error && (
          <div className="card error" role="alert">
            <Icon name="alert" /> Veriler yüklenemedi: {error}. Sayfayı yenileyin.
          </div>
        )}
        {!db && !error && <Loading />}
        {db && index && page === 'sources' && <Sources db={db} brands={brands} />}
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
                  Eğitim ve bilgi amaçlıdır; klinik karar desteği yerine geçmez. Etkileşim: DDInter 2.0 (
                  {db.meta.source.retrieved.split('-').reverse().join('.')}) · Piyasa adları: TİTCK, RxNorm ·{' '}
                  <a href="#/kaynaklar">yöntem</a>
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
                <Welcome db={db} single={list.length === 1 ? db.drugs[list[0]] : null} onOpen={open} />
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
          Etkileşim verisi:{' '}
          <a href="https://ddinter2.scbdd.com/" target="_blank" rel="noreferrer">
            DDInter 2.0
          </a>{' '}
          (CC BY-NC-SA 4.0) · Prospektüs metinleri:{' '}
          <a href="https://open.fda.gov/" target="_blank" rel="noreferrer">
            openFDA
          </a>{' '}
          · <a href="#/kaynaklar">Yöntem ve kaynakça</a>
        </p>
        <p className="muted">DDInter ve FDA ile bağlantılı değildir. Ticari olmayan kullanım içindir.</p>
      </footer>
    </div>
  );
}

function Loading() {
  return (
    <div className="loading" role="status" aria-live="polite">
      <div className="spinner" aria-hidden="true" />
      <p>Etkileşim veritabanı yükleniyor…</p>
    </div>
  );
}

function Welcome({ db, single, onOpen }: { db: Db; single: Drug | null; onOpen: (i: number) => void }) {
  const c = db.meta.counts;
  const n = (x: number) => x.toLocaleString('tr-TR');
  return (
    <section className="welcome card">
      <p className="eyebrow">Hasta güvenliği · polifarmasi</p>
      <h1>
        Hastanın ilaçlarını girin,
        <br />
        <span className="grad">her çifti tek bakışta görün.</span>
      </h1>
      <p className="lead">
        Listeye eklenen her ilaç diğerleriyle tek tek karşılaştırılır. Sonuçlar DDInter 2.0’ın şiddet ve mekanizma
        sınıflandırmasıyla, FDA prospektüslerinden alıntılarla ve her kaydın kaynağına bağlantıyla gösterilir.
      </p>
      {single && (
        <p className="hint">
          <strong>{single.name}</strong> eklendi. Karşılaştırma için en az bir ilaç daha ekleyin ya da{' '}
          <button className="link-btn" onClick={() => onOpen(single.idx)}>
            bu ilacın tüm etkileşimlerini
          </button>{' '}
          inceleyin.
        </p>
      )}
      <dl className="facts">
        <div>
          <dt>İlaç</dt>
          <dd>{n(c.drugs)}</dd>
        </div>
        <div>
          <dt>Etkileşim çifti</dt>
          <dd>{n(c.pairs)}</dd>
        </div>
        <div>
          <dt>Majör</dt>
          <dd>{n(c.levels.Major)}</dd>
        </div>
        <div>
          <dt>Orta</dt>
          <dd>{n(c.levels.Moderate)}</dd>
        </div>
      </dl>
      <ol className="steps">
        <li>
          <strong>Ekleyin.</strong> Etkin madde ya da piyasa adını yazın (varfarin, Augmentin, Majezik Duo) veya reçeteyi
          yapıştırın; kombinasyon ürünlerin tüm bileşenleri eklenir.
        </li>
        <li>
          <strong>Değerlendirin.</strong> Çiftler majörden minöre sıralanır; matris görünümü tüm listeyi tek ekranda gösterir.
        </li>
        <li>
          <strong>Doğrulayın.</strong> Her kartta DDInter kaydı (mekanizma, yönetim, literatür) ve FDA prospektüs alıntısı
          vardır.
        </li>
      </ol>
    </section>
  );
}
