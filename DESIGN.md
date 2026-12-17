# anestezim.com — Tasarım sistemi

Tüm değerler `assets/css/tokens.css` içindedir; bileşenler yalnızca bu token'ları kullanır.

## Renk
| Token | Açık | Koyu | Kullanım |
|---|---|---|---|
| `--c-brand` | #0E7C86 | #2CC2CC | Bağlantı, ana buton, vurgu |
| `--c-navy` | #0B2533 | #04161D | Monitör paneli |
| `--c-ink / -2 / -3` | #0B1B22 / #3C5560 / #6F858E | #E8F1F3 / #A6BCC3 / #6E8790 | Başlık, gövde, ikincil metin |
| `--c-ecg / --c-spo2 / --c-etco2` | #22C55E / #22D3EE / #FACC15 | aynı | Yalnızca dekoratif dalga formları |
| `--c-warn` / `--c-warn-soft` | #B45309 / #FEF3C7 | #FBBF24 / #3A2A06 | Yer tutucu işaretleri |
| `--c-danger` | #B91C1C | aynı | Tıbbi uyarı kutusu |

Monitör renkleri, klinikte alışılan EKG-yeşil / SpO₂-camgöbeği / EtCO₂-sarı düzenine görsel bir gönderme olarak seçildi; sitede gerçek veri gösterilmez.

## Tipografi
Sistem yazı tipleri (ek yükleme yok). Ölçek: `--t-xs` 13px → `--t-3xl` akışkan 40–72px.

## Boşluk, köşe, hareket
4px tabanlı `--s-1…--s-9`; köşe `--r-sm 10`, `--r-md 16`, `--r-lg 24`, `--r-pill`; geçişler `--d-fast .18s`, `--d-med .32s`. `prefers-reduced-motion` açıkken tüm animasyonlar kapanır.

## Bileşenler
- **Nav**: yapışkan, buzlu cam; 860px altında açılır menü (`aria-expanded`).
- **Buton**: `.btn-primary`, `.btn-ghost`.
- **Rozet**: `.badge` (isteğe bağlı nabız noktası).
- **Kart**: `.card` (bağlantı ise `a.card`, üzerine gelince yükselir), ikon kutusu `.ico`.
- **Uyarı**: `.notice` — tıbbi sorumluluk reddi için.
- **Yer tutucu**: `.ph` — yayından önce gerçek içerikle değiştirilmesi gereken her metin. Yayın öncesi kontrol: `grep -n 'class="ph"' *.html` boş dönmeli; sonra `.draft-banner` satırını silin.

## İçerik kuralı
Tıbbi bilgi, kaynakça ve kişisel bilgiler yalnızca hekim tarafından, kaynak belirtilerek girilir.
