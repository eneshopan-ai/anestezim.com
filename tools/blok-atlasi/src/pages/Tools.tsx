import { useState } from 'react';
import { Link } from 'react-router-dom';
import { references, referenceHref } from '../data';
import { Icon } from '../components/Icon';
import { TopBar } from '../components/Chrome';
import { useStored } from '../lib/storage';

const agents = ['Bupivakain', 'Levobupivakain', 'Ropivakain', 'Lidokain', 'Mepivakain', 'Prilokain'];

/** % konsantrasyon → mg/mL: %1 = 10 mg/mL. */
export function mgPerMl(percent: number): number {
  return percent * 10;
}

export function ToolsPage() {
  const [weight, setWeight] = useStored<string>('calc-weight', '70');
  const [agent, setAgent] = useStored<string>('calc-agent', 'Ropivakain');
  const [percent, setPercent] = useStored<string>('calc-percent', '0.375');
  const [volume, setVolume] = useStored<string>('calc-volume', '20');
  const [sides, setSides] = useState(1);

  const w = parseFloat(weight.replace(',', '.'));
  const p = parseFloat(percent.replace(',', '.'));
  const v = parseFloat(volume.replace(',', '.'));
  const valid = w > 0 && p > 0 && v > 0;
  const totalMl = v * sides;
  const totalMg = valid ? mgPerMl(p) * totalMl : 0;
  const perKg = valid ? totalMg / w : 0;
  const rosenberg = references.rosenberg2004;

  return (
    <div>
      <header style={{ padding: '14px 2px 12px' }}>
        <span className="eyebrow">Klinik araçlar</span>
        <h1 className="display">Araçlar</h1>
      </header>

      <Link to="/araclar/last" className="ext-link" style={{ marginBottom: 22 }}>
        <span className="ico" style={{ background: 'var(--danger-soft)', color: 'var(--danger)' }}>
          <Icon name="alert" size={22} />
        </span>
        <span style={{ flex: 1 }}>
          <strong>LAST protokolü</strong>
          <span>Tanı, lipid emülsiyonu dozları, resüsitasyon değişiklikleri</span>
        </span>
        <Icon name="chevron" className="chev" />
      </Link>

      <section className="card">
        <h2 style={{ margin: '0 0 4px', fontSize: 20 }}>Lokal anestezik doz hesaplayıcı</h2>
        <p className="muted" style={{ margin: '0 0 16px', fontSize: 14 }}>
          Konsantrasyon ve hacimden toplam miligram ve mg/kg hesaplar. Bilateral bloklarda dozlar toplanır.
        </p>

        <div className="form-grid">
          <div className="field">
            <label htmlFor="agent">Ajan</label>
            <select id="agent" value={agent} onChange={(e) => setAgent(e.target.value)}>
              {agents.map((a) => (
                <option key={a}>{a}</option>
              ))}
            </select>
          </div>
          <div className="grid-2">
            <div className="field">
              <label htmlFor="pct">Konsantrasyon (%)</label>
              <input id="pct" inputMode="decimal" value={percent} onChange={(e) => setPercent(e.target.value)} />
            </div>
            <div className="field">
              <label htmlFor="vol">Hacim / taraf (mL)</label>
              <input id="vol" inputMode="decimal" value={volume} onChange={(e) => setVolume(e.target.value)} />
            </div>
          </div>
          <div className="grid-2">
            <div className="field">
              <label htmlFor="kg">Ağırlık (kg)</label>
              <input id="kg" inputMode="decimal" value={weight} onChange={(e) => setWeight(e.target.value)} />
            </div>
            <div className="field">
              <label>Taraf</label>
              <div className="seg" role="group" aria-label="Taraf sayısı">
                <button aria-pressed={sides === 1} onClick={() => setSides(1)}>
                  Tek
                </button>
                <button aria-pressed={sides === 2} onClick={() => setSides(2)}>
                  Bilateral
                </button>
              </div>
            </div>
          </div>
        </div>

        <div className="result" style={{ marginTop: 18 }} aria-live="polite">
          <div className="metric">
            <span>Toplam doz</span>
            <b>{valid ? `${fmt(totalMg, 1)} mg` : '—'}</b>
            <span>
              {agent} · {valid ? `${fmt(totalMl, 1)} mL × ${fmt(mgPerMl(p), 2)} mg/mL` : 'değerleri girin'}
            </span>
          </div>
          <div className="metric">
            <span>Ağırlığa göre</span>
            <b>{valid ? fmt(perKg, 2) : '—'}</b>
            <span>mg/kg</span>
          </div>
        </div>

        <div className="callout warn" style={{ marginBottom: 0 }}>
          <strong>Sabit bir "maksimum doz" yoktur</strong>
          Ders kitaplarındaki maksimum doz önerileri kanıta dayalı değildir; güvenli doz bloğun yerine (emilim hızı) ve hastaya ait
          faktörlere (yaş, kalp/karaciğer/böbrek fonksiyonu, gebelik, kas kütlesi) göre belirlenmelidir. Kurumunuzun protokolünü esas
          alın.{' '}
          <a href={referenceHref(rosenberg)} target="_blank" rel="noreferrer" style={{ textDecoration: 'underline' }}>
            Rosenberg ve ark., 2004
          </a>
        </div>
      </section>
    </div>
  );
}

function fmt(n: number, digits: number) {
  return n.toLocaleString('tr-TR', { maximumFractionDigits: digits });
}

