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
