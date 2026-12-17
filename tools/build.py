#!/usr/bin/env python3
"""anestezim.com sayfa üreticisi.

Üretilen dosyalar: index.html, anestezi/index.html, yogun-bakim/index.html, 404.html,
assets/data/araclar.json. Araç adları, alt başlıklar, kategoriler ve ikonlar
asistan/js/data.js, asistan/i18n/tr.json ve asistan/js/icons.js dosyalarından okunur;
burada tıbbi içerik yazılmaz. Asistan kataloğu değişince: python3 tools/build.py
"""
import json, re, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = (ROOT / 'asistan/js/data.js').read_text(encoding='utf-8')
UI = json.loads((ROOT / 'asistan/i18n/tr.json').read_text(encoding='utf-8'))['ui']
_ic = (ROOT / 'asistan/js/icons.js').read_text(encoding='utf-8')
ICONS = json.loads(_ic[_ic.index('{'):_ic.rindex('}') + 1])
E = html.escape

def icon(name, cls='ic'):
    body = ICONS.get(name) or ICONS['circle-dot']
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>'

def catalog(name):
    block = re.search(r'AA\.%s = \[(.*?)\n  \];' % name, DATA, re.S).group(1)
    return [dict(id=i, icon=ic, cat=cat, calc=calc or None)
            for i, ic, cat, calc in re.findall(r"entry\('(\w+)', '([^']*)', '[^']*', '(\w+)', (?:'(\w+)'|null)\)", block)]

def order(name):
    return re.findall(r"'(\w+)'", re.search(r'AA\.%s = \[(.*?)\];' % name, DATA).group(1))

CAT_ICONS = dict(re.findall(r"(\w+): '([\w-]+)'", re.search(r'AA\.CATEGORY_ICONS = \{(.*?)\};', DATA, re.S).group(1)))
# Kategori renkleri (metin rengi, yumuşak zemin) — WCAG AA: metin/zemin >= 4.5:1
COL = {
    'infusion': ('#0B7268', '#DDF7F2'), 'emergency': ('#BE123C', '#FFE4EA'), 'neuromuscular': ('#9A4B00', '#FEF0D7'),
    'vasoactive': ('#5B2FD6', '#ECE6FF'), 'fluids': ('#0369A1', '#E0F0FF'), 'airway': ('#047857', '#D8F7E8'),
    'renal': ('#A8380A', '#FFEADB'), 'sepsis': ('#A21CAF', '#FBE6FF'), 'scores': ('#4338CA', '#E3E7FF'),
    'electrolyte': ('#0E7490', '#D6F5FA'), 'bloodGas': ('#1D4ED8', '#DFE9FF'),
}
SLUG = {'infusion': 'infuzyon', 'emergency': 'acil', 'neuromuscular': 'noromuskuler', 'vasoactive': 'vazoaktif',
        'fluids': 'sivi-kan', 'airway': 'havayolu', 'renal': 'renal', 'sepsis': 'yogun-bakim-skorlari',
        'scores': 'skorlar', 'electrolyte': 'sivi-elektrolit', 'bloodGas': 'kan-gazi'}
FEATURED = {'propofolInfusion', 'remifentanilInfusion', 'sugammadexReversal', 'localAnestheticMax',
            'norepinephrineInfusion', 'bloodGasAnalysis', 'sofaScore', 'hyponatremiaCorrection'}

SECTIONS = {
    'anestezi': dict(key='anes', hub='anesthesia', title='Anestezi', cat='ANESTHESIA_CATALOG', ord='ANESTHESIA_ORDER',
                     icon='activity', lead='Ameliyathanede doz hesaplayıcıları, havayolu değerlendirmesi, acil durum araçları ve skorlar.',
                     topics=['Genel anestezi', 'Rejyonel anestezi', 'Ağrı yönetimi', 'Havayolu yönetimi']),
    'yogun-bakim': dict(key='icu', hub='icu', title='Yoğun Bakım', cat='ICU_CATALOG', ord='ICU_ORDER',
                        icon='bed-double', lead='Vazoaktif infüzyonlar, sepsis ve yoğun bakım skorları, kan gazı ve sıvı–elektrolit araçları.',
                        topics=['Yoğun bakım süreci', 'Vazoaktif tedavi', 'Sepsis', 'Sıvı ve elektrolit']),
}
for s in SECTIONS.values():
    s['items'] = catalog(s['cat'])
    s['ready'] = [x for x in s['items'] if x['calc']]
    s['groups'] = [(c, [x for x in s['items'] if x['cat'] == c]) for c in order(s['ord'])]
    s['groups'] = [g for g in s['groups'] if g[1]]

