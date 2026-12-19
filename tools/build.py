#!/usr/bin/env python3
"""anestezim.com sayfa üreticisi.

Üretilen dosyalar: index.html, 404.html, her ana başlık için <slug>/index.html,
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
# Lucide (ISC) — asistan/js/icons.js'te olmayan, yalnız site kabuğunda kullanılan ikonlar
ICONS.setdefault('mail', '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>')
E = html.escape

def icon(name, cls='ic'):
    body = ICONS.get(name) or ICONS['circle-dot']
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>'

def catalog(name):
    block = re.search(r'AA\.%s = \[(.*?)\n  \];' % name, DATA, re.S).group(1)
    return [dict(id=i, icon=ic, cat=CAT_OVERRIDE.get(i, cat), calc=calc or None)
            for i, ic, cat, calc in re.findall(r"entry\('(\w+)', '([^']*)', '[^']*', '(\w+)', (?:'(\w+)'|null)\)", block)]

# Asistan kataloğunda 'Sıvı ve kan' (fluids) kategorisindeki iki araç sitede kendi ana başlıklarına taşındı
# (2026-12-18): kategori kaldırıldı, her araç kendi kategorisinde ve ana başlığında görünür. Hesap mantığı değişmedi.
CAT_OVERRIDE = {'maintenanceFluid': 'ivFluid', 'allowableBloodLoss': 'bloodLoss'}

def order(name):
    return re.findall(r"'(\w+)'", re.search(r'AA\.%s = \[(.*?)\];' % name, DATA).group(1))

CAT_ICONS = dict(re.findall(r"(\w+): '([\w-]+)'", re.search(r'AA\.CATEGORY_ICONS = \{(.*?)\};', DATA, re.S).group(1)))
# Kategori renkleri (metin rengi, yumuşak zemin) — WCAG AA: metin/zemin >= 4.5:1
COL = {
    'infusion': ('#0B7268', '#DDF7F2'), 'emergency': ('#BE123C', '#FFE4EA'), 'neuromuscular': ('#9A4B00', '#FEF0D7'),
    'vasoactive': ('#5B2FD6', '#ECE6FF'), 'fluids': ('#0369A1', '#E0F0FF'), 'airway': ('#047857', '#D8F7E8'),
    'renal': ('#A8380A', '#FFEADB'), 'sepsis': ('#A21CAF', '#FBE6FF'), 'scores': ('#4338CA', '#E3E7FF'),
    'electrolyte': ('#0E7490', '#D6F5FA'), 'bloodGas': ('#1D4ED8', '#DFE9FF'), 'regional': ('#0A6E8A', '#DBF2F8'),
    'nutrition': ('#5B2FD6', '#ECE6FF'), 'interaction': ('#B4235A', '#FFE6F0'), 'ivFluid': ('#0B7268', '#DDF7F2'), 'bloodLoss': ('#BE123C', '#FFE4EA'),
}
SLUG = {'infusion': 'infuzyon', 'emergency': 'acil', 'neuromuscular': 'noromuskuler', 'vasoactive': 'vazoaktif',
        'fluids': 'sivi-kan', 'airway': 'havayolu', 'renal': 'renal', 'sepsis': 'yogun-bakim-skorlari',
        'scores': 'skorlar', 'electrolyte': 'sivi-elektrolit', 'bloodGas': 'kan-gazi', 'regional': 'rejyonel',
        'nutrition': 'ybu-kalori-protein', 'interaction': 'etkilesim-atlasi', 'ivFluid': 'intraoperatif-sivi', 'bloodLoss': 'kanama-tolerans'}
FEATURED = {'propofolInfusion', 'remifentanilInfusion', 'sugammadexReversal', 'localAnestheticMax',
            'norepinephrineInfusion', 'bloodGasAnalysis', 'sofaScore', 'hyponatremiaCorrection'}

# Sol menüdeki ana başlıklar. Her biri kendi sayfasıdır; araçlar kategoriye göre dağıtılır.
# key: renk teması (anes = turkuaz, icu = mor); srcs: (katalog, sıralama); cats: dahil edilen kategoriler (None = hepsi).
SECTIONS = {
    'anestezi': dict(key='anes', hub='anesthesia', title='Anesteziyoloji', icon='activity',
                     srcs=[('ANESTHESIA_CATALOG', 'ANESTHESIA_ORDER')], skip={'scores', 'bloodGas', 'ivFluid', 'bloodLoss'},
                     lead='Ameliyathanede doz hesaplayıcıları, havayolu değerlendirmesi ve acil durum araçları.',
                     topics=['Genel anestezi', 'Rejyonel anestezi', 'Ağrı yönetimi', 'Havayolu yönetimi']),
    'yogun-bakim': dict(key='icu', hub='icu', title='Yoğun Bakım', icon='bed-double',
                        srcs=[('ICU_CATALOG', 'ICU_ORDER')], skip={'sepsis', 'bloodGas'},
                        lead='İnfüzyon doz hesaplamaları, sıvı–elektrolit, solunum ve renal replasman araçları.',
                        topics=['Yoğun bakım süreci', 'Vazoaktif tedavi', 'Sepsis', 'Sıvı ve elektrolit']),
    'blok-zamanlama': dict(key='anes', hub='anesthesia', title='Kan sulandırıcıya göre Spinal veya blok yapalım mı?', icon='clock', srcs=[], direct=True,
                           lead='Hastanın kullandığı antikoagülan ya da antiagregan ilaca göre EVET/HAYIR ve en erken tarih-saat.', topics=None),
    'rejyonel': dict(key='anes', hub='anesthesia', title='Rejyonel Anestezi', icon='syringe', srcs=[],
                     lead='Antitrombotik ilaç alan hastada blok zamanlaması, lokal anestezik doz hesabı ve LAST protokolü.', topics=None),
    # Etkileşim Atlası: eneshopan-ai/claude-i-in (claude/jolly-hamilton-f80drh, etkilesim-atlasi/) React PWA'sı;
    # kaynak tools/etkilesim-atlasi/, derleme tools/build-etkilesim-atlasi.sh → /etkilesim-atlasi/.
    # build.py bu sayfayı üretmez; yalnızca sol liste, arama, alt bilgi ve site haritasına ekler.
    'etkilesim-atlasi': dict(key='anes', hub='anesthesia', title='İlaç Etkileşimleri', icon='pill', srcs=[], direct=True,
                             lead='Hastanın ilaç listesindeki her ilaç çifti için etkileşim, şiddet ve mekanizma (DDInter 2.0, FDA prospektüsleri).', topics=None),
    'intraoperatif-sivi': dict(key='anes', hub='anesthesia', title='İntraoperatif Sıvı Hesabı', icon='droplets',
                               srcs=[('ANESTHESIA_CATALOG', 'ANESTHESIA_ORDER')], only={'ivFluid'},
                               lead='4-2-1 kuralına göre idame sıvı, açlık defisiti ve cerrahi alan kaybı.', topics=None),
    'kanama-tolerans': dict(key='anes', hub='anesthesia', title='Kanama Tolerans Hesaplayıcı', icon='droplet',
                            srcs=[('ANESTHESIA_CATALOG', 'ANESTHESIA_ORDER')], only={'bloodLoss'},
                            lead='Tahmini kan hacmi ve transfüzyon eşiğine göre izin verilen kan kaybı.', topics=None),
    'kan-gazi': dict(key='icu', hub='icu', title='Kan Gazı Analizi', icon=CAT_ICONS.get('bloodGas', 'droplet'),
                     srcs=[('ICU_CATALOG', 'ICU_ORDER'), ('ANESTHESIA_CATALOG', 'ANESTHESIA_ORDER')], only={'bloodGas'},
                     lead='Arter kan gazı sonuçlarının adım adım çözümlenmesi.', topics=None),
    'anestezi-skorlari': dict(key='anes', hub='anesthesia', title='Anestezi Skorları', icon=CAT_ICONS.get('scores', 'list-checks'),
                              srcs=[('ANESTHESIA_CATALOG', 'ANESTHESIA_ORDER')], only={'scores'},
                              lead='Anestezi pratiğinde kullanılan skorlar ve indeksler.', topics=None),
    'yogun-bakim-skorlari': dict(key='icu', hub='icu', title='Yoğun Bakım Skorları', icon=CAT_ICONS.get('sepsis', 'list-checks'),
                                 srcs=[('ICU_CATALOG', 'ICU_ORDER')], only={'sepsis'},
                                 lead='Sepsis, organ disfonksiyonu, erken uyarı ve diğer yoğun bakım skorları.', topics=None),
    'ybu-kalori-protein': dict(key='icu', hub='icu', title='YBÜ Kalori-Protein Hesaplama Aracı', icon='utensils', srcs=[], direct=True,
                               lead='Enteral, oral ve modüler ürünlerden alınan günlük kalori ve proteini toplar; kg başına hedefle karşılaştırır.', topics=None),
}

# Rejyonel anestezi araçları: eneshopan-ai/claude-i-in (Blok Atlası) deposundan taşındı.
# Bunlar asistan kataloğunda değil, kendi statik sayfalarındadır (tools/regional.py üretir). calc alanı yalnızca "hazır" işaretidir.
CAT_ICONS['regional'] = 'syringe'
UI.update({
    'category.regional': 'Rejyonel anestezi',
    'catalog.lokalDoz.title': 'Lokal anestezik doz hesaplayıcı',
    'catalog.lokalDoz.subtitle': 'Konsantrasyon ve hacimden mg ve mg/kg · kilo ile',
    'catalog.lokalDoz.keywords': 'lokal anestezik bupivakain levobupivakain ropivakain lidokain mepivakain prilokain mg mg/kg blok rejyonel doz',
    'catalog.blokZamanlama.title': 'Kan sulandırıcıya göre Spinal veya blok yapalım mı?',
    'catalog.blokZamanlama.subtitle': 'Spinal, epidural, kateter ve blok için EVET/HAYIR · en erken tarih ve saat',
    'catalog.blokZamanlama.keywords': 'antikoagülan antiagregan antitrombotik doak apiksaban rivaroksaban dabigatran enoksaparin dmah heparin varfarin aspirin klopidogrel spinal epidural nöroaksiyel kateter blok zamanlama esaic esra rejyonel',
    'category.interaction': 'İlaç etkileşimi',
    'catalog.etkilesimAtlasi.title': 'Etkileşim Atlası: ilaç-ilaç etkileşimi denetimi',
    'catalog.etkilesimAtlasi.subtitle': 'İlaç listesi · tüm çiftler · majör/orta/minör · DDInter 2.0 ve FDA prospektüsü',
    'catalog.etkilesimAtlasi.keywords': 'ilaç etkileşimi etkileşim ilac-ilac ddi ddinter fda prospektüs majör kontrendike cyp3a4 qt varfarin klaritromisin amiodaron piyasa adı titck polifarmasi',
    'catalog.lastProtocol.title': 'LAST protokolü',
    'catalog.lastProtocol.subtitle': 'Lokal anestezik sistemik toksisitesi · lipid emülsiyonu dozları',
    'catalog.lastProtocol.keywords': 'last lokal anestezik sistemik toksisite lipid emülsiyonu asra nöbet kardiyak arrest rejyonel',
    'category.nutrition': 'Beslenme',
    'catalog.ybuKaloriProtein.title': 'YBÜ Kalori-Protein Hesaplama Aracı',
    'catalog.ybuKaloriProtein.subtitle': 'Mamadan alınan kalori ve protein · kg başına hedef',
    'catalog.ybuKaloriProtein.keywords': 'beslenme enteral oral mama kalori protein kcal hedef yoğun bakım ybü nepro glucerna oxepa abound nutrison osmolite jevity vital ensure fortimel impact azot ideal düzeltilmiş ağırlık espen',
})
CAT_ICONS['nutrition'] = 'utensils'
CAT_ICONS['interaction'] = 'pill'
CAT_ICONS['ivFluid'], CAT_ICONS['bloodLoss'] = 'droplets', 'droplet'
UI.update({
    'category.ivFluid': 'İntraoperatif sıvı',
    'category.bloodLoss': 'Kanama toleransı',
    'catalog.maintenanceFluid.title': 'İntraoperatif Sıvı Hesabı',
    'catalog.allowableBloodLoss.title': 'Kanama Tolerans Hesaplayıcı',
})
EXTRA = {'anes:Kan sulandırıcıya göre Spinal veya blok yapalım mı?': [('regional', [
    dict(id='blokZamanlama', icon='clock', cat='regional', calc='blokZamanlama', href='blok-zamanlama/')])],
    'anes:Rejyonel Anestezi': [('regional', [
    dict(id='lokalDoz', icon='syringe', cat='regional', calc='lokalDoz', href='rejyonel/lokal-anestezik-doz/'),
    dict(id='lastProtocol', icon='siren', cat='regional', calc='lastProtocol', href='rejyonel/last-protokolu/'),
])], 'anes:İlaç Etkileşimleri': [('interaction', [
    dict(id='etkilesimAtlasi', icon='pill', cat='interaction', calc='etkilesimAtlasi', href='etkilesim-atlasi/')])],
    'icu:YBÜ Kalori-Protein Hesaplama Aracı': [('nutrition', [
    dict(id='ybuKaloriProtein', icon='utensils', cat='nutrition', calc='ybuKaloriProtein', href='ybu-kalori-protein/')])]}
SECTIONS = {k: SECTIONS[k] for k in ('anestezi', 'yogun-bakim', 'blok-zamanlama', 'rejyonel', 'etkilesim-atlasi', 'intraoperatif-sivi', 'kanama-tolerans', 'kan-gazi', 'anestezi-skorlari', 'yogun-bakim-skorlari', 'ybu-kalori-protein')}
# Bu kategoriler kendi sayfalarına sahiptir (kategori bağlantısı doğrudan sayfaya gider).
CAT_PAGE = {'ivFluid': 'intraoperatif-sivi', 'bloodLoss': 'kanama-tolerans', 'regional': 'rejyonel', 'bloodGas': 'kan-gazi', 'scores': 'anestezi-skorlari', 'sepsis': 'yogun-bakim-skorlari'}

# Alt başlıklar (parent): sol listede ayrı satır olarak görünmez; üst başlığın panelinde ve sayfasında listelenir.
def kids(sl):
    return [k for k, v in SECTIONS.items() if v.get('parent') == sl]

def top_sections():
    return [(sl, sec) for sl, sec in SECTIONS.items() if not sec.get('parent')]

# Kılavuzlar (/kilavuzlar/): PDF eklemek için dosyayı kilavuzlar/pdf/ klasörüne koyup buraya bir satır ekleyin,
# ardından python3 tools/build.py çalıştırın. Alanlar: baslik, dosya (kilavuzlar/pdf/ içindeki ad), kaynak (kuruluş/dergi),
# yil, konu (gruplama başlığı, örn. "Anesteziyoloji", "Yoğun Bakım"), aciklama (isteğe bağlı).
KILAVUZLAR = [
    dict(
        baslik='Morbid Obezitede Anestezi İlaç Dozları ve Seçim Kılavuzu',
        dosya='morbid-obezite-anestezi-ilac-dozlari.pdf',
        kaynak='SOBA UK · Bariatrik Farmakokinetik',
        yil=2023,
        konu='Anesteziyoloji',
        aciklama='TBW, IBW, LBW ve AdjBW ağırlık ölçekleri, indüksiyon/idame/adjuvan ilaç dozları, preoksijenasyon ve ventilasyon ilkeleri.',
    ),
    dict(
        baslik='Yaşlı Hastalarda Farmakokinetik ve Farmakodinamik Değişiklikler Kılavuzu',
        dosya='yasli-hastalarda-farmakokinetik-ve-farmakodinamik.pdf',
        kaynak='ASA · ESAIC · AGS Beers',
        yil=2025,
        konu='Anesteziyoloji',
        aciklama='Geriatrik hastalarda ADME değişiklikleri, hedef organ duyarlılığı ve başlıca anestezik ilaçların doz ayarlama tablosu.',
    ),
    dict(
        baslik='Santral Antikolinerjik Sendrom (SAS) Tanı ve Tedavi Kılavuzu',
        dosya='santral-antikolinerjik-sendrom-tani-tedavi.pdf',
        kaynak='ESAIC · Klinik Toksikoloji',
        yil=2024,
        konu='Anesteziyoloji',
        aciklama='Perioperatif SAS etiyolojisi, hiperaktif/hipoaktif klinik bulgular, fizostigmin antidot protokolü ve kontrendikasyonlar.',
    ),
    dict(
        baslik='Nöroaksiyel Anestezide Komorbiditeye Göre Sıvı ve Hemodinami Yönetimi',
        dosya='noroaksiyel-anestezide-komorbiditeye-gore-sivi-hemodinami.pdf',
        kaynak='ESC · ACC/AHA · GOLD',
        yil=2025,
        konu='Anesteziyoloji',
        aciklama="Kalp yetmezliği (HFrEF/HFpEF), kapak hastalıkları (AS, MS, AR, MR) ve KOAH'ta co-loading, vazopresör ve blok yönetimi.",
    ),
    dict(
        baslik='Postpartum Kanama (PPK) Tanımı, Tedavisi ve Anestezi Yönetimi',
        dosya='postpartum-kanama-ve-obstetrik-anestezi.pdf',
        kaynak='WHO E-MOTIVE · ESAIC · RCOG/ACOG',
        yil=2023,
        konu='Anesteziyoloji',
        aciklama='4T etiyolojisi, uterotonik/traneksamik asit dozları, rejyonal/genel anestezi seçimi, masif transfüzyon ve fibrinojen hedefi.',
    ),
    dict(
        baslik='Perioperatif İstenmeyen Hipotermi, Komplikasyonlar ve Titreme Tedavisi',
        dosya='perioperatif-hipotermi-ve-titreme-tedavisi.pdf',
        kaynak='NICE CG65 · ESAIC/S3',
        yil=2023,
        konu='Anesteziyoloji',
        aciklama='Pre-warming ve aktif ısıtma protokolü, hipotermi komplikasyonları ve postoperatif titreme (shivering) tedavi basamakları.',
    ),
    dict(
        baslik='YBÜ PADIS Rehberi: Ağrı, Ajitasyon, Sedasyon ve Deliryum Kılavuzu',
        dosya='ybu-padis-rehberi-agri-ajitasyon-sedasyon-deliryum.pdf',
        kaynak='SCCM PADIS · ICU Liberation',
        yil=2025,
        konu='Yoğun Bakım',
        aciklama='PADIS 5 temel bileşeni, ABCDEF demeti, RASS hedef aralığı, analgosedasyon ve deliryum yönetimi.',
    ),
    dict(
        baslik='YBÜ ve Postoperatif Enteral Beslenme ve Gastrik İntolerans Kılavuzu',
        dosya='ybu-postoperatif-enteral-beslenme-gastrik-intolerans.pdf',
        kaynak='ESPEN · ASPEN/SCCM · ERAS',
        yil=2023,
        konu='Yoğun Bakım',
        aciklama='Erken enteral beslenme, kalori/protein hedefleri, postoperatif beslenme kuralları ve GRV/GFI basamaklı tedavi protokolü.',
    ),
    dict(
        baslik='Havayolu Basınçları (Ppeak, Pplat), Driving Pressure ve PEEP Titrasyonu',
        dosya='mekanik-ventilasyon-basinclari-driving-pressure-peep.pdf',
        kaynak='ESICM ARDS · ATS',
        yil=2024,
        konu='Yoğun Bakım',
        aciklama='Ppeak ve Pplat ayırıcı tanısı, driving pressure (ΔP < 15 cmH2O) hesabı ve bireyselleştirilmiş PEEP titrasyon yöntemleri.',
    ),
    dict(
        baslik='2024 Yeni Küresel ARDS Tanı Kriterleri',
        dosya='2024-yeni-kuresel-ards-tani-kriterleri.pdf',
        kaynak='Küresel Uzlaşı (Matthay et al.)',
        yil=2024,
        konu='Yoğun Bakım',
        aciklama='Entübe, entübe olmayan (HFNO/NIV) ve kaynak sınırlı gruplar için PaO2/FiO2, SpO2/FiO2 ve akciğer USG (LUS) tanı ölçütleri.',
    ),
    dict(
        baslik='Malign Hipertermi (MH): Güncel Kılavuz Özeti',
        dosya='malign-hipertermi-guncel-kilavuz-ozeti.pdf',
        kaynak='EMHG',
        yil=2026,
        konu='Anesteziyoloji',
        aciklama='Tetikleyiciler, erken/geç klinik bulgular, dantrolen doz şeması, sekonder komplikasyonlar ve MH duyarlılık araştırması (IVCT/genetik).',
    ),
    dict(
        baslik='Zor Havayolu ve Zor Entübasyon Kılavuzu',
        dosya='zor-havayolu-ve-zor-entubasyon-kilavuzu.pdf',
        kaynak='ASA · DAS',
        yil=2022,
        konu='Anesteziyoloji',
        aciklama='Zor entübasyon öngörü kriterleri, LEMON ölçeği, Plan A–D algoritması, eFONA ve uyanık entübasyon/ekstübasyon stratejisi.',
    ),
    dict(
        baslik='Lokal Anestezik Sistemik Toksisitesi (LAST) Yönetimi',
        dosya='lokal-anestezik-sistemik-toksisitesi-last-yonetimi.pdf',
        kaynak='ASRA',
        yil=2021,
        konu='Anesteziyoloji',
        aciklama='SSS/KVS bulguları, nöbet ve arrest modifikasyonları, %20 intravenöz lipid emülsiyonu dozaj tablosu ve resüsitasyon sonrası izlem.',
    ),
    dict(
        baslik='Preeklampsi: Tanı Kriterleri, Tedavi ve Anestezi Yönetimi',
        dosya='preeklampsi-tani-tedavi-ve-anestezi-yonetimi.pdf',
        kaynak='ACOG · SOAP',
        yil=2020,
        konu='Anesteziyoloji',
        aciklama='Şiddetli preeklampsi kriterleri, antihipertansif ve magnezyum sülfat protokolü, trombosit eşiği ve nöraksiyel/genel anestezi seçimi.',
    ),
    dict(
        baslik='Akciğer Volümleri, Kapasiteleri ve Spirogram Grafiği',
        dosya='akciger-volumleri-kapasiteleri-ve-spirogram-grafigi.pdf',
        kaynak='Solunum Fizyolojisi Özeti',
        yil=2024,
        konu='Anesteziyoloji',
        aciklama='4 temel akciğer volümü, 4 akciğer kapasitesi, spirogram grafiği, normal değerler ve obstrüktif/restriktif değişimler.',
    ),
    dict(
        baslik='İntrakraniyal Cerrahide Preoperatif ve İntraoperatif Yönetim',
        dosya='intrakraniyal-cerrahide-preoperatif-intraoperatif-yonetim.pdf',
        kaynak='SNACC · BTF · ERAS',
        yil=2021,
        konu='Anesteziyoloji',
        aciklama='CPP/MAP ve PaCO2 hedefleri, TİVA/inhalasyon seçimi, ozmoterapi (mannitol/hipertonik salin) ve venöz hava embolisi yönetimi.',
    ),
    dict(
        baslik='Masif Transfüzyon Protokolü (MTP) ve Replasman Kılavuzu',
        dosya='masif-transfuzyon-protokolu-mtp-ve-replasman.pdf',
        kaynak='Avrupa Travma Kılavuzu · BSH',
        yil=2023,
        konu='Yoğun Bakım',
        aciklama='MTP aktivasyon eşikleri, 1:1:1 oranında kan bileşeni replasmanı, fibrinojen/TXA hedefleri ve acil 0 grubu sonrası ABO geçiş kuralları.',
    ),
    dict(
        baslik="YBÜ'de Weaning (Mekanik Ventilasyondan Ayırma) Kılavuzu",
        dosya='ybu-weaning-mekanik-ventilasyondan-ayirma.pdf',
        kaynak='ATS/ACCP · WIND · ERS/ESICM',
        yil=2022,
        konu='Yoğun Bakım',
        aciklama='WIND sınıflaması, SBT hazırlık ve başarısızlık kriterleri, kaf kaçağı testi ve ekstübasyon sonrası HFNO/NIV desteği.',
    ),
    dict(
        baslik='Kan Transfüzyon Reaksiyonları ve Acil Yönetim Kılavuzu',
        dosya='kan-transfuzyon-reaksiyonlari-ve-acil-yonetim.pdf',
        kaynak='BSH · ISBT/IHN · SHOT',
        yil=2023,
        konu='Yoğun Bakım',
        aciklama='Akut ve gecikmiş transfüzyon reaksiyonları, TRALI vs TACO ayırıcı tanısı ve BSH ilk 5 adım müdahale protokolü.',
    ),
    dict(
        baslik='Kardiyak Performans Belirleyicileri ve Hemodinamik Kılavuz',
        dosya='kardiyak-performans-belirleyicileri-ve-hemodinamik-yonetim.pdf',
        kaynak='ESC · ESICM',
        yil=2021,
        konu='Yoğun Bakım',
        aciklama='CO/CI/SV/EF formülleri, preload/afterload/kontraktilite/lüzitropi hedefleri ve dinamik sıvı yanıtlılık testleri (PPV, SVV, PLR, EEOT).',
    ),
]

def cat_href(c, slug, root=''):
    if SECTIONS[slug].get('direct'):
        return f'{root}{slug}/'
    return f'{root}{CAT_PAGE[c]}/' if c in CAT_PAGE else f'{root}{slug}/#{SLUG[c]}'

# Birden çok başlıkta listelenen araçlar (2026-12-19, Enes): asıl yerleri Yoğun Bakım Skorları'dır, oradan silinmez;
# Anestezi Skorları listesinin sonuna da eklenir. Araç sayfası tektir (aynı /asistan/#c-... adresi); hesaplayıcı
# sayıları ve arama dizini 'calc' alanına göre tekilleştirildiği için çift sayılmaz.
# Biçim: başlık -> [(katalog, [giriş kimlikleri, sırayla], o başlıktaki kategori)]
SHARED = {
    'anestezi-skorlari': [('ICU_CATALOG', ['bromage', 'ramsay', 'sas', 'aldrete'], 'scores')],
}

for slug, s in SECTIONS.items():
    s['slug'] = slug
    s['items'], s['groups'] = [], []
    for cat_name, ord_name in s['srcs']:
        items = [x for x in catalog(cat_name) if x['cat'] in s.get('only', COL) and x['cat'] not in s.get('skip', ())]
        s['items'] += items
        for c in order(ord_name) + [c for c in CAT_OVERRIDE.values() if c not in order(ord_name)]:
            g = [x for x in items if x['cat'] == c]
            if g:
                s['groups'].append((c, g))
    for cat_name, ids, c in SHARED.get(s['slug'], ()):
        by_id = {x['id']: x for x in catalog(cat_name)}
        shared = [dict(by_id[i], cat=c) for i in ids]
        s['items'] += shared
        s['groups'] = [(gc, g + shared) if gc == c else (gc, g) for gc, g in s['groups']]
    for c, extra in EXTRA.get(s['key'] + ':' + s['title'], []):
        s['items'] += extra
        s['groups'].append((c, extra))
    s['ready'] = [x for x in s['items'] if x['calc']]

def t(key, default=''):
    return UI.get(key, default)

def tool_href(x, root):
    return root + (x['href'] if x.get('href') else 'asistan/#c-' + x['calc'])

def tool_card(x, root):
    c, cs = COL[x['cat']]
    title, sub = t(f"catalog.{x['id']}.title"), t(f"catalog.{x['id']}.subtitle")
    q = E(' '.join([title, sub, t(f"catalog.{x['id']}.keywords"), t('category.' + x['cat'])]))
    inner = f'<span class="ti">{icon(x["icon"])}</span><span><b>{E(title)}</b><small>{E(sub)}</small></span>'
    if x['calc']:
        return f'<a class="tool" href="{tool_href(x, root)}" style="--c:{c};--cs:{cs}" data-q="{q}">{inner}{icon("arrow-right", "ic go")}</a>'
    return ''  # Hazır olmayan araç yayında gösterilmez (yarım/"yakında" görünümü olmasın).

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap">')
DESKTOP = ('<script>/* Telefonda "Masaüstü siteyi iste" seçildiğinde geniş düzeni göster */(function(){var n=navigator,m=document.querySelector(\'meta[name="viewport"]\');'
           'if(m&&!/Mobi|Android|iPhone|iPad|iPod/.test(n.userAgent)&&n.maxTouchPoints>0&&Math.min(screen.width,screen.height)<600)m.setAttribute(\'content\',\'width=1200, viewport-fit=cover\')})()</script>')

# Cloudflare Web Analytics (çerezsiz ziyaretçi sayımı). Jeton: Cloudflare panosu > Analytics & Logs > Web Analytics > anestezim.com.
# /asistan/index.html bu üreticiyle üretilmez; jeton değişirse oradaki satırı da güncelleyin.
CF_BEACON_TOKEN = '9d041540af71491589e5d1371675e405'
BEACON = ("<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{\"token\": \"%s\"}'></script><!-- End Cloudflare Web Analytics -->" % CF_BEACON_TOKEN) if CF_BEACON_TOKEN else ''

# Google AdSense yayıncı kimliği (ör. 'ca-pub-1234567890123456'). Boşken reklamla ilgili hiçbir şey üretilmez.
# Doldurulunca: <meta name="google-adsense-account"> (site doğrulaması, çerez kullanmaz) ve ads.txt üretilir;
# reklam komut dosyası ise yalnızca assets/js/consent.js içinde, ziyaretçi "Kabul et" dedikten sonra yüklenir.
# /asistan/index.html bu üreticiyle üretilmez; kimliği oradaki consent.js etiketine de yazın.
ADSENSE_CLIENT = 'ca-pub-3884088250577166'
ADSENSE_META = f'<meta name="google-adsense-account" content="{ADSENSE_CLIENT}">' if ADSENSE_CLIENT else ''

def consent_tags(root):
    r = root or './'
    return (f'<link rel="stylesheet" href="{root}assets/css/consent.css">\n'
            f'<script src="{root}assets/js/consent.js" data-root="{r}" data-adsense-client="{ADSENSE_CLIENT}" defer></script>')

SITE = 'https://anestezim.com/'
# Arama sonuçlarında görünen <title> ve açıklama (sayfadaki görünür başlığı değiştirmez). Anahtar: canonical yol.
# Yalnızca sayfada gerçekten bulunan içeriği anlatın; yeni tıbbi bilgi yazmayın.
SEO = {
    '': ('Anestezim — Anestezi ve Yoğun Bakım Hesaplayıcıları',
         'Anestezi ve yoğun bakım için doz hesaplayıcıları, klinik skorlar, kan gazı analizi, antikoagülan hastada blok zamanlaması ve PDF kılavuzlar tek yerde.'),
    'anestezi/': ('Anestezi Doz Hesaplayıcıları ve Araçlar — Anestezim',
                  'Ameliyathanede ilaç doz hesaplayıcıları, havayolu değerlendirmesi ve acil durum araçları; her araç doğrudan hesaplayıcıya açılır.'),
    'yogun-bakim/': ('Yoğun Bakım Hesaplayıcıları ve İnfüzyon Dozları — Anestezim',
                     'İnfüzyon doz hesaplamaları, sıvı–elektrolit, solunum ve renal replasman hesaplayıcıları; yoğun bakımda hızlı erişim.'),
    'kan-gazi/': ('Kan Gazı Analizi ve Yorumlama — Anestezim',
                  'Arter kan gazı sonuçlarının adım adım çözümlenmesi: 6 adımlı Boston yaklaşımı, anyon açığı, Winters formülü, delta oranı ve Stewart yöntemi.'),
    'rejyonel/': ('Rejyonel Anestezi: Blok Zamanlaması, LA Dozu, LAST — Anestezim',
                  'Antitrombotik ilaç alan hastada blok zamanlaması, lokal anestezik doz hesaplayıcı ve LAST (lokal anestezik sistemik toksisitesi) protokolü.'),
    'blok-zamanlama/': ('Antikoagülan Hastada Spinal ve Blok Zamanlaması — Anestezim', None),
    'rejyonel/lokal-anestezik-doz/': ('Lokal Anestezik Doz Hesaplayıcı (mg ve mg/kg) — Anestezim',
                                      'Lokal anestezik konsantrasyon ve hacminden toplam miligram ve mg/kg hesabı; yalnızca hasta kilosu ile.'),
    'ybu-kalori-protein/': ('YBÜ Kalori-Protein Hesaplama Aracı (Enteral Beslenme) — Anestezim',
                            'Enteral, oral ve modüler beslenme ürünlerinden alınan günlük kalori ve proteini hesaplayın; mevcut, ideal (Devine) veya düzeltilmiş ağırlığa göre kg başına hedefle karşılaştırın.'),
    'rejyonel/last-protokolu/': ('LAST Protokolü ve Lipid Emülsiyonu Dozu — Anestezim', None),
    'intraoperatif-sivi/': ('İntraoperatif Sıvı Hesabı: İdame Sıvı ve Açık Kaybı — Anestezim',
                            '4-2-1 kuralına göre saatlik idame sıvı, açlık defisiti ve cerrahi alan kaybı hesaplayıcısı.'),
    'kanama-tolerans/': ('Kanama Tolerans Hesaplayıcı: İzin Verilen Kan Kaybı — Anestezim',
                         'Tahmini kan hacmi ve hedef hematokrite göre izin verilen kan kaybı ve transfüzyon eşiği hesaplayıcısı.'),
    'anestezi-skorlari/': ('Anestezi Skorları: LEMON, MACOCHA, El-Ganzouri — Anestezim',
                           'Zor havayolu öngörüsü için LEMON, MACOCHA, Wilson risk skoru ve El-Ganzouri (SARI) hesaplayıcıları.'),
    'yogun-bakim-skorlari/': ('Yoğun Bakım Skorları: SOFA, APACHE II, qSOFA — Anestezim',
                              'SOFA, SOFA-2, qSOFA, APACHE II, NEWS2, CAM-ICU, CPOT, mNUTRIC ve diğer yoğun bakım skorlarının hesaplayıcıları.'),
    'kilavuzlar/': ('Anestezi ve Yoğun Bakım Kılavuzları (PDF) — Anestezim',
                    'Morbid obezite, yaşlı hasta farmakolojisi, ARDS, PADIS, postpartum kanama ve diğer konularda anestezi ve yoğun bakım kılavuzları, PDF olarak.'),
}
# Ana sayfadaki yapılandırılmış veri: yalnızca sitede açıkça yazan bilgiler.
JSONLD = json.dumps({'@context': 'https://schema.org', '@graph': [
    {'@type': 'WebSite', '@id': SITE + '#site', 'name': 'Anestezim', 'url': SITE, 'inLanguage': 'tr-TR',
     'publisher': {'@id': SITE + '#yazar'}},
    {'@type': 'Person', '@id': SITE + '#yazar', 'name': 'Dr. Enes Hopan', 'jobTitle': 'Asistan Dr.', 'url': SITE},
]}, ensure_ascii=False)

def head(title, desc, root, canon, noindex=False):
    if not noindex and canon in SEO:
        title, desc = SEO[canon][0], SEO[canon][1] or desc
    url = SITE + canon
    return f'''<!doctype html>
<html lang="tr" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
{DESKTOP}
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#F8FAFD">
{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{url}">'}
<meta property="og:type" content="website"><meta property="og:site_name" content="Anestezim"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:locale" content="tr_TR">{'' if noindex else f'<meta property="og:url" content="{url}">'}
<meta name="twitter:card" content="summary"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}">
{f'<script type="application/ld+json">{JSONLD}</script>' if canon == '' and not noindex else ''}
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/assets/img/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="apple-mobile-web-app-title" content="Anestezim"><meta name="application-name" content="Anestezim">
{FONTS}
<link rel="stylesheet" href="{root}assets/css/tokens.css">
<link rel="stylesheet" href="{root}assets/css/site.css">
<link rel="stylesheet" href="{root}assets/css/palette.css">
<link rel="stylesheet" href="{root}assets/css/nav-dd.css">
{consent_tags(root)}
{ADSENSE_META}
<script>document.documentElement.className='js';try{{var _t=localStorage.getItem('theme');if(_t==='dark'||_t==='light')document.documentElement.setAttribute('data-theme',_t)}}catch(e){{}}</script>
<script src="{root}assets/js/site.js" defer></script>
<script src="{root}assets/js/nav-dd.js" defer></script>
<script src="{root}assets/js/search.js" data-root="{root}" defer></script>
{BEACON}
</head>
<body>
<!-- Bu dosya tools/build.py ile üretilir; elle düzenlemeyin. -->
<a class="skip" href="#icerik">İçeriğe geç</a>
'''

# Üst menüde Kılavuzlar'ın solunda duran, fareyle üzerine gelince (dokunmatikte dokununca) aşağı açılan ana başlıklar.
# Panel içeriği sol listedeki açılır panelle (fly) aynıdır. /asistan/index.html'deki menüye de aynı HTML yazılır.
NAV_DD = ['anestezi', 'yogun-bakim']

def nav_dd(root, current=None):
    out = []
    for sl in NAV_DD:
        sec = SECTIONS[sl]
        on = current == sl or (current in SECTIONS and SECTIONS[current].get('parent') == sl)
        panel = fly(sl, sec, root).replace('<div class="fly', '<div class="fly ndd-p', 1)
        out.append(f'      <li class="ndd {sec["key"]}"><a class="ndd-t" href="{root}{sl}/" aria-haspopup="true" aria-expanded="false"'
                   f'{" aria-current=\"page\"" if on else ""}>{E(sec["title"])}{icon("chevron-down", "ic ndd-c")}</a>{panel}</li>')
    # Mobil (☰) menüde sitedeki diğer tüm ana başlıklar da listelenir (Enes, 2026-12-19); masaüstü üst menüde gizli (nav-dd.css .ndd-m)
    for sl, sec in top_sections():
        if sl in NAV_DD:
            continue
        on = current == sl
        f = fly(sl, sec, root)
        cur = ' aria-current="page"' if on else ''
        if f:
            out.append(f'      <li class="ndd ndd-m {sec["key"]}"><a class="ndd-t" href="{main_href(sl, sec, root)}" aria-haspopup="true" aria-expanded="false"{cur}>'
                       f'{E(sec["title"])}{icon("chevron-down", "ic ndd-c")}</a>{f.replace("<div class=\"fly", "<div class=\"fly ndd-p", 1)}</li>')
        else:
            out.append(f'      <li class="ndd-m {sec["key"]}"><a href="{main_href(sl, sec, root)}"{cur}>{E(sec["title"])}</a></li>')
    return '\n'.join(out)

# Bantta eşit boyutlu karolara sığmayan uzun başlıkların kısa adları (tam ad aria-label/title'da kalır)
HBAR_SHORT = {'blok-zamanlama': 'Blok Zamanlama', 'kanama-tolerans': 'Kanama Toleransı', 'ybu-kalori-protein': 'YBÜ Kalori-Protein'}

def hbar(root, current=None):
    """Başlık bandı (2026-12-19, Enes): sitedeki tüm başlıklar üst menünün hemen altında yan yana, sığmazsa alt satıra
    sarar. Eski sol 'Ana başlıklar' listesinin ve üst menü bağlantılarının yerini alır (ana sayfa ve bölüm sayfaları).
    Paneli olan başlıklar masaüstünde fareyle, dokunmatikte dokununca kategori + araç panelini (fly) açar."""
    home = root or './'
    lis = []
    for sl, sec in top_sections():
        on = current == sl or (current in SECTIONS and SECTIONS[current].get('parent') == sl)
        f = fly(sl, sec, root)
        short = HBAR_SHORT.get(sl)
        lab = f' aria-label="{E(sec["title"])}" title="{E(sec["title"])}"' if short else ''
        lis.append(f'<li class="hb {sec["key"]}"><a class="hb-t" href="{main_href(sl, sec, root)}"{lab}{" aria-current=\"page\"" if on else ""}>'
                   f'<span class="sd">{icon(sec["icon"])}</span><span class="nm">{E(short or sec["title"])}</span>'
                   f'{icon("chevron-down", "ic hb-c") if f else ""}</a>{f}</li>')
    for h, l, ic, k in ((f'{root}kilavuzlar/', 'Kılavuzlar', 'book-open', 'kilavuzlar'), (f'{home}#hakkinda', 'Hakkında', 'user', None),
                        (f'{root}iletisim/', 'İletişim', 'mail', 'iletisim')):
        lis.append(f'<li class="hb site"><a class="hb-t" href="{h}"{" aria-current=\"page\"" if k and k == current else ""}>'
                   f'<span class="sd">{icon(ic)}</span><span class="nm">{l}</span></a></li>')
    return f'''<nav class="hbar" aria-label="Ana başlıklar">
  <div class="container">
    <ul>
      {chr(10).join(lis)}
    </ul>
    <div class="hb-panel" hidden></div>
  </div>
</nav>
'''

def nav(root, current=None, bar=False):
    """bar=True: başlıklar bantta (hbar) olduğundan üst menü yalnız logo, tema ve aramadan oluşur (çift gösterim yok)."""
    home = root or './'
    # 'Hesaplayıcılar' sekmesi Enes'in isteğiyle kaldırıldı (2026-12-18); /anestezi/ adresi ve sol liste duruyor.
    items = [(f'{root}kilavuzlar/', 'Kılavuzlar', 'kilavuzlar'),
             (f'{home}#hakkinda', 'Hakkında', None), (f'{root}iletisim/', 'İletişim', 'iletisim')]
    cur = current
    lis = nav_dd(root, current) + '\n' + '\n'.join(f'      <li><a href="{h}"{" aria-current=\"page\"" if k and k == cur else ""}>{l}</a></li>' for h, l, k in items)
    moon = '<svg class="ic ic-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>'
    sun = '<svg class="ic ic-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></svg>'
    return f'''<nav class="nav" aria-label="Ana menü" data-open="false">
  <div class="container">
    <a class="brand" href="{home}"><img src="{root}assets/img/logo.svg" alt="" width="44" height="44"><span class="bt"><span>Anestezim<b>.com</b></span><small>Dr. Enes Hopan</small></span></a>
    {'' if bar else f'''<ul id="menu">
{lis}
    </ul>'''}
    <button class="theme-btn" type="button" data-theme-toggle aria-label="Temayı değiştir" title="Açık / Koyu tema">{moon}{sun}</button>
    <button class="search-btn" type="button" data-search-open aria-label="Sitede ara">{icon("search")}<span class="lbl">Ara</span><kbd data-kbd hidden>Ctrl K</kbd></button>
    {'' if bar else f'<button class="menu-btn" type="button" aria-controls="menu" aria-expanded="false" aria-label="Menüyü aç">{icon("list")}</button>'}
  </div>
</nav>
''' + (hbar(root, current) if bar else '')

def footer(root):
    home = root or './'
    def col(*slugs):
        return '\n'.join(f'<li><a href="{root}{sl}/">{E(SECTIONS[sl]["title"])}</a></li>' for sl in slugs)
    return f'''<footer class="site">
  <div class="container">
    <div class="f-grid">
      <div>
        <a class="brand" href="{home}"><img src="{root}assets/img/logo.svg" alt="" width="44" height="44"><span class="bt"><span>Anestezim<b>.com</b></span><small>Dr. Enes Hopan</small></span></a>
        <p>İçerikler genel bilgilendirme amaçlıdır; muayene, tanı ve tedavinin yerini tutmaz. Hesaplayıcılar karar destek amaçlıdır, onaylı bir tıbbi cihaz değildir. Acil durumlarda 112'yi arayın.</p>
      </div>
      <div><h3>{E(SECTIONS['anestezi']['title'])}</h3><ul>{col('anestezi', 'blok-zamanlama', 'rejyonel', 'etkilesim-atlasi', 'intraoperatif-sivi', 'kanama-tolerans', 'anestezi-skorlari')}</ul></div>
      <div><h3>Yoğun Bakım</h3><ul>{col('yogun-bakim', 'yogun-bakim-skorlari', 'kan-gazi', 'ybu-kalori-protein')}</ul></div>
      <div><h3>Site</h3><ul>
        <li><a href="{root}kilavuzlar/">Kılavuzlar</a></li>
        <li><a href="{home}#hakkinda">Hakkında</a></li>
        <li><a href="{root}iletisim/">İletişim</a></li>
        <li><a href="{root}gizlilik/">Gizlilik ve Çerez Politikası</a></li>
        <li><button class="cc-open" type="button" data-consent-open>Çerez tercihleri</button></li></ul></div>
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
def main_href(sl, sec, root):
    """Tek araçlı ana başlık doğrudan hesaplama aracını açar; diğerleri bölüm sayfasını."""
    if not sec.get('direct') and len(sec['ready']) == 1:
        return tool_href(sec['ready'][0], root)
    return f'{root}{sl}/'

def row_count(sl):
    """Sol listedeki sayı: başlığın ve alt başlıklarının benzersiz hazır araçları."""
    return len({x['calc'] for k in [sl] + kids(sl) for x in SECTIONS[k]['ready']})

def fly_details(sec, root):
    gs = [(c, [x for x in es if x['calc']]) for c, es in sec['groups']]
    gs = [(c, es) for c, es in gs if es]
    return ''.join(
        f'<details style="--c:{COL[c][0]};--cs:{COL[c][1]}"><summary><span class="gi">{icon(CAT_ICONS.get(c, "circle-dot"))}</span>{E(t("category." + c))}<em>{len(es)}</em>{icon("chevron-down", "ic chev")}</summary>'
        f'<ul>{"".join("<li><a href=\"" + tool_href(x, root) + "\">" + E(t("catalog." + x["id"] + ".title")) + "</a></li>" for x in es)}</ul></details>'
        for c, es in gs)

def fly_kids(sl, root, current=None):
    """Üst başlığın panelinin altındaki alt başlık blokları (ör. Anesteziyoloji → Yoğun Bakım)."""
    out = ''
    for k in kids(sl):
        ks = SECTIONS[k]
        out += (f'<div class="fly-kid {ks["key"]}"><span class="fly-kid-h">Alt başlık</span>'
                f'<a class="fly-all" href="{root}{k}/"{" aria-current=\"page\"" if k == current else ""}><span class="fk-t">{icon(ks["icon"])}{E(ks["title"])}</span><em>{len(ks["ready"])} araç</em>{icon("arrow-right")}</a>'
                f'{fly_details(ks, root)}</div>')
    return out

def fly(sl, sec, root):
    """Sol listede üzerine gelince/tıklayınca açılan kategori ve araç paneli."""
    if sec.get('direct'):
        return ''
    gs = [(c, [x for x in es if x['calc']]) for c, es in sec['groups']]
    gs = [(c, es) for c, es in gs if es]
    if kids(sl):
        return (f'<div class="fly" role="group" aria-label="{E(sec["title"])} araçları"><a class="fly-all" href="{root}{sl}/">{E(sec["title"])} sayfasına git{icon("arrow-right")}</a>'
                f'{fly_details(sec, root)}{fly_kids(sl, root)}</div>')
    if sum(len(es) for _, es in gs) <= 1:
        return ''  # tek araç: açılır panel yok, bağlantı doğrudan araca/sayfaya gider
    one = len(gs) == 1  # tek kategori: araçlar doğrudan listelenir
    if one:
        c, es = gs[0]
        lis = ''.join('<li><a href="' + tool_href(x, root) + '">' + E(t("catalog." + x["id"] + ".title")) + '</a></li>' for x in es)
        return (f'<div class="fly flat" role="group" aria-label="{E(sec["title"])} araçları"><a class="fly-all" href="{root}{sl}/">{E(sec["title"])} sayfasına git{icon("arrow-right")}</a>'
                f'<ul style="--c:{COL[c][0]};--cs:{COL[c][1]}">{lis}</ul></div>')
    det = ''.join(
        f'<details{" open" if one else ""} style="--c:{COL[c][0]};--cs:{COL[c][1]}"><summary><span class="gi">{icon(CAT_ICONS.get(c, "circle-dot"))}</span>{E(t("category." + c))}<em>{len(es)}</em>{icon("chevron-down", "ic chev")}</summary>'
        f'<ul>{"".join("<li><a href=\"" + tool_href(x, root) + "\">" + E(t("catalog." + x["id"] + ".title")) + "</a></li>" for x in es)}</ul></details>'
        for c, es in gs)
    return (f'<div class="fly" role="group" aria-label="{E(sec["title"])} araçları"><a class="fly-all" href="{root}{sl}/">{E(sec["title"])} sayfasına git{icon("arrow-right")}</a>{det}</div>')

# Kaldırılan kategori anchor'ları: eski bağlantılar yeni ana başlığa yönlenir (ör. /anestezi/#sivi-kan).
LEGACY_HASH = {'anestezi': '<script>if(location.hash===\'#sivi-kan\')location.replace(\'../intraoperatif-sivi/\');</script>\n'}

def section_page(slug, s):
    root = '../'
    ready = len(s['ready'])
    ncat = sum(1 for _, es in s['groups'] if any(x['calc'] for x in es))
    def cats(sec):
        return ''.join(f'<li><a href="#{SLUG[c]}" style="--c:{COL[c][0]};--cs:{COL[c][1]}">{E(t("category." + c))}<em>{sum(1 for x in es if x["calc"])}</em></a></li>'
                       for c, es in sec['groups'] if any(x['calc'] for x in es))
    def kid_link(k):
        ks = SECTIONS[k]
        return (f'<li class="kid {ks["key"]}"><a href="{"#icerik" if k == slug else root + k + "/"}"{" aria-current=\"page\" class=\"on\"" if k == slug else ""}>'
                f'{icon(ks["icon"])}{E(ks["title"])}<em>{len(ks["ready"])}</em></a></li>')
    # Bölüm içi kısayollar (eski sol listenin alt satırları): kategoriler ve alt başlıklar, içerik üstünde yatay çipler
    owner = s.get('parent') or slug
    chips = (cats(s) if len(s['groups']) > 1 else '') + ''.join(kid_link(k) for k in kids(owner))
    if s.get('parent'):
        chips = kid_link(owner).replace(' class="kid', ' class="kid up', 1) + chips
    sec_nav = f'<ul class="sec-cats" aria-label="Bu bölümdeki kategoriler ve alt başlıklar">{chips}</ul>' if chips else ''
    groups = '\n'.join(f'''<div class="group" id="{SLUG[c]}" style="--c:{COL[c][0]};--cs:{COL[c][1]}">
        <div class="group-h"><span class="gi">{icon(CAT_ICONS.get(c, "circle-dot"))}</span><h2>{E(t("category." + c))}</h2><span>{len(res)} araç</span></div>
        <div class="tools">{"".join(tool_card(x, root) for x in res)}</div>
      </div>''' for c, es in s['groups'] if (res := [x for x in es if x['calc']]))
    k = s['key']
    konular = ''
    return head(f"{s['title']} — Anestezim", s['lead'], root, slug + '/') + nav(root, slug, bar=True) + f'''
<main id="icerik">
<header class="page-hero {k}">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="Konum"><a href="../">Ana sayfa</a>{icon("chevron-right")}{f'<a href="../{s["parent"]}/">{E(SECTIONS[s["parent"]]["title"])}</a>' + icon("chevron-right") if s.get("parent") else ""}<span aria-current="page">{E(s["title"])}</span></nav>
    <div class="ph-grid">
      <div>
        <span class="eyebrow">{E(SECTIONS[s["parent"]]["title"]) + " · alt başlık" if s.get("parent") else "Bölüm"}</span>
        <h1>{E(s["title"])}</h1>
        <p class="lead">{E(s["lead"])}</p>
        <div class="ph-actions">
          <a class="btn btn-{k}" href="#{SLUG[s["groups"][0][0]]}">Araçlara git{icon("arrow-right")}</a>
        </div>
      </div>
      <div class="ph-stats"><div><b>{ready}</b><span>hazır araç</span></div><div><b>{ncat}</b><span>kategori</span></div></div>
    </div>
  </div>
</header>

<section aria-label="{E(s["title"])} araçları" style="--c:var(--{k}-ink)">
  <div class="container">
    <div>
      {sec_nav}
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

{konular}
</main>
{LEGACY_HASH.get(slug, '')}''' + footer(root)

# ------------------------------------------------------------------ Ana sayfa
def home_page():
    root = ''
    A, I = SECTIONS['anestezi'], SECTIONS['yogun-bakim']
    unique = {x['calc'] for s in SECTIONS.values() for x in s['ready']} - {'etkilesimAtlasi'}  # Etkileşim Atlası hesaplayıcı sayılmaz
    cats_all = [c for c in COL if any(x['cat'] == c and x['calc'] for s in SECTIONS.values() for x in s['items'])]

    def area(slug):
        s = SECTIONS[slug]
        if len(s['groups']) > 1:
            tags = ''.join(f'<li class="tag" style="--c:{COL[c][0]};--cs:{COL[c][1]}">{E(t("category." + c))}</li>'
                           for c, es in s['groups'] if any(x['calc'] for x in es))
        else:
            c = s['groups'][0][0]
            tags = ''.join(f'<li class="tag" style="--c:{COL[c][0]};--cs:{COL[c][1]}">{E(t("catalog." + x["id"] + ".title"))}</li>' for x in s['ready'][:3])
        big = slug in ('anestezi', 'yogun-bakim')
        return f'''<a class="area {s["key"]}{" big" if big else ""} reveal" href="{slug}/">
        <div class="a-top"><span class="a-ic">{icon(s["icon"])}</span>{icon("arrow-up-right")}</div>
        <h3>{E(s["title"])}</h3>
        <p>{E(s["lead"])}</p>
        <ul aria-label="Öne çıkanlar">{tags}</ul>
        <div class="a-foot"><span class="count">{len(s["ready"])}<small>hazır araç</small></span><span class="link-arrow">Araçlara git{icon("arrow-right")}</span></div>
      </a>'''

    def cat_tile(c):
        links, first = [], None
        for slug, s in SECTIONS.items():
            n = sum(1 for x in s['ready'] if x['cat'] == c)
            if n:
                first = first or cat_href(c, slug)
                links.append(f'<a class="tag" href="{cat_href(c, slug)}" style="--c:{COL[c][0]};--cs:{COL[c][1]}">{E(s["title"])} · {n}</a>')
        return f'''<div class="cat reveal" style="--c:{COL[c][0]};--cs:{COL[c][1]}">
        <span class="c-ic">{icon(CAT_ICONS.get(c, "circle-dot"))}</span>
        <h3><a class="c-main" href="{first}">{E(t("category." + c))}</a></h3>
        <div class="c-links">{"".join(links)}</div>
      </div>'''

    quick_items = [
        ('blok-zamanlama/', 'Blok zamanlama', COL['regional'][0], COL['regional'][1]),
        ('rejyonel/last-protokolu/', 'LAST protokolü', COL['emergency'][0], COL['emergency'][1]),
        ('asistan/#c-norepinephrineInfusion', 'Noradrenalin', COL['vasoactive'][0], COL['vasoactive'][1]),
        ('asistan/#c-sugammadexReversal', 'Sugammadeks', COL['neuromuscular'][0], COL['neuromuscular'][1]),
        ('kan-gazi/', 'Kan gazı', COL['bloodGas'][0], COL['bloodGas'][1]),
        ('kilavuzlar/', 'Kılavuzlar', '#0B7268', '#DDF7F2'),
    ]
    quick = ''.join(f'<a class="tag" href="{u}" style="--c:{c};--cs:{cs}">{E(lbl)}</a>' for u, lbl, c, cs in quick_items)

    def sc_row(cid):
        x = next(x for s in SECTIONS.values() for x in s['items'] if x['id'] == cid)
        c, cs = COL[x['cat']]
        return f'<div class="sc-row"><span class="sc-ic" style="--c:{c};--cs:{cs}">{icon(x["icon"])}</span><span>{E(t("catalog." + cid + ".title"))}<small>{E(t("catalog." + cid + ".subtitle"))}</small></span></div>'

    vc, vcs = COL['vasoactive']
    ic, ics = COL['infusion']
    return head('Anestezim — Anestezi ve Yoğun Bakım', 'Anestezi ve yoğun bakım için hesaplayıcılar, skorlar, hasta bilgilendirme ve mesleki yazılar.', root, '') + nav(root, bar=True) + f'''
<main id="icerik">
<header class="hero">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <div class="hero-grid">
    <div class="reveal">
      <span class="pill"><i>{len(unique)}</i>hesaplayıcı tek yerde</span>
      <h1>Ameliyathaneden yoğun bakıma, <span class="grad">hızlı ve net hesaplar.</span></h1>
      <p class="lead">Anestezi ve yoğun bakım için doz hesaplayıcıları, klinik skorlar ve kan gazı araçları.</p>
      <button class="hero-search" type="button" data-search-open aria-label="Hesaplayıcı ara">{icon("search")}<span>İlaç, skor veya hesaplayıcı ara…</span><kbd data-kbd hidden>Ctrl K</kbd></button>
      <div class="quick"><small>Hızlı erişim:</small>{quick}</div>
      <div class="stats">
        <div><b>{len(unique)}</b><span>hesaplayıcı</span></div>
        <div><b>{len(top_sections())}</b><span>ana başlık</span></div>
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
        <span class="tag" style="--c:{ic};--cs:{ics}">{E(A["title"])}</span>
        <b>{E(t("catalog.propofol.title"))}</b>
        <p>{E(t("catalog.propofol.subtitle"))}</p>
        <svg class="wave" viewBox="0 0 240 42" preserveAspectRatio="none"><path stroke="#0FA89A" d="M0 30h30l5-4 5 4h18l4 6 5-30 5 36 4-12h26l6-6 8 6h30l5-4 5 4h18l4 6 5-30 5 36 4-12h22"/></svg>
      </div>
      <div class="sc-card sc-badge"><i></i>Hasta verisi cihazdan çıkmaz</div>
    </div>
    </div>
  </div>
</header>

<section class="band" aria-labelledby="kat-h">
  <div class="container">
    <div class="section-head reveal"><div>
      <span class="eyebrow" style="--c:var(--icu-ink)">Kategoriler</span>
      <h2 id="kat-h">Kategoriye göre göz atın</h2>
      <p>Her kategori, ilgili başlıktaki araç listesine götürür.</p>
    </div></div>
    <div class="cats">
      {"".join(cat_tile(c) for c in cats_all)}
    </div>
  </div>
</section>

<section aria-label="Bilgilendirme notu">
  <div class="container">
    <aside class="notice reveal" role="note">
      <span class="n-ic">{icon("triangle-alert")}</span>
      <div><strong>Bu sitedeki bilgiler genel bilgilendirme amaçlıdır.</strong>
      <p>Muayene, tanı ve tedavinin yerini tutmaz. Kendi durumunuz için hekiminize danışın. Acil durumlarda 112'yi arayın.</p></div>
    </aside>
  </div>
</section>

<section id="hakkinda" aria-labelledby="hak-h" class="band">
  <div class="container about">
    <div class="reveal">
      <span class="eyebrow">Hakkında</span>
      <h2 id="hak-h">Dr. Enes Hopan</h2>
      <p class="muted"><strong>Asistan Dr.</strong></p>
    </div>
  </div>
  <div class="container apps-wrap reveal">
    <h3>App Store'daki uygulamalarım</h3>
    <div class="apps">
      <a class="app" href="https://apps.apple.com/tr/app/yandal-anestezi-ydus-haz%C4%B1rl%C4%B1k/id6840138145" target="_blank" rel="noopener noreferrer"><img src="assets/img/apps/yandal.png" alt="" width="64" height="64" loading="lazy"><span><b>Yandal Anestezi: YDUS Hazırlık</b><small>Anesteziyoloji yan dal sınavı için bilgi kartları ve sorular</small></span>{icon("arrow-right", "ic go")}</a>
      <a class="app" href="https://apps.apple.com/tr/app/folio-notes-colorful-notebook/id6812507667" target="_blank" rel="noopener noreferrer"><img src="assets/img/apps/folio.png" alt="" width="64" height="64" loading="lazy"><span><b>Folio Notes: Colorful Notebook</b><small>Renkli notlar ve widget'lar</small></span>{icon("arrow-right", "ic go")}</a>
      <a class="app" href="https://apps.apple.com/tr/app/lugat-i-ngilizce-kelime/id6813183074" target="_blank" rel="noopener noreferrer"><img src="assets/img/apps/lugat.png" alt="" width="64" height="64" loading="lazy"><span><b>Lugat: İngilizce Kelime</b><small>İngilizce kelime ve akademik tıbbi İngilizce</small></span>{icon("arrow-right", "ic go")}</a>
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
        <div class="c-item"><small>E-posta</small><a href="mailto:eneshopan@outlook.com">eneshopan@outlook.com</a></div>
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


# ---------------------------------------------------------------- Rejyonel araç sayfaları
# İçerik, metinler, dozlar ve kaynaklar eneshopan-ai/claude-i-in/blok-atlasi (Tools.tsx, references.ts) dosyalarından
# değiştirilmeden alınmıştır. Burada yeni tıbbi içerik yazılmaz.
REF = {
    'rosenberg2004': ('Rosenberg PH, Veering BT, Urmey WF. Maximum recommended doses of local anesthetics: a multifactorial concept. Reg Anesth Pain Med. 2004;29(6):564–575.', 'https://doi.org/10.1016/j.rapm.2004.08.003'),
    'neal2018': ('Neal JM, Barrington MJ, Fettiplace MR, et al. The Third American Society of Regional Anesthesia and Pain Medicine Practice Advisory on Local Anesthetic Systemic Toxicity: executive summary 2017. Reg Anesth Pain Med. 2018;43(2):113–123.', 'https://rapm.bmj.com/content/43/2/113'),
    'barrington2013': ('Barrington MJ, Kluger R. Ultrasound guidance reduces the risk of local anesthetic systemic toxicity following peripheral nerve blockade. Reg Anesth Pain Med. 2013;38(4):289–299.', 'https://rapm.bmj.com/content/38/4/289'),
    'neal2021': ('Neal JM, Neal EJ, Weinberg GL. American Society of Regional Anesthesia and Pain Medicine Local Anesthetic Systemic Toxicity checklist: 2020 version. Reg Anesth Pain Med. 2021;46(1):81.', 'https://rapm.bmj.com/content/46/1/81'),
}

def tool_page(slug, title, lead, body, script='', wide=False, direct=False, key='anes', eyebrow='Rejyonel Anestezi'):
    root = '../' if direct else '../../'
    crumb = '' if direct else f'<a href="../">Rejyonel Anestezi</a>{icon("chevron-right")}'
    home_href = '../' if direct else '../../'
    return head(f'{title} — Anestezim', lead, root, slug + '/') + nav(root, slug.split('/')[0]) + f"""
