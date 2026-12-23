"""Preoperatif ilaç kesme (/preoperatif-ilac-kesme/, /en/...). tools/build.py çağırır.
Veri ve kurallar: tools/preop_ilac_veri.py · motor: assets/js/preop-ilac.js · test: node tools/test-preop-ilac.js

Kural metni sayfada bir kez ("Kural tablosu") yazılır; ilaç satırı yalnız ad + durum taşır, açılınca motor kuralı satırın altına kopyalar.
marka_json(): TİTCK ürün adları (tools/etkilesim-atlasi/src/data/brands.json) -> ilaç eşlemesi, aramada yüklenir."""
import html
import json
import os
import re
import unicodedata

from preop_ilac_veri import KURAL, REF, TARIH

E = html.escape
URL = 'preoperatif-ilac-kesme/'
DURUM = {'kes': ('Kesilir', 'Stop'), 'devam': ('Devam', 'Continue'), 'karar': ('Karar', 'Decide')}
FLAS = {'kes': ('KESİLECEK', 'STOP'), 'devam': ('İLACINA DEVAM EDEBİLİR', 'CONTINUE'), 'karar': ('HEKİMLE KARAR VERİLİR', 'DECIDE WITH THE TEAM')}
ILACLAR = [(ad, k) for k in KURAL for ad in k['ilac']]  # sıra: marka dosyasındaki ilaç numarası
SAYI = len(ILACLAR)


def sade(s):
    """Arama anahtarı: küçük harf, aksansız. JS'teki sade() ile aynı."""
    s = s.replace('İ', 'i').replace('I', 'ı').lower().replace('ı', 'i')
    return ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c))


# ---- marka eşlemesi
_ES = {  # DDInter / TİTCK yazımı -> listemizdeki İngilizce ad
    'acetaminophen': 'Paracetamol', 'acetylsalicylic acid': 'Aspirin', 'acyclovir': 'Aciclovir', 'cyclosporine': 'Ciclosporin', 'risedronic acid': 'Risedronate',
    'mycophenolate mofetil': 'Mycophenolate', 'mycophenolic acid': 'Mycophenolate', 'tenofovir disoproxil': 'Tenofovir', 'tenofovir alafenamide': 'Tenofovir',
    'potassium chloride': 'Potassium', 'calcium carbonate': 'Calcium', 'cholecalciferol': 'Vitamin D', 'cyanocobalamin': 'Vitamin B12', 'thiamine': 'Thiamine (B1)',
    'lithium carbonate': 'Lithium', 'simethicone': 'Simeticone', 'somatotropin': 'Somatropin', 'erythropoietin': 'Epoetin', 'clavulanic acid': 'Amoxicillin + clavulanic acid',
    'aluminum hydroxide': 'Aluminium hydroxide', 'trimethoprim': 'Trimethoprim + sulfamethoxazole', 'sulfamethoxazole': 'Trimethoprim + sulfamethoxazole',
    'ascorbic acid': 'Vitamin C (>2 g/day)', 'chlorthalidone': 'Chlortalidone', 'lanthanum carbonate': 'Lanthanum', 'meperidine': 'Pethidine', 'picosulfuric acid': 'Sodium picosulfate',
    'medroxyprogesterone acetate': 'Medroxyprogesterone', 'folic acid': 'Folic acid', 'carbidopa': 'Levodopa (with carbidopa/benserazide)', 'benserazid': 'Levodopa (with carbidopa/benserazide)',
    'mometasone furoate': 'Mometasone (inhaled)', 'beclomethasone dipropionate': 'Beclometasone (inhaled)', 'metamizole sodium': 'Metamizole', 'formoterol fumarad': 'Formoterol',
    'interferon beta-1a': 'Interferon beta', 'interferon beta-1b': 'Interferon beta', 'polyethylene glycol (3350 with electrolytes)': 'Macrogol',
    'timolol (ophthalmic)': 'Timolol (eye drops)', 'brimonidine (ophthalmic)': 'Brimonidine (eye drops)', 'betaxolol (ophthalmic)': 'Betaxolol (eye drops)',
}
_TUZ = (r'\b(hidroklorur|hidroklorit|hcl|hci|sodyum|potasyum|sitrat|maleat|fumarat|mesilat|besilat|tartarat|suksinat|asetat|fosfat|sulfat|nitrat|bromur|trometamol|tometamol|valerat|oksalat|okzalat|'
        r'tosilat|dihidrat|monohidrat|trihidrat|hemihidrat|pentahidrat|anhidr|anhidrat|mikronize|pellet\w*|propandiol|hidrojen|dihidroklorur|kalsiyum|arjinin|meglumin|pivoksil|proksetil|aksetil|medoksomil|sileksetil|pivoksetil|laktobiyonat|estolat)\b')