export function LastPage() {
  const [checked, setChecked] = useState<Record<number, boolean>>({});
  const steps = [
    'Enjeksiyonu durdur, yardım çağır.',
    'Lipid emülsiyonunu (%20) ve LAST kitini iste.',
    'Havayolu yönetimi: %100 oksijen ile ventilasyon; hipoksi ve asidozu önle.',
    'Nöbet kontrolü: benzodiazepin tercih edilir. Kardiyovasküler instabilite varsa propofolden kaçın.',
    'Kardiyak arrestte KPR başlat; epinefrini düşük dozlarda (≤1 µg/kg) kullan; vazopressin, kalsiyum kanal blokerleri, beta blokerler ve lokal anesteziklerden kaçın.',
    'Lipid emülsiyonu bolus ve infüzyonunu başlat (aşağıdaki doz tablosu).',
    'En yakın kardiyopulmoner bypass / ECMO olanağı olan merkezi bilgilendir.',
    'İzlem: kardiyovasküler olay sonrası en az 4–6 saat, yalnızca sınırlı SSS bulguları sonrası en az 2 saat.',
  ];

  return (
    <div>
      <TopBar title="LAST protokolü" chip="ASRA 2020 kontrol listesine dayanır" />

      <div className="callout danger">
        <strong>Acil durum</strong>
        Bu sayfa kurumunuzun LAST protokolünün ve ASRA kontrol listesinin yerine geçmez; hızlı başvuru içindir.
      </div>

      <h2 className="h2">Belirti ve bulgular</h2>
      <div className="prose">
        <ul>
          <li>SSS: perioral uyuşma, metalik tat, kulak çınlaması, ajitasyon, konfüzyon, nöbet, bilinç kaybı.</li>
          <li>Kardiyovasküler: başlangıçta hipertansiyon/taşikardi; ardından bradikardi, hipotansiyon, ileti bozuklukları, ventriküler aritmi, asistoli.</li>
          <li>
            Güncel olgu bildirimleri gecikmiş başlangıca doğru bir eğilim gösterir (ultrason rehberliği, infiltrasyon teknikleri ve sürekli
            infüzyonlar); küçük vücut yapısı ve sarkopeni riski artırır.
            <sup className="cite">
              <a href={referenceHref(references.neal2018)} target="_blank" rel="noreferrer">
                1
              </a>
            </sup>
          </li>
        </ul>
      </div>

      <h2 className="h2">Yönetim kontrol listesi</h2>
      <ul className="checklist">
        {steps.map((s, i) => (
          <li key={i}>
            <label>
              <input type="checkbox" checked={!!checked[i]} onChange={(e) => setChecked((c) => ({ ...c, [i]: e.target.checked }))} />
              <span>{s}</span>
            </label>
          </li>
        ))}
      </ul>

      <h2 className="h2">%20 lipid emülsiyonu</h2>
      <div className="facts">
        <div className="fact">
          <dt>&gt; 70 kg</dt>
          <dd>100 mL bolus (2–3 dk), ardından 200–250 mL infüzyon (15–20 dk)</dd>
        </div>
        <div className="fact">
          <dt>&lt; 70 kg</dt>
          <dd>1,5 mL/kg bolus (yağsız vücut ağırlığı, 2–3 dk), ardından 0,25 mL/kg/dk infüzyon</dd>
        </div>
        <div className="fact">
          <dt>Stabil değilse</dt>
          <dd>Bolus 1–2 kez tekrarlanabilir, infüzyon hızı iki katına çıkarılabilir. Toplam üst sınır yaklaşık 12 mL/kg.</dd>
        </div>
      </div>
      <p className="muted" style={{ fontSize: 14 }}>
        Propofol lipid emülsiyonunun yerine kullanılamaz.
      </p>

      <h2 className="h2">Önleme</h2>
      <div className="prose">
        <ul>
          <li>Bloğa ve hastaya uygun en düşük etkili doz; aspirasyon ve fraksiyone enjeksiyon; enjeksiyon sırasında ve sonrasında hasta ile iletişim ve monitörizasyon.</li>
          <li>
            Ultrason rehberliği: ANZ bölgesel anestezi kayıt verilerinde (25.336 periferik blok) LAST sıklığı 1000 blokta 0,87 bulunmuş ve
            ultrason kullanımı daha düşük LAST sıklığıyla ilişkili saptanmıştır.
            <sup className="cite">
              <a href={referenceHref(references.barrington2013)} target="_blank" rel="noreferrer">
                2
              </a>
            </sup>
          </li>
        </ul>
      </div>

      <h2 className="h2">Kaynakça</h2>
      <ol className="ref-list">
        {[references.neal2018, references.barrington2013, references.neal2021].map((r, i) => (
          <li key={r.id}>
            <span className="n">{i + 1}</span>
            <span>
              {r.citation}
              <br />
              <a className="verify" href={referenceHref(r)} target="_blank" rel="noreferrer">
                Doğrula <Icon name="external" size={14} />
              </a>
            </span>
          </li>
        ))}
      </ol>
      <p className="muted" style={{ fontSize: 13, marginTop: 12 }}>
        Yönetim adımları ve lipid dozları ASRA LAST kontrol listesinin 2020 sürümüne (kaynak 3) dayanır; resmi kontrol listesi ASRA
        tarafından eğitim ve klinik kullanım için ücretsiz yayımlanmaktadır.
      </p>
    </div>
  );
}
