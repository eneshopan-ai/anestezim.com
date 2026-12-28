import type { Db, Level } from '../lib/data';
import { isoDate, L, num } from '../lib/lang';
import { LEVELS, LEVEL_ORDER } from '../lib/severity';

const COUNT_KEY = ['Unknown', 'Minor', 'Moderate', 'Major'] as const;

/** Giriş ekranının altındaki tanıtım: aracın ne yaptığı, veri kaynakları, düzeyler ve sınırlılıklar.
 *  tools/etkilesim-atlasi-prerender.js bu metni arama motorları için sayfanın HTML'ine de yazar.
 *  Yeni tıbbi bilgi eklenmez; tanımlar ve sayılar Kaynaklar sayfasındakilerle aynıdır. */
export function About({ db }: { db: Db }) {
  const c = db.meta.counts;
  return (
    <section className="about prose card">
      <h2>{L('İlaç etkileşimi denetimi nasıl çalışır?', 'How does the drug interaction check work?')}</h2>
      <p>
        {L(
          `Etkileşim Atlası, hastanın ilaç listesindeki her ilaç çiftini tek tek denetler; kayıtlı ilaç-ilaç etkileşimini, şiddetini ve mekanizmasını gösterir. Veritabanında ${num(c.drugs)} ilaç ve ${num(c.pairs)} etkileşim çifti vardır. Araç yeni etkileşim bilgisi üretmez; her sonuç kaynağına bağlantı verir.`,
          `Interaction Atlas checks every drug pair in the patient’s medication list and shows the recorded drug–drug interaction, its severity and its mechanism. The database holds ${num(c.drugs)} drugs and ${num(c.pairs)} interacting pairs. The tool does not generate new interaction information; every result links to its source.`,
        )}
      </p>
      <h2>{L('Veriler nereden geliyor?', 'Where do the data come from?')}</h2>
      <p>
        {L(
          `Etkileşim kayıtları açık erişimli DDInter 2.0 veritabanından alınmıştır (${isoDate(db.meta.source.retrieved)}). İkinci katmanda, seçilen ilaçların en güncel FDA prospektüsleri openFDA üzerinden taranır ve diğer ilacın adının geçtiği cümleler bölüm adıyla alıntılanır. Piyasa adları Türkiye için TİTCK Ruhsatlı Beşeri Tıbbi Ürünler Listesi’nden, ABD için RxNorm’dan gelir.`,
          `Interaction records were taken from the open-access DDInter 2.0 database (${isoDate(db.meta.source.retrieved)}). As a second layer, the most recent FDA labels of the selected drugs are searched through openFDA, and sentences that name the other drug are quoted with their section. Brand names come from the TİTCK list of licensed medicinal products for Türkiye and from RxNorm for the USA.`,
        )}{' '}
        <a href="#/kaynaklar">{L('Yöntem ve kaynakça', 'Methods and references')}</a>
      </p>
      <h2>{L('Majör, orta ve minör etkileşim ne anlama gelir?', 'What do major, moderate and minor interactions mean?')}</h2>
      <ul className="about-levels">
        {LEVEL_ORDER.map((l: Level) => (
          <li key={l}>
            <span className={`badge sev-${LEVELS[l].key}`}>{LEVELS[l].label}</span>{' '}
            <span className="muted">
              {num(c.levels[COUNT_KEY[l]] ?? 0)} {L('kayıt', 'records')}
            </span>
            <p>{LEVELS[l].definition}</p>
          </li>
        ))}
      </ul>
      <h2>{L('Sınırlılıklar', 'Limitations')}</h2>
      <p>
        {L(
          'Kayıt bulunmaması etkileşim olmadığı anlamına gelmez. Doz, uygulama yolu, süre, böbrek/karaciğer işlevi ve farmakogenetik özellikler değerlendirmeye katılmaz. Araç eğitim ve bilgi amaçlıdır; klinik karar destek sistemi, ruhsatlı ilaç bilgisi ya da hekim ve eczacı değerlendirmesinin yerine geçmez.',
          'The absence of a record does not mean that there is no interaction. Dose, route, duration, renal/hepatic function and pharmacogenetics are not taken into account. The tool is for education and information; it does not replace a clinical decision support system, licensed product information, or the judgement of a physician or pharmacist.',
        )}
      </p>
      <p>
        <a href="../">{L('Anestezim.com ana sayfa', 'Anestezim.com home')}</a> ·{' '}
        <a href="../pediatrik-ilac-dozlari/">{L('Pediatrik ilaç dozları', 'Paediatric drug doses')}</a> ·{' '}
        <a href="../anestezi/">{L('Anestezi hesaplayıcıları', 'Anaesthesia calculators')}</a> ·{' '}
        <a href="../hakkinda/">{L('Hakkında', 'About')}</a> · <a href="../iletisim/">{L('İletişim', 'Contact')}</a> ·{' '}
        <a href="../gizlilik/">{L('Gizlilik ve Çerez Politikası', 'Privacy and Cookie Policy')}</a> ·{' '}
        <a href="../kullanim-kosullari/">{L('Kullanım Koşulları', 'Terms of Use')}</a>
      </p>
    </section>
  );
}