_YUKSEK = ('Vitamin C (>2 g/day)', 'Vitamin A (>25,000 IU/day)', 'Vitamin E (>400 IU/day)', 'Zinc (high dose)')  # yalnız yüksek dozda kural var


_BAS = [(r'(demir|ferrik|ferric|iron)\b', 'Iron (oral)'), (r'(hiyosin.n|butylscopolamine)', 'Hyoscine butylbromide'), (r'ginkgo', 'Ginkgo biloba'), (r'vitamin b1\b', 'Thiamine (B1)'), (r'vitamin b6\b', 'Pyridoxine (B6)'),
        (r'vitamin b12\b', 'Vitamin B12'), (r'vitamin d', 'Vitamin D'), (r'vitamin k', 'Vitamin K'), (r'(tiyokolsikozit|tiyoklosikosid)', 'Thiocolchicoside')]


def _sozluk():
    """ad -> ilaç numaraları. Ayraçsız ad, dozu/kullanımı farklı bütün kartları gösterir (ör. everolimus: nakil ve kanser)."""
    tam, kisa = {}, {}
    for i, ((tr, en, ara), _) in enumerate(ILACLAR):
        for x in (en, tr):
            tam[sade(x)] = {i}
            kisa.setdefault(sade(re.split(r'\s*\(|, ', x)[0]).strip(), set()).add(i)
        for x in ara.split():
            if len(x) > 5:
                kisa.setdefault(sade(x), set()).add(i)
    return {**kisa, **tam}


def marka_eslestir():
    kok = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'etkilesim-atlasi', 'src', 'data')
    br = json.load(open(os.path.join(kok, 'brands.json'), encoding='utf-8'))['brands']
    dd = {d[0]: d[1] for d in json.load(open(os.path.join(kok, 'drugs.json'), encoding='utf-8'))['drugs']}
    ad = _sozluk()
    bul_en = lambda en: ad[sade(en)]
    yuksek = {next(iter(bul_en(x))) for x in _YUKSEK}
    ee = bul_en('Ethinylestradiol (combined contraceptive)')
    tek = {i for i, ((_, en, _a), _k) in enumerate(ILACLAR) if en.endswith('(alone)')} | bul_en('Levonorgestrel (pill, IUS)')
    topik, burun, goz = bul_en('Creams, ointments and gels (topical)'), bul_en('Nasal spray (steroid, antihistamine)'), bul_en('Eye drops (other)')

    def kimlik(n):
        k = sade(n)
        if k in _ES:
            return bul_en(_ES[k])
        if k in ad:
            return ad[k]
        if '(topical)' in k:
            return topik
        if '(nasal)' in k:
            return burun
        if '(ophthalmic)' in k:
            return ad.get(k.replace('(ophthalmic)', '').strip() + ' (eye drops)', goz)
        k = re.sub(r'\s*\(.*?\)', '', k).strip()
        return bul_en(_ES[k]) if k in _ES else ad.get(k)

    def serbest(n):
        k = re.sub(r'\s*\(.*?\)|\d.*$', '', sade(n)).strip()
        for x in (k, re.sub(r'\s+', ' ', re.sub(_TUZ, '', k)).strip()):
            if len(x) > 4 and x in ad:
                return ad[x]
        return next((bul_en(en) for d, en in _BAS if re.match(d, sade(n).strip())), None)

    out, eksik = {}, {}
    for b in br:
        if not b[5] & 1:
            continue
        if re.search(r'\b(KREM|MERHEM|POMAD|JEL|LOSYON|ŞAMPUAN|SAMPUAN)\b', (b[0] + ' ' + b[3]).upper()):
            no = set(topik)  # cilde sürülen ürün: ağızdan alınan etken maddenin kuralı uygulanmaz
        elif re.search(r'\bins(u|ü)l', ' '.join(b[2]).lower()) or re.search(r'HUMALOG|NOVOM[İI]X|HUMUL[İI]N|ACTRAPID|INSULATARD', b[0].upper()):  # insülin: karışım/NPH/regüler adından
            t = (b[0] + ' ' + ' '.join(b[2])).lower()
            no = set(bul_en('Premixed insulin (biphasic aspart, lispro, isophane)') if re.search(r'mix|mıx|protamin|/\s*\d0|humul[iı]n m', t) else
                     bul_en('Insulin isophane (NPH)') if re.search(r'insulatard|isofan|izofan|nph|humul[iı]n n', t) else
                     bul_en('Insulin lispro') if 'humalog' in t else
                     bul_en('Insulin human (regular)') if re.search(r'actrapid|humul[iı]n r', t) else ()) or set().union(*(kimlik(dd[i]) or () for i in b[1]), *(serbest(n) or () for n in b[2]))
        else:
            no = set().union(*(kimlik(dd[i]) or () for i in b[1]), *(serbest(n) or () for n in b[2]))
            if len(b[1]) + len(b[2]) > 1:
                no -= yuksek
            if no & ee:
                no -= tek  # östrojenli hap: progestojenin tek başına kuralı geçmez
            if any(kimlik(dd[i]) is None for i in b[1]) or any(serbest(n) is None and len(n) > 3 for n in b[2]):
                no = no and no | {-1}  # ürünün eşlenemeyen etken maddesi var
            for n in [dd[i] for i in b[1] if kimlik(dd[i]) is None] + [n for n in b[2] if serbest(n) is None]:
                eksik[n] = eksik.get(n, 0) + 1
        isim = re.sub(r'[\s,.%/-]+$', '', re.split(r'\s+(?=[\d%(])|,', b[0].strip())[0]).strip()
        if no and len(isim) > 2:
            out.setdefault(isim, set()).update(no)
    return out, eksik