def t(key, default=''):
    return UI.get(key, default)

def tool_card(x, root):
    c, cs = COL[x['cat']]
    title, sub = t(f"catalog.{x['id']}.title"), t(f"catalog.{x['id']}.subtitle")
    q = E(' '.join([title, sub, t(f"catalog.{x['id']}.keywords"), t('category.' + x['cat'])]))
    inner = f'<span class="ti">{icon(x["icon"])}</span><span><b>{E(title)}</b><small>{E(sub)}</small></span>'
    if x['calc']:
        return f'<a class="tool" href="{root}asistan/#c-{x["calc"]}" style="--c:{c};--cs:{cs}" data-q="{q}">{inner}{icon("arrow-right", "ic go")}</a>'
    return f'<div class="tool soon" style="--c:{c};--cs:{cs}" data-q="{q}" aria-disabled="true">{inner}<span class="soon-b">{E(t("common.comingSoon", "Yakında"))}</span></div>'

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap">')
DESKTOP = ('<script>/* Telefonda "Masaüstü siteyi iste" seçildiğinde geniş düzeni göster */(function(){var n=navigator,m=document.querySelector(\'meta[name="viewport"]\');'
           'if(m&&!/Mobi|Android|iPhone|iPad|iPod/.test(n.userAgent)&&n.maxTouchPoints>0&&Math.min(screen.width,screen.height)<600)m.setAttribute(\'content\',\'width=1200, viewport-fit=cover\')})()</script>')

def head(title, desc, root, canon, noindex=False):
    return f'''<!doctype html>
<html lang="tr" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
{DESKTOP}
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#F8FAFD">
{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="https://anestezim.com/{canon}">'}
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:locale" content="tr_TR">
<link rel="icon" href="{root}assets/img/logo.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="{root}assets/css/tokens.css">
<link rel="stylesheet" href="{root}assets/css/site.css">
<link rel="stylesheet" href="{root}assets/css/palette.css">
<script>document.documentElement.className='js'</script>
<script src="{root}assets/js/site.js" defer></script>
<script src="{root}assets/js/search.js" data-root="{root}" defer></script>
</head>
<body>
<!-- Bu dosya tools/build.py ile üretilir; elle düzenlemeyin. -->
<a class="skip" href="#icerik">İçeriğe geç</a>
<div class="draft-banner" role="note">Taslak sürüm · Sarı işaretli alanlar yayından önce gerçek içerikle değiştirilecek.</div>
'''

def nav(root, current=None):
    home = root or './'
    items = [(f'{root}anestezi/', 'Anestezi', 'anestezi', 'var(--anes)'), (f'{root}yogun-bakim/', 'Yoğun Bakım', 'yogun-bakim', 'var(--icu)'),
             (f'{home}#hasta', 'Hasta Bilgilendirme', None, None), (f'{home}#yazilar', 'Yazılar', None, None),
             (f'{home}#hakkinda', 'Hakkında', None, None), (f'{home}#iletisim', 'İletişim', None, None)]
    lis = '\n'.join(f'      <li><a href="{h}"{" aria-current=\"page\"" if k and k == current else ""}>'
                    f'{f"<span class=\"dot\" style=\"background:{d}\"></span>" if d else ""}{l}</a></li>' for h, l, k, d in items)
    return f'''<nav class="nav" aria-label="Ana menü" data-open="false">
  <div class="container">
    <a class="brand" href="{home}"><img src="{root}assets/img/logo.svg" alt="" width="36" height="36"><span>anestezi<b>m</b></span></a>
    <ul id="menu">
{lis}
    </ul>
    <button class="search-btn" type="button" data-search-open aria-label="Sitede ara">{icon("search")}<span class="lbl">Ara</span><kbd>⌘K</kbd></button>
    <button class="menu-btn" type="button" aria-controls="menu" aria-expanded="false" aria-label="Menüyü aç">{icon("list")}</button>
  </div>
</nav>
'''

