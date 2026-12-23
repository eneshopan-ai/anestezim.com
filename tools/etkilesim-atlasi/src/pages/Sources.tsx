import type { BrandDb } from '../lib/brands';
import type { Db } from '../lib/data';
import { LEVELS, LEVEL_ORDER, MECH } from '../lib/severity';
import { MECHANISMS } from '../lib/data';
import { ONC_RESULTS } from '../lib/validation';

// Kaynakça: her künye PubMed (esummary) ve Crossref kayıtlarıyla teyit edilmiştir.
// Biçim: Vancouver (NLM) — altıdan fazla yazarda ilk altı yazar ve "et al.".
export const REFERENCES = [
  {
    id: 'tian2025',
    text: 'Tian Y, Yi J, Wang N, Wu C, Peng J, Liu S, et al. DDInter 2.0: an enhanced drug interaction resource with expanded data coverage, new interaction types, and improved user interface. Nucleic Acids Res. 2025;53(D1):D1356-D1362.',
    doi: '10.1093/nar/gkae726',
    pmid: '39180399',
  },
  {
    id: 'xiong2022',
    text: 'Xiong G, Yang Z, Yi J, Wang N, Wang L, Zhu H, et al. DDInter: an online drug-drug interaction database towards improving clinical decision-making and patient safety. Nucleic Acids Res. 2022;50(D1):D1200-D1207.',
    doi: '10.1093/nar/gkab880',
    pmid: '34634800',
  },
  {
    id: 'tatonetti2012',
    text: 'Tatonetti NP, Ye PP, Daneshjou R, Altman RB. Data-driven prediction of drug effects and interactions. Sci Transl Med. 2012;4(125):125ra31.',
    doi: '10.1126/scitranslmed.3003377',
    pmid: '22422992',
  },
  {
    id: 'kasshout2016',
    text: 'Kass-Hout TA, Xu Z, Mohebbi M, Nelsen H, Baker A, Levine J, et al. OpenFDA: an innovative platform providing access to a wealth of FDA’s publicly available data. J Am Med Inform Assoc. 2016;23(3):596-600.',
    doi: '10.1093/jamia/ocv153',
    pmid: '26644398',
  },
  {
    id: 'phansalkar2012',
    text: 'Phansalkar S, Desai AA, Bell D, Yoshida E, Doole J, Czochanski M, et al. High-priority drug-drug interactions for use in electronic health records. J Am Med Inform Assoc. 2012;19(5):735-743.',
    doi: '10.1136/amiajnl-2011-000612',
    pmid: '22539083',
  },
  {
    id: 'nelson2011',
    text: 'Nelson SJ, Zeng K, Kilbourne J, Powell T, Moore R. Normalized names for clinical drugs: RxNorm at 6 years. J Am Med Inform Assoc. 2011;18(4):441-448.',
    doi: '10.1136/amiajnl-2011-000116',
    pmid: '21515544',
  },
  {
    id: 'kheshti2016',
    text: 'Kheshti R, Aalipour M, Namazi S. A comparison of five common drug-drug interaction software programs regarding accuracy and comprehensiveness. J Res Pharm Pract. 2016;5(4):257-263.',
    doi: '10.4103/2279-042X.192461',
    pmid: '27843962',
  },
] as const;

const n = (x: number) => x.toLocaleString('tr-TR');


export function Ref({ k }: { k: number }) {
  return (
    <a className="cite" href={`#ref-${REFERENCES[k - 1].id}`} onClick={(e) => {
      e.preventDefault();
      document.getElementById(`ref-${REFERENCES[k - 1].id}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }}>
      [{k}]
    </a>
  );
}

export function ReferenceList() {
  return (
    <ol className="refs">
      {REFERENCES.map((r) => (
        <li key={r.id} id={`ref-${r.id}`}>
          {r.text}{' '}
          <a href={`https://doi.org/${r.doi}`} target="_blank" rel="noreferrer">
            doi:{r.doi}
          </a>
          . PMID:{' '}
          <a href={`https://pubmed.ncbi.nlm.nih.gov/${r.pmid}/`} target="_blank" rel="noreferrer">
            {r.pmid}
          </a>
          .
        </li>
      ))}
    </ol>
  );
}

