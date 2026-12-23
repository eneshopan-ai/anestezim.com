# Etkileşim Atlası

Hastanın ilaç listesini girin; listedeki her ilaç çifti için ilaç-ilaç etkileşimi
olup olmadığını, şiddetini ve mekanizmasını gösteren Türkçe web uygulaması.
Sonuçlar **DDInter 2.0** veritabanına ve **FDA onaylı prospektüslere** dayanır;
her kayıt kaynağına bağlantı verir. Uygulama yeni etkileşim bilgisi üretmez.

```bash
cd etkilesim-atlasi
npm install
npm run dev        # http://localhost:5173
npm test           # veri bütünlüğü, arama, denetim ve FDA eşleştirme testleri
npm run build      # dist/ — statik site
npm run shots      # derlenmiş uygulamanın Chromium ekran görüntüleri (shots/)
```

## Ne yapar

- **Piyasa adıyla arama.** "Augmentin", "Majezik Duo", "Coumadin" gibi piyasa adları
  tanınır; seçilen ürünün tüm etkin maddeleri listeye eklenir ve kartlarda ürün adı
  gösterilir. Türkiye adları TİTCK Ruhsatlı Beşeri Tıbbi Ürünler Listesi'nden, ABD
  adları RxNorm'dan gelir. DDInter'de karşılığı olmayan bileşenler (ör. metamizol,
  tiyokolşikosid) "denetlenemez" uyarısıyla gösterilir; aynı etkin madde iki üründe
  varsa terapötik çakışma uyarısı verilir.
- **İlaç ekleme.** Etken madde adı Türkçe ya da İngilizce yazılabilir; arama ses
  benzerliğiyle eşleşir (`varfarin` → Warfarin, `siprofloksasin` → Ciprofloxacin,
  `asetilsalisilik asit` → Acetylsalicylic acid). INN/USAN eş adları (parasetamol →
  Acetaminophen, rifampin → Rifampicin) ve sabit kombinasyonlar (kotrimoksazol →
  Sulfamethoxazole + Trimethoprim) tanınır. Reçete listesi doz ve form bilgisiyle
  birlikte yapıştırılabilir.
- **Denetim.** n ilaç için n(n−1)/2 çiftin tamamı denetlenir. Sonuçlar majör →
  orta → minör → sınıflandırılmamış sırasıyla, mekanizma kategorileriyle (emilim,
  dağılım, metabolizma, atılım, sinerji, antagonizma) gösterilir. Matris görünümü
  tüm listeyi tek ekranda verir.
- **Ne olur?** Her kartta "Ne olur? Açıklama ve yönetim" düğmesi, DDInter kaydının
  metnini (etkileşimde ne olduğu, yönetim önerisi, dayanak literatür) gösterir. Metin,
  kart açılınca `netlify/functions/interaction.ts` ile tek sayfa olarak çekilir; dönen
  kaydın ilaçları karttakilerle eşleşmezse gösterilmez. DDInter metinleri İngilizcedir;
  sık geçen cümleler `src/data/tm.json` çeviri belleğiyle Türkçe gösterilir, çevrilemeyen
  cümleler eğik ve İngilizce kalır, özgün metin her zaman verilir (aşağıdaki
  "Türkçe çeviri belleği" bölümü). Şiddeti "Sınıflandırılmamış" olan kayıtlarda DDInter
  açıklama vermez.
- **Kanıt.** Her kartta DDInter kaydına bağlantı bulunur. Ayrıca her ilacın en güncel FDA prospektüsü openFDA
  üzerinden tarayıcıda indirilir ve diğer ilacın adının geçtiği cümleler bölüm
  adıyla (Kontrendikasyonlar, İlaç etkileşimleri…) alıntılanır. DDInter'de kaydı
  olmayıp prospektüste geçen çiftler ayrı başlıkta listelenir.
- **İlaç sayfası.** ATC sınıflandırması, DDInter ve DrugBank bağlantıları ve
  ilacın tüm etkileşimlerinin süzülebilir listesi.
- Özeti panoya kopyalama, paylaşım bağlantısı, yazdırma/PDF, açık/koyu tema,
  çevrimdışı çalışma (PWA).

## Veri

