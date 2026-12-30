"""Erişkin yoğun bakımda fosfat replasmanı (/ybu-fosfat-replasmani/, /en/...). tools/build.py çağırır.

İçerik Prof. Dr. Hülya Ulusoy'un (KTÜ Anestezi Yoğun Bakım) çizelgesidir; doz, eşik ya da süre değiştirilecekse önce belge değişmelidir.
Hız ve derişim BANT'taki hacimden hesaplanır. Sınama: node tools/test-fosfat.js
"""
from html import escape as E

TARIH = ('30 Aralık 2026', '30 December 2026')
SURE = 12  # saat
PERIFERIK, SANTRAL = 0.1, 0.2  # mmol/mL üst sınırları

# id, renk, ad, mg/dL aralığı, mmol/L aralığı, üst sınır (mg/dL, mmol/L), üst sınır dahil mi, yaklaşım, doz mmol, (periferik, santral son hacim), kontrol
IV_K = ('Başlangıç, 4–6. saat, bitişten 2–4 saat sonra', 'Baseline, at 4–6 h, and 2–4 h after the end')
BANT = [
 ('ciddi', '#D42A4E', ('Ciddi düşük', 'Severely low'), '<1,0', '<0,32', (1.0, 0.32), 0, ('Acil hekim değerlendirmesi', 'Urgent physician review'), 20, (500, 100), IV_K),
 ('orta', '#E8730C', ('Orta düşük', 'Moderately low'), '1,0–<2,0', '0,32–<0,65', (2.0, 0.65), 0, ('IV yalnızca endikasyon varsa', 'IV only if indicated'), 15, (250, 100), IV_K),
 ('hafif', '#D9A400', ('Hafif düşük', 'Mildly low'), '2,0–<2,5', '0,65–<0,81', (2.5, 0.81), 0, ('Enteral öncelikli. IV yalnız seçilmiş olguda', 'Enteral first. IV only in selected cases'), 10, (100, 100),
  ('IV verildiyse: başlangıç, 4–6. saat, bitişten 2–4 saat sonra. Verilmediyse 12–24 saat', 'If IV given: baseline, at 4–6 h, and 2–4 h after the end. Otherwise 12–24 h')),
 ('normal', '#0B9A6B', ('Normal', 'Normal'), '2,5–4,5', '0,81–1,45', (4.5, 1.45), 1, ('Ek IV replasman yok. Nütrisyon gereksinimini karşıla', 'No extra IV replacement. Meet nutritional requirements'), 0, None,
  ('24 saat; refeeding riski varsa daha sık', '24 h; more often if at risk of refeeding')),
 ('hafifyuksek', '#3B6FE0', ('Hafif yüksek*', 'Mildly high*'), '>4,5–5,5', '>1,45–1,78', (5.5, 1.78), 1, ('Fosfat desteğini durdur, neden ve renal fonksiyonu değerlendir', 'Stop phosphate supplements; assess the cause and renal function'), 0, None,
  ('6–12 saat, klinik duruma göre', '6–12 h, according to clinical status')),
 ('yuksek', '#A21CAF', ('Yüksek*', 'High*'), '>5,5', '>1,78', None, 0, ('Fosfat verme. AKI, hücre yıkımı ve hipokalsemi açısından değerlendir', 'Do not give phosphate. Assess for AKI, cell breakdown and hypocalcaemia'), 0, None,
  ('4–6 saat veya instabilitede daha sık', '4–6 h, or more often if unstable')),
]

