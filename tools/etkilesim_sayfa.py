# -*- coding: utf-8 -*-
"""Etkileşim Atlası derlemesini siteye yerleştirir: /etkilesim-atlasi/ (Türkçe) ve /en/etkilesim-atlasi/ (İngilizce).

tools/build-etkilesim-atlasi.sh çağırır. İki sayfa aynı derlemeyi kullanır; arayüz dili <html lang> değerinden okunur
(tools/etkilesim-atlasi/src/lib/lang.ts). Burada kanonik adres, hreflang çifti, dil betiği, Cloudflare Web Analytics ve
İngilizce sayfanın başlık/açıklama metinleri yazılır; gövdedeki giriş metnini tools/etkilesim-atlasi-prerender.js ekler.
Bu sayfalarda reklam (AdSense) yüklenmez: DDInter verisi CC BY-NC-SA 4.0 (ticari olmayan) lisanslıdır."""
import re
import build

CANON = 'etkilesim-atlasi/'
TR = build.ROOT / CANON / 'index.html'
EN = build.ROOT / 'en' / CANON / 'index.html'

EN_METIN = [  # tools/etkilesim-atlasi/index.html → İngilizce
    ('<html lang="tr">', '<html lang="en">'),
    ('<title>İlaç Etkileşimleri Kontrolü: Etkileşim Atlası — Anestezim</title>', '<title>Drug Interaction Checker: Interaction Atlas — Anestezim</title>'),
    ('content="Hastanın ilaç listesindeki ilaç-ilaç etkileşimlerini DDInter 2.0 ve FDA prospektüslerine dayanarak gösteren Türkçe web uygulaması."',
     'content="Check a patient’s medication list for drug–drug interactions: severity, mechanism and sources for every pair, based on DDInter 2.0 and FDA labels."'),
    ('content="İlaç Etkileşimleri Kontrolü: Etkileşim Atlası"', 'content="Drug Interaction Checker: Interaction Atlas"'),
    ('content="https://anestezim.com/etkilesim-atlasi/"', 'content="https://anestezim.com/en/etkilesim-atlasi/"'),
    ('content="tr_TR"', 'content="en_GB"'),
    ('content="Etkileşim"', 'content="Interactions"'),
    ("Etkileşim Atlası'nı kullanmak için JavaScript'i etkinleştirin.", 'Enable JavaScript to use Interaction Atlas.'),
]

def place(s, lang):
    url = build.SITE + ('en/' if lang == 'en' else '') + CANON
    extra = f'<link rel="canonical" href="{url}" />\n{build.alt_tags(CANON, lang)}\n{build.BEACON}\n'
    s = s.replace('</head>', extra + '</head>', 1)
    # lang.js: tarayıcı dili Türkçe olmayan ziyaretçiye "View in English" önerisi (yalnızca Türkçe sayfada gösterilir)
    return s.replace('<body>', '<body>\n    <script src="/assets/js/lang.js"></script>', 1)

if __name__ == '__main__':
    src = TR.read_text(encoding='utf-8')
    en = src
    for a, b in EN_METIN:
        if a not in en:
            raise SystemExit('etkilesim-atlasi/index.html: çevrilecek metin bulunamadı: ' + a)
        en = en.replace(a, b)
    en = re.sub(r'\s*<link rel="manifest"[^>]*>', '', en)  # yüklenebilir uygulama ve çevrimdışı kopya Türkçe adrestedir
    en = re.sub(r'(href|src)="\./', rf'\1="/{CANON}', en)
    TR.write_text(place(src, 'tr'), encoding='utf-8')
    EN.parent.mkdir(parents=True, exist_ok=True)
    EN.write_text(place(en, 'en'), encoding='utf-8')