def footer(root):
    home = root or './'
    def col(slug):
        s = SECTIONS[slug]
        return '\n'.join(f'<li><a href="{root}{slug}/#{SLUG[c]}">{E(t("category." + c))}</a></li>'
                         for c, es in s['groups'] if any(x['calc'] for x in es))
    return f'''<footer class="site">
  <div class="container">
    <div class="f-grid">
      <div>
        <a class="brand" href="{home}"><img src="{root}assets/img/logo.svg" alt="" width="36" height="36"><span>anestezi<b>m</b></span></a>
        <p>İçerikler genel bilgilendirme amaçlıdır; muayene, tanı ve tedavinin yerini tutmaz. Hesaplayıcılar karar destek amaçlıdır, onaylı bir tıbbi cihaz değildir. Acil durumlarda 112'yi arayın.</p>
      </div>
      <div><h3>Anestezi</h3><ul>{col('anestezi')}</ul></div>
      <div><h3>Yoğun Bakım</h3><ul>{col('yogun-bakim')}</ul></div>
      <div><h3>Site</h3><ul>
        <li><a href="{home}#hasta">Hasta bilgilendirme</a></li><li><a href="{home}#yazilar">Yazılar</a></li>
        <li><a href="{home}#hakkinda">Hakkında</a></li><li><a href="{home}#iletisim">İletişim</a></li></ul></div>
    </div>
    <div class="f-bottom"><span>© <span data-year>2026</span> anestezim.com</span><span>İkonlar: Lucide (ISC lisansı)</span></div>
  </div>
</footer>
</body>
</html>
'''

def notice():
    return f'''<aside class="notice reveal" role="note">
      <span class="n-ic">{icon("shield-alert")}</span>
      <div><strong>Hesaplayıcılar karar destek amaçlıdır.</strong>
      <p>Onaylı bir tıbbi cihaz değildir ve klinik değerlendirmenin yerini almaz. Doz ve tedavi kararları hastanın durumu, kurum protokolleri ve güncel kılavuzlar gözetilerek hekim tarafından verilir. Her hesaplayıcının kaynakçası kendi bilgi ekranındadır.</p></div>
    </aside>'''

# ------------------------------------------------------------------ Bölüm sayfaları
def section_page(slug, s):
    root = '../'
    ready = len(s['ready'])
    ncat = sum(1 for _, es in s['groups'] if any(x['calc'] for x in es))
    side = '\n'.join(f'<li><a href="#{SLUG[c]}" style="--c:{COL[c][0]};--cs:{COL[c][1]}"><span class="sd">{icon(CAT_ICONS.get(c, "circle-dot"))}</span>{E(t("category." + c))}<em>{len(es)}</em></a></li>'
                     for c, es in s['groups'])
    groups = '\n'.join(f'''<div class="group" id="{SLUG[c]}" style="--c:{COL[c][0]};--cs:{COL[c][1]}">
        <div class="group-h"><span class="gi">{icon(CAT_ICONS.get(c, "circle-dot"))}</span><h2>{E(t("category." + c))}</h2><span>{len(es)} araç</span></div>
        <div class="tools">{"".join(tool_card(x, root) for x in es)}</div>
      </div>''' for c, es in s['groups'])
    topics = '\n'.join(f'<article class="card reveal"><h3>{E(x)}</h3><p><span class="ph">[YER TUTUCU: Kısa açıklama]</span></p></article>' for x in s['topics'])
    k = s['key']
    return head(f"{s['title']} — Anestezim", s['lead'], root, slug + '/') + nav(root, slug) + f'''
<main id="icerik">
<header class="page-hero {k}">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="Konum"><a href="../">Ana sayfa</a>{icon("chevron-right")}<span aria-current="page">{E(s["title"])}</span></nav>
    <div class="ph-grid">
      <div>
        <span class="eyebrow">Bölüm</span>
        <h1>{E(s["title"])}</h1>
        <p class="lead">{E(s["lead"])}</p>
        <div class="ph-actions">
          <a class="btn btn-{k}" href="../asistan/#{s["hub"]}">Hesaplayıcıları aç{icon("arrow-right")}</a>
          <a class="btn btn-ghost" href="#konular">Konular</a>
        </div>
      </div>
      <div class="ph-stats"><div><b>{ready}</b><span>hazır araç</span></div><div><b>{ncat}</b><span>kategori</span></div></div>
    </div>
  </div>
</header>

<section aria-labelledby="dizin-baslik" style="--c:var(--{k}-ink)">
  <div class="container directory">
    <aside class="side" aria-label="Kategoriler">
      <h2 id="dizin-baslik">Kategoriler</h2>
      <ul>
{side}
      </ul>
    </aside>
    <div>
      <div class="filter">
        {icon("search")}
        <label class="sr-only" for="q">{E(s["title"])} araçlarında ara</label>
        <input id="q" type="search" placeholder="{E(s["title"])} araçlarında ara: ilaç, skor, kısaltma…" autocomplete="off" spellcheck="false">
        <button class="clear" type="button" aria-label="Aramayı temizle">{icon("x")}</button>
      </div>
{groups}
      <div class="empty" role="status">
        <div class="e-ic">{icon("search")}</div>
        <h3>“<span data-q-echo></span>” için araç bulunamadı</h3>
        <p>Farklı bir ilaç adı, skor veya kısaltma deneyin.</p>
        <button class="btn btn-ghost" type="button" data-clear-filter>Aramayı temizle</button>
      </div>
      {notice()}
    </div>
  </div>
</section>

<section id="konular" class="band">
  <div class="container">
    <div class="section-head reveal"><div>
      <span class="eyebrow" style="--c:var(--{k}-ink)">Konular</span>
      <h2>{E(s["title"])} başlıkları</h2>
      <p><span class="ph">[YER TUTUCU: Bölüm giriş metni]</span></p>
    </div></div>
    <div class="grid">
{topics}
    </div>
  </div>
</section>
</main>
''' + footer(root)