# Belgenin kendi kaynakçası: (künye tr, künye en, adres)
REF = [
 ('GLOSFATE kısa ürün bilgisi (KÜB), 22.07.2026 (üçüncü taraf kopyası).', 'GLOSFATE Turkish summary of product characteristics (KÜB), 22 July 2026 (third-party copy).', ''),
 ('MHRA. Sodium glycerophosphate concentrate, IV adult monograph (ek 103553).', 'MHRA. Sodium glycerophosphate concentrate, IV adult monograph (attachment 103553).', 'https://www.cas.mhra.gov.uk/ViewandAcknowledgment/ViewAttachment.aspx?Attachment_id=103553'),
 ('NHS Greater Glasgow and Clyde. Management of Hypophosphataemia. 2023.', 'NHS Greater Glasgow and Clyde. Management of Hypophosphataemia. 2023.', 'https://handbook.ggcmedicines.org.uk/guidelines/electrolyte-disturbances/management-of-hypophosphataemia/'),
 ('Doncaster and Bassetlaw Teaching Hospitals (DBTH). Phosphate prescribing guidance.', 'Doncaster and Bassetlaw Teaching Hospitals (DBTH). Phosphate prescribing guidance.', 'https://www.dbth.nhs.uk/wp-content/uploads/2021/05/Phosphate.pdf'),
]


