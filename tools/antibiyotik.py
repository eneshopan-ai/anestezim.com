"""/ybu-antibiyotik/ sayfası. Veri: tools/antibiyotik_veri.py · motor: assets/js/ybu-antibiyotik.js"""
import json
import re
from html import escape as E

from antibiyotik_veri import REF, SINIF, ILAC

SLUG = 'ybu-antibiyotik/'
TARIH = ('22 Aralık 2026', '22 December 2026')


SIKLIK = r'q(\d+(?:–\d+)?)h'
ACIK = [  # sırayla uygulanır: (desen, karşılık)
    ('idame günlük doz q12h’ye bölünür', 'günlük idame dozu ikiye bölünüp 12 saatte bir verilir'),
    (r'\(1–8\. gün → 9\. günden sonra\)', '(1–8. gün; 9. günden itibaren daha seyrek)'),
    (rf'{SIKLIK} → {SIKLIK}', r'q\1h; 9. günden itibaren q\2h'),
    (r'^([\d.]+ m?g) ×1 → ', r'Önce \1 tek doz, sonra '),
    ('Yükleme → idame', 'Yükleme, ardından idame'),
    (rf'{SIKLIK} ×(\d+(?:–\d+)?)', r'q\1h, toplam \2 doz'),
    (r'\(veya 100 mg ×2\)', '(veya 2 kez 100 mg)'),
    (r' ×1\b', ' tek doz'),
    (r'\b1 DS\b', '1 çift kuvvetli (DS, 160/800 mg) tablet'),
    (r'\b1 SS\b', '1 tek kuvvetli (SS, 80/400 mg) tablet'),
    (r'\bMÜ\b', 'milyon Ü'),
    (rf'/gün, {SIKLIK}(?:–{SIKLIK})?', r'/gün; q\1h bölünerek'),
    (r'12 g/24 sa sürekli', '24 saatte 12 g sürekli infüzyon'),
    (rf'(?<=[gÜ\)t]) {SIKLIK}', r', \1 saatte bir'),
    (rf'(?<=mg/kg) {SIKLIK}', r', \1 saatte bir'),
    (SIKLIK, r'\1 saatte bir'),
    (r'\((\d) saatte\)', r'(\1 saatlik infüzyon)'),
    (r'L/sa’te', 'L/saat akımda'),
    (r'L/sa\b', 'L/saat'),
    (r'mg·sa/L', 'mg·saat/L'),
    (r'Düzeye göre \(TDM\) doz', 'İlaç düzeyine göre doz'),
    (r'\(TDM\)', '(ilaç düzeyini izleyin)'),
    (r'sonrası TDM', 'sonrası ilaç düzeyine göre'),
    (r'haftada 3(?! kez)\b', 'haftada 3 kez'),
    (r'\bHD’den', 'hemodiyalizden'),
    (r'\bHD’de', 'hemodiyalizde'),
    (r'\bHD ile', 'hemodiyalizle'),
    (r'\bHD\b', 'hemodiyaliz'),
    (r'\bSSS\b', 'santral sinir sistemi'),
    (r'\bİYE’de', 'idrar yolu enfeksiyonunda'),
    (r'\bİYE\b', 'idrar yolu enfeksiyonu'),
]


def acik(s):
    """Türkçe doz metnindeki kısaltmaları açık yazar: '4.5 g q8h' -> '4.5 g, 8 saatte bir'."""
    for a, b in ACIK:
        s = re.sub(a, b, s)
    return {'h': 'H', 's': 'S', 'i': 'İ'}.get(s[:1], s[:1]) + s[1:] if s.startswith(('hemodiyaliz', 'santral', 'idrar')) else s


