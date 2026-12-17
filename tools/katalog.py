#!/usr/bin/env python3
"""anestezi/ ve yogun-bakim/ sayfalarını üretir.

Araç listeleri asistan/js/data.js (ANESTHESIA_CATALOG / ICU_CATALOG) ve
asistan/i18n/tr.json içinden okunur; yalnızca uygulamada hazır olan (calcId'si olan)
araçlar listelenir. Asistan kataloğu değişince: python3 tools/katalog.py
"""
import json, re, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
data = (ROOT / 'asistan/js/data.js').read_text(encoding='utf-8')
ui = json.loads((ROOT / 'asistan/i18n/tr.json').read_text(encoding='utf-8'))['ui']
E = html.escape

def catalog(name):
    block = re.search(r'AA\.%s = \[(.*?)\n  \];' % name, data, re.S).group(1)
    rows = re.findall(r"entry\('(\w+)', '[^']*', '[^']*', '(\w+)', (?:'(\w+)'|null)\)", block)
    return [(i, cat, calc) for i, cat, calc in rows if calc]

def order(name):
    return re.findall(r"'(\w+)'", re.search(r'AA\.%s = \[(.*?)\];' % name, data).group(1))

PAGES = {
    'anestezi': dict(
        title='Anestezi', hub='anesthesia', cat='ANESTHESIA_CATALOG', ord='ANESTHESIA_ORDER',
        eyebrow='Anesteziyoloji',
        h1='Anestezi',
        lead='Ameliyathanede anestezi uygulamaları, hasta bilgilendirme ve doz hesaplayıcıları.',
        topics=['Genel anestezi', 'Rejyonel anestezi', 'Ağrı yönetimi', 'Havayolu yönetimi'],
    ),
    'yogun-bakim': dict(
        title='Yoğun Bakım', hub='icu', cat='ICU_CATALOG', ord='ICU_ORDER',
        eyebrow='Yoğun bakım',
        h1='Yoğun Bakım',
        lead='Yoğun bakım süreçleri, hasta yakınları için bilgilendirme ve yoğun bakım hesaplayıcıları.',
        topics=['Yoğun bakım süreci', 'Vazoaktif tedavi', 'Sepsis', 'Sıvı ve elektrolit'],
    ),
}

NAV = [('../anestezi/', 'Anestezi'), ('../yogun-bakim/', 'Yoğun Bakım'), ('../asistan/', 'Asistan'),
       ('../#hasta', 'Hasta Bilgilendirme'), ('../#yazilar', 'Yazılar'), ('../#hakkinda', 'Hakkında'), ('../#iletisim', 'İletişim')]