# ------------------------------------------------------------------ Ana sayfa
def home_page():
    root = ''
    A, I = SECTIONS['anestezi'], SECTIONS['yogun-bakim']
    unique = {x['calc'] for s in SECTIONS.values() for x in s['ready']}
    cats_all = [c for c in COL if any(x['cat'] == c and x['calc'] for s in SECTIONS.values() for x in s['items'])]

    def area(slug):
        s = SECTIONS[slug]
        tags = ''.join(f'<li class="tag" style="--c:{COL[c][0]};--cs:{COL[c][1]}">{E(t("category." + c))}</li>'
                       for c, es in s['groups'] if any(x['calc'] for x in es))
        return f'''<a class="area {s["key"]} reveal" href="{slug}/">
        <div class="a-top"><span class="a-ic">{icon(s["icon"])}</span>{icon("arrow-up-right")}</div>
        <h3>{E(s["title"])}</h3>
        <p>{E(s["lead"])}</p>
        <ul aria-label="Kategoriler">{tags}</ul>
        <div class="a-foot"><span class="count">{len(s["ready"])}<small>hazır araç</small></span><span class="link-arrow">{E(s["title"])} araçları{icon("arrow-right")}</span></div>
      </a>'''

    def cat_tile(c):
        links = []
        for slug, s in SECTIONS.items():
            n = sum(1 for x in s['ready'] if x['cat'] == c)
            if n:
                links.append(f'<a class="tag" href="{slug}/#{SLUG[c]}" style="--c:{COL[c][0]};--cs:{COL[c][1]}">{E(s["title"])} · {n}</a>')
        return f'''<div class="cat reveal" style="--c:{COL[c][0]};--cs:{COL[c][1]}">
        <span class="c-ic">{icon(CAT_ICONS.get(c, "circle-dot"))}</span>
        <h3>{E(t("category." + c))}</h3>
        <div class="c-links">{"".join(links)}</div>
      </div>'''

    quick = ''.join(f'<a class="tag" href="{slug}/#{SLUG[c]}" style="--c:{COL[c][0]};--cs:{COL[c][1]}">{E(t("category." + c))}</a>'
                    for slug, c in [('anestezi', 'infusion'), ('yogun-bakim', 'vasoactive'), ('yogun-bakim', 'bloodGas'), ('anestezi', 'airway'), ('yogun-bakim', 'sepsis')])

    def sc_row(cid):
        x = next(x for s in SECTIONS.values() for x in s['items'] if x['id'] == cid)
        c, cs = COL[x['cat']]
        return f'<div class="sc-row"><span class="sc-ic" style="--c:{c};--cs:{cs}">{icon(x["icon"])}</span><span>{E(t("catalog." + cid + ".title"))}<small>{E(t("catalog." + cid + ".subtitle"))}</small></span></div>'

    vc, vcs = COL['vasoactive']
    ic, ics = COL['infusion']
    return head('Anestezim — Anestezi ve Yoğun Bakım', 'Anestezi ve yoğun bakım için hesaplayıcılar, skorlar, hasta bilgilendirme ve mesleki yazılar.', root, '') + nav(root) + f'''
<main id="icerik">
<header class="hero">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container hero-grid">
    <div class="reveal">
      <span class="pill"><i>{len(unique)}</i>hesaplayıcı tek yerde</span>
      <h1>Ameliyathaneden yoğun bakıma, <span class="grad">hızlı ve net hesaplar.</span></h1>
      <p class="lead">Anestezi ve yoğun bakım için doz hesaplayıcıları, klinik skorlar ve kan gazı araçları; hastalar ve yakınları için sade bilgilendirme.</p>
      <button class="hero-search" type="button" data-search-open aria-label="Hesaplayıcı ara">{icon("search")}<span>İlaç, skor veya hesaplayıcı ara…</span><kbd>⌘K</kbd></button>
      <div class="quick"><small>Hızlı erişim:</small>{quick}</div>
      <div class="stats">
        <div><b>{len(unique)}</b><span>hesaplayıcı</span></div>
        <div><b>2</b><span>klinik bölüm</span></div>
        <div><b>{len(cats_all)}</b><span>kategori</span></div>
        <div><b>2</b><span>arayüz dili (TR, EN)</span></div>
      </div>
    </div>
    <div class="showcase reveal" aria-hidden="true">
      <div class="sc-card sc-main">
        <header><span class="sc-ic" style="--c:{vc};--cs:{vcs}">{icon("heart-plus")}</span><div><b>{E(t("category.vasoactive"))}</b><small>Yoğun Bakım</small></div></header>
        {sc_row("norepinephrine")}{sc_row("vasopressin")}{sc_row("dobutamine")}
      </div>
      <div class="sc-card sc-float">
        <span class="tag" style="--c:{ic};--cs:{ics}">Anestezi</span>
        <b>{E(t("catalog.propofol.title"))}</b>
        <p>{E(t("catalog.propofol.subtitle"))}</p>
        <svg class="wave" viewBox="0 0 240 42" preserveAspectRatio="none"><path stroke="#0FA89A" d="M0 30h30l5-4 5 4h18l4 6 5-30 5 36 4-12h26l6-6 8 6h30l5-4 5 4h18l4 6 5-30 5 36 4-12h22"/></svg>
      </div>
      <div class="sc-card sc-badge"><i></i>Hasta verisi cihazdan çıkmaz</div>
    </div>
  </div>
</header>

<section id="alanlar" aria-labelledby="alanlar-h">
  <div class="container">
    <div class="section-head reveal"><div>
      <span class="eyebrow">İki ana bölüm</span>
      <h2 id="alanlar-h">Nereden başlamak istersiniz?</h2>
      <p>Araçlar klinik alana göre ayrıldı. Bir bölüm seçin ya da üstteki arama ile doğrudan ulaşın.</p>
    </div></div>
    <div class="areas">
      {area("anestezi")}
      {area("yogun-bakim")}
    </div>
  </div>
</section>

<section class="band" aria-labelledby="kat-h">
  <div class="container">
    <div class="section-head reveal"><div>
      <span class="eyebrow" style="--c:var(--icu-ink)">Kategoriler</span>
      <h2 id="kat-h">Kategoriye göre göz atın</h2>
      <p>Her kategori, ilgili bölümdeki araç listesine götürür.</p>
    </div></div>
    <div class="cats">
      {"".join(cat_tile(c) for c in cats_all)}
    </div>
  </div>
</section>

<section id="hasta" aria-labelledby="hasta-h">
  <div class="container">
    <div class="section-head reveal"><div>
      <span class="eyebrow" style="--c:#0369A1">Hasta ve yakınları için</span>
      <h2 id="hasta-h">Ameliyat öncesi, sırası ve sonrası</h2>
      <p>Her adım, kaynakları belirtilerek hekim tarafından yazılacak bir bilgilendirme sayfasına bağlanacak.</p>
    </div></div>
    <div class="journey">
      <div class="step reveal"><h3>Ameliyattan önce</h3><p><span class="ph">[YER TUTUCU: Anestezi öncesi değerlendirme ve hazırlık]</span></p></div>
      <div class="step reveal" style="--c:#0369A1"><h3>Anestezi sırasında</h3><p><span class="ph">[YER TUTUCU: Ameliyathanede neler olur]</span></p></div>
      <div class="step reveal" style="--c:#4338CA"><h3>Uyanma ve derlenme</h3><p><span class="ph">[YER TUTUCU: Derlenme ünitesi süreci]</span></p></div>
      <div class="step reveal" style="--c:var(--icu-ink)"><h3>Yoğun bakımda yakınınız</h3><p><span class="ph">[YER TUTUCU: Ziyaret ve bilgilendirme]</span></p></div>
    </div>
    <aside class="notice reveal" role="note">
      <span class="n-ic">{icon("triangle-alert")}</span>
      <div><strong>Bu sitedeki bilgiler genel bilgilendirme amaçlıdır.</strong>
      <p>Muayene, tanı ve tedavinin yerini tutmaz. Kendi durumunuz için hekiminize danışın. Acil durumlarda 112'yi arayın.</p></div>
    </aside>
  </div>
</section>

<section id="yazilar" class="band" aria-labelledby="yazi-h">
  <div class="container">
    <div class="section-head reveal"><div>
      <span class="eyebrow" style="--c:#A8380A">Yazılar</span>
      <h2 id="yazi-h">Meslektaşlar için notlar ve derlemeler</h2>
      <p>Her yazı kaynakçasıyla birlikte yayımlanacak.</p>
    </div></div>
    <div class="grid">
      <article class="card post reveal"><div class="thumb" style="--thumb:linear-gradient(135deg,#BFF1E8,#DCEBFF)"></div><div class="body"><span class="tag" style="--c:var(--anes-ink);--cs:var(--anes-soft)">Anestezi</span><h3 style="margin-top:12px"><span class="ph">[YER TUTUCU: Yazı başlığı]</span></h3><p><span class="ph">[YER TUTUCU: Özet]</span></p><div class="meta"><span>Tarih</span>·<span>Okuma süresi</span></div></div></article>
      <article class="card post reveal"><div class="thumb" style="--thumb:linear-gradient(135deg,#E3D9FF,#FFE3EC)"></div><div class="body"><span class="tag" style="--c:var(--icu-ink);--cs:var(--icu-soft)">Yoğun Bakım</span><h3 style="margin-top:12px"><span class="ph">[YER TUTUCU: Yazı başlığı]</span></h3><p><span class="ph">[YER TUTUCU: Özet]</span></p><div class="meta"><span>Tarih</span>·<span>Okuma süresi</span></div></div></article>
      <article class="card post reveal"><div class="thumb" style="--thumb:linear-gradient(135deg,#FFE3D0,#FFF4C7)"></div><div class="body"><span class="tag" style="--c:#A8380A;--cs:#FFEADB">Farmakoloji</span><h3 style="margin-top:12px"><span class="ph">[YER TUTUCU: Yazı başlığı]</span></h3><p><span class="ph">[YER TUTUCU: Özet]</span></p><div class="meta"><span>Tarih</span>·<span>Okuma süresi</span></div></div></article>
    </div>
  </div>
</section>

<section id="hakkinda" aria-labelledby="hak-h">
  <div class="container about">
    <div class="avatar reveal">[YER TUTUCU: Fotoğraf]</div>
    <div class="reveal">
      <span class="eyebrow">Hakkında</span>
      <h2 id="hak-h"><span class="ph">[YER TUTUCU: Unvan ve ad soyad]</span></h2>
      <p><span class="ph">[YER TUTUCU: Kısa biyografi: eğitim, kurum, ilgi alanları]</span></p>
      <p><span class="ph">[YER TUTUCU: Yayınlar / akademik profil bağlantıları]</span></p>
    </div>
  </div>
</section>

<section id="iletisim" aria-labelledby="il-h" style="padding-top:0">
  <div class="container">
    <div class="cta-band reveal">
      <div>
        <h2 id="il-h">Soru ve iş birliği için yazın</h2>
        <p>Bu kanal tıbbi danışmanlık için değildir; öneri, düzeltme ve iş birliği talepleri içindir.</p>
      </div>
      <div class="contact">
        <div class="c-item"><small>E-posta</small><span class="ph">[YER TUTUCU: iletisim@anestezim.com]</span></div>
        <div class="c-item"><small>Sosyal medya</small><span class="ph">[YER TUTUCU: Hesap bağlantıları]</span></div>
      </div>
    </div>
  </div>
</section>
</main>
''' + footer(root)