<main id="icerik">
<header class="page-hero {key}">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="Konum"><a href="{home_href}">Ana sayfa</a>{icon("chevron-right")}{crumb}<span aria-current="page">{E(title)}</span></nav>
    <span class="eyebrow">{E(eyebrow)}</span>
    <h1>{E(title)}</h1>
    <p class="lead">{E(lead)}</p>
  </div>
</header>
<section style="--c:var(--{key}-ink)">
  <div class="container tool-page{' wide' if wide else ''}">
{body}
  </div>
</section>
</main>
""" + footer(root).replace('</body>', script + '</body>')

def cite(k): return f'<a href="{REF[k][1]}" target="_blank" rel="noopener noreferrer">'

def local_dose_page():
    agents = ['Bupivakain', 'Levobupivakain', 'Ropivakain', 'Lidokain', 'Mepivakain', 'Prilokain']
    opts = ''.join(f'<option{" selected" if a == "Ropivakain" else ""}>{a}</option>' for a in agents)
    body = f"""    <section class="card calc" id="hesap">
      <h2>Lokal anestezik doz hesaplayıcı</h2>
      <p class="muted">Konsantrasyon ve hacimden toplam miligram ve mg/kg hesaplar. Bilateral bloklarda dozlar toplanır. Yalnızca kilo gerekir; yaş ve boy istenmez.</p>
      <div class="form-grid">
        <div class="field"><label for="agent">Ajan</label><select id="agent">{opts}</select></div>
        <div class="grid-2">
          <div class="field"><label for="pct">Konsantrasyon (%)</label><input id="pct" inputmode="decimal" value="0.375" autocomplete="off"></div>
          <div class="field"><label for="vol">Hacim / taraf (mL)</label><input id="vol" inputmode="decimal" value="20" autocomplete="off"></div>
        </div>
        <div class="grid-2">
          <div class="field"><label for="kg">Ağırlık (kg)</label><input id="kg" inputmode="decimal" value="70" autocomplete="off"></div>
          <div class="field"><span class="lbl" id="sd-l">Taraf</span>
            <div class="seg" role="group" aria-labelledby="sd-l"><button type="button" data-sides="1" aria-pressed="true">Tek</button><button type="button" data-sides="2" aria-pressed="false">Bilateral</button></div></div>
        </div>
      </div>
      <div class="result" aria-live="polite">
        <div class="metric"><span>Toplam doz</span><b id="r-mg">—</b><span id="r-sub">değerleri girin</span></div>
        <div class="metric"><span>Ağırlığa göre</span><b id="r-kg">—</b><span>mg/kg</span></div>
      </div>
      <div class="callout warn"><strong>Sabit bir "maksimum doz" yoktur</strong>
        Ders kitaplarındaki maksimum doz önerileri kanıta dayalı değildir; güvenli doz bloğun yerine (emilim hızı) ve hastaya ait faktörlere (yaş, kalp/karaciğer/böbrek fonksiyonu, gebelik, kas kütlesi) göre belirlenmelidir. Kurumunuzun protokolünü esas alın. {cite('rosenberg2004')}Rosenberg ve ark., 2004</a></div>
      <p class="muted small">Formül: mg/mL = % × 10; toplam mg = mg/mL × hacim × taraf sayısı; mg/kg = toplam mg ÷ ağırlık. Kaynak: <a href="{REF['rosenberg2004'][1]}" target="_blank" rel="noopener noreferrer">{E(REF['rosenberg2004'][0])}</a></p>
      <p><a class="btn btn-ghost" href="../last-protokolu/">LAST protokolü{icon("arrow-right")}</a></p>
    </section>"""
    script = '<script src="../../assets/js/regional.js" defer></script>'
    return tool_page('rejyonel/lokal-anestezik-doz', 'Lokal anestezik doz hesaplayıcı', 'Konsantrasyon ve hacimden toplam miligram ve mg/kg, yalnızca kilo ile.', body, script)

def last_page():
    steps = ['Enjeksiyonu durdur, yardım çağır.', 'Lipid emülsiyonunu (%20) ve LAST kitini iste.',
             'Havayolu yönetimi: %100 oksijen ile ventilasyon; hipoksi ve asidozu önle.',
             'Nöbet kontrolü: benzodiazepin tercih edilir. Kardiyovasküler instabilite varsa propofolden kaçın.',
             'Kardiyak arrestte KPR başlat; epinefrini düşük dozlarda (≤1 µg/kg) kullan; vazopressin, kalsiyum kanal blokerleri, beta blokerler ve lokal anesteziklerden kaçın.',
             'Lipid emülsiyonu bolus ve infüzyonunu başlat (aşağıdaki doz tablosu).',
             'En yakın kardiyopulmoner bypass / ECMO olanağı olan merkezi bilgilendir.',
             'İzlem: kardiyovasküler olay sonrası en az 4–6 saat, yalnızca sınırlı SSS bulguları sonrası en az 2 saat.']
    chk = ''.join(f'<li><label><input type="checkbox"><span>{E(x)}</span></label></li>' for x in steps)
    refs = ''.join(f'<li><span class="n">{i+1}</span><span>{E(REF[k][0])}<br><a class="verify" href="{REF[k][1]}" target="_blank" rel="noopener noreferrer">Doğrula</a></span></li>'
                   for i, k in enumerate(['neal2018', 'barrington2013', 'neal2021']))
    body = f"""    <div class="callout danger"><strong>Acil durum</strong> Bu sayfa kurumunuzun LAST protokolünün ve ASRA kontrol listesinin yerine geçmez; hızlı başvuru içindir.</div>
    <div class="card prose">
      <h2>Belirti ve bulgular</h2>
      <ul>
        <li>SSS: perioral uyuşma, metalik tat, kulak çınlaması, ajitasyon, konfüzyon, nöbet, bilinç kaybı.</li>
        <li>Kardiyovasküler: başlangıçta hipertansiyon/taşikardi; ardından bradikardi, hipotansiyon, ileti bozuklukları, ventriküler aritmi, asistoli.</li>
        <li>Güncel olgu bildirimleri gecikmiş başlangıca doğru bir eğilim gösterir (ultrason rehberliği, infiltrasyon teknikleri ve sürekli infüzyonlar); küçük vücut yapısı ve sarkopeni riski artırır.<sup class="cite">{cite('neal2018')}1</a></sup></li>
      </ul>
      <h2>Yönetim kontrol listesi</h2>
      <ul class="checklist">{chk}</ul>
      <h2>%20 lipid emülsiyonu</h2>
      <dl class="facts">
        <div class="fact"><dt>&gt; 70 kg</dt><dd>100 mL bolus (2–3 dk), ardından 200–250 mL infüzyon (15–20 dk)</dd></div>
        <div class="fact"><dt>&lt; 70 kg</dt><dd>1,5 mL/kg bolus (yağsız vücut ağırlığı, 2–3 dk), ardından 0,25 mL/kg/dk infüzyon</dd></div>
        <div class="fact"><dt>Stabil değilse</dt><dd>Bolus 1–2 kez tekrarlanabilir, infüzyon hızı iki katına çıkarılabilir. Toplam üst sınır yaklaşık 12 mL/kg.</dd></div>
      </dl>
      <p class="muted">Propofol lipid emülsiyonunun yerine kullanılamaz.</p>
      <h2>Önleme</h2>
      <ul>
        <li>Bloğa ve hastaya uygun en düşük etkili doz; aspirasyon ve fraksiyone enjeksiyon; enjeksiyon sırasında ve sonrasında hasta ile iletişim ve monitörizasyon.</li>
        <li>Ultrason rehberliği: ANZ bölgesel anestezi kayıt verilerinde (25.336 periferik blok) LAST sıklığı 1000 blokta 0,87 bulunmuş ve ultrason kullanımı daha düşük LAST sıklığıyla ilişkili saptanmıştır.<sup class="cite">{cite('barrington2013')}2</a></sup></li>
      </ul>
      <h2>Kaynakça</h2>
      <ol class="ref-list">{refs}</ol>
      <p class="muted small">Yönetim adımları ve lipid dozları ASRA LAST kontrol listesinin 2020 sürümüne (kaynak 3) dayanır; resmi kontrol listesi ASRA tarafından eğitim ve klinik kullanım için ücretsiz yayımlanmaktadır.</p>
      <p><a class="btn btn-ghost" href="../lokal-anestezik-doz/">Lokal anestezik doz hesaplayıcı{icon("arrow-right")}</a></p>
    </div>"""
    return tool_page('rejyonel/last-protokolu', 'LAST protokolü', 'Lokal anestezik sistemik toksisitesi: tanı, lipid emülsiyonu dozları, resüsitasyon değişiklikleri.', body)


def blok_zamanlama_page():
    ek = lambda k: REF[k]
    body = f"""    <div id="bz" class="bz">
      <div class="bz-col bz-sonuc">
        <div id="bz-hero"></div>
        <section class="card" aria-labelledby="bz-il-h">
          <div class="bz-bas"><h2 id="bz-il-h">Kullandığı ilaçlar <span class="bz-say" id="bz-say"></span></h2><div class="bz-bas-btn"><button type="button" class="btn btn-ghost" id="bz-sifirla-ust" data-sifirla hidden>Sıfırla</button><button type="button" class="btn btn-anes" data-ilac-ekle>İlaç ekle</button></div></div>
          <div id="bz-ekle" class="bz-ekle" hidden>
            <div class="bz-bas"><h3>İlaç ekle</h3><button type="button" class="btn btn-ghost" data-kapat>Kapat</button></div>
            <div id="bz-ekle-icerik"></div>
          </div>
          <div id="bz-liste"></div>
        </section>
      </div>
      <div class="bz-col bz-form">
        <section class="card" aria-labelledby="bz-g-h">
          <h2 id="bz-g-h">Planlanan girişim</h2>
          <div id="bz-girisim" class="bz-girisim"></div>
          <p class="muted small" id="bz-girisim-not"></p>
        </section>
        <section class="card" aria-labelledby="bz-h-h">
          <h2 id="bz-h-h">Hasta</h2>
          <div class="grid-3">
            <div class="field"><label for="bz-yas">Yaş (yıl)</label><input id="bz-yas" inputmode="decimal" autocomplete="off" value="45" placeholder="45"></div>
            <div class="field"><label for="bz-kilo">Kilo (kg)</label><input id="bz-kilo" inputmode="decimal" autocomplete="off" value="75" placeholder="75"></div>
            <div class="field"><label for="bz-kre">Kreatinin (mg/dL)</label><input id="bz-kre" inputmode="decimal" autocomplete="off" placeholder="1,0"></div>
          </div>
          <div class="bz-satir"><span>Cinsiyet</span><div id="bz-cins"></div></div>
          <div id="bz-klerens" class="bz-klerens"></div>
          <div class="bz-satir"><span>INR</span><div id="bz-inr"></div></div>
          <div class="bz-satir"><span>Trombosit</span><div id="bz-trom"></div></div>
          <p class="muted small">Yaş, kilo ve kreatinin yalnızca kreatinin klerensi (Cockcroft-Gault) ve kg başına doz eşikleri içindir. Değiştirilmezse yaş 45, kilo 75 kg kullanılır; kreatinin girilmezse klerens normal kabul edilir.</p>
          <p><button type="button" class="btn btn-ghost" data-sifirla>Sıfırla</button></p>
        </section>
      </div>
    </div>
    <aside class="callout warn"><strong>Hasta verisi cihazınızdan çıkmaz.</strong> Hesap tamamen tarayıcınızda yapılır; girdiğiniz bilgiler sunucuya gönderilmez, çerez ya da yerel depoya kaydedilmez. Sayfa kapatılınca silinir.</aside>
    <aside class="callout"><strong>Klinik kararın yerine geçmez.</strong> Bireysel risk-yarar değerlendirmesi hekime aittir. Kılavuzlar bakım standardını tanımlamaz; bireysel risk-yarar değerlendirmesi, kurum protokolleri ve hastanın tromboz riski hekim tarafından değerlendirilmelidir. Motor yalnızca ESAIC/ESRA 2022 kılavuzunu uygular; eksik veri girildiğinde daha uzun güvenli aralığı seçer ve uyarı verir.</aside>
    <section class="card prose" aria-labelledby="bz-k-h">
      <h2 id="bz-k-h">Kaynaklar</h2>
      <h3>Kararların dayandığı kılavuz</h3>
      <p>Kietaibl S, Ferrandis R, Godier A, et al. Regional anaesthesia in patients on antithrombotic drugs: Joint ESAIC/ESRA guidelines. Eur J Anaesthesiol. 2022;39(2):100–132. <a href="https://doi.org/10.1097/EJA.0000000000001600" target="_blank" rel="noopener noreferrer">doi:10.1097/EJA.0000000000001600</a></p>
      <p class="muted small">Aralıklar Tablo 1–4 ve R1–R19'dan alınmıştır. Her sonuç kartında ilgili tablo ve öneri numarası ile kanıt düzeyi gösterilir.</p>
      <h3>Hesaplamalar</h3>
      <p>Cockcroft DW, Gault MH. Prediction of creatinine clearance from serum creatinine. Nephron. 1976;16(1):31–41. <a href="https://doi.org/10.1159/000180580" target="_blank" rel="noopener noreferrer">doi:10.1159/000180580</a></p>
      <p class="muted small">Kreatinin klerensi: [(140 − yaş) × kilo] / (72 × kreatinin), kadında × 0,85. Enoksaparin: 1 mg = 100 IU anti-Xa (Clexane ürün bilgisi, bölüm 2).</p>
      <h3>Karşılaştırma için</h3>
      <p>Kopp SL, Vandermeulen E, McBane RD, Perlas A, Leffert L, Horlocker T. Regional anesthesia in the patient receiving antithrombotic or thrombolytic therapy: American Society of Regional Anesthesia and Pain Medicine Evidence-Based Guidelines (fifth edition). Reg Anesth Pain Med. 2026;51(11):1233–1261. <a href="https://doi.org/10.1136/rapm-2024-105766" target="_blank" rel="noopener noreferrer">doi:10.1136/rapm-2024-105766</a></p>
      <p class="muted small">ASRA 5. baskının tam metni doğrulanmadığı için bu aracın kararlarında kullanılmaz.</p>
    </section>"""
    script = '<script src="../assets/js/antikoagulan.js"></script><script src="../assets/js/blok-zamanlama.js"></script>'
    return tool_page('blok-zamanlama', 'Kan sulandırıcıya göre Spinal veya blok yapalım mı?', 'Hastanın kullandığı antikoagülan ya da antiagregan ilaca göre spinal, epidural, kateter çekme, derin ve yüzeyel blok için EVET/HAYIR ve en erken tarih-saat.', body, script, wide=True, direct=True)

# ---------------------------------------------------------------- YBÜ kalori-protein hesaplama aracı
# Ürün değerleri, formüller ve kaynaklar kullanıcının kendi hesaplama aracından (Models/Formula.swift, Intake.swift,
# Patient.swift, SourcesView.swift) birebir alınmıştır. Hesap: birim başına değer × girilen miktar. Yeni tıbbi içerik yazılmaz.
# (ad, kcal/birim, protein g/birim, birim, kategori, not)
BESLENME_URUNLERI = [
    ('Nepro', 1.8, 0.08, 'cc', 'enteral', 'Böbrek yetmezliği'),
    ('Glucerna SR', 0.93, 0.042, 'cc', 'enteral', 'Diyabetik'),
    ('Oxepa', 1.5, 0.06, 'cc', 'enteral', 'Pulmoner'),
    ('Abound', 89, 14.8, 'saşe', 'module', 'Saşe başına değer'),
    ('Fortimel Energy', 1.5, 0.06, 'cc', 'oral', 'Yüksek kalorili'),
    ('Resource Glutamin', 85, 5, 'saşe', 'module', 'Saşe başına değer'),
    ('Nutrison MF', 1.25, 0.063, 'cc', 'enteral', 'Multi fibre'),
    ('Nutrivigor', 1.5, 0.09, 'cc', 'oral', 'Yüksek proteinli'),
    ('Ensure Plus', 1.5, 0.065, 'cc', 'oral', 'Yüksek kalorili'),
    ('Fresubin Hepa', 1.3, 0.04, 'cc', 'enteral', 'Hepatik'),
    ('Impact Glutamin', 1.013, 0.06, 'cc', 'enteral', 'İmmünonütrisyon'),
    ('Resource Diyabet', 1, 0.07, 'cc', 'oral', 'Diyabetik'),
    ('Vital', 1.5, 0.067, 'cc', 'enteral', 'Peptid bazlı'),
    ('Resource Energy', 1.5, 0.056, 'cc', 'oral', 'Yüksek kalorili'),
    ('Nutrison', 1, 0.05, 'cc', 'enteral', 'Standart'),
    ('Osmolite', 1, 0.04, 'cc', 'enteral', 'Standart izotonik'),
    ('Jevity Plus', 1.2, 0.05, 'cc', 'enteral', 'Lifli'),
]
BESLENME_KAT = [('enteral', 'Enteral', 'Tüple verilen ürünler', 'droplet'), ('oral', 'Oral', 'Ağızdan destek ürünleri', 'milk'),
                ('module', 'Modüler', 'Tek başına eklenen destekler', 'layers')]
BESLENME_KAYNAK = [
    ('Günlük kalori ve protein hedefi',
     'Varsayılan başlangıç değerleri (25 kcal/kg, 1,3 g/kg) bu kılavuzlardaki aralıklarla uyumludur. Kişisel hedefi hastayı takip eden hekim veya diyetisyen belirler.', [
        ('Singer P, ve ark. ESPEN guideline on clinical nutrition in the intensive care unit. Clin Nutr. 2019;38(1):48–79.', 'https://doi.org/10.1016/j.clnu.2018.08.037', 'doi:10.1016/j.clnu.2018.08.037'),
        ('Bischoff SC, ve ark. ESPEN guideline on home enteral nutrition. Clin Nutr. 2020;39(1):5–22.', 'https://doi.org/10.1016/j.clnu.2019.04.022', 'doi:10.1016/j.clnu.2019.04.022')]),
    ('İdeal ve düzeltilmiş ağırlık, BMI', None, [
        ('Pai MP, Paloucek FP. The origin of the “ideal” body weight equations. Ann Pharmacother. 2000;34(9):1066–1069.', 'https://doi.org/10.1345/aph.19381', 'doi:10.1345/aph.19381'),
        ('Krenitsky J. Adjusted body weight, pro: evidence to support the use of adjusted body weight in calculating calorie requirements. Nutr Clin Pract. 2005;20(4):468–473.', 'https://doi.org/10.1177/0115426505020004468', 'doi:10.1177/0115426505020004468'),
        ('Dünya Sağlık Örgütü. Vücut kütle indeksi (BMI) sınıflaması.', 'https://www.who.int/data/gho/data/themes/topics/topic-details/GHO/body-mass-index', 'who.int')]),
    ('Protein dışı kalori / azot oranı', 'Azot = protein ÷ 6,25.', [
        ('Mariotti F, Tomé D, Mirand PP. Converting nitrogen into protein — beyond 6.25 and Jones\' factors. Crit Rev Food Sci Nutr. 2008;48(2):177–184.', 'https://doi.org/10.1080/10408390701279749', 'doi:10.1080/10408390701279749')]),
    ('Ürün besin değerleri',
     'Ürün değerleri başlangıç değerleridir. Üreticiler formülleri değiştirebilir; her ürünün güncel değeri için üretici etiketine bakın. Listede olmayan ya da değeri farklı bir ürün için "Diğer ürün" satırını kullanın.', [
        ('Abbott', 'https://www.abbott.com/', 'abbott.com'), ('Nutricia', 'https://www.nutricia.com/', 'nutricia.com'),
        ('Nestlé Health Science', 'https://www.nestlehealthscience.com/', 'nestlehealthscience.com'), ('Fresenius Kabi', 'https://www.fresenius-kabi.com/', 'fresenius-kabi.com')]),
]

def ybu_kalori_protein_page():
    def num(v):
        return ('%g' % v).replace('.', ',')
    def row(i, ad, kc, pr, birim, note):
        step = 50 if birim == 'cc' else 1
        return (f'<li class="kp-row" data-kcal="{kc}" data-prot="{pr}" data-step="{step}">'
                f'<div class="kp-ad"><b>{E(ad)}</b><span>{E(note)} · {num(kc)} kcal/{birim} · {num(pr)} g/{birim}</span></div>'
                f'<div class="kp-mik"><button type="button" class="kp-btn" data-eksi aria-label="{E(ad)} azalt">{icon("minus")}</button>'
                f'<label class="kp-inp"><span class="sr-only">{E(ad)} miktarı ({birim})</span><input id="kp-u{i}" inputmode="decimal" autocomplete="off" placeholder="0"><em>{birim}</em></label>'
                f'<button type="button" class="kp-btn" data-arti aria-label="{E(ad)} artır">{icon("plus")}</button></div>'
                f'<div class="kp-sat" aria-live="off"><b data-kc>—</b><span data-pr></span></div></li>')
    gruplar, i = '', 0
    for k, ad, alt, ic in BESLENME_KAT:
        lis = ''
        for u in BESLENME_URUNLERI:
            if u[4] == k:
                lis += row(i, u[0], u[1], u[2], u[3], u[5]); i += 1
        gruplar += f'<div class="kp-grup"><h3><span class="gi">{icon(ic)}</span>{E(ad)}<small>{E(alt)}</small></h3><ul>{lis}</ul></div>'
    diger = ('<div class="kp-grup"><h3><span class="gi">{}</span>Diğer ürün<small>Etiketteki birim başına değerle</small></h3>'
             '<div class="kp-diger"><div class="field"><label for="kp-d-kc">kcal / birim</label><input id="kp-d-kc" inputmode="decimal" autocomplete="off" placeholder="örn. 1,5"></div>'
             '<div class="field"><label for="kp-d-pr">Protein g / birim</label><input id="kp-d-pr" inputmode="decimal" autocomplete="off" placeholder="örn. 0,06"></div>'
             '<div class="field"><label for="kp-d-m">Miktar (birim)</label><input id="kp-d-m" inputmode="decimal" autocomplete="off" placeholder="0"></div></div>'
             '<p class="muted small" id="kp-d-s"></p></div>').format(icon('plus'))
    kaynak = ''
    for baslik, not_, refs in BESLENME_KAYNAK:
        kaynak += f'<h3>{E(baslik)}</h3>' + (f'<p class="muted small">{E(not_)}</p>' if not_ else '')
        kaynak += '<ul class="kp-ref">' + ''.join(f'<li>{E(c)} <a href="{u}" target="_blank" rel="noopener noreferrer">{E(l)}</a></li>' for c, u, l in refs) + '</ul>'
    body = f"""    <div id="kp" class="kp">
      <div class="kp-col">
        <section class="card" aria-labelledby="kp-u-h">
          <div class="kp-bas"><h2 id="kp-u-h">Alınan ürünler <span class="kp-say" id="kp-say"></span></h2><button type="button" class="btn btn-ghost" data-kp-sifirla>Sıfırla</button></div>
          <p class="muted small">Miktar girilen her ürün hesaba katılır. Kalori = birim başına kalori × miktar; protein = birim başına protein × miktar. − / + düğmeleri cc'de 50, saşede 1 basamak değiştirir.</p>
          {gruplar}{diger}
        </section>
      </div>
      <div class="kp-col kp-yan">
        <section class="card" aria-labelledby="kp-h-h">
          <h2 id="kp-h-h">Hasta ve hedef</h2>
          <div class="grid-2">
            <div class="field"><label for="kp-kilo">Ağırlık (kg)</label><input id="kp-kilo" inputmode="decimal" autocomplete="off" value="70"></div>
            <div class="field"><label for="kp-boy">Boy (cm)</label><input id="kp-boy" inputmode="decimal" autocomplete="off" value="170"></div>
          </div>
          <div class="field kp-f"><span class="lbl" id="kp-c-l">Cinsiyet</span>
            <div class="seg" role="group" aria-labelledby="kp-c-l"><button type="button" data-cins="male" aria-pressed="true">Erkek</button><button type="button" data-cins="female" aria-pressed="false">Kadın</button></div></div>
          <div class="field kp-f"><span class="lbl" id="kp-a-l">Hedef ağırlığı</span>
            <div class="seg seg-3" role="group" aria-labelledby="kp-a-l"><button type="button" data-temel="actual" aria-pressed="true">Mevcut</button><button type="button" data-temel="ideal" aria-pressed="false">İdeal</button><button type="button" data-temel="adjusted" aria-pressed="false">Düzeltilmiş</button></div>
            <span class="muted small" id="kp-temel-not"></span></div>
          <div class="kp-slider"><label for="kp-kckg">Kalori <b id="kp-kckg-v"></b></label><input type="range" id="kp-kckg" min="10" max="45" step="0.5" value="25"></div>
          <div class="kp-slider"><label for="kp-prkg">Protein <b id="kp-prkg-v"></b></label><input type="range" id="kp-prkg" min="0.5" max="3" step="0.1" value="1.3"></div>
          <dl class="kp-agr">
            <div><dt>İdeal (Devine)</dt><dd id="kp-ibw">—</dd></div>
            <div><dt>Düzeltilmiş</dt><dd id="kp-abw">—</dd></div>
            <div><dt>BMI</dt><dd id="kp-bmi">—</dd></div>
          </dl>
        </section>
        <section class="card kp-ozet" aria-labelledby="kp-o-h" aria-live="polite">
          <h2 id="kp-o-h">Günlük toplam</h2>
          <div class="kp-m kc"><div class="kp-m-ust"><span>Kalori</span><b id="kp-kc">0 kcal</b></div><div class="kp-bar"><i id="kp-kc-bar"></i></div><div class="kp-m-alt"><span id="kp-kc-h"></span><span id="kp-kc-k"></span></div></div>
          <div class="kp-m pr"><div class="kp-m-ust"><span>Protein</span><b id="kp-pr">0 g</b></div><div class="kp-bar"><i id="kp-pr-bar"></i></div><div class="kp-m-alt"><span id="kp-pr-h"></span><span id="kp-pr-k"></span></div></div>
          <p class="muted small" id="kp-npc"></p>
        </section>
      </div>
    </div>
    <div class="kp-alt-bar" id="kp-alt" aria-hidden="true"><span><small>Kalori</small><b id="kp-alt-kc">0 kcal</b></span><span><small>Protein</small><b id="kp-alt-pr">0 g</b></span><a href="#kp-o-h">Özet</a></div>
    <aside class="callout warn"><strong>Hasta verisi cihazınızdan çıkmaz.</strong> Hesap tamamen tarayıcınızda yapılır; girdiğiniz bilgiler sunucuya gönderilmez ve kaydedilmez.</aside>
    <aside class="callout"><strong>Klinik kararın yerine geçmez.</strong> Bu araç tanı koymaz, tedavi ya da doz önermez; girilen miktarların besin içeriğini toplar. Kişisel kalori ve protein hedefini hastayı takip eden hekim veya diyetisyen belirler.</aside>
    <section class="card prose" aria-labelledby="kp-y-h">
      <h2 id="kp-y-h">Yöntem</h2>
      <dl class="kp-yontem">
        <div><dt>Kalori ve protein</dt><dd>Ürünün birim başına değeri × girilen miktar. Toplam, miktar girilen tüm ürünlerin toplamıdır.</dd></div>
        <div><dt>Hedef</dt><dd>Seçilen vücut ağırlığı × kg başına kalori (ve protein) değeri.</dd></div>
        <div><dt>İdeal ağırlık (Devine)</dt><dd>Erkek 50 kg, kadın 45,5 kg; boyun 60 inçten fazla olan her inçi için +2,3 kg.</dd></div>
        <div><dt>Düzeltilmiş ağırlık</dt><dd>İdeal ağırlık + 0,33 × (mevcut − ideal). Mevcut ağırlık idealden düşükse mevcut ağırlık kullanılır.</dd></div>
        <div><dt>BMI</dt><dd>Kilo (kg) ÷ boy (m)².</dd></div>
        <div><dt>Protein dışı kalori / azot</dt><dd>(Toplam kalori − 4 × protein) ÷ (protein ÷ 6,25).</dd></div>
      </dl>
      <h2>Kaynaklar</h2>
      {kaynak}
    </section>"""
    script = '<script src="../assets/js/ybu-kalori-protein.js" defer></script>'
    return tool_page('ybu-kalori-protein', 'YBÜ Kalori-Protein Hesaplama Aracı', 'Enteral, oral ve modüler ürünlerden alınan günlük kalori ve proteini toplar; mevcut, ideal ya da düzeltilmiş ağırlık üzerinden kg başına hedefle karşılaştırır.', body, script, wide=True, direct=True, key='icu', eyebrow='Yoğun Bakım')

# ---------------------------------------------------------------- Kılavuzlar
def kilavuz_page():
    root = '../'
    def size(f):
        fp = ROOT / 'kilavuzlar/pdf' / f
        if not fp.exists():
            return ''
        b = fp.stat().st_size
        return f'{b / 1048576:.1f} MB'.replace('.', ',') if b >= 1048576 else f'{max(1, round(b / 1024))} KB'
    konular = []
    for k in KILAVUZLAR:
        if k.get('konu', 'Diğer') not in konular:
            konular.append(k.get('konu', 'Diğer'))
    def card(k):
        meta = ' · '.join(E(str(v)) for v in (k.get('kaynak'), k.get('yil'), size(k['dosya'])) if v)
        return (f'<a class="guide" href="pdf/{E(k["dosya"])}" target="_blank" rel="noopener" data-q="{E(" ".join(str(v) for v in k.values()))}">'
                f'<span class="g-ic">{icon("file-text")}<small>PDF</small></span>'
                f'<span class="g-tx"><b>{E(k["baslik"])}</b>{f"<small>{meta}</small>" if meta else ""}{f"<span>{E(k['aciklama'])}</span>" if k.get("aciklama") else ""}</span>'
                f'{icon("arrow-up-right", "ic go")}</a>')
    if KILAVUZLAR:
        flt = f'''<div class="filter"><label class="sr-only" for="flt">Kılavuzlarda ara</label>{icon("search")}<input id="flt" type="search" placeholder="Kılavuz adı, kaynak, yıl veya konu yazın (örn. PADIS, ARDS, SOBA)…" autocomplete="off" spellcheck="false"><button class="clear" type="button" aria-label="Aramayı temizle">{icon("x")}</button></div>'''
        empty = f'''<div class="empty" aria-live="polite"><span class="e-ic">{icon("search")}</span><h3>“<span data-q-echo></span>” için kılavuz bulunamadı</h3><p>Farklı bir anahtar kelime deneyin veya tüm kılavuzları görmek için filtreyi temizleyin.</p><button class="btn btn-ghost" type="button" data-clear-filter>Filtreyi temizle</button></div>'''
        body = flt + ''.join(f'<div class="g-group"><h2>{E(kn)}</h2><div class="guides">{"".join(card(k) for k in KILAVUZLAR if k.get("konu", "Diğer") == kn)}</div></div>' for kn in konular) + empty
    else:
        body = f'''<div class="g-empty">
        <span class="e-ic">{icon("book-open")}</span>
        <h2>Bu bölümde şu an belge yok</h2>
        <p>Hesaplayıcılara ve klinik skorlara ana başlıklardan ulaşabilirsiniz.</p>
        <a class="btn btn-ghost" href="../anestezi/">Hesaplayıcılara göz atın{icon("arrow-right")}</a>
      </div>'''
    lead = 'Anesteziyoloji ve yoğun bakım kılavuzları, PDF olarak tek yerde.'
    return head('Kılavuzlar — Anestezim', lead, root, 'kilavuzlar/') + nav(root, 'kilavuzlar') + f'''
<main id="icerik">
<header class="page-hero anes">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="Konum"><a href="../">Ana sayfa</a>{icon("chevron-right")}<span aria-current="page">Kılavuzlar</span></nav>
    <span class="eyebrow">Kaynaklar</span>
    <h1>Kılavuzlar</h1>
    <p class="lead">{E(lead)}</p>
  </div>
</header>
<section aria-label="Kılavuz listesi">
  <div class="container kilavuzlar">
      {body}
  </div>
</section>
</main>
''' + footer(root)

# ---------------------------------------------------------------- İletişim ve Gizlilik
# Hukuki metinde yalnızca bilinen gerçekler yazılır: yeni kişi, kurum, adres veya e-posta eklemeyin.
ILETISIM_EPOSTA = 'eneshopan@outlook.com'
POLITIKA_TARIHI = '18 Aralık 2026'

def info_page(slug, title, eyebrow, lead, body):
    root = '../'
    return head(f'{title} — Anestezim', lead, root, slug + '/') + nav(root, slug) + f'''
<main id="icerik">
<header class="page-hero anes">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="Konum"><a href="../">Ana sayfa</a>{icon("chevron-right")}<span aria-current="page">{E(title)}</span></nav>
    <span class="eyebrow">{E(eyebrow)}</span>
    <h1>{E(title)}</h1>
    <p class="lead">{E(lead)}</p>
  </div>
</header>
<section aria-label="{E(title)}">
  <div class="container"><div class="legal prose">
{body}
  </div></div>
</section>
</main>
''' + footer(root)

def iletisim_page():
    m = ILETISIM_EPOSTA
    body = f'''    <div class="cta-band">
      <div>
        <h2>Soru ve iş birliği için yazın</h2>
        <p>Öneri, hata bildirimi, içerik düzeltmesi ve iş birliği talepleriniz için e-posta gönderebilirsiniz.</p>
      </div>
      <div class="contact">
        <div class="c-item"><small>E-posta</small><a href="mailto:{m}">{m}</a></div>
      </div>
    </div>
    <aside class="callout warn" role="note"><strong>Tıbbi danışmanlık verilmez.</strong>Bu kanal hasta değerlendirmesi veya tedavi önerisi için değildir. Lütfen e-postanıza hastayı tanımlayabilecek bilgi (ad, T.C. kimlik no, dosya no, görüntü vb.) eklemeyin. Acil durumlarda 112'yi arayın.</aside>
    <h2>Hata veya düzeltme bildirirken</h2>
    <ul>
      <li>hesaplayıcının ya da sayfanın adını veya adresini (URL),</li>
      <li>girdiğiniz değerleri ve beklediğiniz sonucu,</li>
      <li>varsa dayandığınız kaynağı (kılavuz, makale, DOI)</li>
    </ul>
    <p>yazmanız incelemeyi hızlandırır.</p>
    <p>Kişisel verilerinize ilişkin başvurular için de aynı adresi kullanabilirsiniz; ayrıntılar <a href="../gizlilik/">Gizlilik ve Çerez Politikası</a> sayfasındadır.</p>'''
    return info_page('iletisim', 'İletişim', 'Bize ulaşın', 'Öneri, düzeltme ve iş birliği talepleri için e-posta adresi.', body)

def gizlilik_page():
    m = ILETISIM_EPOSTA
    onay = '<strong>yalnızca çerez bildiriminde “Kabul et” seçeneğini işaretlerseniz</strong>'
    if ADSENSE_CLIENT:
        reklam = f'<p>Sitede Google AdSense aracılığıyla reklam gösterilir. AdSense komut dosyası ve reklam çerezleri {onay} yüklenir. Reddederseniz reklam komut dosyası hiç yüklenmez ve sitenin hiçbir özelliği kısıtlanmaz.</p>'
    else:
        reklam = f'<p>Şu anda sitede reklam gösterilmemektedir. İleride Google AdSense ile reklam yayınına başlanırsa, AdSense komut dosyası ve reklam çerezleri {onay} yüklenecektir. Reddederseniz reklam komut dosyası hiç yüklenmez ve sitenin hiçbir özelliği kısıtlanmaz.</p>'
    body = f'''    <p class="muted">Son güncelleme: {POLITIKA_TARIHI}</p>
    <p>Bu metin, anestezim.com ziyaretçilerine 6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK) ve Avrupa Birliği Genel Veri Koruma Tüzüğü (GDPR, 2016/679) kapsamında kişisel verilerin nasıl işlendiğini ve çerez kullanımını açıklamak amacıyla hazırlanmıştır.</p>

    <h2>1. Veri sorumlusu ve iletişim</h2>
    <p>anestezim.com, Dr. Enes Hopan tarafından yayınlanır. Bu politika ve kişisel verilerinizle ilgili her türlü soru ve başvuru için: <a href="mailto:{m}">{m}</a>.</p>

    <h2>2. Hesaplayıcılara girdiğiniz bilgiler</h2>
    <p>Hesaplayıcılar ve skorlar tarayıcınızda çalışır. Girdiğiniz kilo, laboratuvar değeri, ilaç bilgisi gibi değerler bir sunucuya gönderilmez. Bazı araçlar, bir sonraki kullanımda kolaylık olsun diye ayarlarınızı ve son girdiğiniz değerleri yalnızca kendi cihazınızdaki tarayıcı depolamasında saklar; bu bilgilere site sahibi erişemez. Tarayıcınızın site verilerini temizleyerek bunları istediğiniz zaman silebilirsiniz. Lütfen araçlara hastayı tanımlayabilecek bilgi (ad, kimlik numarası vb.) girmeyin.</p>

    <h2>3. Çerezler ve tarayıcıda saklanan bilgiler</h2>
    <div class="legal-scroll"><table class="legal-t">
      <thead><tr><th scope="col">Kategori</th><th scope="col">Ne için</th><th scope="col">Onay</th></tr></thead>
      <tbody>
        <tr><td>Zorunlu (tarayıcı depolaması)</td><td>Açık/koyu tema seçimi, çerez tercihiniz, hesaplayıcı ayarları; çevrimdışı kullanım için sayfaların tarayıcı önbelleğinde tutulması (service worker).</td><td>Gerekmez; sitenin çalışması için zorunludur ve sunucuya gönderilmez.</td></tr>
        <tr><td>Çerezsiz ziyaret ölçümü</td><td>Cloudflare Web Analytics ile toplu sayfa görüntüleme sayısının ölçülmesi.</td><td>Çerez veya tarayıcı depolaması kullanmaz.</td></tr>
        <tr><td>Reklam çerezleri</td><td>Google AdSense reklamlarının gösterilmesi ve ölçülmesi.</td><td><strong>Yalnızca açık onayınızla.</strong> Varsayılan olarak kapalıdır.</td></tr>
      </tbody>
    </table></div>
    <p>Tercihinizi istediğiniz zaman değiştirebilirsiniz.</p>
    <p><button class="btn btn-ghost" type="button" data-consent-open>Çerez tercihlerini aç</button></p>

    <h2>4. Reklamlar</h2>
    {reklam}
    <p>Google'ın, iş ortağı sitelerden gelen bilgileri nasıl kullandığı hakkında: <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener noreferrer">policies.google.com/technologies/partner-sites</a>.</p>

    <h2>5. Siteyi çalıştıran hizmet sağlayıcılar</h2>
    <ul>
      <li><strong>Barındırma (GitHub Pages, GitHub Inc.):</strong> Sayfalar GitHub Pages üzerinden sunulur. GitHub, güvenlik amacıyla ziyaretçilerin IP adreslerini kaydedebilir.</li>
      <li><strong>Alan adı ve ölçüm (Cloudflare):</strong> Alan adının DNS hizmeti ve çerezsiz ziyaret ölçümü Cloudflare tarafından sağlanır. Ölçüm betiği, sayfa adresi ve tarayıcı türü gibi teknik bilgileri toplu istatistik üretmek için iletir; çerez kullanmaz.</li>
      <li><strong>Yazı tipleri (Google Fonts):</strong> Yazı tipleri Google sunucularından yüklenir; bu sırada IP adresiniz ve tarayıcı bilginiz Google'a iletilir.</li>
      <li><strong>İsteğe bağlı hesap (Google Firebase):</strong> Anestezi Asistanı'nda isteğe bağlı hesap özelliğini kullanırsanız, e-posta adresiniz (veya Google hesabınızla giriş bilgileriniz) Firebase Authentication'da; ayarlarınız ve infüzyon/vazoaktif hesaplayıcı tercihleriniz Cloud Firestore'da hesabınıza bağlı olarak saklanır. Hasta kartı ve hastaya özgü değerler buluta gönderilmez. Hesabınızı ve bulut verilerinizi uygulamanın ayarlar ekranından silebilirsiniz.</li>
    </ul>
    <p>Bu hizmet sağlayıcıların sunucuları Türkiye dışında bulunabilir; bu nedenle yukarıdaki teknik veriler yurt dışında işlenebilir.</p>

    <h2>6. İşleme amaçları ve hukuki sebepler</h2>
    <ul>
      <li>Sitenin sunulması, güvenliği ve çerezsiz toplu ziyaret ölçümü: veri sorumlusunun meşru menfaati (KVKK m.5/2-f; GDPR m.6/1-f).</li>
      <li>Reklam çerezleri: açık rızanız (KVKK m.5/1; GDPR m.6/1-a). Rızanızı istediğiniz zaman geri alabilirsiniz.</li>
      <li>İsteğe bağlı hesap: hesabı açmanızla kurulan hizmet ilişkisi (KVKK m.5/2-c; GDPR m.6/1-b).</li>
      <li>E-posta ile ilettiğiniz başvuru ve mesajların yanıtlanması: talebinizin karşılanması.</li>
    </ul>

    <h2>7. Haklarınız</h2>
    <p>KVKK'nın 11. maddesi uyarınca; kişisel verilerinizin işlenip işlenmediğini öğrenme, işlenmişse buna ilişkin bilgi talep etme, işlenme amacını ve amacına uygun kullanılıp kullanılmadığını öğrenme, yurt içinde veya yurt dışında aktarıldığı üçüncü kişileri bilme, eksik veya yanlış işlenmişse düzeltilmesini, KVKK'nın 7. maddesindeki şartlar çerçevesinde silinmesini veya yok edilmesini ve bu işlemlerin aktarıldığı üçüncü kişilere bildirilmesini isteme, münhasıran otomatik sistemlerle analiz edilmesi suretiyle aleyhinize bir sonucun ortaya çıkmasına itiraz etme ve kanuna aykırı işleme sebebiyle zarara uğramanız hâlinde zararın giderilmesini talep etme haklarına sahipsiniz.</p>
    <p>GDPR kapsamındaysanız ayrıca erişim, düzeltme, silme, işlemeyi kısıtlama, veri taşınabilirliği ve itiraz haklarınız ile verdiğiniz rızayı geri alma hakkınız bulunur.</p>
    <p>Başvurularınızı <a href="mailto:{m}">{m}</a> adresine iletebilirsiniz. Başvurular KVKK m.13 uyarınca en geç otuz gün içinde yanıtlanır. Ayrıca Kişisel Verileri Koruma Kurulu'na veya bulunduğunuz ülkedeki veri koruma otoritesine şikâyette bulunma hakkınız saklıdır.</p>

    <h2>8. Değişiklikler</h2>
    <p>Bu metin, sitede kullanılan hizmetler değiştikçe güncellenir. Güncel sürüm her zaman bu sayfada yayımlanır; üstteki tarih son güncellemeyi gösterir.</p>'''
    return info_page('gizlilik', 'Gizlilik ve Çerez Politikası', 'KVKK / GDPR', 'Hangi verilerin işlendiği, çerezlerin ne için kullanıldığı ve haklarınız.', body)

def search_json():
    seen = {}
    for slug, s in SECTIONS.items():
        for x in s['ready']:
            c, cs = COL[x['cat']]
            if x['calc'] in seen:
                seen[x['calc']]['sec'] = seen[x['calc']]['sec'] + ' · ' + s['title']
                continue
            seen[x['calc']] = dict(t=t(f"catalog.{x['id']}.title"), s=t(f"catalog.{x['id']}.subtitle"),
                                   k=t(f"catalog.{x['id']}.keywords"), c=t('category.' + x['cat']), sec=s['title'],
                                   u=x.get('href') or f"asistan/#c-{x['calc']}", col=c, soft=cs, ic=icon(x['icon']),
                                   featured=x['calc'] in FEATURED)
    pages = [dict(t=sec['title'], s=(f"{SECTIONS[sec['parent']]['title']} alt başlığı" if sec.get('parent') else 'Ana başlık') + f" · {len(sec['ready'])} araç", k=sec['title'].lower() + ' bolum baslik', c='Sayfa', sec='Sayfa', u=sl + '/',
                  col='#0B7268' if sec['key'] == 'anes' else '#5B2FD6', soft='#DDF7F2' if sec['key'] == 'anes' else '#ECE6FF', ic=icon(sec['icon']), featured=False)
             for sl, sec in SECTIONS.items() if not sec.get('direct')]
    pages.append(dict(t='Kılavuzlar', s=f"PDF kılavuzlar · {len(KILAVUZLAR)} belge" if KILAVUZLAR else 'PDF kılavuzlar', k='kilavuz kilavuzlar guideline pdf rehber protokol',
                      c='Sayfa', sec='Sayfa', u='kilavuzlar/', col='#0B7268', soft='#DDF7F2', ic=icon('book-open'), featured=False))
    for k in KILAVUZLAR:
        pages.append(dict(
            t=k['baslik'],
            s=' · '.join(str(v) for v in (k.get('kaynak'), k.get('yil'), 'PDF') if v),
            k=f"kilavuz pdf {k.get('konu', '')} {k.get('aciklama', '')}",
            c=k.get('konu', 'Kılavuz'),
            sec='Kılavuzlar',
            u=f"kilavuzlar/pdf/{k['dosya']}",
            col='#D42A4E',
            soft='#FFE6EC',
            ic=icon('file-text'),
            featured=False,
        ))
    pages.append(dict(t='İletişim', s='Öneri, düzeltme ve iş birliği', k='iletisim e-posta mail ulasin', c='Sayfa', sec='Sayfa', u='iletisim/', col='#0B7268', soft='#DDF7F2', ic=icon('info'), featured=False))
    pages.append(dict(t='Gizlilik ve Çerez Politikası', s='KVKK / GDPR aydınlatma metni ve çerez tercihleri', k='gizlilik cerez kvkk gdpr aydinlatma kisisel veri', c='Sayfa', sec='Sayfa', u='gizlilik/', col='#0B7268', soft='#DDF7F2', ic=icon('shield-check'), featured=False))
    return dict(items=list(seen.values()) + pages)

if __name__ == '__main__':
    out = {'index.html': home_page(), '404.html': page_404()}
    for slug, s in SECTIONS.items():
        if not s.get('direct'):
            out[f'{slug}/index.html'] = section_page(slug, s)
    out['blok-zamanlama/index.html'] = blok_zamanlama_page()
    out['ybu-kalori-protein/index.html'] = ybu_kalori_protein_page()
    out['kilavuzlar/index.html'] = kilavuz_page()
    out['iletisim/index.html'] = iletisim_page()
    out['gizlilik/index.html'] = gizlilik_page()
    out['rejyonel/lokal-anestezik-doz/index.html'] = local_dose_page()
    out['rejyonel/last-protokolu/index.html'] = last_page()
    for p, txt in out.items():
        f = ROOT / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(txt, encoding='utf-8')
    urls = [''] + sorted([p[:-10] for p in out if p not in ('index.html', '404.html') and p.endswith('index.html')] + ['etkilesim-atlasi/'])
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
         '\n'.join(f'  <url><loc>https://anestezim.com/{u}</loc></url>' for u in urls) + '\n</urlset>\n'
    (ROOT / 'sitemap.xml').write_text(sm, encoding='utf-8')
    if ADSENSE_CLIENT:  # AdSense yetkili satıcı kaydı (ads.txt)
        (ROOT / 'ads.txt').write_text(f"google.com, {ADSENSE_CLIENT.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n", encoding='utf-8')
    # /asistan/index.html elle yazılır; yalnızca üst menüdeki açılır başlıklar işaretler arasına yazılır.
    ap = ROOT / 'asistan/index.html'
    at = ap.read_text(encoding='utf-8')
    a0, a1 = '<!-- nav-dd:start (tools/build.py) -->', '<!-- nav-dd:end -->'
    if a0 in at and a1 in at:
        at = at[:at.index(a0) + len(a0)] + '\n' + nav_dd('../') + '\n      ' + at[at.index(a1):]
        ap.write_text(at, encoding='utf-8')
    d = ROOT / 'assets/data'
    d.mkdir(parents=True, exist_ok=True)
    (d / 'araclar.json').write_text(json.dumps(search_json(), ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    for slug, s in SECTIONS.items():
        print(f"{slug}: {len(s['ready'])} hazır, {len(s['items']) - len(s['ready'])} yakında")
    print('arama dizini:', len(search_json()['items']), 'kayıt')