def page(L, icon, head, nav, footer):
    en = L('', 'x') == 'x'
    used = []
    # veri metinleri: str ya da (tr, en) demeti
    def pick(p):
        v = p[1 if en else 0] if isinstance(p, tuple) else p
        return v if en else acik(v)
    onda = lambda s: s if en else re.sub(r'(\d)\.(\d{1,2})(?!\d)', r'\1,\2', s)

    def sup(*keys):
        out = []
        for k in keys:
            if k not in used:
                used.append(k)
            out.append(f'<a href="#k{used.index(k) + 1}">{used.index(k) + 1}</a>')
        return '<sup class="cite">' + ','.join(out) + '</sup>'

    def yerel(k):
        """JS'e giden veri: demetler seçilen dile indirgenir"""
        k = dict(k)
        if 'tip' not in k:
            k['rows'] = [[pick(i), [[lo, hi, pick(t)] for lo, hi, t in b]] for i, b in k['rows']]
            k['hd'] = k['hd'] and [[pick(i), pick(t)] for i, t in k['hd']]
        elif k['tip'] == 'genel':
            k['rows'] = [[pick(i), pick(t)] for i, t in k['rows']]
        elif k['tip'] == 'akis':
            k['rows'] = [[pick(i), [pick(t) for t in s]] for i, s in k['rows']]
        elif k['tip'] == 'qd':
            k['rows'] = [[pick(i), y and pick(y), [pick(t) for t in s]] for i, y, s in k['rows']]
        else:
            k['rows'] = [[u, pick(t)] for u, t in k['rows']]
        return k

    def bant_ad(lo, hi, basis):
        u = 'eGFR' if basis == 'egfr' else 'CrCl'
        if lo == 0 and hi is None:
            return L('Böbrek işlevinden bağımsız', 'Any renal function')
        return f'{u} ≥{lo}' if hi is None else f'{u} &lt;{hi}' if lo == 0 else f'{u} {lo}–{hi - 1}'

    def dl(cift):
        return '<dl>' + ''.join(f'<div><dt>{a}</dt><dd>{E(onda(b))}</dd></div>' for a, b in cift) + '</dl>'

    def endik(s):
        return f'<p class="ab-end">{E(pick(s))}</p>' if pick(s) else ''

    def kaynak_adi(k):
        return REF[k][0] or k

    def tablo_crcl(k):
        ic = ''.join(endik(i) + dl((bant_ad(lo, hi, k['basis']), pick(t)) for lo, hi, t in b) for i, b in k['rows'])
        if k['hd']:
            ic += f'<p class="ab-end ab-hd">{L("Aralıklı hemodiyaliz", "Intermittent haemodialysis")}</p>' + ''.join(endik(i) + dl([(L('Hemodiyaliz', 'HD'), pick(t))]) for i, t in k['hd'])
        return f'<div class="ab-src"><p class="ab-src-b">{E(kaynak_adi(k["src"]))} · {L("böbrek işlevine göre", "by renal function")}{sup(k["src"])}</p>{ic}</div>'

    def tablo_crrt(k):
        sa = L('sa', 'h')
        ek = ''
        if k['tip'] == 'genel':
            ek = 'CRRT'
            ic = ''.join(endik(i) + dl([('CRRT', pick(t))]) for i, t in k['rows'])
        elif k['tip'] == 'akis':
            ek = L('CRRT, toplam akım (diyalizat + ultrafiltrat)', 'CRRT, total flow (dialysate + ultrafiltrate)')
            ad = [L('Anürik, CRRT yok', 'Anephric, no CRRT'), f'1 L/{sa}', f'2 L/{sa}', f'3 L/{sa}', f'4+ L/{sa}']
            ic = ''.join(endik(i) + dl((a, pick(t)) for a, t in zip(ad, s)) for i, s in k['rows'])
        elif k['tip'] == 'qd':
            ek = L('CVVHD, diyalizat akımı', 'CVVHD, dialysate flow')
            ad = [L('Anürik, CRRT yok', 'Anephric, no CRRT'), f'1 L/{sa}', f'2 L/{sa}', f'3–4 L/{sa}']
            ic = ''.join(endik(i) + dl(([(L('Yükleme', 'Loading'), pick(y))] if y else []) + [(a, pick(t)) for a, t in zip(ad, s)]) for i, y, s in k['rows'])
        else:
            ek = L('CRRT, efluent akımı', 'CRRT, effluent flow')
            alt = [f'≤2 L/{sa}', f'2,1–3 L/{sa}', f'3,1–4 L/{sa}', f'≥4,1 L/{sa}']
            ic = dl(((a.replace(',', '.') if en else a), pick(t)) for a, (_, t) in zip(alt, k['rows']))
        return f'<div class="ab-src"><p class="ab-src-b">{E(kaynak_adi(k["src"]))} · {ek}{sup(k["src"])}</p>{ic}</div>'

    def kart(d):
        q = ' '.join([d['ad'][0], d['ad'][1], d['ara']])
        ic = '<div class="ab-hasta" hidden></div>'
        tum = ''.join(map(tablo_crcl, d['crcl'])) + ''.join(map(tablo_crrt, d['crrt']))
        if not d['crrt']:
            tum += f'<p class="ab-yok">{L("Okunan kaynaklarda bu ilaç için CRRT dozu bulunamadı.", "No CRRT dose for this drug was found in the sources read.")}</p>'
        ic += f'<details class="ab-tam"><summary>{L("Tüm doz tablosu", "Full dose table")}{icon("chevron-down")}</summary>{tum}</details>'
        for anahtar, etiket in (('yuk', L('Yükleme', 'Loading')), ('not_', L('Not', 'Note'))):
            if d[anahtar]:
                ic += f'<p class="pd-w">{icon("triangle-alert")}<span><b>{etiket}:</b> {E(onda(pick(d[anahtar])))}</span></p>'
        return (f'<details class="pd-i" data-id="{d["id"]}" data-q="{E(q)}"><summary><h3>{E(pick(d["ad"]))}</h3>{icon("chevron-down")}</summary>'
                f'<div class="pd-ic">{ic}</div></details>')

    ikon = dict(pen='pill', sef='pill', kar='shield-check', gly='droplets', ami='activity', flo='zap', tet='layers', dig='flask-conical', tb='stethoscope')
    bolum = toc = ''
    for sid, ad in SINIF:
        ils = [d for d in ILAC if d['sinif'] == sid]
        bolum += f'<section class="pd-g" aria-labelledby="s-{sid}"><h2 id="s-{sid}">{icon(ikon[sid])}{E(pick(ad))}</h2><div class="pd-liste">{"".join(map(kart, ils))}</div></section>'
        toc += f'<a class="sss-chip" href="#s-{sid}">{icon(ikon[sid])}<span>{E(pick(ad))}</span></a>'

    def alan(i, ad, birim, ph, ek=''):
        return f'<div class="pd-f"><label for="ab-{i}">{ad}{f" <i>{birim}</i>" if birim else ""}</label><input id="ab-{i}" type="text" inputmode="decimal" maxlength="7" placeholder="{ph}"{ek}></div>'

    def sec(i, ad, ops):
        return f'<div class="pd-f"><label for="ab-{i}">{ad}</label><select id="ab-{i}">' + ''.join(f'<option value="{v}">{t}</option>' for v, t in ops) + '</select></div>'

    def radyo(n, ad, ops, secili=None):
        return (f'<fieldset class="ab-seg ab-seg-{n}"><legend>{ad}</legend><div>' +
                ''.join(f'<label><input type="radio" name="{n}" value="{v}"{" checked" if v == secili else ""}><span>{t}</span></label>' for v, t in ops) + '</div></fieldset>')

    oto = L('Otomatik', 'Automatic')
    sa = L('mL/saat', 'mL/h')
    form = f"""<form class="card ab-form" id="ab-form" autocomplete="off" aria-labelledby="ab-h">
        <div class="ms-bas"><h2 id="ab-h">{L('GFR ve kreatinin klerensi hesapla', 'Calculate GFR and creatinine clearance')}</h2><button type="reset" class="ms-temizle">{icon('rotate-ccw')}{L('Temizle', 'Clear')}</button></div>
        <div class="ab-alan">
          {radyo('cins', L('Cinsiyet', 'Sex'), [('e', L('Erkek', 'Male')), ('k', L('Kadın', 'Female'))])}
          {alan('yas', L('Yaş', 'Age'), L('yıl', 'y'), '60')}
          {alan('kg', L('Kilo', 'Weight'), 'kg', '75')}
          {alan('boy', L('Boy', 'Height'), 'cm', '172')}
          {alan('scr', L('Serum kreatinin', 'Serum creatinine'), '', L('1,0', '1.0'))}
          {sec('birim', L('Kreatinin birimi', 'Creatinine unit'), [('mgdl', 'mg/dL'), ('umol', 'µmol/L')])}
        </div>
        {radyo('rrt', L('Renal replasman tedavisi', 'Renal replacement therapy'), [('yok', L('Yok', 'None')), ('hd', L('Hemodiyaliz', 'Intermittent HD')), ('crrt', 'CRRT')], 'yok')}
        <fieldset class="ab-crrt" id="ab-crrt" hidden><legend>{L('CRRT ayarları', 'CRRT settings')}</legend>
          <div class="ab-alan">
            {sec('mod', L('Mod', 'Mode'), [('CVVHDF', 'CVVHDF'), ('CVVHD', 'CVVHD'), ('CVVH', 'CVVH')])}
            {alan('qd', L('Diyalizat', 'Dialysate'), sa, '1500')}
            {alan('qr', L('Replasman', 'Replacement'), sa, '500')}
            {alan('uf', L('Net UF', 'Net UF'), sa, '100')}
            {alan('mlkg', L('veya doz', 'or dose'), L('mL/kg/sa', 'mL/kg/h'), '25')}
          </div>
          <p class="muted small">{L('Efluent = diyalizat + replasman + net UF. Akımları bilmiyorsanız yalnız doz (mL/kg/saat) ve kilo girin.', 'Effluent = dialysate + replacement + net UF. If you do not know the flows, enter only the dose (mL/kg/h) and weight.')}</p>
        </fieldset>
        <details class="ab-ek"><summary>{icon('sliders-horizontal')}{L('Gelişmiş: CrCl ağırlığı ve elle CrCl', 'Advanced: CrCl weight and manual CrCl')}{icon('chevron-down')}</summary>
          <div class="ab-alan">
            {sec('agr', L('CrCl için ağırlık', 'Weight for CrCl'), [('oto', oto), ('tbw', L('Gerçek', 'Actual')), ('ibw', L('İdeal', 'Ideal')), ('adj', L('Düzeltilmiş', 'Adjusted'))])}
            {alan('crcl', L('Ölçülen CrCl', 'Measured CrCl'), L('mL/dk', 'mL/min'), '—')}
          </div>
        </details>
        <p class="pd-uy" id="ab-hata" role="status" hidden></p>
        <div id="ab-sonuc" aria-live="polite"></div>
      </form>"""

    t = dict(
        h=dict(yas=L('Yaş 18–120 olmalı.', 'Age must be 18–120.'), kg=L('Kilo 30–300 kg olmalı.', 'Weight must be 30–300 kg.'), boy=L('Boy 120–230 cm olmalı.', 'Height must be 120–230 cm.'),
               scr=L('Kreatinin 0,1–25 mg/dL (9–2200 µmol/L) olmalı.', 'Creatinine must be 0.1–25 mg/dL (9–2200 µmol/L).'), crcl=L('CrCl 0–300 olmalı.', 'CrCl must be 0–300.'),
               qd=L('Diyalizat 0–8000 mL/saat olmalı.', 'Dialysate must be 0–8000 mL/h.'), qr=L('Replasman 0–8000 mL/saat olmalı.', 'Replacement must be 0–8000 mL/h.'),
               uf=L('Net UF 0–1000 mL/saat olmalı.', 'Net UF must be 0–1000 mL/h.'), mlkg=L('Doz 5–80 mL/kg/saat olmalı.', 'Dose must be 5–80 mL/kg/h.')),
        crcl=L('CrCl (Cockcroft-Gault)', 'CrCl (Cockcroft-Gault)'), dk=L('dk', 'min'), sa=L('saat', 'h'), elle=L('elle girilen değer', 'entered by hand'),
        ag=dict(tbw=L('gerçek ağırlık', 'actual weight'), ibw=L('ideal ağırlık', 'ideal weight'), adj=L('düzeltilmiş ağırlık', 'adjusted weight')),
        crclGerek=L('yaş, cinsiyet, kilo, kreatinin girin', 'enter age, sex, weight, creatinine'), ibw=L('İdeal ağırlık', 'Ideal weight'), adj=L('düzeltilmiş', 'adjusted'),
        boyGerek=L('boy ve cinsiyet girin', 'enter height and sex'), efl=L('CRRT efluenti', 'CRRT effluent'), eflGerek=L('akımları veya doz + kilo girin', 'enter flows, or dose + weight'), bki=L('BKİ', 'BMI'),
        u=dict(
            ilk=L('Akut ve ağır enfeksiyonda ilk 24–48 saatte yükleme ve tam doz verin; idame azaltımı bundan sonra yapılır.', 'In acute severe infection give loading and full doses for the first 24–48 h; reduce maintenance after that.'),
            durdu=L('Tablodaki CRRT dozları kesintisiz çalışan devre içindir. Devre durduğunda veya akım değiştiğinde dozu yeniden değerlendirin.', 'CRRT doses assume an uninterrupted circuit. Reassess when the circuit stops or flows change.'),
            crrtCrcl=L('CRRT sırasında serum kreatinininden hesaplanan CrCl doz için kullanılmaz; efluent akımı kullanılır.', 'During CRRT, creatinine-based CrCl is not used for dosing; effluent flow is used.'),
            hd=L('Aralıklı diyalizde doz zamanını diyaliz sonrasına getirin.', 'With intermittent haemodialysis, time doses after the session.'),
            aki=L('Akut böbrek hasarında kreatinin kararlı değilse Cockcroft-Gault ve eGFR güvenilir değildir.', 'In acute kidney injury with unstable creatinine, Cockcroft-Gault and eGFR are unreliable.'),
            arc=L('CrCl ≥130: artmış renal klirens olasıdır; beta-laktam ve vankomisinde düzey izlemi ve uzun infüzyon düşünün.', 'CrCl ≥130: augmented renal clearance is likely; consider level monitoring and prolonged infusion for beta-lactams and vancomycin.'),
            tbw=L('Karşılaştırma: gerçek ağırlıkla CrCl %1 mL/dk.', 'For comparison: CrCl with actual weight is %1 mL/min.')),
        bagimsiz=L('böbrek işlevinden bağımsız', 'any renal function'), sutunEfl=L('toplam akım sütunu', 'total flow column'), sutunQd=L('diyalizat sütunu', 'dialysate column'), hd=L('aralıklı hemodiyaliz', 'intermittent HD'),
        buHasta=L('Bu hasta için', 'For this patient'), crrtYok=L('Bu ilaç için seçilen modda CRRT dozu bulunamadı. Aşağıdaki tam tabloya bakın; enfeksiyon hastalıkları veya klinik eczacıya danışın.', 'No CRRT dose was found for this drug in the selected mode. See the full table; consult infectious diseases or a clinical pharmacist.'),
        bantYok=L('Bu ilaç için böbrek işlevine göre satır yok; tam tabloya bakın.', 'No renal-function row for this drug; see the full table.'), gun=L('gün', 'day'), yukleme=L('Yükleme', 'Loading'),
        b=dict(eflGir=L('CRRT akımlarını girin.', 'Enter the CRRT flows.'), qdGir=L('Diyalizat akımını girin.', 'Enter the dialysate flow.'), hdAyarsiz=L('Kaynakta böbrek işlevine göre ayar yok; diyaliz için ayrı doz belirtilmemiş.', 'The source gives no renal adjustment and no separate dialysis dose.'), hdYok=L('Bu kaynakta hemodiyaliz dozu yok.', 'This source gives no intermittent HD dose.'),
               egfrGir=L('eGFR için yaş, cinsiyet ve kreatinin girin.', 'Enter age, sex and creatinine for eGFR.'), crclGir=L('CrCl için yaş, cinsiyet, kilo ve kreatinin girin.', 'Enter age, sex, weight and creatinine for CrCl.'),
               eflDis=L('Akımınız tablonun aralığı dışında; en yakın sütun gösteriliyor.', 'Your flow is outside the table range; the nearest column is shown.')))

    veri = dict(t=t, ref={k: dict(ad=kaynak_adi(k)) for k in REF}, ilac=[dict(id=d['id'], adj=d['adj'], crcl=[yerel(k) for k in d['crcl']], crrt=[yerel(k) for k in d['crrt']]) for d in ILAC])
    js = json.dumps(veri, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

    yontem = ''.join(f'<li>{x}</li>' for x in [
        L('<b>Cockcroft-Gault:</b> CrCl = (140 − yaş) × ağırlık / (72 × serum kreatinin), kadında × 0,85.', '<b>Cockcroft-Gault:</b> CrCl = (140 − age) × weight / (72 × serum creatinine), × 0.85 in women.') + sup('cg'),
        L('<b>Otomatik ağırlık:</b> gerçek &lt; ideal ise gerçek; gerçek &gt; idealin %120’si ise düzeltilmiş (ideal + 0,4 × fark); arada ideal. İdeal ağırlık Devine formülüyledir. Boy yoksa gerçek ağırlık kullanılır.', '<b>Automatic weight:</b> actual if below ideal; adjusted (ideal + 0.4 × excess) if above 120% of ideal; otherwise ideal (Devine). Actual weight is used if height is missing.') + sup('nmr'),
        L('<b>eGFR:</b> CKD-EPI 2021 (ırk katsayısız), mL/dk/1,73 m². Doz bantları kaynakların çoğunda CrCl ile verildiğinden eGFR yalnız kaynağın eGFR istediği ilaçta kullanılır.', '<b>eGFR:</b> CKD-EPI 2021 (race-free), mL/min/1.73 m². Most sources band doses by CrCl, so eGFR is used only where the source asks for it.') + sup('ckd'),
        L('<b>CRRT:</b> efluent akımı ilacın klirensinin ana belirleyicisidir. Akıma göre tablolarda en yakın sütun seçilir; anürik sütun CRRT alan hastada kullanılmaz.', '<b>CRRT:</b> effluent flow is the main determinant of drug clearance. Flow-based tables use the nearest column; the anephric column is never used on CRRT.') + sup('nw', 'li20'),
        L('<b>mg/kg dozları:</b> girilen kiloyla mg’a çevrilir. Aminoglikozid, daptomisin, plazomisin ve TMP-SMX’te ağırlık idealin %120’sini aşarsa düzeltilmiş ağırlık kullanılır.', '<b>mg/kg doses</b> are converted with the entered weight. For aminoglycosides, daptomycin, plazomicin and TMP-SMX, adjusted weight is used above 120% of ideal.'),
        L('<b>Kaynaklar neden farklı?</b> Kurum kılavuzları farklı hedef maruziyet, infüzyon süresi ve CRRT akımı varsayar. Kaynaklar yan yana gösterilir; CRRT’de doz azaltımının gereğinden düşük maruziyete yol açabileceği bildirilmiştir.', '<b>Why do sources differ?</b> Institutional guides assume different exposure targets, infusion times and CRRT flows. They are shown side by side; dose reduction on CRRT may lead to underexposure.') + sup('gat21', 'li20')])
    kapsam = L(f'{len(ILAC)} sistemik antibakteriyel (antitüberküloz ilaçlar dahil). Dünyadaki tüm antibiyotikler değildir: antifungal ve antiviraller ile güvenilir bir kaynağı okunamayan ilaçlar (ör. sefiksim, streptomisin, ornidazol, kloramfenikol) yoktur. Yalnız erişkin.',
               f'{len(ILAC)} systemic antibacterials (including antituberculous drugs). Not every antibiotic in the world: antifungals, antivirals and drugs without a readable reliable source (e.g. cefixime, streptomycin, ornidazole, chloramphenicol) are absent. Adults only.')

    root = '../'
    title = L('Antibiyotik Renal ve CRRT Dozu', 'Antibiotic Renal and CRRT Dosing')
    lead = L('Kilo, yaş ve kreatinini girin: kreatinin klerensi ve eGFR hesaplansın; antibiyotik dozu böbrek işlevine, hemodiyalize veya CRRT akımına göre gösterilsin.',
             'Enter weight, age and creatinine to get creatinine clearance and eGFR, then see antibiotic doses by renal function, haemodialysis or CRRT flow.')

    refs = ''
    for i, k in enumerate(used):
        _, tx, u, pm = (k,) + REF[k][1:]
        doi = u.startswith('10.')
        refs += (f'<li id="k{i + 1}"><span class="n">{i + 1}</span><span>{E(tx)}<br><a class="verify" href="{E("https://doi.org/" + u if doi else u)}" target="_blank" rel="noopener noreferrer">{E("DOI: " + u) if doi else L("Belgeyi aç", "Open document")}</a>'
                 + (f' · <a class="verify" href="https://pubmed.ncbi.nlm.nih.gov/{pm}/" target="_blank" rel="noopener noreferrer">PMID: {pm}</a>' if pm else '') + '</span></li>')

    body = f"""    <div id="ab" class="last pd ab">
      {form}
      <div class="pd-ara">{icon('search')}<label class="sr-only" for="ab-q">{L('Antibiyotik ara', 'Search antibiotics')}</label><input id="ab-q" type="search" placeholder="{L('Antibiyotik ara: meropenem, Tazocin, vanko…', 'Search: meropenem, Tazocin, vanco…')}"></div>
      <nav class="sss-toc last-toc" aria-label="{L('Antibiyotik grupları', 'Antibiotic groups')}">{toc}</nav>
      <aside class="callout warn"><strong>{L('Vermeden önce doğrulayın.', 'Verify before giving.')}</strong> {L('Karar desteğidir; hekim ve klinik eczacı kararının yerine geçmez. Etken, MİK, enfeksiyon odağı, karaciğer işlevi ve ilaç düzeyi (TDM) dozu değiştirir. Yurt dışı kaynaklar Türkiye’deki KÜB’den farklı olabilir.', 'Decision support only; it does not replace the physician or clinical pharmacist. Pathogen, MIC, site of infection, liver function and drug levels change the dose. Sources may differ from your local product information.')}</aside>
      {bolum}
      <p class="empty-t" id="ab-bos" role="status" hidden>{L('Bu adla antibiyotik bulunamadı.', 'No antibiotic found with that name.')}</p>
      <section class="card prose" aria-labelledby="yontem">
        <h2 id="yontem">{L('Hesap ve kapsam', 'Method and scope')}</h2>
        <ul>{yontem}</ul>
        <p>{kapsam}</p>
        <p>{L('İlgili sayfa:', 'Related page:')} <a href="{root}ybu-crrt/">{L('CRRT: Filtre, Mod ve Reçete', 'CRRT: Filter, Mode and Prescription')}</a></p>
      </section>
      <section class="card prose" aria-labelledby="kaynaklar">
        <h2 id="kaynaklar">{L('Kaynaklar', 'References')}</h2>
        @@KAY@@
        <p class="muted small">{L('Kaynakların metinleri bu tarihte okundu', 'Source texts read on')}: {pick(TARIH)}.</p>
      </section>
    </div>
    <script type="application/json" id="ab-veri">{js}</script>"""
    # kaynak listesi: yöntem maddelerindeki atıflar da numaralandıktan sonra kurulur
    body = body.replace('@@KAY@@', f'<details class="pd-kay" id="ab-kay"><summary>{L(f"{len(used)} kaynağı göster", f"Show {len(used)} references")}{icon("chevron-down")}</summary><ol class="ref-list">{refs}</ol></details>')

    return head(f'{title} — Anestezim', lead, root, SLUG) + nav(root, 'yogun-bakim') + f"""
<main id="icerik">
<header class="page-hero icu">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="../">{L('Ana sayfa', 'Home')}</a>{icon("chevron-right")}<a href="../yogun-bakim/">{L('Yoğun Bakım', 'Intensive Care')}</a>{icon("chevron-right")}<span aria-current="page">{E(title)}</span></nav>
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
""" + footer(root).replace('</body>', '<script src="../assets/js/ybu-antibiyotik.js" defer></script></body>')