def page(slug, p):
    items = catalog(p['cat'])
    groups = [(c, [x for x in items if x[1] == c]) for c in order(p['ord'])]
    groups = [g for g in groups if g[1]]
    count = len(items)
    nav = '\n'.join('      <li><a href="%s"%s>%s</a></li>' % (h, ' aria-current="page"' if h == '../%s/' % slug else '', t) for h, t in NAV)
    topics = '\n'.join('''      <article class="card reveal">
        <h3>%s</h3>
        <p><span class="ph">[YER TUTUCU: Kısa açıklama]</span></p>
      </article>''' % E(t) for t in p['topics'])
    tools = '\n'.join('''    <div class="tool-group reveal">
      <h3>%s <small>%d</small></h3>
      <ul class="tool-list">
%s
      </ul>
    </div>''' % (E(ui['category.' + c]), len(es), '\n'.join(
        '        <li><a href="../asistan/#c-%s">%s</a></li>' % (calc, E(ui['catalog.%s.title' % i])) for i, _, calc in es)) for c, es in groups)
    return f'''<!doctype html>
<html lang="tr" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<script>/* Telefonda "Masaüstü siteyi iste" seçildiğinde geniş düzeni göster */(function(){{var n=navigator,m=document.querySelector('meta[name="viewport"]');if(m&&!/Mobi|Android|iPhone|iPad|iPod/.test(n.userAgent)&&n.maxTouchPoints>0&&Math.min(screen.width,screen.height)<600)m.setAttribute('content','width=1200, viewport-fit=cover')}})()</script>
<title>{E(p['title'])} — Anestezim</title>
<meta name="description" content="{E(p['lead'])}">
<meta name="theme-color" content="#0E7C86">
<link rel="canonical" href="https://anestezim.com/{slug}/">
<link rel="icon" href="../assets/img/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="../assets/css/tokens.css">
<link rel="stylesheet" href="../assets/css/site.css">
<script>document.documentElement.className='js'</script>
<script src="../assets/js/site.js" defer></script>
</head>
<body>
<!-- Bu dosya tools/katalog.py ile üretilir; araç listesi asistan kataloğundan gelir. -->
<a class="skip" href="#icerik">İçeriğe geç</a>
<div class="draft-banner" role="note">Taslak sürüm · Sarı işaretli alanlar yayından önce gerçek içerikle değiştirilecek.</div>

<nav class="nav" aria-label="Ana menü" data-open="false">
  <div class="container">
    <a class="brand" href="../"><img src="../assets/img/logo.svg" alt="" width="34" height="34"><span>anestezi<b>m</b></span></a>
    <ul id="menu">
{nav}
    </ul>
    <button class="menu-btn" type="button" aria-controls="menu" aria-expanded="false" aria-label="Menüyü aç">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
    </button>
  </div>
</nav>

<main id="icerik">
<header class="page-hero">
  <div class="container reveal">
    <nav class="crumbs" aria-label="Konum"><a href="../">Ana sayfa</a> / <span>{E(p['title'])}</span></nav>
    <span class="eyebrow">{E(p['eyebrow'])}</span>
    <h1>{E(p['h1'])}</h1>
    <p class="lead">{E(p['lead'])}</p>
    <div class="cta">
      <a class="btn btn-primary" href="../asistan/#{p['hub']}">{E(p['title'])} hesaplayıcılarını aç
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a>
      <a class="btn btn-ghost" href="#araclar">Araç listesi</a>
    </div>
  </div>
</header>

<section>
  <div class="container">
    <div class="section-head reveal">
      <span class="eyebrow">Konular</span>
      <h2>{E(p['title'])} başlıkları</h2>
      <p><span class="ph">[YER TUTUCU: Bölüm giriş metni]</span></p>
    </div>
    <div class="grid">
{topics}
    </div>
  </div>
</section>

<section id="araclar" class="alt">
  <div class="container">
    <div class="section-head reveal">
      <span class="eyebrow">Anestezi Asistanı</span>
      <h2>{E(p['title'])} hesaplayıcıları</h2>
      <p>Uygulamada hazır {count} araç. Her biri Anestezi Asistanı'nda doğrudan açılır; kaynakçası uygulama içindeki bilgi ekranındadır.</p>
    </div>
    <div class="tool-groups">
{tools}
    </div>
    <aside class="notice reveal" role="note">
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--c-danger)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 9v4M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/></svg>
      <div><strong>Hesaplayıcılar karar destek amaçlıdır.</strong>
      <p>Onaylı bir tıbbi cihaz değildir ve klinik değerlendirmenin yerini almaz. Doz ve tedavi kararları hastanın durumu, kurum protokolleri ve güncel kılavuzlar gözetilerek hekim tarafından verilir.</p></div>
    </aside>
  </div>
</section>
</main>

<footer>
  <div class="container">
    <span>© <span id="yil">2026</span> anestezim.com</span>
    <p>İçerikler genel bilgilendirme amaçlıdır; hekim muayenesinin yerini tutmaz.</p>
  </div>
</footer>
</body>
</html>
'''

for slug, p in PAGES.items():
    out = ROOT / slug / 'index.html'
    out.parent.mkdir(exist_ok=True)
    out.write_text(page(slug, p), encoding='utf-8')
    print(out.relative_to(ROOT), len(catalog(p['cat'])), 'araç')
