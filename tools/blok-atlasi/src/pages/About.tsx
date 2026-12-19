import { Link } from 'react-router-dom';
import { catalog, notes, quiz } from '../data';
import { Icon } from '../components/Icon';
import { NysoraCredit } from '../components/NysoraCredit';
import { useStored, writeStore } from '../lib/storage';

type Theme = 'system' | 'light' | 'dark';

export function applyTheme(theme: Theme) {
  if (theme === 'system') document.documentElement.removeAttribute('data-theme');
  else document.documentElement.setAttribute('data-theme', theme);
}

export function AboutPage() {
  const [theme, setTheme] = useStored<Theme>('theme', 'system');
  const choose = (t: Theme) => {
    setTheme(t);
    applyTheme(t);
  };

  const resetProgress = () => {
    if (!window.confirm('Okuma ilerlemesi, son görüntülenenler ve günlük soru serisi silinsin mi? Kayıtlı bloklar korunur.')) return;
    writeStore('progress', {});
    writeStore('recent', []);
    writeStore('streak', { count: 0, best: 0, answers: {} });
  };

  const linkCount = catalog.reduce((n, b) => n + b.links.length, 0);

  return (
    <div>
      <header style={{ padding: '14px 2px 12px' }}>
        <span className="eyebrow">Sürüm 0.2</span>
        <h1 className="display">Hakkında</h1>
      </header>

      <div className="result" style={{ marginBottom: 22 }}>
        <div className="metric">
          <b>{catalog.length}</b>
          <span>blok</span>
        </div>
        <div className="metric">
          <b>{linkCount}</b>
          <span>NYSORA sayfası</span>
        </div>
      </div>

      <section className="card">
        <h2 style={{ margin: '0 0 10px', fontSize: 20 }}>Görünüm</h2>
        <div className="seg" role="group" aria-label="Tema">
          {(['system', 'light', 'dark'] as Theme[]).map((t) => (
            <button key={t} aria-pressed={theme === t} onClick={() => choose(t)}>
              {t === 'system' ? 'Sistem' : t === 'light' ? 'Açık' : 'Koyu'}
            </button>
          ))}
        </div>
      </section>

      <div style={{ marginTop: 22 }}>
        <NysoraCredit />
      </div>

      <div className="prose" style={{ marginTop: 8 }}>
        <h2 className="h2">İçerik nereden geliyor?</h2>
        <p>
          Blok Atlası, NYSORA'nın (New York School of Regional Anesthesia) web sitesindeki rejyonel anestezi içeriklerine Türkçe bir giriş
          kapısıdır. Her blok için ilgili NYSORA sayfaları düzenlenmiş, bölgelere ayrılmış ve aranabilir hale getirilmiştir.
        </p>
        <ul>
          <li>Metin, görsel ve videolar NYSORA'ya aittir ve doğrudan nysora.com'dan açılır; uygulama bu içerikleri kopyalamaz ya da saklamaz.</li>
          <li>
            "Uygulamada oku" sayfayı NYSORA'nın sunucusundan çerçeve içinde gösterir. NYSORA bir sayfanın başka sitelerde gösterilmesine izin
            vermiyorsa tarayıcı bu tercihe uyar; o durumda sayfa nysora.com'da açılır.
          </li>
          <li>Önizleme kartları, WordPress'in yayıncı tarafından sağlanan gömme (embed) özelliğiyle NYSORA tarafından sunulur.</li>
          <li>Bu uygulama bağımsızdır; NYSORA ile bağlantılı değildir ve NYSORA tarafından onaylanmamıştır. NYSORA, ilgili hak sahibinin markasıdır.</li>
        </ul>

        <h2 className="h2">Ek materyaller</h2>
        <ul>
          <li>
            {notes.length} blok için <strong>Türkçe literatür özeti</strong>: NYSORA içeriği değildir; hakemli makale, kılavuz ve ders
            kitaplarından derlenmiştir ve her ifade numaralı kaynağa bağlıdır. Blok sayfasında "Ek" olarak ayrıca gösterilir.
          </li>
          <li>{quiz.length} soruluk günlük soru bankası, lokal anestezik doz hesaplayıcı ve ASRA 2020 kontrol listesine dayalı LAST özeti.</li>
        </ul>

        <h2 className="h2">Sorumluluk reddi</h2>
        <p>
          Eğitim amaçlıdır; klinik karar desteği ya da kurum protokollerinin yerine geçmez. Rejyonel anestezi uygulamaları uygun eğitim ve
          gözetim altında yapılmalıdır.
        </p>

        <h2 className="h2">Veriler</h2>
        <p>Kayıtlı bloklar, okuma ilerlemesi ve günlük soru serisi yalnızca bu cihazın tarayıcısında saklanır; hiçbir sunucuya gönderilmez.</p>
      </div>

      <button className="btn ghost" style={{ width: '100%', marginTop: 10 }} onClick={resetProgress}>
        İlerlemeyi sıfırla
      </button>

      <Link to="/araclar/last" className="ext-link" style={{ marginTop: 22 }}>
        <span className="ico">
          <Icon name="book" size={20} />
        </span>
        <span style={{ flex: 1 }}>
          <strong>LAST protokolü</strong>
          <span>ASRA 2020 kontrol listesine dayalı özet</span>
        </span>
        <Icon name="chevron" className="chev" />
      </Link>
    </div>
  );
}