export function Sources({ db, brands }: { db: Db; brands: BrandDb | null }) {
  const m = db.meta;
  return (
    <article className="prose card">
      <p className="eyebrow">Yöntem ve kaynaklar</p>
      <h1>Veriler nereden geliyor?</h1>
      <p className="lead">
        Etkileşim Atlası yeni bir etkileşim bilgisi üretmez. Her sonuç, aşağıda belirtilen hakemli yayınlarla tanımlanmış
        açık veri kaynaklarından olduğu gibi aktarılır ve kaynağına bağlantı verilir.
      </p>

      <h2>1. Birincil kaynak: DDInter 2.0</h2>
      <p>
        DDInter, ilaç-ilaç etkileşimlerine özgü, açık erişimli bir veritabanıdır <Ref k={2} />. 2.0 sürümü veri kapsamını
        genişletmiş, ilaç-besin ve ilaç-hastalık etkileşimleri ile terapötik çakışma kayıtlarını eklemiştir <Ref k={1} />.
        Etkileşim verileri bilimsel literatür, prospektüsler ve ürün bilgilerinden derlenmiştir; her kayıt için mekanizma
        açıklaması, risk düzeyi, yönetim önerisi ve kaynakça sunulur <Ref k={1} />.
      </p>
      <dl className="facts">
        <div>
          <dt>İlaç</dt>
          <dd>{n(m.counts.drugs)}</dd>
        </div>
        <div>
          <dt>Etkileşim çifti</dt>
          <dd>{n(m.counts.pairs)}</dd>
        </div>
        <div>
          <dt>Verinin alındığı tarih</dt>
          <dd>{m.source.retrieved.split('-').reverse().join('.')}</dd>
        </div>
        <div>
          <dt>Lisans</dt>
          <dd>
            <a href={m.source.licenseUrl} target="_blank" rel="noreferrer">
              {m.source.license}
            </a>
          </dd>
        </div>
      </dl>
      <p>
        <strong>Verinin alınması.</strong> DDInter’in indirme sayfasındaki sekiz CSV dosyası yalnızca A, B, D, H, L, P, R ve
        V ATC gruplarındaki ilaçları içeren etkileşimleri kapsar; örneğin iki kardiyovasküler (C) ya da iki sinir sistemi (N)
        ilacı arasındaki etkileşimler bu dosyalarda yoktur. Bu nedenle veriler, DDInter 2.0 web sitesinin her ilaç sayfasında
        kullandığı etkileşim listesi hizmetinden ilaç ilaç alınmıştır. Alınan veri CSV dosyalarıyla karşılaştırılmış; CSV’deki
        222.383 satırın tamamının taranan veride bulunduğu doğrulanmıştır. DDInter bazı çiftler için birden fazla kayıt
        tutar; bu durumda daha yüksek düzey ve mekanizmaların birleşimi gösterilir ve bağlantı yüksek düzeyli kayda gider.
        CSV ile düzeyi farklı görünen 19 satırın tamamı bu tür çift kayıtlardır.
      </p>
      <p>
        <strong>Ayrıntı.</strong> Her etkileşim kartındaki “Ne olur? Açıklama ve yönetim” düğmesi, çiftin DDInter kaydındaki
        üç alanı gösterir: etkileşimde ne olduğu, klinik yönetim önerisi ve dayanak literatür. Metin, kart açıldığında tek
        bir DDInter sayfasından alınır (sunucu işlevi; sonuç bir hafta önbelleğe alınır) ve dönen kaydın iki ilacı kartla
        karşılaştırılır, uyuşmazsa gösterilmez. Metin, DDInter’in özgün İngilizcesidir; sık geçen cümlelerin Türkçesi aşağıda
        anlatılan çeviri belleğiyle gösterilir, çevrilemeyen cümleler İngilizce kalır ve özgün metin her zaman verilir. Bu istek yalnızca
        kayıt numarasını taşır; hastanın ilaç listesi hiçbir yere gönderilmez. Şiddeti “Sınıflandırılmamış” olan kayıtlarda
        DDInter açıklama vermez.</p>

      <h2>2. Şiddet sınıflandırması</h2>
      <p>
        DDInter, DRUGDEX ve benzeri kaynakların önerdiği kategorileri kullanır <Ref k={1} />. Türkçe metinler DDInter’in özgün
        tanımlarının çevirisidir.
      </p>
      <div className="table-wrap">
        <table className="def-table">
          <thead>
            <tr>
              <th>Düzey</th>
              <th>Tanım</th>
              <th>Kayıt</th>
            </tr>
          </thead>
          <tbody>
            {LEVEL_ORDER.map((l) => (
              <tr key={l}>
                <td>
                  <span className={`badge sev-${LEVELS[l].key}`}>{LEVELS[l].label}</span>
                </td>
                <td>
                  {LEVELS[l].definition}
                  <span className="original" lang="en">
                    {LEVELS[l].original}
                  </span>
                </td>
                <td className="num">{n(m.counts.levels[['Unknown', 'Minor', 'Moderate', 'Major'][l]] ?? 0)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p>
        “Sınıflandırılmamış” kayıtlar, advers olay raporlarından veri madenciliğiyle türetilen Tatonetti ve ark. çalışmasından{' '}
        <Ref k={3} /> alınmıştır; mekanizma açıklaması içermezler ve kanıt düzeyleri diğer kayıtlardan farklıdır.
      </p>

      <h2>3. Mekanizma kategorileri</h2>
      <ul className="mech-defs">
        {MECHANISMS.map((k) => (
          <li key={k}>
            <strong>{MECH[k].label}.</strong> {MECH[k].definition}
          </li>
        ))}
      </ul>

      <h2>4. İkinci katman: FDA prospektüsleri</h2>
      <p>
        Seçilen her ilaç için ABD Gıda ve İlaç Dairesi’nin (FDA) yapılandırılmış ürün etiketlerinden (SPL) en güncel prospektüs,
        openFDA uygulama programlama arayüzü üzerinden tarayıcıda indirilir <Ref k={4} />. Bir çiftin her iki ilacının
        prospektüsünde <em>Kutulu uyarı, Kontrendikasyonlar, Uyarılar ve önlemler, Uyarılar, Önlemler</em> ve{' '}
        <em>İlaç etkileşimleri</em> bölümleri, diğer ilacın adı ve bilinen eş adları için taranır; adın geçtiği cümle, bölüm adı
        ve DailyMed bağlantısıyla gösterilir. DDInter’de kaydı olmayan ama prospektüste geçen çiftler ayrı bir başlıkta
        listelenir.
      </p>
      <p>
        Sınırlılık: Prospektüsler etkileşimleri çoğu zaman ilaç sınıfı ya da enzim düzeyinde (ör. “nitratlar”, “güçlü CYP3A4
        inhibitörleri”) tanımlar; ad eşleştirmesi bu ifadeleri yakalamaz. openFDA verileri kendi açıklamasına göre doğrulanmamış
        kabul edilmelidir.
      </p>

      <h2>5. Dış doğrulama</h2>
      <p>
        Uygulamanın verisi, ilaç bilgi tabanı sağlayıcıları, akademik merkezler ve FDA’dan oluşan bir uzman panelinin
        birlikte kullanımı kontrendike düzeyde kritik saydığı 15 etkileşimlik ONC listesine karşı test edilmiştir <Ref k={5} />.
        Her etkileşim sınıfı, makalenin Tablo 2’sindeki ilaç üyeleriyle somut ilaç çiftlerine açılmıştır. Trisiklik
        antidepresanlar için WHO ATC N06AA grubu kullanılmış, üyeleri makalede sayılmayan QT uzatan ilaçlar sınıfı test dışı
        bırakılmıştır. Referanstaki ilaçlardan yalnızca moklobemid DDInter’de yoktur.
      </p>
      <dl className="facts">
        <div>
          <dt>Test edilen çift</dt>
          <dd>409</dd>
        </div>
        <div>
          <dt>Kayıtlı (duyarlılık)</dt>
          <dd>397 · %97,1</dd>
        </div>
        <div>
          <dt>Majör olarak</dt>
          <dd>361 · %88,3</dd>
        </div>
        <div>
          <dt>Orta olarak</dt>
          <dd>36 · %8,8</dd>
        </div>
      </dl>
      <div className="table-wrap">
        <table className="def-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Etkileşim sınıfı</th>
              <th className="num">Çift</th>
              <th className="num">Kayıtlı</th>
              <th className="num">Majör</th>
            </tr>
          </thead>
          <tbody>
            {ONC_RESULTS.map(([id, label, pairs, found, major]) => (
              <tr key={id}>
                <td>{id}</td>
                <td>{label}</td>
                <td className="num">{pairs}</td>
                <td className="num">{found}</td>
                <td className="num">{major}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p>
        Kayıtsız 12 çiftin tamamı lopinavir ve tipranavir çiftleridir. Lopinavir FDA’da yalnızca ritonavirle sabit
        kombinasyon olarak kayıtlıdır; uygulamada “lopinavir-ritonavir” arandığında iki madde birlikte eklenir ve ritonavir
        çiftleri lopinavirin 7 eksik çiftindeki etkileşimleri majör olarak gösterir. Orta düzeyde kalan 36 çiftin tamamı
        #23 (CYP3A4 indükleyicileri – proteaz inhibitörleri; 25), #11 (irinotekan; 8) ve #22 (ramelteon; 3)
        sınıflarındadır. Makalede
        ticari bilgi tabanlarından First DataBank bu üç sınıfa 9 puanlık önem ölçeğinde sırasıyla 5, 6 ve 5 puan vermiştir;
        bunlar First DataBank’in listedeki sınıflara verdiği en düşük iki puandır <Ref k={5} />. Bu bulgu, şiddet
        derecelendirmesinin kaynaktan kaynağa değiştiğini gösterir.
      </p>
      <p>
        Bu test <code>test/benchmark.test.ts</code> içinde otomatik çalışır; veri güncellendiğinde sonuçların bu değerlerin
        altına düşmesi testi başarısız kılar.
      </p>

      <h2>6. Piyasa adları</h2>
      <p>
        Arama kutusu etkin madde adlarının yanında piyasa adlarını da tanır. Bir piyasa adı seçildiğinde ürünün tüm etkin
        maddeleri listeye eklenir; çip ve kartlarda ürün adı da gösterilir.
      </p>
      <ul>
        <li>
          <strong>Türkiye:</strong> Türkiye İlaç ve Tıbbi Cihaz Kurumu’nun (TİTCK) haftalık yayımladığı{' '}
          <a href="https://www.titck.gov.tr/dinamikmodul/85" target="_blank" rel="noreferrer">
            Ruhsatlı Beşeri Tıbbi Ürünler Listesi
          </a>
          {brands && <> ({(brands.meta.sources.tr.date ?? brands.meta.sources.tr.retrieved).split('-').reverse().join('.')} tarihli liste)</>}. Ruhsatı askıda olan
          ürünler de “ruhsatı askıda” etiketiyle aranabilir.
        </li>
        <li>
          <strong>ABD:</strong> ABD Ulusal Tıp Kütüphanesi’nin (NLM) normalize ilaç adları veri kümesi RxNorm’daki piyasa
          adları (RxNav uygulama programlama arayüzüyle alınmıştır) <Ref k={6} />. NLM bu uygulamadan sorumlu değildir ve onu
          desteklemez.
        </li>
      </ul>
      <p>
        <strong>Eşleştirme.</strong> TİTCK listesindeki Türkçe etkin madde adları DDInter kayıtlarına kurallarla eşlenir:
        kombinasyonlar bileşenlerine ayrılır; tuz, ester ve hidrat sözcükleri (hidroklorür, medoksomil, trihidrat…) atılır;
        Türkçe yazım İngilizce adla aynı ses anahtarına indirgenir (lamotrijin ≡ lamotrigine). Yalnızca anahtarı birebir
        aynı olan eşleşmeler kabul edilir. Listedeki yazım hataları için son çare olarak, tek bileşenli üründe ad en çok iki
        harf farklı <em>ve</em> ATC kodu birebir aynıysa eşleşme kabul edilir. Kombinasyon ürünlerde kural daha sıkıdır: ad en
        çok bir harf farklı olmalı, iki harf içinde başka aday bulunmamalı ve ATC ana grubu aynı olmalıdır. Bu iki kuralla
        yapılan bütün eşleşmeler tek tek incelenmiştir. Göz, burun ve cilt formları DDInter’de ayrı
        kaydı varsa o kayda bağlanır. DDInter’de karşılığı olmayan bileşenler atılmaz; listede “denetlenemez” uyarısıyla
        gösterilir.
      </p>
      {brands && (
        <dl className="facts">
          <div>
            <dt>TİTCK ürünü</dt>
            <dd>{n(brands.meta.counts['ürün'] ?? 0)}</dd>
          </div>
          <div>
            <dt>Tüm bileşenleri eşlenen</dt>
            <dd>{n(brands.meta.counts['tamamı eşlenen'] ?? 0)}</dd>
          </div>
          <div>
            <dt>Kısmen eşlenen</dt>
            <dd>{n(brands.meta.counts['kısmen eşlenen'] ?? 0)}</dd>
          </div>
          <div>
            <dt>ABD piyasa adı (RxNorm)</dt>
            <dd>{n(brands.meta.counts['ABD piyasa adı'] ?? 0)}</dd>
          </div>
          <div>
            <dt>Aranabilir piyasa adı</dt>
            <dd>{n(brands.brands.length)}</dd>
          </div>
        </dl>
      )}
      <p>
        Hiç eşlenemeyen ürünlerin büyük kısmı serum, elektrolit, amino asit ve aşı gibi DDInter kapsamı dışındaki
        ürünlerdir. Aynı etkin madde listede birden fazla ürünle bulunduğunda “terapötik çakışma” uyarısı verilir. Aynı
        ürünün bileşenleri arasındaki kayıtlar bilerek birlikte formüle edildikleri için ayrı bir başlıkta gösterilir.
      </p>

      <h2>7. Açıklamaların Türkçesi</h2>
      <p>
        DDInter’in etkileşim açıklamaları İngilizcedir. Metinleri otomatik çeviri hizmetine göndermek yerine (maliyet ve
        çeviri hatası riski), DDInter’in aynı cümleleri tekrar tekrar kullandığı gerçeğinden yararlanılmıştır: yaklaşık 300
        bin kaydın metni birkaç bin farklı cümle kalıbına dayanır. Bu kalıp cümleler bir kez yapay zekâ (Claude) ile Türkçeleştirilmiş ve{' '}
        <code>src/data/tm.json</code> dosyasına konmuştur. Bir kaydın metni cümlelere bölünür, çiftin iki ilaç adı yer
        tutucuya çevrilir ve yalnızca <strong>birebir eşleşen</strong> cümleler Türkçe gösterilir; eşleşmeyen cümle özgün
        İngilizcesiyle (eğik) kalır. Hiçbir cümle tahmin edilmez; hata yönü “yanlış çeviri” değil “çevrilmemiş cümle”dir.
      </p>
      <ul>
        <li>Doz, süre ve yüzde gibi sayılar ile CYP3A4, QT gibi kısaltmaların çeviride korunduğu, tüm bellek için otomatik
          testle denetlenir.</li>
        <li>Çeviriler yapay zekâ ile hazırlanmıştır; bir tıp çevirmeni veya farmakolog tarafından gözden geçirilmemiştir ve resmi
          çeviri değildir. Klinik karar öncesinde ve akademik çalışmalarda atıf için özgün metne ve DDInter kaydına
          başvurulmalıdır; her kartta ikisi de vardır.</li>
        <li>Çevrilmeyen cümleler için kartta “Tüm metni Google Çeviri’de aç” bağlantısı bulunur. Bağlantıya tıklarsanız
          yalnızca o kaydın (kamuya açık) DDInter metni Google’a gönderilir; hastaya ait bir bilgi gönderilmez.</li>
      </ul>

      <h2>8. Sınırlılıklar</h2>
      <ul>
        <li>
          <strong>Kayıt bulunmaması güvenli olduğu anlamına gelmez.</strong> DDInter ekibi veritabanının eksik olduğunu ve
          hata içerebileceğini, bir etkileşimin kayıtlı olmamasının etkileşim olmadığını göstermediğini açıkça belirtir.
        </li>
        <li>
          Veritabanı ağırlıklı olarak FDA onaylı etkin maddeleri içerir. Türkiye’de sık kullanılan bazı ilaçlar (ör. metamizol,
          deksketoprofen, tenoksikam, gliklazid, etamsilat) DDInter 2.0’da yer almaz. Bu ilaçları içeren ürünler piyasa
          adıyla bulunabilir, ancak ilgili bileşen “denetlenemez” olarak işaretlenir ve etkileşimleri gösterilmez.
        </li>
        <li>
          Etkileşim denetim yazılımları arasında doğruluk ve kapsam açısından belirgin farklar bildirilmiştir <Ref k={7} />;
          tek bir veritabanına dayanmak yerine sonuçların prospektüs ve klinik farmakoloji kaynaklarıyla birlikte
          değerlendirilmesi önerilir.
        </li>
        <li>
          Doz, uygulama yolu, süre, böbrek/karaciğer işlevi ve farmakogenetik özellikler değerlendirmeye katılmaz.
        </li>
      </ul>

      <h2>Kaynakça</h2>
      <ReferenceList />

      <h2>Lisans ve sorumluluk reddi</h2>
      <p>
        Etkileşim verileri DDInter’e aittir ve{' '}
        <a href={m.source.licenseUrl} target="_blank" rel="noreferrer">
          Creative Commons Atıf-GayriTicari-AynıLisanslaPaylaş 4.0
        </a>{' '}
        lisansıyla sunulur; bu uygulamadaki türetilmiş veri dosyası da aynı lisansa tabidir ve ticari amaçla kullanılamaz.
        Uygulama kodu MIT lisanslıdır. Etkileşim Atlası eğitim ve bilgi amaçlıdır; klinik karar destek sistemi, ruhsatlı ilaç
        bilgisi ya da hekim ve eczacı değerlendirmesinin yerine geçmez. DDInter ve FDA ile bağlantılı değildir.
      </p>
    </article>
  );
}