def page(L, icon, head, nav, footer):
    en = L('', 'x') == 'x'
    root = '../'
    p = lambda x: x[1] if en else x[0]
    s = lambda x: x.replace(',', '.') if en else x
    n = lambda v, b: s(f'{v:.{b}f}'.replace('.', ','))
    sa = L('sa', 'h')

    def iv(doz, hacim, sinir):
        if doz / hacim > sinir + 1e-9:
            raise SystemExit(f'fosfat: derişim sınırı aşıldı: {doz} mmol / {hacim} mL')
        return f'<b>{hacim - doz} + {doz} = {hacim} mL</b><small>{n(hacim / SURE, 1)} mL/{sa}</small>'

    bas = (L('Serum fosforu', 'Serum phosphorus'), L('Yaklaşım / ilk doz', 'Approach / first dose'), L('Periferik IV', 'Peripheral IV'), L('Santral IV', 'Central IV'), L('Süre / fosfat hızı', 'Duration / phosphate rate'), L('Laboratuvar kontrolü', 'Laboratory checks'))
    alt = ('mg/dL (mmol/L)', '', L('%5 dekstroz + ilaç', '5% dextrose + drug'), L('%5 dekstroz + ilaç', '5% dextrose + drug'), '', '')
    satir = ''
    for i, renk, ad, mg, mm, ust, dahil, yak, doz, hac, kon in BANT:
        d = f' data-mg="{ust[0]}" data-mm="{ust[1]}" data-dahil="{dahil}"' if ust else ''
        h = [(f'<b>{doz} mmol ({doz} mL)</b>' if doz else '') + f'<span>{p(yak)}</span>']
        h += [iv(doz, hac[0], PERIFERIK), iv(doz, hac[1], SANTRAL), f'<b>{SURE} {L("saat", "hours")}</b><small>{n(doz / SURE, 2)} mmol/{sa}</small>'] if doz else [''] * 3
        h.append(f'<span>{p(kon)}</span>')
        hucre = ''.join(f'<td role="cell"{"" if x else " class=\"fs-yok\""}><i aria-hidden="true">{bas[k + 1]}{f" <em>{alt[k + 1]}</em>" if alt[k + 1] else ""}</i><div>{x or "—"}</div></td>' for k, x in enumerate(h))
        satir += (f'<tr role="row" id="fs-{i}" style="--b:{renk}"{d}><th role="rowheader" scope="row"><b>{p(ad)}</b><span>{E(s(mg))} mg/dL</span><small>{E(s(mm))} mmol/L</small></th>{hucre}</tr>')
    tablo = ('<table class="fs-t" role="table" aria-labelledby="fs-th"><thead role="rowgroup"><tr role="row">' + ''.join(f'<th role="columnheader" scope="col">{b}{f"<small>{a}</small>" if a else ""}</th>' for b, a in zip(bas, alt))
             + f'</tr></thead><tbody role="rowgroup">{satir}</tbody></table>')

    def kart(ic, sinif, ad, *xs):
        return f'<section class="fs-k {sinif}"><h3>{icon(ic)}{ad}</h3><ul>{"".join(f"<li>{x}</li>" for x in xs)}</ul></section>'

    guvenlik = ''.join((
        kart('activity', '', L('Her IV doz öncesi ve kontrolünde', 'Before every IV dose and at each check'),
             L('Fosfor, iyonize Ca, K, Mg, Na, kreatinin', 'Phosphorus, ionised Ca, K, Mg, Na, creatinine'),
             L('Saatlik diürez, EKG ve kan basıncı izlemi', 'Hourly urine output, ECG and blood pressure monitoring'),
             L('İkinci doz otomatik verilmez', 'A second dose is never automatic')),
        kart('triangle-alert', 'dur', L('İnfüzyonu durdur', 'Stop the infusion'),
             L('Hipokalsemi', 'Hypocalcaemia'), L('Aritmi', 'Arrhythmia'), L('Hipotansiyon', 'Hypotension'), L('Oligüri', 'Oliguria'), L('Hiperfosfatemi', 'Hyperphosphataemia')),
        kart('shield-alert', 'dur', L('KÜB kontrendikasyonları', 'Labelled contraindications'),
             L('Şok', 'Shock'), L('Ağır böbrek yetmezliği', 'Severe renal failure'), L('Hipernatremi', 'Hypernatraemia'), L('Hiperfosfatemi', 'Hyperphosphataemia'), L('Dehidratasyon', 'Dehydration')),
        kart('syringe', '', L('Hazırlama ve uygulama', 'Preparation and administration'),
             L('Bolus yok; KÜB’e göre en az 8 saat', 'No bolus; at least 8 hours per the product label'),
             L('Periferik ≤0,1 mmol/mL; santral örnek ≤0,2 mmol/mL', 'Peripheral ≤0.1 mmol/mL; central example ≤0.2 mmol/mL'),
             L('Tablodaki hacimler son toplam hacimdir', 'Volumes in the table are final total volumes'),
             L('Geçimlilik doğrulanmadan kalsiyumla aynı lümenden verme', 'Do not give through the same lumen as calcium unless compatibility is confirmed')),
    ))
    refs = ''.join(f'<li><span class="n">{i + 1}</span><span>{E(b if en else a)}' + (f'<br><a class="verify" href="{E(u)}" target="_blank" rel="noopener noreferrer">{L("Belgeyi aç", "Open document")}</a>' if u else '') + '</span></li>' for i, (a, b, u) in enumerate(REF))

    title = L('Fosfat Replasmanı', 'Phosphate Replacement')
    lead = L('Erişkin yoğun bakımda serum fosforuna göre GLOSFATE dozu, periferik ve santral hazırlama, infüzyon hızı ve kontrol zamanı.',
             'GLOSFATE dose, peripheral and central preparation, infusion rate and check times by serum phosphorus in adult intensive care.')
    metin = E(L('Geçerli bir değer girin; birimi kontrol edin.', 'Enter a valid value; check the unit.'))
    body = f"""    <div id="fs" class="last pd fs" data-hata="{metin}">
      <aside class="callout warn"><strong>{L('60–80 kg, stabil erişkin, normal renal fonksiyon içindir.', 'For stable adults of 60–80 kg with normal renal function.')}</strong> {L('Akut IV replasman ruhsat dışı kullanımdır. SRRT bu çizelgenin dışındadır.', 'Acute IV replacement is off-label. CRRT is outside the scope of this chart.')}</aside>
      <dl class="fs-u"><div><dt>GLOSFATE 216 mg/mL</dt><dd>20 mL</dd></div><div><dt>{L('Fosfat', 'Phosphate')}</dt><dd>20 mmol</dd></div><div><dt>{L('Sodyum', 'Sodium')}</dt><dd>40 mEq</dd></div><div><dt>{L('Serum fosforu 1 mg/dL', 'Serum phosphorus 1 mg/dL')}</dt><dd>{s('0,323')} mmol/L</dd></div></dl>
      <form class="fs-g" id="fs-form" autocomplete="off" aria-label="{L('Serum fosforu girişi', 'Serum phosphorus entry')}">
        <div class="pd-f"><label for="fs-p">{L('Serum fosforu', 'Serum phosphorus')}</label><input id="fs-p" type="text" inputmode="decimal" maxlength="5" placeholder="{L('ör. 1,5', 'e.g. 1.5')}" aria-describedby="fs-c"></div>
        <div class="pd-f"><label for="fs-b">{L('Birim', 'Unit')}</label><select id="fs-b"><option value="mg">mg/dL</option><option value="mm">mmol/L</option></select></div>
        <p id="fs-c" role="status"></p>
      </form>
      <div class="fs-s" id="fs-s" aria-live="polite" hidden></div>
      <section aria-labelledby="fs-th"><h2 id="fs-th">{L('Replasman çizelgesi', 'Replacement chart')}</h2>{tablo}
        <p class="fs-n">{L('*Yüksek değer ayrımı ve kontrol aralıkları yerel taslak eşiklerdir; laboratuvar referansı esas alınır.', '*The high-value cut-offs and check intervals are local draft thresholds; use your laboratory’s reference range.')}</p></section>
      <section aria-labelledby="fs-gh"><h2 id="fs-gh">{L('Güvenlik ve izlem', 'Safety and monitoring')}</h2><div class="fs-kl">{guvenlik}</div></section>
      <aside class="callout warn"><strong>{L('Küçük hacimli %5 dekstroz dilüsyonlarını eczaneyle doğrulayın.', 'Confirm the small-volume 5% dextrose dilutions with pharmacy.')}</strong> {L('GLOSFATE için bu dilüsyonlar üretici ya da eczane tarafından yazılı doğrulanmalıdır. Dozlar ve sık izlem konservatif uyarlamadır, valide GLOSFATE algoritması değildir.', 'For GLOSFATE these dilutions must be confirmed in writing by the manufacturer or pharmacy. The doses and frequent monitoring are a conservative adaptation, not a validated GLOSFATE algorithm.')}</aside>
      <section class="card prose" aria-labelledby="kaynaklar">
        <h2 id="kaynaklar">{L('Hazırlayan ve kaynaklar', 'Author and references')}</h2>
        <p>{L('Çizelge: <b>Prof. Dr. Hülya Ulusoy</b>, KTÜ Anestezi Yoğun Bakım.', 'Chart: <b>Prof. Dr. Hülya Ulusoy</b>, Karadeniz Technical University (KTÜ), Anaesthesia Intensive Care.')}</p>
        <ol class="ref-list">{refs}</ol>
        <p class="muted small">{L('Son güncelleme', 'Last updated')}: {p(TARIH)}. {L('Girilen değer kaydedilmez ve gönderilmez.', 'The value entered is not stored or sent.')}</p>
      </section>
    </div>"""
    return head(f'{title} — Anestezim', lead, root, 'ybu-fosfat-replasmani/') + nav(root, 'yogun-bakim') + f"""
<main id="icerik">
<header class="page-hero icu pd-hero">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="../">{L('Ana sayfa', 'Home')}</a>{icon("chevron-right")}<a href="../yogun-bakim/">{L('Yoğun Bakım', 'Intensive Care')}</a>{icon("chevron-right")}<a href="../yogun-bakim/#sivi-elektrolit">{L('Sıvı ve elektrolit', 'Fluids and electrolytes')}</a>{icon("chevron-right")}<span aria-current="page">{E(title)}</span></nav>
    <h1>{E(title)}</h1>
    <p class="lead">{E(lead)}</p>
  </div>
</header>
<section style="--c:var(--icu-ink)">
  <div class="container tool-page wide">
{body}
  </div>
</section>
</main>
""" + footer(root).replace('</body>', '<script src="../assets/js/ybu-fosfat.js" defer></script></body>')
