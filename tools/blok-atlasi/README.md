# Blok Atlası

NYSORA'nın (nysora.com) rejyonel anestezi blok içeriklerine Türkçe, mobil
öncelikli bir giriş kapısı (PWA). Bloklar bölgelere ayrılmış ve aranabilir;
her bloğun NYSORA sayfaları uygulama içinde, NYSORA'nın kendi sunucusundan
açılır. GitHub Pages üzerinde yayınlanır; iPhone'da Safari → Paylaş → **Ana
Ekrana Ekle** ile uygulama gibi açılır.

```bash
cd blok-atlasi
npm install
npm run dev        # http://localhost:5173
npm test           # katalog, kaynak ve mantık testleri
npm run build      # dist/ — statik site
npm run shots      # derlenmiş uygulamanın ekran görüntüleri ve tüm sayfaların taranması
```

## İçerik nasıl sunulur

- **Ana içerik NYSORA'dır.** `src/data/nysora.ts` içindeki katalog 37 bloğu
  (Baş-Boyun 6, Üst Ekstremite 8, Alt Ekstremite 13, Toraks-Karın Duvarı 10)
  ve her biri için NYSORA sayfalarını (ultrason tekniği, landmark tekniği,
  video, ipuçları, güncel çalışmalar) tutar. Her bağlantı nysora.com'da var
  olduğu görülerek eklenmiştir.
- **Kopyalama yoktur.** Uygulama NYSORA metnini, görselini ya da videosunu
  saklamaz. Blok sayfasında:
  - **Önizleme:** WordPress'in yayıncı tarafından sağlanan gömme kartı
    (`…/embed/`). Kart yüklenmezse yerine nysora.com bağlantılı sade bir kart
    gösterilir.
  - **Uygulamada oku:** NYSORA sayfası çerçeve içinde, NYSORA'nın sunucusundan
    açılır. Çerçeveye kısıtlama (sandbox) uygulanmaz; NYSORA bir sayfanın başka
    sitelerde gösterilmesine izin vermiyorsa tarayıcı buna uyar ve kullanıcı
    "nysora.com'da aç" ile sayfaya gider.
  - **NYSORA'da aç:** sayfayı doğrudan nysora.com'da açar.
- **Kaynak her yerde görünür.** Blok sayfalarında "İçerik kaynağı: NYSORA"
  etiketi bulunur. Uygulama bağımsızdır; NYSORA ile bağlantılı değildir.

## Ek materyaller (NYSORA içeriği değildir)

- **Türkçe literatür özeti** (16 blok, `src/data/blocks/`): hakemli makale,
  kılavuz ve ders kitaplarından derlenmiş çalışma notu ve şematik
  sono-anatomi. Blok sayfasında "Ek" başlığıyla ve "NYSORA içeriği değildir"
  etiketiyle ayrı gösterilir. Kaynakçası `src/data/references.ts` dosyasındadır;
  DOI ve PMID yalnızca kayıtta teyit edildiyse yazılır.
- Günlük soru, lokal anestezik doz hesaplayıcı ve ASRA 2020 kontrol listesine
  dayalı LAST özeti.

## Yeni blok eklemek

1. nysora.com'da bloğun sayfasını bulun.
2. `src/data/nysora.ts` → `catalog` dizisine Türkçe adı, NYSORA'daki adı,
   arama anahtar kelimelerini ve bağlantıları ekleyin (ilk bağlantı ana
   sayfadır).
3. `npm test` çalıştırın: testler bağlantıların yalnızca `https://nysora.com`'a
   gittiğini ve kimliklerin benzersiz olduğunu denetler.

## Yayın

anestezim.com içinde **https://anestezim.com/blok-atlasi/** adresinde yayınlanır
(kaynak: eneshopan-ai/claude-i-in → blok-atlasi/). Değişiklikten sonra depo
kökünde `bash tools/build-blok-atlasi.sh` çalıştırın: testleri koşar, derler ve
çıktıyı `/blok-atlasi/` klasörüne yazar. Sol listedeki başlık `tools/build.py`
içindeki `blok-atlasi` bölümündendir.

## Sorumluluk reddi

Eğitim amaçlıdır; klinik karar desteği ya da kurum protokollerinin yerine
geçmez. NYSORA, ilgili hak sahibinin markasıdır.