def marka_json():
    m, _ = marka_eslestir()
    return json.dumps([[k, *sorted(v)] for k, v in sorted(m.items())], ensure_ascii=False, separators=(',', ':'))


def page(L, icon, head, nav, footer):
    en = L('', 'x') == 'x'
    pick = lambda p: p if isinstance(p, str) else p[1 if en else 0]
    used = []

    def no(k):
        if k not in used:
            used.append(k)
        return used.index(k) + 1

    sup = lambda keys: '<sup class="cite">' + ','.join(f'<a href="#k{no(k)}">{no(k)}</a>' for k in keys) + '</sup>'
    cite = lambda s: re.sub(r'\{(\w+)\}', lambda m: sup([m.group(1)]), E(s, quote=False))

    def kural(k):
        d = k['durum']
        gun = [[pick(a), n] for a, n in k['gun']]
        return (f'<article class="pi-r" id="r-{k["id"]}"><h3>{E(pick(k["sinif"]))}</h3><div class="pi-k">'
                f'<div class="pi-f {d}"><strong>{pick(FLAS[d])}</strong><span>{E(pick(k["flas"]))}</span></div>'
                + (f'<p class="pi-t" data-gun="{E(json.dumps(gun, ensure_ascii=False))}" hidden></p>' if gun else '')
                + (f'<p class="pi-ist"><b>{L("Dikkat:", "Note:")}</b> {cite(pick(k["ist"]))}</p>' if k['ist'] else '')
                + f'<p>{cite(pick(k["ac"]))}{sup(k["refs"])}</p></div></article>')

    # Türkçe alfabe sırası (EN'de Latin sırası); ç, ş, ö... kendi temel harfinin altında toplanır
    sira = sorted(range(SAYI), key=lambda i: re.sub(r'^[^a-z0-9]+', '', sade(pick(ILACLAR[i][0][:2]))))
    harfler = {}
    for i in sira:
        (tr, eng, ara), k = ILACLAR[i]
        ad, oteki = (eng, tr) if en else (tr, eng)
        h = re.sub(r'^[^a-z0-9]+', '', sade(ad))[0].upper()
        h = '0–9' if h.isdigit() else h
        ek = f' data-q="{E(ara)}"' if ara else ''
        harfler.setdefault(h, []).append(
            f'<details class="pi-i {k["durum"]}" data-n="{i}" data-k="{k["id"]}"{ek}><summary><h3>{E(ad)}</h3>' + (f'<i>{E(oteki)}</i>' if oteki != ad else '')
            + f'<b>{pick(DURUM[k["durum"]])}</b></summary></details>')
    liste = ''.join(f'<section class="pi-g" aria-labelledby="h-{h[0]}"><h2 id="h-{h[0]}">{h}</h2><div class="pi-l">{"".join(v)}</div></section>' for h, v in harfler.items())
    harf = ''.join(f'<a href="#h-{h[0]}">{h}</a>' for h in harfler)
    kurallar = ''.join(kural(k) for k in KURAL)
    say = {d: sum(k['durum'] == d for _, k in ILACLAR) for d in DURUM}
    marka_ref = sup(['titck'])

    refs = ''
    for i, k in enumerate(used):
        t, u, pm = REF[k]
        doi = u.startswith('10.')
        refs += (f'<li id="k{i + 1}"><span class="n">{i + 1}</span><span>{E(t)}<br><a class="verify" href="{E("https://doi.org/" + u if doi else u)}" target="_blank" rel="noopener noreferrer">{E("DOI: " + u) if doi else L("Belgeyi aç", "Open document")}</a>'
                 + (f' · <a class="verify" href="https://pubmed.ncbi.nlm.nih.gov/{pm}/" target="_blank" rel="noopener noreferrer">PMID: {pm}</a>' if pm else '') + '</span></li>')

    root = '../'
    title = L('Preoperatif İlaç Kesme', 'Stopping Medicines Before Surgery')
    lead = L('İlacı bulun ve dokunun: ameliyattan önce kesilecek mi, kaç gün ya da saat önce kesilecek, yoksa devam mı edilecek, hemen altında görün.',
             'Find the drug and tap it: see at once whether to stop it before surgery, how many days or hours before, or whether to continue.')
    say_metni = f'{SAYI:,}'.replace(',', ',' if en else '.')
    body = f"""    <div id="pi" class="last pi">
      <div class="pi-ust">
        <div class="pd-ara">{icon('search')}<label class="sr-only" for="pi-q">{L('İlaç ara', 'Search drugs')}</label><input id="pi-q" type="search" placeholder="{L('Etken madde veya piyasa adı ara: Coraspin, Glifor…', 'Search a drug or Turkish brand name')}" autocomplete="off" spellcheck="false"></div>
        <div class="pi-tar"><label for="pi-tarih">{L('Ameliyat tarihi', 'Surgery date')} <i>({L('isteğe bağlı', 'optional')})</i></label><input id="pi-tarih" type="date"></div>
        <div class="pi-sec" role="group" aria-label="{L('Listeyi süz', 'Filter the list')}">
          <button type="button" data-d="" aria-pressed="true">{L('Tümü', 'All')} <span>{say_metni}</span></button>
          <button type="button" data-d="kes" aria-pressed="false">{L('Kesilir', 'Stop')} <span>{say['kes']}</span></button>
          <button type="button" data-d="devam" aria-pressed="false">{L('Devam', 'Continue')} <span>{say['devam']}</span></button>
          <button type="button" data-d="karar" aria-pressed="false">{L('Hekimle karar', 'Decide')} <span>{say['karar']}</span></button>
        </div>
      </div>
      <aside class="callout warn"><strong>{L('Hastalar: ilacınızı kendi başınıza kesmeyin.', 'Patients: do not stop a medicine on your own.')}</strong> {L('Bu sayfa sağlık çalışanları için karar desteğidir. Son karar, hastayı ve ameliyatı bilen cerrah, anestezist ve ilacı yazan hekimindir.', 'This page is decision support for clinicians. The final decision rests with the surgeon, anaesthetist and prescriber who know the patient and the operation.')}</aside>
      <noscript><p class="callout warn">{L('İlaca dokununca açılan bilgi için JavaScript gerekir. Tüm kurallar sayfanın altındaki kural tablosundadır.', 'JavaScript is needed to expand a drug. All rules are in the rule table below.')}</p></noscript>
      <p class="sr-only" id="pi-say" role="status"></p>
      <div class="pi-m" id="pi-marka" hidden></div>
      <nav class="pi-h" aria-label="{L('Harfe git', 'Jump to letter')}">{harf}</nav>
      <div id="pi-liste">{liste}</div>
      <p class="empty-t" id="pi-bos" hidden>{L('Bu adla ilaç bulunamadı. Kutudaki etken madde adını yazmayı deneyin. Listede olmayan ilaç için anesteziste sorun.', 'No drug found with that name. Try the active ingredient. For a drug that is not listed ask the anaesthetist.')}</p>
      <section class="card prose" aria-labelledby="yontem">
        <h2 id="yontem">{L('Nasıl okunur?', 'How to read it')}</h2>
        <ul>
          <li>{L('Süre, elektif ameliyat içindir. Acil ameliyatta ilaç kesilmesi beklenmez; anestezi plana göre ayarlanır.', 'Intervals are for elective surgery. Emergency surgery does not wait for them; the anaesthetic is adapted.')}</li>
          <li>{L('Yeşil “ameliyat sabahı alınır” demektir: ilaç bir yudum suyla yutulur, aç kalma kuralı bozulmaz.', 'Green means the morning dose is taken with a sip of water, which does not break the fast.')}</li>
          <li>{L('Bir ilaç için özel öneri okunmadıysa kart bunu açıkça yazar ve genel ilkeyi uygular.', 'If no specific advice was read for a drug, the card says so and applies the general principle.')}</li>
          <li>{L('Birden çok etken madde içeren ilaçta her madde ayrı ayrı kontrol edilir; en uzun süre geçerlidir.', 'For combination products check each ingredient; the longest interval applies.')}</li>
          <li>{L('Ameliyat tarihi girilince, süresi gün olarak belli ilaçlarda takvim günü de yazılır.', 'Enter the surgery date to see the calendar day for drugs with an interval in days.')}</li>
          <li>{L('Piyasa adları TİTCK ürün listesinden eşlenmiştir; kutudaki etken maddeyle doğrulayın.', 'Brand names are matched from the Turkish licensed product list; verify against the pack.')}{marka_ref}</li>
          <li>{L('Yalnız hastanede verilen ilaçlar (anestezikler, kontrast maddeler, aşılar, serumlar) listede yoktur.', 'Hospital-only drugs (anaesthetics, contrast media, vaccines, infusions) are not listed.')}</li>
        </ul>
        <p>{L('Spinal, epidural veya sinir bloğu için:', 'For spinal, epidural or nerve blocks:')} <a href="{root}blok-zamanlama/">{L('Blok Zamanlama aracı', 'Block timing tool')}</a></p>
      </section>
      <section class="card prose" aria-labelledby="kurallar">
        <h2 id="kurallar">{L('Kural tablosu', 'Rule table')}</h2>
        <details class="pd-kay"><summary>{L(f'{len(KURAL)} kuralı göster', f'Show {len(KURAL)} rules')}{icon('chevron-down')}</summary><div class="pi-rl">{kurallar}</div></details>
      </section>
      <section class="card prose" aria-labelledby="kaynaklar">
        <h2 id="kaynaklar">{L('Kaynaklar', 'References')}</h2>
        <details class="pd-kay" id="pd-kay"><summary>{L(f'{len(used)} kaynağı göster', f'Show {len(used)} references')}{icon('chevron-down')}</summary><ol class="ref-list">{refs}</ol></details>
        <p class="muted small">{L('CHEST 2022 önerileri AFP özetinden, ACR/AAHKS 2022 AAHKS uygulama tablosundan, AHA 2024 resmi slayt setinden, SPAQI bitkisel ürün önerileri OpenAnesthesia özetinden okunmuştur.', 'CHEST 2022 was read through the AFP summary, ACR/AAHKS 2022 through the AAHKS sheet, AHA 2024 through the official slide set and the SPAQI herbal advice through OpenAnesthesia.')} {L('FDA ve Birleşik Krallık belgeleri Türkiye’deki KÜB’den farklı olabilir.', 'FDA and UK documents may differ from the Turkish SmPC.')} {L('Son güncelleme', 'Last updated')}: {pick(TARIH)}.</p>
      </section>
    </div>"""
    return head(f'{title} — Anestezim', lead, root, URL) + nav(root, 'anestezi') + f"""
<main id="icerik">
<header class="page-hero anes pd-hero">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="../">{L('Ana sayfa', 'Home')}</a>{icon("chevron-right")}<a href="../anestezi/">{L('Anesteziyoloji', 'Anaesthesiology')}</a>{icon("chevron-right")}<span aria-current="page">{E(title)}</span></nav>
    <h1>{E(title)}</h1>
    <p class="lead">{E(lead)}</p>
  </div>
</header>
<section style="--c:var(--anes-ink)">
  <div class="container tool-page wide">
{body}
  </div>
</section>
</main>
""" + footer(root).replace('</body>', '<script src="../assets/js/preop-ilac.js" defer></script></body>')