def page_404():
    root = '/'
    return head('Sayfa bulunamadı — Anestezim', 'Aradığınız sayfa bulunamadı.', root, '', noindex=True) + nav(root) + f'''
<main id="icerik">
<header class="hero" style="text-align:center">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container" style="max-width:640px">
    <span class="pill"><i>404</i>Sayfa bulunamadı</span>
    <h1>Bu sayfa <span class="grad">yerinde değil.</span></h1>
    <p class="lead" style="margin-inline:auto">Adres değişmiş ya da yanlış yazılmış olabilir. Aradığınız aracı arama ile bulabilirsiniz.</p>
    <div class="ph-actions" style="justify-content:center">
      <button class="btn btn-dark" type="button" data-search-open>{icon("search")}Ara</button>
      <a class="btn btn-ghost" href="/">Ana sayfa</a>
    </div>
  </div>
</header>
</main>
''' + footer(root)

def search_json():
    seen = {}
    for slug, s in SECTIONS.items():
        for x in s['ready']:
            c, cs = COL[x['cat']]
            if x['calc'] in seen:
                seen[x['calc']]['sec'] = 'Anestezi · Yoğun Bakım'
                continue
            seen[x['calc']] = dict(t=t(f"catalog.{x['id']}.title"), s=t(f"catalog.{x['id']}.subtitle"),
                                   k=t(f"catalog.{x['id']}.keywords"), c=t('category.' + x['cat']), sec=s['title'],
                                   u=f"asistan/#c-{x['calc']}", col=c, soft=cs, ic=icon(x['icon']),
                                   featured=x['calc'] in FEATURED)
    pages = [dict(t='Anestezi', s='Bölüm sayfası · tüm anestezi araçları', k='anestezi bolum', c='Sayfa', sec='Sayfa', u='anestezi/', col='#0B7268', soft='#DDF7F2', ic=icon('activity'), featured=False),
             dict(t='Yoğun Bakım', s='Bölüm sayfası · tüm yoğun bakım araçları', k='yogun bakim icu bolum', c='Sayfa', sec='Sayfa', u='yogun-bakim/', col='#5B2FD6', soft='#ECE6FF', ic=icon('bed-double'), featured=False),
             dict(t='Hasta bilgilendirme', s='Ameliyat öncesi, sırası ve sonrası', k='hasta yakini bilgilendirme ameliyat', c='Sayfa', sec='Sayfa', u='#hasta', col='#0369A1', soft='#E0F0FF', ic=icon('users'), featured=False)]
    pages[2]['u'] = './#hasta'
    return dict(items=list(seen.values()) + pages)

if __name__ == '__main__':
    out = {'index.html': home_page(), '404.html': page_404()}
    for slug, s in SECTIONS.items():
        out[f'{slug}/index.html'] = section_page(slug, s)
    for p, txt in out.items():
        f = ROOT / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(txt, encoding='utf-8')
    d = ROOT / 'assets/data'
    d.mkdir(parents=True, exist_ok=True)
    (d / 'araclar.json').write_text(json.dumps(search_json(), ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    for slug, s in SECTIONS.items():
        print(f"{slug}: {len(s['ready'])} hazır, {len(s['items']) - len(s['ready'])} yakında")
    print('arama dizini:', len(search_json()['items']), 'kayıt')