| | |
| --- | --- |
| Kaynak | DDInter 2.0 — https://ddinter2.scbdd.com/ |
| Kapsam | 2.290 ilaç, 295.183 etkileşim çifti (Majör 51.003 · Orta 189.426 · Minör 12.339 · Sınıflandırılmamış 42.415) |
| Alındığı tarih | 23.11.2026 |
| Lisans | CC BY-NC-SA 4.0 (bkz. `src/data/LICENSE.md`) |

DDInter'in indirme sayfasındaki sekiz CSV dosyası yalnızca A, B, D, H, L, P, R ve
V ATC gruplarındaki ilaçları içeren etkileşimleri kapsar; iki kardiyovasküler ya da
iki sinir sistemi ilacı arasındaki etkileşimler (ör. sildenafil + nitrogliserin,
amiodaron + digoksin) bu dosyalarda yoktur. Bu yüzden veri, DDInter 2.0 web
sitesinin ilaç sayfalarında kullandığı etkileşim listesi hizmetinden ilaç ilaç
alınmıştır (`scripts/crawl_ddinter.py`). Doğrulama:

- CSV'lerdeki 222.383 satırın tamamı taranan veride bulunur.
- 19 satırda düzey farklıdır; hepsi DDInter'in aynı çift için ikinci bir kayıt
  tuttuğu durumlardır. Uygulama bu çiftlerde daha yüksek düzeyi gösterir ve
  bağlantıyı o kayda verir.

Veriyi yenilemek için:

```bash
python3 -I scripts/crawl_ddinter.py /tmp/ddinter          # ~1 saat, kaldığı yerden devam eder
python3 -I scripts/build_data.py /tmp/ddinter [csv_klasörü] # src/data/drugs.json + pairs.bin
npm test
```

`pairs.bin` gzip ile sıkıştırılmış, sütun düzeninde ikili bir dosyadır (~1 MB);
biçimi `src/lib/data.ts` başında açıklanmıştır. Tarayıcı dosyayı yerleşik
`DecompressionStream` ile açar.

## Piyasa adları

| Kaynak | İçerik |
| --- | --- |
| TİTCK Ruhsatlı Beşeri Tıbbi Ürünler Listesi (04.12.2026) | 23.257 ürün; ürün adı, etkin madde(ler), ATC kodu, askı durumu |
| RxNorm (NLM, RxNav API) | ABD piyasa adları (BN) ve her adın etkin maddeleri (IN) |

TİTCK'deki Türkçe etkin madde adları DDInter kayıtlarına `scripts/build_brands.py`
ile eşlenir. Kombinasyonlar bileşenlerine ayrılır (ondalık virgül ayırıcı sayılmaz).
Tuz, ester ve hidrat sözcükleri ile doz ifadeleri atılır. Türkçe yazım, İngilizce adla
aynı ses anahtarına indirgenir; yalnızca birebir eşitlik kabul edilir. Göz, burun ve cilt
formları DDInter'in ayrı kaydına bağlanır.

TİTCK listesindeki yazım hataları için iki son çare kuralı vardır; her ikisi de iki
bağımsız kanıt arar:

- **Tek bileşenli ürünlerde:** ad en çok 2 harf farklı ve ATC kodu birebir aynı.
- **Kombinasyonlarda:** ad en çok 1 harf farklı, 2 harf içinde başka aday yok ve ATC
  ana grubu aynı. 2 harf toleransı denendi; ornidazol → tinidazol ve izokonazol →
  tiokonazol gibi yanlış eşleşmeler ürettiği için kaldırıldı.

Bu iki kuralla yapılan bütün eşleşmeler `--report` dosyasına yazılır ve elle
incelenmiştir.

Sonuç: Tüm bileşenleri eşlenen ürün 16.972 (%73). Kısmen eşlenen 1.781. Hiç eşlenmeyen
4.505; bunlar ağırlıklı olarak serum, elektrolit, amino asit ve aşılardır.

```bash
python3 -I scripts/crawl_rxnorm.py /tmp/rxnorm            # ABD adları, önbellekli
python3 -I scripts/build_brands.py <ruhsatli.xlsx> --date 2026-12-04 \
        --rxnorm /tmp/rxnorm/rxnorm.json --report /tmp/rapor.txt
```

## Türkçe çeviri belleği

