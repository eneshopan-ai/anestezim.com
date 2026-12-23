# anestezim.com — Tasarım sistemi (v2, açık ve renkli tema)

Tüm değerler `assets/css/tokens.css` içindedir; bileşenler yalnızca bu token'ları kullanır.
/asistan sayfası uygulamanın kendi tema değişkenlerini kullanır; `assets/css/asistan-site.css` açık temada bu değişkenleri aşağıdaki değerlere eşitler, koyu tema uygulamanın kendi ayarıyla çalışır.

## Renk
| Token | Değer | Kullanım |
|---|---|---|
| `--bg` / `--bg-tint` / `--surface` | #F8FAFD / #F1F5FB / #FFFFFF | Zemin, ikincil zemin, kart |
| `--line` / `--line-strong` | #E4E9F2 / #CFD7E6 | Ayraç ve kenarlık |
| `--ink` / `--ink-2` / `--ink-3` | #0B1324 / #3F4B63 / #5B6780 | Başlık, gövde, ikincil metin (hepsi zeminde ≥ 4.5:1) |
| `--anes` / `--anes-ink` / `--anes-soft` | #0FA89A / #0B7268 / #DDF7F2 | Anestezi bölümü (metin için yalnızca `-ink`) |
| `--icu` / `--icu-ink` / `--icu-soft` | #7C4DFF / #5B2FD6 / #ECE6FF | Yoğun Bakım bölümü |
| `--sun`, `--sky`, `--rose` (+ `-soft`) | #FF8A3D, #2F8CFF, #F0457A | Dekoratif vurgu, degrade hale |
| `--warn-ink` / `--warn-soft` | #9A4B00 / #FFF4E0 | Uyarı kutuları |
| `--danger` / `--danger-soft` | #D42A4E / #FFE6EC | Tıbbi uyarı |

Kategori renkleri (`tools/build.py` → `COL`) metin/zemin çifti olarak tanımlıdır ve her çift WCAG AA (≥ 4.5:1) sağlar; axe-core ile doğrulandı.

## Tipografi
Başlık: **Plus Jakarta Sans** 600–800; gövde: **Inter** 400–800 (`assets/fonts`, `assets/css/fonts.css`, siteden sunulur; `swap`, sistem yazı tipine düşer).
Ölçek `--t-xs` 13px → `--t-3xl` akışkan 42–76px. Büyük başlıklarda harf aralığı −0.032em.

## Boşluk, köşe, gölge, hareket
4px tabanlı `--s-1…--s-9`; köşe `--r-sm 10`, `--r-md 14`, `--r-lg 20`, `--r-xl 28`, `--r-pill`; gölge `--sh-1…3`; geçiş `--d-fast .16s`, `--d-med .3s`. `prefers-reduced-motion` açıkken animasyonlar kapanır.

## Bileşenler
- **Nav**: yapışkan, buzlu cam; bölüm renk noktaları; arama düğmesi (kısayol ipucu platforma göre: Mac'te ⌘K, Windows/Linux'ta Ctrl K; dokunmatik cihazlarda gizli); ilk öğe Kılavuzlar; 1080px altında açılır menü.
- **Başlık bandı** (`hbar`, 2026-12-19): sitedeki tüm başlıklar (bölümler + Kılavuzlar, Hakkında, İletişim) ana sayfa ve bölüm sayfalarında üst menünün hemen altında eşit boyutlu karolar hâlinde durur: masaüstünde 7 sütun × 2 satır (ikon üstte, ad altta, ortalı), tablette eşit genişlikte ortalanmış satırlar, telefonda 2 sütunlu ızgara. Uzun adlar bantta `HBAR_SHORT` kısa adıyla gösterilir (tam ad aria-label/title). Sol dikey liste kaldırıldı; bu sayfalarda üst menü yalnız logo, tema ve aramadır (çift gösterim yok). Paneli olan çip masaüstünde fareyle başlığın altında, dokunmatikte dokununca bandın altında tam genişlikte açılır. Bölüm sayfasının kategori/alt başlık kısayolları içerik üstünde `.sec-cats` çipleridir. Diğer sayfalarda (araçlar, Kılavuzlar, İletişim, /asistan) üst menü aynen durur.
- **Başlık sırası**: sıra `SECTIONS` sırasıdır; en üstte Anesteziyoloji, hemen altında Yoğun Bakım (ayrı ana başlık). İsteğe bağlı `parent` alanı bir başlığı başka bir başlığın paneline alt başlık olarak taşır (şu an kullanılmıyor).
- **Panel içi klasörler** (2026-12-23): açılır panellerde sayfa bağlantıları bölüm renginde (yeşil/mor), yerinde açılan kategori klasörleri kehribar (`--kl-*`, `assets/css/nav-dd.css`) kutudur; sayı ve ok klasör kutusunda kalır.
- **Kılavuzlar** (`/kilavuzlar/`): PDF'ler `kilavuzlar/pdf/` içine konur ve `tools/build.py` → `KILAVUZLAR` listesine eklenir.
- **Arama paleti** (`palette.css`, `search.js`): `role=dialog`, `listbox` + `aria-activedescendant`, ↑↓/Enter/Esc; boşken "Hızlı erişim" listesi.
- **Hero**: pastel degrade hale (`.mesh`), büyük başlık, arama alanı, hızlı erişim etiketleri, istatistikler, gerçek katalogdan örnek kartlar (`.showcase`).
- **Bölüm kartı** `.area.anes/.icu`, **kategori karosu** `.cat`, **araç kartı** `.tool` (hazır olmayan araçlar hiç listelenmez).
- **Araç dizini** `.directory`: yapışkan kategori menüsü (kaydırma takibi), Türkçe karakter duyarsız filtre, boş durum `.empty`.
- **Buton** `.btn-dark/anes/icu/ghost`, **etiket** `.tag`, **rozet** `.pill`, **uyarı** `.notice`, **alt bilgi** koyu bant.
- **Çerez onayı** `.cc-banner` / `.cc-modal` (`consent.css`): alt bant + tercihler penceresi; Kabul et ve Reddet eşit ağırlıkta; `[data-consent-open]` pencereyi açar.
- **Hukuki/bilgi sayfası** `.legal` (`/gizlilik/`, `/iletisim/`): 820px okuma genişliği, kaydırılabilir tablo `.legal-t`.

## Tasarım incelemesi (v1 → v2)
- design-critique: v1 koyu "monitör" estetiği klinik ama soğuktu; araçlar tek uzun listedeydi, arama yoktu. → Açık, renkli tema; bölüm renkleri; kategori ve arama odaklı bilgi mimarisi.
- ux-copy: CTA'lar belirginleştirildi ("Anestezi araçları"), terimler birleştirildi ("Anestezi" her yerde aynı), sayılar tutarlı (53 benzersiz hesaplayıcı), boş durum metni çözüm önerir.
- accessibility-review: axe-core (WCAG 2.1 AA) ile tüm sayfalarda 0 ihlal; iki kategori rengi koyulaştırıldı; klavye ile arama paleti açılır/kapanır, odak geri döner; "İçeriğe geç" bağlantısı.

## İçerik kuralı
Tıbbi bilgi, kaynakça ve kişisel bilgiler yalnızca hekim tarafından, kaynak belirtilerek girilir. İkonlar: Lucide (ISC lisansı).
