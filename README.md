# anestezim.com

Anestezi ve yoğun bakım temalı statik site (saf HTML + CSS + az miktarda JS, derleme adımı yok).

## Yapı
```
index.html            Ana sayfa                     ┐
anestezi/ yogun-bakim/ kan-gazi/ anestezi-skorlari/ yogun-bakim-skorlari/  Ana başlık sayfaları (sol menü)  │ tools/build.py
yogun-bakim/          Yoğun Bakım araç dizini       │ ile üretilir
404.html              Bulunamadı sayfası            │
kilavuzlar/           Kılavuzlar (PDF: kilavuzlar/pdf/, liste: build.py KILAVUZLAR) │
assets/data/araclar.json  Site içi arama dizini     ┘
assets/css/tokens.css Tasarım token'ları (DESIGN.md)
assets/css/site.css   Bileşen stilleri
assets/css/palette.css Arama paleti (site + /asistan)
assets/css/asistan-site.css  /asistan için site çerçevesi
assets/js/site.js     Mobil menü, araç filtresi, kategori takibi, animasyon
assets/js/search.js   Arama paleti (Mac ⌘K, Windows/Linux Ctrl K, "/")
assets/js/asistan-site.js  /asistan menü, sekme ve başlık eşlemesi
assets/img/logo.svg   Logo
asistan/              Anestezi Asistanı web uygulaması (derleme yok)
_headers              Cloudflare Pages güvenlik/önbellek başlıkları
robots.txt            Arama motorlarına açık; sitemap.xml ve sayfa başlıkları/açıklamaları (SEO) tools/build.py ile üretilir
```

## Yerelde açma
`index.html` dosyasını tarayıcıda açmanız yeterli. Ya da: `python3 -m http.server 8000`

## Cloudflare Pages'e bağlama
1. Cloudflare → Workers & Pages → Create → Pages → Connect to Git → `anestezim.com` deposu.
2. Framework preset: **None**, Build command: **boş**, Build output directory: **/**.
3. Site `<proje>.pages.dev` adresinde yayına çıkar; her `main` push'unda güncellenir.

## Alan adı (sonra)
Alan adını aldıktan sonra Pages projesi → Custom domains → `anestezim.com` ve `www.anestezim.com` ekleyin. Alan adı Cloudflare'de ise DNS kayıtları otomatik oluşur.

## Yayın öncesi kontrol listesi
- [x] Yer tutucu metin ve bloklar kaldırıldı; hazır olmayan araçlar listelenmez
- [x] Çerez onayı (KVKK/GDPR), Gizlilik ve Çerez Politikası (`/gizlilik/`) ve İletişim (`/iletisim/`) sayfaları
- [x] `robots.txt` içindeki `Disallow: /` silindi

## Anestezi Asistanı (/asistan)
Uygulamanın tüm dosyaları bu depoda, `asistan/` klasöründedir; geliştirme artık burada yapılır. İlk kopya `eneshopan-ai/AnesteziAsistan-` deposunun `e2268f8` sürümünden değiştirilmeden alındı.
- Ayrıntılı notlar: `asistan/CLAUDE.md`, `asistan/README.md`
- `asistan/js/` veya `asistan/i18n/` değiştiğinde commit'ten önce `asistan/bump-build.sh` çalıştırılır (sürüm etiketi ve otomatik yenileme).
- Her hesaplayıcının kendi sayfası vardır: `hesaplayici/<ad>/` ve `en/hesaplayici/<ad>/`. `asistan/index.html`'den `tools/build.py` üretir (adlar: `CALC_SLUG`); `bump-build.sh`'den **sonra** `python3 tools/build.py` çalıştırın. Eski `/asistan/#c-…` adresleri bu sayfalara yönlenir.
- Arama motorları: hesaplayıcı sayfalarının ilk hali ve altındaki bilgi bölümü `tools/prerender/<dil>.json`'dan gelir. `asistan/js` ya da `asistan/i18n` değişince sırayla: `sh asistan/bump-build.sh && python3 tools/build.py && node tools/prerender.js && python3 tools/build.py`. Başlıklar ve ilgili sayfalar `tools/calc_seo.py`; site haritasındaki `lastmod` tarihleri `tools/lastmod.json` (kendiliğinden yenilenir).
- İsteğe bağlı hesap girişi için yeni alan adları (ör. `anestezim.com`, `*.pages.dev`, `eneshopan-ai.github.io`) Firebase Console → Authentication → Settings → Authorized domains listesine eklenmelidir.

## Anestezi ve Yoğun Bakım sayfaları
`anestezi/` ve `yogun-bakim/` sayfalarındaki hesaplayıcı listeleri Asistan kataloğundan (`asistan/js/data.js`, `asistan/i18n/tr.json`) üretilir ve her araç doğrudan Asistan'daki ekrana bağlanır. Sayfaları elle düzenlemeyin; metin veya düzen değişikliği `tools/build.py` içinde yapılır. Asistan'a araç eklenince ya da şablon değişince: `python3 tools/build.py`

## Çerez onayı ve reklam (AdSense)
- Onay bannerı: `assets/js/consent.js` + `assets/css/consent.css` (tüm sayfalar ve `/asistan`). Kabul et / Reddet / Tercihler; seçim `localStorage` → `anestezim.consent`; altbilgideki **Çerez tercihleri** ile değiştirilebilir. Google Consent Mode v2 varsayılanları `denied`.
- Cloudflare Web Analytics çerezsizdir, onaydan bağımsız çalışır.
- AdSense onaylanınca: `tools/build.py` → `ADSENSE_CLIENT = 'ca-pub-…'` yazıp `python3 tools/build.py` çalıştırın (meta doğrulama etiketi ve `ads.txt` üretilir, gizlilik metni güncellenir) ve aynı kimliği `asistan/index.html` içindeki `consent.js` etiketinin `data-adsense-client` özniteliğine yazın. Reklam komut dosyası yalnızca ziyaretçi onay verince `consent.js` içinden yüklenir; başka yere AdSense kodu eklemeyin.
- AB/AEA, Birleşik Krallık ve İsviçre'den gelen ziyaretçilere kişiselleştirilmiş reklam için Google, IAB TCF ile entegre sertifikalı bir CMP şartı arar (ör. AdSense → Gizlilik ve mesajlaşma → GDPR mesajı). Bu banner KVKK içindir; o bölgeler için AdSense'in kendi mesajı açılmazsa yalnızca kişiselleştirilmemiş/sınırlı reklam gösterilir.