Otomatik çeviri hizmeti kullanılmaz (maliyet ve çeviri hatası riski). DDInter ~300 bin
kaydı birkaç bin farklı cümle kalıbıyla anlatır; en sık geçen kalıplar
Türkçeleştirilip `src/data/tm.json` içine konmuştur. `src/lib/localize.ts` bir kaydı
cümlelere böler, çiftin iki ilaç adını ilk geçiş sırasına göre `{1}`, `{2}` yapar ve
yalnızca **birebir eşleşen** cümleleri Türkçe gösterir; eşleşmeyen cümle özgün
İngilizcesiyle kalır. Hata yönü "yanlış çeviri" değil "çevrilmemiş cümle"dir.

`test/localize.test.ts` bütün bellek için doz/süre sayılarının, `{n}` yer tutucularının ve
büyük harfli kısaltmaların (CYP3A4, QT…) korunduğunu denetler. Çeviriler bu projede
yapay zekâ (Claude) ile hazırlanmıştır; bir tıp çevirmeni veya farmakolog gözden geçirmemiştir,
resmi çeviri değildir. Akademik çalışmalarda özgün DDInter metnine atıf yapın.

Belleği genişletmek için: DDInter'den rastgele kayıtlar örneklenir, cümleler maskelenip
sıklığa göre sıralanır, en sık çevrilmemiş cümleler Türkçeleştirilip `tm.json` dosyasına
eklenir (`npm test` tutarlılığı denetler).

Kapsam, bellekte hiç bulunmayan 400 rastgele kayıtta ölçüldü (315 cümle): cümlelerin %42'si
(majör kayıtlarda %49) Türkçe görünür; bir alanın tamamı Türkçe olanlar %31, en az bir
cümlesi Türkçe olanlar %48'dir. Kalan cümleler İngilizce kalır. Belleği büyütmek bu oranı
yavaş yavaş artırır (en sık 80 cümle ≈ +2–3 puan).

## Dış doğrulama

Veri, ONC'nin yüksek öncelikli (birlikte kullanımı kontrendike düzeyde kritik) 15
etkileşimlik listesine karşı test edilir (Phansalkar 2012, Tablo 2). Her sınıf
makaledeki ilaç üyeleriyle somut çiftlere açılır. Trisiklik antidepresanlar için
WHO ATC N06AA kullanılır. Üyeleri makalede sayılmayan QT sınıfı test dışıdır.
Test `test/benchmark.test.ts` içindedir ve her `npm test` ile çalışır.

