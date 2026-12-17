# anestezim.com

Anestezi ve yoğun bakım temalı statik site (saf HTML + CSS + az miktarda JS, derleme adımı yok).

## Yapı
```
index.html            Ana sayfa
404.html              Bulunamadı sayfası
assets/css/tokens.css Tasarım token'ları (DESIGN.md)
assets/css/site.css   Bileşen stilleri
assets/js/site.js     Mobil menü, kaydırma animasyonu
assets/img/logo.svg   Logo
asistan/              Anestezi Asistanı (git submodule → eneshopan-ai/AnesteziAsistan-)
_headers              Cloudflare Pages güvenlik/önbellek başlıkları
robots.txt            Taslakta arama motorlarına kapalı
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
- [ ] Tüm `[YER TUTUCU]` alanları gerçek içerikle dolduruldu (`grep -n 'class="ph"' *.html`)
- [ ] Taslak şeridi (`.draft-banner`) kaldırıldı
- [ ] `robots.txt` içindeki `Disallow: /` silindi

## Anestezi Asistanı (/asistan)
Uygulama kendi deposunda geliştirilir ve buraya `asistan/` alt modülü olarak bağlanır; kod kopyalanmaz.
- Klonlarken: `git clone --recurse-submodules ...`
- Asistan deposunda yapılan değişiklikleri siteye almak için: `git submodule update --remote asistan && git commit -am "Asistanı güncelle" && git push`
- İsteğe bağlı hesap girişi için yeni alan adları (ör. `anestezim.com`, `*.pages.dev`) Firebase Console → Authentication → Settings → Authorized domains listesine eklenmelidir.