| Ölçüt | Sonuç |
| --- | --- |
| Test edilen çift | 409 (referanstaki ilaçlardan yalnızca moklobemid DDInter'de yok) |
| DDInter'de kayıtlı | 397 (%97,1) |
| Majör | 361 (%88,3) |
| Orta | 36 (%8,8): #23 indükleyici–proteaz inhibitörü, #11 irinotekan, #22 ramelteon |
| Kayıtsız | 12; hepsi lopinavir ve tipranavir çiftleri |

Lopinavir FDA'da yalnızca ritonavirle sabit kombinasyon olarak kayıtlıdır;
"lopinavir-ritonavir" araması iki maddeyi birlikte ekler ve ritonavir çiftleri
lopinavirin eksik 7 çiftini majör olarak kapatır. Bu doğrulama sırasında
ergonovin, metilergonovin ve metamfetamin USAN adlarının aramada eksik olduğu
görüldü ve eş adlara eklendi.

WebMD gibi ticari denetleyicilerle otomatik karşılaştırma yapılmamıştır: WebMD'nin
`robots.txt` dosyası etkileşim API'sini botlara kapatır ve sayfa reCAPTCHA ile
korunur.

## Kaynakça

Künyeler PubMed ve Crossref kayıtlarıyla teyit edilmiştir.

1. Tian Y, Yi J, Wang N, Wu C, Peng J, Liu S, et al. DDInter 2.0: an enhanced drug interaction resource with expanded data coverage, new interaction types, and improved user interface. Nucleic Acids Res. 2025;53(D1):D1356-D1362. doi:10.1093/nar/gkae726. PMID: 39180399.
2. Xiong G, Yang Z, Yi J, Wang N, Wang L, Zhu H, et al. DDInter: an online drug-drug interaction database towards improving clinical decision-making and patient safety. Nucleic Acids Res. 2022;50(D1):D1200-D1207. doi:10.1093/nar/gkab880. PMID: 34634800.
3. Tatonetti NP, Ye PP, Daneshjou R, Altman RB. Data-driven prediction of drug effects and interactions. Sci Transl Med. 2012;4(125):125ra31. doi:10.1126/scitranslmed.3003377. PMID: 22422992.
4. Kass-Hout TA, Xu Z, Mohebbi M, Nelsen H, Baker A, Levine J, et al. OpenFDA: an innovative platform providing access to a wealth of FDA's publicly available data. J Am Med Inform Assoc. 2016;23(3):596-600. doi:10.1093/jamia/ocv153. PMID: 26644398.
5. Phansalkar S, Desai AA, Bell D, Yoshida E, Doole J, Czochanski M, et al. High-priority drug-drug interactions for use in electronic health records. J Am Med Inform Assoc. 2012;19(5):735-743. doi:10.1136/amiajnl-2011-000612. PMID: 22539083.
6. Nelson SJ, Zeng K, Kilbourne J, Powell T, Moore R. Normalized names for clinical drugs: RxNorm at 6 years. J Am Med Inform Assoc. 2011;18(4):441-448. doi:10.1136/amiajnl-2011-000116. PMID: 21515544.
7. Kheshti R, Aalipour M, Namazi S. A comparison of five common drug-drug interaction software programs regarding accuracy and comprehensiveness. J Res Pharm Pract. 2016;5(4):257-263. doi:10.4103/2279-042X.192461. PMID: 27843962.

## Sınırlılıklar

- Kayıt bulunmaması etkileşim olmadığı anlamına gelmez (DDInter'in kendi uyarısı).
- DDInter ağırlıklı olarak FDA onaylı etkin maddeleri içerir. Türkiye'de sık
  kullanılan metamizol, deksketoprofen, tenoksikam, gliklazid ve etamsilat
  veritabanında yoktur; uygulama bunlar için "bulunamadı" der.
- "Sınıflandırılmamış" kayıtlar advers olay raporlarından veri madenciliğiyle
  türetilmiştir (Tatonetti 2012) ve mekanizma açıklaması içermez.
- FDA alıntıları ad eşleştirmesiyle seçilir; prospektüste yalnızca sınıf adıyla
  ("nitratlar", "güçlü CYP3A4 inhibitörleri") geçen etkileşimler yakalanmaz.
- Doz, yol, süre, organ işlevi ve farmakogenetik değerlendirmeye katılmaz.

## Yayın

anestezim.com içinde **https://anestezim.com/etkilesim-atlasi/** adresinde yayınlanır
(kaynak: eneshopan-ai/claude-i-in → claude/jolly-hamilton-f80drh dalı, etkilesim-atlasi/).
Değişiklikten sonra depo kökünde `bash tools/build-etkilesim-atlasi.sh` çalıştırın: testleri
koşar, `VITE_DETAIL_API=''` ile derler ve çıktıyı `/etkilesim-atlasi/` klasörüne yazar. Aynı derleme
`/en/etkilesim-atlasi/` adresinde İngilizce açılır: arayüz dili `<html lang>` değerinden okunur, metinler
`L('Türkçe', 'English')` ile yan yana yazılır (`src/lib/lang.ts`; Kaynaklar sayfası: `Sources.tsx` / `SourcesEn.tsx`).
Giriş ekranının metni `tools/etkilesim-atlasi-prerender.js` ile HTML'ye yazılır. Ardından `python3 tools/build.py`.
GitHub Pages sunucu işlevi çalıştırmadığından "Ne olur?" açıklaması bu yayında çekilmez;
kart DDInter kaydına bağlantı verir. Sol listedeki başlık `tools/build.py` içindeki
`etkilesim-atlasi` bölümündendir. Netlify yayını (`netlify.toml`, `netlify/functions/`) olduğu gibi duruyor.

## Lisans ve sorumluluk reddi

Kod MIT lisanslıdır. `src/data/` altındaki veri DDInter'den türetilmiştir ve
CC BY-NC-SA 4.0 lisansına tabidir: ticari amaçla kullanılamaz, aynı lisansla
paylaşılmalıdır. Eğitim ve bilgi amaçlıdır; klinik karar destek sistemi, ruhsatlı
ilaç bilgisi ya da hekim ve eczacı değerlendirmesinin yerine geçmez. DDInter ve
FDA ile bağlantılı değildir.
