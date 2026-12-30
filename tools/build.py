#!/usr/bin/env python3
"""anestezim.com sayfa üreticisi.

Üretilen dosyalar: index.html, 404.html, her ana başlık için <slug>/index.html,
assets/data/araclar.json. Araç adları, alt başlıklar, kategoriler ve ikonlar
asistan/js/data.js, asistan/i18n/tr.json ve asistan/js/icons.js dosyalarından okunur;
burada tıbbi içerik yazılmaz. Asistan kataloğu değişince: python3 tools/build.py

İngilizce sürüm (2026-12-19): aynı sayfalar en/<slug>/ altında üretilir (L('tr', 'en') metinleri, SECTIONS_EN,
SEO_EN, UI_EN = asistan/i18n/en-GB.json). Hesaplayıcılar en/asistan/index.html kopyasında İngilizce açılır.
Dil düğmesi (TR/EN) tema düğmesinin solundadır; seçim localStorage 'lang' anahtarında tutulur. Türkçe adresler değişmez.
Henüz İngilizcesi olmayan sayfalar (blok-zamanlama, ybu-kalori-protein) /en/ sayfalarından Türkçe
adreslerine bağlanır (fix_urls).
"""
import datetime, hashlib, json, re, html, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mama_secimi  # /ybu-mama-secimi/ içeriği
import protein_secimi  # /ybu-protein-amino-asit/ içeriği
import blok_ilac  # /sinir-blogu-ilac-hazirlama/ içeriği
import picco  # /picco-parametreleri/ içeriği
import havayolu_boyut  # /tup-lma-bleyd-boyutu/ içeriği
import preop_ilac  # /preoperatif-ilac-kesme/ içeriği
import pediatrik_doz  # /pediatrik-ilac-dozlari/ içeriği
import crrt  # /ybu-crrt/ içeriği
import fosfat  # /ybu-fosfat-replasmani/ içeriği
import antibiyotik  # /ybu-antibiyotik/ içeriği
import beyin_olumu  # /beyin-olumu/ içeriği
import calc_text  # hesaplayıcı altı açıklama metinleri
import calc_seo  # hesaplayıcıların arama başlıkları ve ilgili sayfaları

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = (ROOT / 'asistan/js/data.js').read_text(encoding='utf-8')
UI = json.loads((ROOT / 'asistan/i18n/tr.json').read_text(encoding='utf-8'))['ui']
# İngilizce sürüm (/en/): araç adları ve kategoriler asistanın en-GB çevirisinden okunur.
UI_EN = json.loads((ROOT / 'asistan/i18n/en-GB.json').read_text(encoding='utf-8'))['ui']
LANG = 'tr'  # set_lang() ile 'en' yapılır; L(tr, en) o anki dildeki metni döndürür

def L(tr, en):
    return en if LANG == 'en' else tr
_ic = (ROOT / 'asistan/js/icons.js').read_text(encoding='utf-8')
ICONS = json.loads(_ic[_ic.index('{'):_ic.rindex('}') + 1])
# Lucide (ISC) — asistan/js/icons.js'te olmayan, yalnız site kabuğunda kullanılan ikonlar
ICONS.setdefault('mail', '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>')
ICONS.setdefault('droplet-off', '<path d="M18.715 13.186C18.29 11.858 17.384 10.607 16 9.5c-2-1.6-3.5-4-4-6.5a10.7 10.7 0 0 1-.884 2.586"/><path d="m2 2 20 20"/><path d="M8.795 8.797A11 11 0 0 1 8 9.5C6 11.1 5 13 5 15a7 7 0 0 0 13.222 3.208"/>')
ICONS.setdefault('toilet', '<path d="M7 12h13a1 1 0 0 1 1 1 5 5 0 0 1-5 5h-.598a.5.5 0 0 0-.424.765l1.544 2.47a.5.5 0 0 1-.424.765H5.402a.5.5 0 0 1-.424-.765L7 18"/><path d="M8 18a5 5 0 0 1-5-5V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v8"/>')
ICONS.setdefault('battery-low', '<path d="M22 14v-4"/><path d="M6 14v-4"/><rect x="2" y="6" width="16" height="12" rx="2"/>')
ICONS.setdefault('candy', '<path d="M10 7v10.9"/><path d="M14 6.1V17"/><path d="M16 7V3a1 1 0 0 1 1.707-.707 2.5 2.5 0 0 0 2.152.717 1 1 0 0 1 1.131 1.131 2.5 2.5 0 0 0 .717 2.152A1 1 0 0 1 21 8h-4"/><path d="M16.536 7.465a5 5 0 0 0-7.072 0l-2 2a5 5 0 0 0 0 7.07 5 5 0 0 0 7.072 0l2-2a5 5 0 0 0 0-7.07"/><path d="M8 17v4a1 1 0 0 1-1.707.707 2.5 2.5 0 0 0-2.152-.717 1 1 0 0 1-1.131-1.131 2.5 2.5 0 0 0-.717-2.152A1 1 0 0 1 3 16h4"/>')
ICONS.setdefault('scissors', '<circle cx="6" cy="6" r="3"/><path d="M8.12 8.12 12 12"/><path d="M20 4 8.12 15.88"/><circle cx="6" cy="18" r="3"/><path d="M14.8 14.8 20 20"/>')
ICONS.setdefault('ambulance', '<path d="M10 10H6"/><path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.28a1 1 0 0 0-.684-.948l-1.923-.641a1 1 0 0 1-.578-.502l-1.539-3.076A1 1 0 0 0 16.382 8H14"/><path d="M8 8v4"/><path d="M9 18h6"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/>')
ICONS.setdefault('refresh-cw', '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>')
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
# Her hesaplayıcının kendi sayfası (2026-12-22, Enes): /hesaplayici/<ad>/ ve /en/hesaplayici/<ad>/. Yayına çıkan ad DEĞİŞTİRİLMEZ.
# Sayfalar asistan/index.html'den üretilir (aynı uygulama, window.AA_ROUTE ile o araçta açılır); eski /asistan/#c-... adresleri
# buraya yönlenir. Kataloğa yeni hesaplayıcı eklenince buraya da bir ad yazılmalıdır (yoksa üretici durur).
CALC_SLUG = {
    'pentothalInfusion': 'pentotal-infuzyonu', 'propofolInfusion': 'propofol-infuzyonu', 'remifentanilInfusion': 'remifentanil-infuzyonu',
    'ketamineInfusion': 'ketamin-infuzyonu', 'localAnestheticMax': 'lokal-anestezik-maksimum-doz', 'lastLipid': 'last-lipid-emulsiyonu',
    'malignantHyperthermia': 'malign-hipertermi-dantrolen', 'pediatricEmergency': 'pediatrik-acil-ilac-dozlari', 'sugammadexReversal': 'sugammadeks-dozu',
    'maintenanceFluid': 'intraoperatif-sivi', 'allowableBloodLoss': 'kanama-tolerans', 'mallampatiScore': 'mallampati', 'cormackLehaneScore': 'cormack-lehane',
    'airwayMeasurements': 'havayolu-olcumleri', 'wilsonScore': 'wilson-skoru', 'elGanzouriScore': 'el-ganzouri', 'lemonScore': 'lemon', 'macochaScore': 'macocha',
    'flaccScore': 'flacc', 'norepinephrineInfusion': 'noradrenalin-infuzyonu', 'epinephrineInfusion': 'adrenalin-infuzyonu', 'dopamineInfusion': 'dopamin-infuzyonu',
    'vasopressinInfusion': 'vazopressin-infuzyonu', 'isoprenalineInfusion': 'izoprenalin-infuzyonu', 'dexmedetomidineInfusion': 'deksmedetomidin-infuzyonu',
    'dobutamineInfusion': 'dobutamin-infuzyonu', 'milrinoneInfusion': 'milrinon-infuzyonu', 'esmololInfusion': 'esmolol-infuzyonu', 'sofaScore': 'sofa',
    'sofa2Score': 'sofa-2', 'qsofaScore': 'qsofa', 'news2Score': 'news2', 'mewsScore': 'mews', 'apacheIIScore': 'apache-ii', 'sicScore': 'sic-skoru',
    'dicScore': 'isth-dic', 'cpisScore': 'cpis', 'camICUScore': 'cam-icu', 'preDelericScore': 'pre-deliric', 'cpotScore': 'cpot',
    'clinicalFrailtyScale': 'klinik-kirilganlik-olcegi', 'mNutricScore': 'mnutric', 'charlsonIndex': 'charlson', 'gcsScore': 'glasgow-koma-skalasi',
    'gosScore': 'glasgow-sonuc-skalasi', 'ramsayScore': 'ramsay', 'sasScore': 'riker-sas', 'saps2Score': 'saps-ii', 'modsScore': 'mods', 'rifleScore': 'rifle',
    'akinScore': 'akin', 'mehranScore': 'mehran', 'glimCriteria': 'glim', 'aldreteScore': 'aldrete', 'apfelScore': 'apfel', 'stopBangScore': 'stop-bang', 'asaClass': 'asa-siniflamasi',
    'bromageScore': 'bromage', 'sarcFScore': 'sarc-f', 'bloodGasAnalysis': 'kan-gazi-analizi', 'hyponatremiaCorrection': 'hiponatremi',
    'hypernatremiaCorrection': 'hipernatremi', 'potassiumReplacement': 'potasyum-replasmani', 'electrolyteCorrections': 'duzeltilmis-sodyum-kalsiyum',
    'anionGapPanel': 'anyon-acigi', 'cumulativeFluidBalance': 'kumulatif-sivi-dengesi', 'kdigoStaging': 'kdigo', 'fractionalExcretion': 'fena-feure',
    'crystalloidTable': 'kristalloid-tablosu',
}
def calc_path(calc):
    return f'hesaplayici/{CALC_SLUG[calc]}/'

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
    # kaynak tools/etkilesim-atlasi/, derleme tools/build-etkilesim-atlasi.sh → /etkilesim-atlasi/ ve /en/etkilesim-atlasi/.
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
    'catalog.fosfat.title': 'Fosfat replasmanı',
    'catalog.fosfat.subtitle': 'Serum fosforuna göre GLOSFATE dozu, dilüsyon ve hız',
    'catalog.fosfat.keywords': 'fosfat fosfor hipofosfatemi hiperfosfatemi glosfate sodyum gliserofosfat glycophos replasman refeeding dilüsyon infüzyon hızı',
})
# İngilizce karşılıklar (asistan en-GB çevirisinde olmayan site anahtarları). Tıbbi içerik: Türkçe metnin sadık çevirisi.
UI_EN.update({
    'category.regional': 'Regional anaesthesia',
    'catalog.lokalDoz.title': 'Local anaesthetic dose calculator',
    'catalog.lokalDoz.subtitle': 'mg and mg/kg from concentration and volume · weight only',
    'catalog.lokalDoz.keywords': 'local anaesthetic anesthetic bupivacaine levobupivacaine ropivacaine lidocaine mepivacaine prilocaine mg mg/kg block regional dose',
    'catalog.blokZamanlama.title': 'Spinal or block on anticoagulants?',
    'catalog.blokZamanlama.subtitle': 'YES/NO for spinal, epidural, catheter and blocks · earliest date and time',
    'catalog.blokZamanlama.keywords': 'anticoagulant antiplatelet antithrombotic doac apixaban rivaroxaban dabigatran enoxaparin lmwh heparin warfarin aspirin clopidogrel spinal epidural neuraxial catheter block timing esaic esra regional',
    'category.interaction': 'Drug interactions',
    'catalog.etkilesimAtlasi.title': 'Interaction Atlas: drug–drug interaction checker',
    'catalog.etkilesimAtlasi.subtitle': 'Medication list · all pairs · major/moderate/minor · DDInter 2.0 and FDA labels',
    'catalog.etkilesimAtlasi.keywords': 'drug interaction interactions ddi ddinter fda label major contraindicated cyp3a4 qt warfarin clarithromycin amiodarone polypharmacy',
    'catalog.lastProtocol.title': 'LAST protocol',
    'catalog.lastProtocol.subtitle': 'Local anaesthetic systemic toxicity · lipid emulsion doses',
    'catalog.lastProtocol.keywords': 'last local anaesthetic anesthetic systemic toxicity lipid emulsion asra seizure cardiac arrest regional',
    'category.nutrition': 'Nutrition',
    'catalog.ybuKaloriProtein.title': 'ICU Calorie-Protein Calculator',
    'catalog.ybuKaloriProtein.subtitle': 'Calories and protein from feeds · per-kg target',
    'catalog.ybuKaloriProtein.keywords': 'nutrition enteral oral feed calorie protein kcal target intensive care icu nepro glucerna oxepa abound nutrison osmolite jevity vital ensure fortimel impact nitrogen ideal adjusted weight espen',
    'category.ivFluid': 'Intraoperative fluids',
    'category.bloodLoss': 'Blood loss tolerance',
    'catalog.maintenanceFluid.title': 'Intraoperative Fluid Calculator',
    'catalog.allowableBloodLoss.title': 'Allowable Blood Loss Calculator',
    'catalog.fosfat.title': 'Phosphate replacement',
    'catalog.fosfat.subtitle': 'GLOSFATE dose, dilution and rate by serum phosphorus',
    'catalog.fosfat.keywords': 'phosphate phosphorus hypophosphataemia hypophosphatemia hyperphosphataemia glosfate sodium glycerophosphate glycophos replacement refeeding dilution infusion rate',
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
# Asistan kataloğundaki bir kategorinin içinde, verilen aracın hemen ardından listelenen statik sayfalar (2026-12-30, Enes)
ARAYA = {'yogun-bakim': [('potassium', dict(id='fosfat', icon='flask-conical', cat='electrolyte', calc='fosfat', href='ybu-fosfat-replasmani/'))]}
SECTIONS = {k: SECTIONS[k] for k in ('anestezi', 'yogun-bakim', 'blok-zamanlama', 'rejyonel', 'etkilesim-atlasi', 'intraoperatif-sivi', 'kanama-tolerans', 'kan-gazi', 'anestezi-skorlari', 'yogun-bakim-skorlari', 'ybu-kalori-protein')}
# Bu kategoriler kendi sayfalarına sahiptir (kategori bağlantısı doğrudan sayfaya gider).
CAT_PAGE = {'ivFluid': 'intraoperatif-sivi', 'bloodLoss': 'kanama-tolerans', 'regional': 'rejyonel', 'bloodGas': 'kan-gazi', 'scores': 'anestezi-skorlari', 'sepsis': 'yogun-bakim-skorlari'}

# Ana başlıkların İngilizce adları ve açıklamaları (/en/ sayfaları)
SECTIONS_EN = {
    'anestezi': ('Anaesthesiology', 'Dose calculators, airway assessment and emergency tools for the operating theatre.'),
    'yogun-bakim': ('Intensive Care', 'Infusion dose calculations, fluid–electrolyte, respiratory and renal replacement tools.'),
    'blok-zamanlama': ('Spinal or block on anticoagulants?', 'YES/NO and the earliest date and time, based on the anticoagulant or antiplatelet drug the patient takes.'),
    'rejyonel': ('Regional Anaesthesia', 'Block timing in patients on antithrombotic drugs, local anaesthetic dose calculator and LAST protocol.'),
    'etkilesim-atlasi': ('Drug Interactions', 'Interaction, severity and mechanism for every drug pair in the patient’s medication list (DDInter 2.0, FDA labels).'),
    'intraoperatif-sivi': ('Intraoperative Fluid Calculator', 'Maintenance fluid, fasting deficit and surgical losses by the 4-2-1 rule.'),
    'kanama-tolerans': ('Allowable Blood Loss Calculator', 'Allowable blood loss based on estimated blood volume and the transfusion threshold.'),
    'kan-gazi': ('Blood Gas Analysis', 'Step-by-step interpretation of arterial blood gas results.'),
    'anestezi-skorlari': ('Anaesthesia Scores', 'Scores and indices used in anaesthesia practice.'),
    'yogun-bakim-skorlari': ('Intensive Care Scores', 'Sepsis, organ dysfunction, early warning and other intensive care scores.'),
    'ybu-kalori-protein': ('ICU Calorie-Protein Calculator', 'Sums daily calories and protein from enteral, oral and modular products and compares them with a per-kg target.'),
}
HBAR_SHORT_EN = {'anestezi': 'Anaesthesia', 'blok-zamanlama': 'Block Timing', 'intraoperatif-sivi': 'Intraoperative Fluids', 'kanama-tolerans': 'Blood Loss', 'ybu-kalori-protein': 'ICU Calorie-Protein'}
# İngilizce sürümü olan sayfalar (site köküne göre yol). Olmayanlara /en/ sayfalarından Türkçe sayfaya bağlantı verilir.
EN_PAGES = set()

def set_lang(lang):
    """Üretimi verilen dile geçirir: başlık adları/açıklamaları ve metin tablosu değişir."""
    global LANG
    LANG = lang
    for sl, sec in SECTIONS.items():
        sec.setdefault('_tr', (sec['title'], sec['lead']))
        sec['title'], sec['lead'] = SECTIONS_EN[sl] if lang == 'en' else sec['_tr']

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
    # STOP-Bang'in asıl yeri Anestezi Skorları; Anesteziyoloji > Havayolu altında da listelenir (2026-12-27, Enes)
    'anestezi': [('ANESTHESIA_CATALOG', ['stopbang'], 'airway')],
}

for slug, s in SECTIONS.items():
    s['slug'] = slug
    s['items'], s['groups'] = [], []
    for cat_name, ord_name in s['srcs']:
        items = [x for x in catalog(cat_name) if x['cat'] in s.get('only', COL) and x['cat'] not in s.get('skip', ())]
        for onceki, yeni in ARAYA.get(slug, ()):
            items.insert(next(i for i, x in enumerate(items) if x['id'] == onceki) + 1, yeni)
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
    return (UI_EN if LANG == 'en' else UI).get(key, default)

def tool_href(x, root):
    return root + (x['href'] if x.get('href') else calc_path(x['calc']))

def tool_card(x, root):
    c, cs = COL[x['cat']]
    title, sub = t(f"catalog.{x['id']}.title"), t(f"catalog.{x['id']}.subtitle")
    q = E(' '.join([title, sub, t(f"catalog.{x['id']}.keywords"), t('category.' + x['cat'])]))
    inner = f'<span class="ti">{icon(x["icon"])}</span><span><b>{E(title)}</b><small>{E(sub)}</small></span>'
    if x['calc']:
        return f'<a class="tool" href="{tool_href(x, root)}" style="--c:{c};--cs:{cs}" data-q="{q}">{inner}{icon("arrow-right", "ic go")}</a>'
    return ''  # Hazır olmayan araç yayında gösterilmez (yarım/"yakında" görünümü olmasın).

# Yazı tipleri siteden sunulur (assets/fonts, assets/css/fonts.css); ilk ekranda kullanılanlar önden yüklenir.
FONTS = '\n'.join(f'<link rel="preload" href="/assets/fonts/{n}.woff2" as="font" type="font/woff2" crossorigin>' for n in
                  ('inter-latin', 'inter-latin-ext', 'plus-jakarta-sans-latin', 'plus-jakarta-sans-latin-ext')) + '\n<link rel="stylesheet" href="/assets/css/fonts.css">'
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
    '': ('Anestezi ve Yoğun Bakım Hesaplayıcıları — Anestezim',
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
    'tup-lma-bleyd-boyutu/': ('Entübasyon Tüpü, LMA ve Laringoskop Bleyd Boyutu — Anestezim',
                              'Yaş, kilo ve boya göre entübasyon tüpü numarası ve derinliği, LMA ve i-gel boyu, laringoskop bleydi numarası. Yenidoğan, çocuk ve erişkin için kaynaklı hesaplama ve tablolar.'),
    'preoperatif-ilac-kesme/': ('Ameliyattan Önce Kesilecek İlaçlar: Kaç Gün Önce Kesilir?',
                               'Ameliyattan önce hangi ilaç kesilir, hangisine devam edilir? Kan sulandırıcı, diyabet, tansiyon, psikiyatri ve bitkisel ürünler dahil 1.400’den fazla ilaç, kesme süreleri, kaynaklı.'),
    'sinir-blogu-ilac-hazirlama/': ('Sinir Bloğu Dozları: Hacim, Derişim ve Adjuvan Hazırlama',
                               'Periferik sinir ve fasya planı bloklarında enjektör hazırlama: kaç mL lokal anestezik, hangi derişim, deksametazon, deksmedetomidin ve adrenalin dozu; kaynaklı hesaplama.'),
    'ybu-antibiyotik/': ('Antibiyotik Renal Doz Ayarı: GFR, Kreatinin Klerensi ve CRRT — Anestezim',
                        'Kilo ve kreatininle kreatinin klerensi ve eGFR hesabı; antibiyotik dozunun böbrek işlevine, hemodiyalize ve CRRT akımına göre ayarlanması. Kaynakları yan yana gösterilir.'),
    'ybu-crrt/': ('CRRT Reçetesi, Filtre ve Mod Seçimi (CVVH, CVVHD, CVVHDF) — Anestezim',
                  'Yoğun bakımda endikasyona göre hemofiltre ve CRRT modu seçimi; kilo ve hematokritle doz, kan akımı, filtrasyon fraksiyonu, sitrat ve net ultrafiltrasyon hesabı. Güncel kaynaklı.'),
    'ybu-fosfat-replasmani/': ('Fosfat Replasmanı: Hipofosfatemide GLOSFATE Dozu — Anestezim',
                               'Erişkin yoğun bakımda serum fosforuna göre fosfat replasmanı: GLOSFATE dozu, periferik ve santral dilüsyon, infüzyon hızı, laboratuvar kontrolü ve güvenlik.'),
    'beyin-olumu/': ('Beyin Ölümü Tanısı, Apne Testi ve Donör Bakımı — Anestezim',
                     'Beyin ölümü tanısı için gerekenler, adım adım işaretlenen apne testi ve organ donöründe vazopressin, noradrenalin, inotrop, desmopressin ve steroid dozları; kaynaklı.'),
    'picco-parametreleri/': ('PiCCO Parametreleri: Normal Değerler ve Anlamları — Anestezim',
                             'PiCCO monitöründeki CI, GEDI, SVV, PPV, SVRI, GEF, CFI, dPmx, ELWI, PVPI ve diğer parametrelerin normal aralıkları; düşük ve yüksek değer ne anlama gelir, kaynaklı.'),
    'pediatrik-ilac-dozlari/': ('Pediatrik İlaç Dozları: Kiloya Göre Anestezi Dozu Hesaplama',
                               'Çocuklarda anestezik, opioid, kas gevşetici, acil, antiemetik, steroid ve analjezik ilaç dozları: kilo, yaş ve vücut yüzey alanına göre hesaplama, kaynaklı mg/kg dozları.'),
    'ybu-protein-amino-asit/': ('Yoğun Bakımda Protein ve Amino Asit Dozu, Solüsyon Seçimi',
                                'Yoğun bakımda böbrek ve karaciğer yetmezliği, sepsis, yanık, obezite ve diğer durumlarda protein hedefi ve amino asit solüsyonu seçimi; piyasa adlarıyla ürün tabloları, kaynaklı.'),
    'ybu-mama-secimi/': ('Yoğun Bakımda Mama Seçimi: Hastalığa Göre Enteral Ürün',
                         'Yoğun bakımda diyabet, böbrek ve karaciğer yetmezliği, KOAH, ARDS, pankreatit, sepsis ve diğer durumlarda hangi enteral mama: ESPEN ve ASPEN/SCCM önerileri, 28 ürünün karşılaştırma tablosu, kaynaklı.'),
    'rejyonel/last-protokolu/': ('LAST Kontrol Listesi: Acil Adımlar ve Lipid Dozu — Anestezim', None),
    'kilavuzlar/malign-hipertermi/': ('Malign Hipertermi Tedavisi: Kriz Algoritması ve Dantrolen Dozu',
                                      'Malign hipertermi krizinde adım adım algoritma: tanı, dantrolen dozları, soğutma, hiperkalemi ve aritmi tedavisi, yoğun bakım izlemi, nüks ve sevk; EMHG 2024, MHAUS ve JSA 2025 karşılaştırmalı, kaynaklı.'),
    'kilavuzlar/last-protokolu/': ('Lokal Anestezik Sistemik Toksisitesi (LAST): Protokol ve Tedavi',
                                   'Lokal anestezik sistemik toksisitesi (LAST) protokolü: tanı, nöbet ve aritmi yönetimi, %20 lipid emülsiyonu dozları (ASRA 2020, Association of Anaesthetists 2023, ERC 2025, AHA 2025), izlem ve bildirim; kaynaklı.'),
    'kilavuzlar/erc-2025-als/': ('ERC 2025 İleri Yaşam Desteği (ALS) Kılavuzu: Türkçe Özet',
                                 'ERC 2025 erişkin ileri yaşam desteği kılavuzunun Türkçe özeti: ALS algoritması, adrenalin ve amiodaron dozları, defibrilasyon, havayolu, 4H–4T, periarrest taşiaritmi ve bradikardi tabloları; kaynaklı.'),
    'kilavuzlar/pediatrik-intraoperatif-arrest/': ('Pediatrik İntraoperatif Kardiyak Arrest: Algoritma ve Dozlar',
                                                   'Pediatrik intraoperatif kardiyak arrest yönetimi: AHA 2025 PALS, ERC 2025 PLS ve PeRLS 2025 temelinde algoritma, KPR hedefleri, adrenalin/amiodaron ve defibrilasyon dozları, ameliyathane nedenleri ve ROSC bakımı.'),
    'intraoperatif-sivi/': ('İntraoperatif Sıvı Hesabı: İdame Sıvı ve Açık Kaybı — Anestezim',
                            '4-2-1 kuralına göre saatlik idame sıvı, açlık defisiti ve cerrahi alan kaybı hesaplayıcısı.'),
    'kanama-tolerans/': ('Kanama Tolerans Hesaplayıcı: İzin Verilen Kan Kaybı — Anestezim',
                         'Tahmini kan hacmi ve hedef hematokrite göre izin verilen kan kaybı ve transfüzyon eşiği hesaplayıcısı.'),
    'anestezi-skorlari/': ('Anestezi Skorları: LEMON, MACOCHA, El-Ganzouri — Anestezim',
                           'Zor havayolu öngörüsü için LEMON, MACOCHA, Wilson risk skoru ve El-Ganzouri (SARI) hesaplayıcıları.'),
    'yogun-bakim-skorlari/': ('Yoğun Bakım Skorları: SOFA, APACHE II, GKS — Anestezim',
                              'SOFA, SOFA-2, qSOFA, APACHE II, NEWS2, CAM-ICU, CPOT, mNUTRIC ve diğer yoğun bakım skorlarının hesaplayıcıları.'),
    'kilavuzlar/': ('Anestezi ve Yoğun Bakım Kılavuzları ve Algoritmaları (PDF) — Anestezim',
                    'Morbid obezite, yaşlı hasta farmakolojisi, ARDS, PADIS, postpartum kanama ve diğer konularda anestezi ve yoğun bakım kılavuzları, PDF olarak.'),
}
SEO_EN = {
    '': ('Anaesthesia and Intensive Care Calculators — Anestezim',
         'Dose calculators, clinical scores, blood gas analysis, block timing in anticoagulated patients and PDF guidelines for anaesthesia and intensive care in one place.'),
    'anestezi/': ('Anaesthesia Dose Calculators and Tools — Anestezim',
                  'Drug dose calculators, airway assessment and emergency tools for the operating theatre; every tool opens straight to the calculator.'),
    'yogun-bakim/': ('Intensive Care Calculators and Infusion Doses — Anestezim',
                     'Infusion dose calculations, fluid–electrolyte, respiratory and renal replacement calculators for quick access in the ICU.'),
    'kan-gazi/': ('Blood Gas Analysis and Interpretation — Anestezim',
                  'Step-by-step interpretation of arterial blood gas results: the six-step Boston approach, anion gap, Winters’ formula, delta ratio and the Stewart method.'),
    'rejyonel/': ('Regional Anaesthesia: Block Timing, LA Dose, LAST — Anestezim',
                  'Block timing in patients on antithrombotic drugs, a local anaesthetic dose calculator and the LAST (local anaesthetic systemic toxicity) protocol.'),
    'rejyonel/lokal-anestezik-doz/': ('Local Anaesthetic Dose Calculator (mg and mg/kg) — Anestezim',
                                      'Total milligrams and mg/kg from local anaesthetic concentration and volume; patient weight only.'),
    'tup-lma-bleyd-boyutu/': ('Endotracheal Tube, LMA and Blade Size Calculator — Anestezim',
                              'Endotracheal tube size and depth, LMA and i-gel size and laryngoscope blade by age, weight and height. Referenced calculator and tables for neonates, children and adults.'),
    'preoperatif-ilac-kesme/': ('Stopping Medicines Before Surgery: How Many Days? — Anestezim',
                               'Which medicines to stop before surgery and which to continue: over 1,400 drugs including anticoagulants, diabetes, blood pressure, psychiatric and herbal products, with intervals and references.'),
    'sinir-blogu-ilac-hazirlama/': ('Nerve Block Drug Preparation: Volume, Concentration, Adjuvants — Anestezim',
                               'Prepare the syringe for peripheral nerve and fascial plane blocks: local anaesthetic volume and concentration, dexamethasone, dexmedetomidine and epinephrine doses, with references.'),
    'ybu-antibiyotik/': ('Antibiotic Renal Dosing: GFR, Creatinine Clearance and CRRT — Anestezim',
                        'Calculate creatinine clearance and eGFR, then adjust antibiotic doses for renal function, haemodialysis or CRRT effluent flow, with sources shown side by side.'),
    'ybu-crrt/': ('CRRT Prescription, Filter and Mode Selection (CVVH, CVVHD, CVVHDF) — Anestezim',
                  'Choose the haemofilter and CRRT mode by ICU indication; calculate dose, blood flow, filtration fraction, citrate and net ultrafiltration from weight and haematocrit, with current references.'),
    'ybu-fosfat-replasmani/': ('Phosphate Replacement in ICU: Sodium Glycerophosphate Dose — Anestezim',
                               'Phosphate replacement by serum phosphorus in adult intensive care: sodium glycerophosphate dose, peripheral and central dilution, infusion rate, checks and safety.'),
    'beyin-olumu/': ('Brain Death: Diagnosis, Apnoea Test and Donor Care Doses — Anestezim',
                     'Requirements for brain death diagnosis, a step-by-step tick-through apnoea test, and vasopressin, noradrenaline, inotrope, desmopressin and steroid doses for organ donors, with references.'),
    'picco-parametreleri/': ('PiCCO Parameters: Normal Values and Meaning — Anestezim',
                             'Normal ranges of CI, GEDI, SVV, PPV, SVRI, GEF, CFI, dPmx, ELWI, PVPI and the other PiCCO monitor parameters, and what low and high values mean, with references.'),
    'pediatrik-ilac-dozlari/': ('Paediatric Anaesthesia Drug Dose Calculator (mg/kg and m²) — Anestezim',
                               'Paediatric doses of anaesthetics, opioids, muscle relaxants, emergency drugs, antiemetics, steroids and analgesics, calculated by weight, age and body surface area, with references.'),
    'ybu-protein-amino-asit/': ('ICU Protein and Amino Acid Selection: Dose, Solution, Product — Anestezim',
                                'Protein targets and amino acid solution choice in the ICU by kidney and liver failure, sepsis, burns, obesity and more; product tables by brand name, with references.'),
    'ybu-mama-secimi/': ('ICU Enteral Formula Selection by Disease (ESPEN, ASPEN) — Anestezim',
                         'Which enteral formula in the ICU for diabetes, kidney or liver failure, COPD, ARDS, pancreatitis, sepsis and more: ESPEN and ASPEN/SCCM recommendations and a comparison table of 28 products, with references.'),
    'rejyonel/last-protokolu/': ('LAST Checklist: Emergency Steps and Lipid Dose — Anestezim', None),
    'kilavuzlar/malign-hipertermi/': ('Malignant Hyperthermia: Crisis Algorithm and Dantrolene Dose',
                                      'Malignant hyperthermia crisis algorithm: recognition, dantrolene dosing, cooling, hyperkalaemia and ICU care. EMHG 2024, MHAUS and JSA 2025 compared.'),
    'kilavuzlar/last-protokolu/': ('Local Anaesthetic Systemic Toxicity (LAST): Protocol and Treatment',
                                   'LAST protocol: recognise local anaesthetic systemic toxicity, manage seizures and arrhythmias, dose 20% lipid emulsion. Four current guidelines compared.'),
    'kilavuzlar/erc-2025-als/': ('ERC 2025 Adult ALS Guideline: Summary and Algorithm',
                                 'ERC 2025 adult ALS guideline in one page: algorithm, adrenaline and amiodarone doses, defibrillation, 4 Hs and 4 Ts, peri-arrest arrhythmias. Referenced.'),
    'kilavuzlar/pediatrik-intraoperatif-arrest/': ('Paediatric Intraoperative Cardiac Arrest: Algorithm and Doses',
                                                   'Paediatric intraoperative cardiac arrest management based on AHA 2025 PALS, ERC 2025 PLS and PeRLS 2025: crisis algorithm, CPR targets, adrenaline/amiodarone and defibrillation doses, operating room causes and post-ROSC care.'),
    'intraoperatif-sivi/': ('Intraoperative Fluid Calculator: Maintenance and Deficit — Anestezim',
                            'Hourly maintenance fluid, fasting deficit and surgical losses by the 4-2-1 rule.'),
    'kanama-tolerans/': ('Allowable Blood Loss Calculator — Anestezim',
                         'Allowable blood loss and transfusion threshold from estimated blood volume and target haematocrit.'),
    'anestezi-skorlari/': ('Anaesthesia Scores: LEMON, MACOCHA, El-Ganzouri — Anestezim',
                           'Calculators for difficult airway prediction (LEMON, MACOCHA, Wilson risk score, El-Ganzouri/SARI) and other anaesthesia scores.'),
    'yogun-bakim-skorlari/': ('Intensive Care Scores: SOFA, APACHE II, qSOFA — Anestezim',
                              'Calculators for SOFA, SOFA-2, qSOFA, APACHE II, NEWS2, CAM-ICU, CPOT, mNUTRIC and other intensive care scores.'),
    'kilavuzlar/': ('Anaesthesia and Intensive Care Guidelines and Algorithms (PDF) — Anestezim',
                    'Anaesthesia and intensive care guidance documents (in Turkish) on morbid obesity, older patients, ARDS, PADIS, postpartum haemorrhage and more, as PDFs.'),
}
# Ana sayfadaki yapılandırılmış veri: yalnızca sitede açıkça yazan bilgiler.
JSONLD = json.dumps({'@context': 'https://schema.org', '@graph': [
    {'@type': 'WebSite', '@id': SITE + '#site', 'name': 'Anestezim', 'url': SITE, 'inLanguage': 'tr-TR',
     'publisher': {'@id': SITE + '#yazar'}},
    {'@type': 'Person', '@id': SITE + '#yazar', 'name': 'Dr. Enes Hopan', 'jobTitle': 'Asistan Dr.', 'url': SITE + 'hakkinda/',
     'affiliation': {'@type': 'CollegeOrUniversity', 'name': 'Karadeniz Teknik Üniversitesi Tıp Fakültesi'}},
]}, ensure_ascii=False)
JSONLD_EN = json.dumps({'@context': 'https://schema.org', '@graph': [
    {'@type': 'WebSite', '@id': SITE + 'en/#site', 'name': 'Anestezim', 'url': SITE + 'en/', 'inLanguage': 'en',
     'publisher': {'@id': SITE + '#yazar'}},
    {'@type': 'Person', '@id': SITE + '#yazar', 'name': 'Dr. Enes Hopan', 'jobTitle': 'Resident Physician', 'url': SITE + 'en/hakkinda/',
     'affiliation': {'@type': 'CollegeOrUniversity', 'name': 'Karadeniz Technical University Faculty of Medicine'}},
]}, ensure_ascii=False)

def head(title, desc, root, canon, noindex=False):
    seo = SEO_EN if LANG == 'en' else SEO
    if not noindex and canon in seo:
        title, desc = seo[canon][0], seo[canon][1] or desc
    url = SITE + L('', 'en/') + canon
    return f'''<!doctype html>
<html lang="{L('tr', 'en')}" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
{DESKTOP}
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#F8FAFD">
{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{url}">'}
<meta property="og:type" content="website"><meta property="og:site_name" content="Anestezim"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:locale" content="{L('tr_TR', 'en_GB')}">{'' if noindex else f'<meta property="og:url" content="{url}">'}
<meta property="og:image" content="{SITE}assets/img/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Anestezim.com">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}">
{f'<script type="application/ld+json">{L(JSONLD, JSONLD_EN)}</script>' if canon == '' and not noindex else ''}
<!--ALT-->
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
<script src="{root}assets/js/search.js" data-root="{root}" data-index="/assets/data/{L('araclar', 'araclar-en')}.json" defer></script>
{BEACON}
</head>
<body>
<!-- Bu dosya tools/build.py ile üretilir; elle düzenlemeyin. -->
<script src="{root}assets/js/lang.js"></script>
<a class="skip" href="#icerik">{L('İçeriğe geç', 'Skip to content')}</a>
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
    # Kılavuzlar ve Algoritmalar: masaüstünde de görünen açılır başlık; panelde tüm kılavuzlar + LAST Protokolü (Enes, 2026-12-20)
    kc = ' aria-current="page"' if current == 'kilavuzlar' else ''
    out.append(f'      <li class="ndd anes kil"><a class="ndd-t" href="{root}kilavuzlar/" aria-haspopup="true" aria-expanded="false"{kc}>'
               f'{L("Kılavuzlar ve Algoritmalar", "Guidelines and Algorithms")}{icon("chevron-down", "ic ndd-c")}</a>{kil_fly(root).replace("<div class=\"fly", "<div class=\"fly ndd-p", 1)}</li>')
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
        short = (HBAR_SHORT_EN if LANG == 'en' else HBAR_SHORT).get(sl)
        lab = f' title="{E(sec["title"])}"' if short else ''
        lis.append(f'<li class="hb {sec["key"]}"><a class="hb-t" href="{main_href(sl, sec, root)}"{lab}{" aria-current=\"page\"" if on else ""}>'
                   f'<span class="sd">{icon(sec["icon"])}</span><span class="nm">{E(short or sec["title"])}</span>'
                   f'{icon("chevron-down", "ic hb-c") if f else ""}</a>{f}</li>')
    # SSS karosu (2026-12-20, Enes: ana sayfada SSS'ye giriş yoktu) → 15 karo: masaüstünde 5 sütun × 3 satır
    for h, l, ic, k in ((f'{root}kilavuzlar/', L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms'), 'book-open', 'kilavuzlar'),
                        (f'{root}sss/', L('Sık Sorulan Sorular', 'FAQ'), 'circle-help', 'sss'), (f'{root}hakkinda/', L('Hakkında', 'About'), 'user', 'hakkinda'),
                        (f'{root}iletisim/', L('İletişim', 'Contact'), 'mail', 'iletisim')):
        kf = kil_fly(root) if k == 'kilavuzlar' else ''  # Kılavuzlar: LAST Protokolü alt sayfası açılır panelde
        lis.append(f'<li class="hb site{" kil" if kf else ""}"><a class="hb-t" href="{h}"{" aria-current=\"page\"" if k and k == current else ""}>'
                   f'<span class="sd">{icon(ic)}</span><span class="nm">{l}</span>{icon("chevron-down", "ic hb-c") if kf else ""}</a>{kf}</li>')
    # tek sayıda karo: telefonda son karo iki sütunu kaplar (sınıfla; açılan panel satırı nth-child sayımını bozmasın)
    if len(lis) % 2:
        lis[-1] = lis[-1].replace('<li class="hb ', '<li class="hb wide ', 1)
    # Dokunmatik/dar ekranda açılan panel (2026-12-20, Enes): site.js bu satırı dokunulan karonun satırının hemen altına
    # taşır (tam genişlik, sonraki karolar aşağı kayar); bandın en altında açılmaz.
    return f'''<nav class="hbar" aria-label="{L('Ana başlıklar', 'Main sections')}">
  <div class="container">
    <ul>
      {chr(10).join(lis)}
      <li class="hb-panel" hidden></li>
    </ul>
  </div>
</nav>
'''

def nav(root, current=None, bar=False):
    """bar=True: başlıklar bantta (hbar) olduğundan üst menü yalnız logo, tema ve aramadan oluşur (çift gösterim yok)."""
    home = root or './'
    # 'Hesaplayıcılar' sekmesi Enes'in isteğiyle kaldırıldı (2026-12-18); /anestezi/ adresi ve sol liste duruyor.
    # Kılavuzlar ve Algoritmalar artık açılır başlık (nav_dd sonunda, LAST Protokolü alt sayfasıyla; 2026-12-20)
    items = [(f'{root}sss/', L('SSS', 'FAQ'), 'sss'),
             (f'{root}hakkinda/', L('Hakkında', 'About'), 'hakkinda'), (f'{root}iletisim/', L('İletişim', 'Contact'), 'iletisim')]
    cur = current
    lis = nav_dd(root, current) + '\n' + '\n'.join(f'      <li><a href="{h}"{" aria-current=\"page\"" if k and k == cur else ""}>{l}</a></li>' for h, l, k in items)
    moon = '<svg class="ic ic-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>'
    sun = '<svg class="ic ic-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></svg>'
    return f'''<nav class="nav" aria-label="{L('Ana menü', 'Main menu')}" data-open="false">
  <div class="container">
    <a class="brand" href="{home}"><img src="{root}assets/img/logo.svg" alt="" width="44" height="44"><span class="bt"><span>Anestezim<b>.com</b></span><small>Dr. Enes Hopan</small></span></a>
    {'' if bar else f'''<ul id="menu">
{lis}
    </ul>'''}
    <!--LANGBTN-->
    <button class="theme-btn" type="button" data-theme-toggle aria-label="{L('Temayı değiştir', 'Toggle theme')}" title="{L('Açık / Koyu tema', 'Light / dark theme')}">{moon}{sun}</button>
    <button class="search-btn" type="button" data-search-open aria-label="{L('Sitede ara', 'Search the site')}">{icon("search")}<span class="lbl">{L('Ara', 'Search')}</span><kbd data-kbd aria-hidden="true" hidden>Ctrl K</kbd></button>
    {'' if bar else f'<button class="menu-btn" type="button" aria-controls="menu" aria-expanded="false" aria-label="{L("Menüyü aç", "Open menu")}">{icon("list")}</button>'}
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
        <p>{L("İçerikler genel bilgilendirme amaçlıdır; muayene, tanı ve tedavinin yerini tutmaz. Hesaplayıcılar karar destek amaçlıdır, onaylı bir tıbbi cihaz değildir. Acil durumlarda 112'yi arayın.", "Content is for general information only and does not replace examination, diagnosis or treatment. The calculators are decision-support tools, not an approved medical device. In an emergency, call your local emergency number (112 in Türkiye).")}</p>
      </div>
      <div><h2>{E(SECTIONS['anestezi']['title'])}</h2><ul>{col('anestezi')}<li><a href="{root}tup-lma-bleyd-boyutu/">{L('Tüp, LMA ve Bleyd Boyutu', 'Tube, LMA and Blade Size')}</a></li><li><a href="{root}preoperatif-ilac-kesme/">{L('Preoperatif İlaç Kesme', 'Stopping Medicines Before Surgery')}</a></li><li><a href="{root}sinir-blogu-ilac-hazirlama/">{L('Sinir Bloğu İlaç Hazırlama', 'Nerve Block Drug Preparation')}</a></li><li><a href="{root}pediatrik-ilac-dozlari/">{L('Pediatrik İlaç Dozları', 'Paediatric Drug Doses')}</a></li>{col('blok-zamanlama', 'rejyonel', 'etkilesim-atlasi', 'intraoperatif-sivi', 'kanama-tolerans', 'anestezi-skorlari')}</ul></div>
      <div><h2>{E(SECTIONS['yogun-bakim']['title'])}</h2><ul>{col('yogun-bakim', 'yogun-bakim-skorlari', 'kan-gazi', 'ybu-kalori-protein')}<li><a href="{root}ybu-antibiyotik/">{L('Antibiyotik Renal ve CRRT Dozu', 'Antibiotic Renal and CRRT Dosing')}</a></li><li><a href="{root}ybu-crrt/">{L('CRRT: Filtre, Mod ve Reçete', 'CRRT: Filter, Mode, Prescription')}</a></li><li><a href="{root}beyin-olumu/">{L('Beyin Ölümü ve Donör Bakımı', 'Brain Death and Donor Care')}</a></li><li><a href="{root}ybu-mama-secimi/">{L('YBÜ’de Mama Seçimi', 'ICU Enteral Formula Selection')}</a></li><li><a href="{root}ybu-protein-amino-asit/">{L('YBÜ’de Protein ve Amino Asit', 'ICU Protein and Amino Acids')}</a></li><li><a href="{root}picco-parametreleri/">{L('PiCCO Parametreleri', 'PiCCO Parameters')}</a></li></ul></div>
      <div><h2>Site</h2><ul>
        <li><a href="{root}kilavuzlar/">{L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms')}</a></li>
        <li><a href="{root}sss/">{L('Sık Sorulan Sorular', 'FAQ')}</a></li>
        <li><a href="{root}hakkinda/">{L('Hakkında', 'About')}</a></li>
        <li><a href="{root}iletisim/">{L('İletişim', 'Contact')}</a></li>
        <li><a href="{root}gizlilik/">{L('Gizlilik ve Çerez Politikası', 'Privacy and Cookie Policy')}</a></li>
        <li><a href="{root}kullanim-kosullari/">{L('Kullanım Koşulları ve Tıbbi Sorumluluk Reddi', 'Terms of Use and Medical Disclaimer')}</a></li>
        <li><button class="cc-open" type="button" data-consent-open>{L('Çerez tercihleri', 'Cookie preferences')}</button></li>
        <li><a href="/" hreflang="tr" lang="tr" data-lang-set="tr">Türkçe</a> · <a href="/en/" hreflang="en" lang="en" data-lang-set="en">English</a></li></ul></div>
    </div>
    <div class="f-bottom"><span>© <span data-year>2026</span> anestezim.com</span><span>{L('İkonlar: Lucide (ISC lisansı)', 'Icons: Lucide (ISC licence)')}</span></div>
  </div>
</footer>
</body>
</html>
'''

def notice():
    return f'''<aside class="notice reveal" role="note">
      <span class="n-ic">{icon("shield-alert")}</span>
      <div><strong>{L('Hesaplayıcılar karar destek amaçlıdır.', 'The calculators are for decision support.')}</strong>
      <p>{L('Onaylı bir tıbbi cihaz değildir ve klinik değerlendirmenin yerini almaz. Doz ve tedavi kararları hastanın durumu, kurum protokolleri ve güncel kılavuzlar gözetilerek hekim tarafından verilir. Her hesaplayıcının kaynakçası kendi bilgi ekranındadır.', 'They are not an approved medical device and do not replace clinical judgement. Dose and treatment decisions are made by the physician, taking into account the patient’s condition, institutional protocols and current guidelines. Each calculator lists its references on its own information screen.')}</p></div>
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
        out += (f'<div class="fly-kid {ks["key"]}"><span class="fly-kid-h">{L("Alt başlık", "Subsection")}</span>'
                f'<a class="fly-all" href="{root}{k}/"{" aria-current=\"page\"" if k == current else ""}><span class="fk-t">{icon(ks["icon"])}{E(ks["title"])}</span><em>{len(ks["ready"])} {L("araç", "tools")}</em>{icon("arrow-right")}</a>'
                f'{fly_details(ks, root)}</div>')
    return out

# Doğrudan sayfalı başlığın altındaki ek sayfalar (Enes, 2026-12-22): başlığın üzerine gelince/dokununca panelde listelenir.
EK_SAYFALAR = {'ybu-kalori-protein': [('ybu-mama-secimi/', 'YBÜ’de Mama Seçimi', 'ICU Enteral Formula Selection'),
                                  ('ybu-protein-amino-asit/', 'YBÜ’de Protein ve Amino Asit', 'ICU Protein and Amino Acids')]}

# Kategorili başlığın panelinde en üstte duran ek sayfa bağlantıları (Enes, 2026-12-22): Anesteziyoloji → Pediatrik İlaç Dozları
FLY_EK = {'anestezi': [('preoperatif-ilac-kesme/', 'Preoperatif İlaç Kesme', 'Stopping Medicines Before Surgery', 'pill'),
                       ('sinir-blogu-ilac-hazirlama/', 'Sinir Bloğu İlaç Hazırlama', 'Nerve Block Drug Preparation', 'syringe'),
                       ('pediatrik-ilac-dozlari/', 'Pediatrik İlaç Dozları', 'Paediatric Drug Doses', 'baby'),
                       ('tup-lma-bleyd-boyutu/', 'Tüp, LMA ve Bleyd Boyutu', 'Tube, LMA and Blade Size', 'ruler')],
          'yogun-bakim': [('ybu-antibiyotik/', 'Antibiyotik Renal / CRRT Dozu', 'Antibiotic Renal / CRRT Dosing', 'pill'),
                          ('ybu-crrt/', 'CRRT: Filtre, Mod ve Reçete', 'CRRT: Filter, Mode, Prescription', 'droplets'),
                          ('picco-parametreleri/', 'PiCCO Parametreleri', 'PiCCO Parameters', 'monitor-dot'),
                          ('beyin-olumu/', 'Beyin Ölümü ve Donör Bakımı', 'Brain Death and Donor Care', 'brain')]}

def fly_ek(sl, root):
    return ''.join(f'<a class="fly-all fly-ek" href="{root}{u}"><span class="fk-t">{icon(ic)}{L(tr, en)}</span>{icon("arrow-right")}</a>' for u, tr, en, ic in FLY_EK.get(sl, ()))

def ek_fly(sl, sec, root):
    c = COL['nutrition']
    return (f'<div class="fly flat" role="group" aria-label="{E(sec["title"])} {L("sayfaları", "pages")}">'
            f'<ul style="--c:{c[0]};--cs:{c[1]}"><li><a href="{root}{sl}/">{E(sec["title"])}</a></li>'
            + ''.join(f'<li><a href="{root}{u}">{L(tr, en)}</a></li>' for u, tr, en in EK_SAYFALAR[sl]) + '</ul></div>')

def fly(sl, sec, root):
    """Sol listede üzerine gelince/tıklayınca açılan kategori ve araç paneli."""
    if sl in EK_SAYFALAR:
        return ek_fly(sl, sec, root)
    if sec.get('direct'):
        return ''
    gs = [(c, [x for x in es if x['calc']]) for c, es in sec['groups']]
    gs = [(c, es) for c, es in gs if es]
    if kids(sl):
        return (f'<div class="fly" role="group" aria-label="{E(sec["title"])} {L("araçları", "tools")}"><a class="fly-all" href="{root}{sl}/">{L(E(sec["title"]) + " sayfasına git", "Go to " + E(sec["title"]))}{icon("arrow-right")}</a>'
                f'{fly_details(sec, root)}{fly_kids(sl, root)}</div>')
    if sum(len(es) for _, es in gs) <= 1:
        return ''  # tek araç: açılır panel yok, bağlantı doğrudan araca/sayfaya gider
    one = len(gs) == 1  # tek kategori: araçlar doğrudan listelenir
    if one:
        c, es = gs[0]
        lis = ''.join('<li><a href="' + tool_href(x, root) + '">' + E(t("catalog." + x["id"] + ".title")) + '</a></li>' for x in es)
        return (f'<div class="fly flat" role="group" aria-label="{E(sec["title"])} {L("araçları", "tools")}"><a class="fly-all" href="{root}{sl}/">{L(E(sec["title"]) + " sayfasına git", "Go to " + E(sec["title"]))}{icon("arrow-right")}</a>'
                f'<ul style="--c:{COL[c][0]};--cs:{COL[c][1]}">{lis}</ul></div>')
    det = ''.join(
        f'<details{" open" if one else ""} style="--c:{COL[c][0]};--cs:{COL[c][1]}"><summary><span class="gi">{icon(CAT_ICONS.get(c, "circle-dot"))}</span>{E(t("category." + c))}<em>{len(es)}</em>{icon("chevron-down", "ic chev")}</summary>'
        f'<ul>{"".join("<li><a href=\"" + tool_href(x, root) + "\">" + E(t("catalog." + x["id"] + ".title")) + "</a></li>" for x in es)}</ul></details>'
        for c, es in gs)
    return (f'<div class="fly" role="group" aria-label="{E(sec["title"])} {L("araçları", "tools")}"><a class="fly-all" href="{root}{sl}/">{L(E(sec["title"]) + " sayfasına git", "Go to " + E(sec["title"]))}{icon("arrow-right")}</a>{fly_ek(sl, root)}{det}</div>')

# Kaldırılan kategori anchor'ları: eski bağlantılar yeni ana başlığa yönlenir (ör. /anestezi/#sivi-kan).
LEGACY_HASH = {'anestezi': '<script>if(location.hash===\'#sivi-kan\')location.replace(\'../hesaplayici/intraoperatif-sivi/\');</script>\n'}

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
    sec_nav = f'<ul class="sec-cats" aria-label="{L("Bu bölümdeki kategoriler ve alt başlıklar", "Categories and subsections in this section")}">{chips}</ul>' if chips else ''
    groups = '\n'.join(f'''<div class="group" id="{SLUG[c]}" style="--c:{COL[c][0]};--cs:{COL[c][1]}">
        <div class="group-h"><span class="gi">{icon(CAT_ICONS.get(c, "circle-dot"))}</span><h2>{E(t("category." + c))}</h2><span>{len(res)} {L("araç", "tools")}</span></div>
        <div class="tools">{"".join(tool_card(x, root) for x in res)}</div>
      </div>''' for c, es in s['groups'] if (res := [x for x in es if x['calc']]))
    k = s['key']
    konular = ''
    return head(f"{s['title']} — Anestezim", s['lead'], root, slug + '/') + nav(root, slug, bar=True) + f'''
<main id="icerik">
<header class="page-hero {k}">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="../">{L('Ana sayfa', 'Home')}</a>{icon("chevron-right")}{f'<a href="../{s["parent"]}/">{E(SECTIONS[s["parent"]]["title"])}</a>' + icon("chevron-right") if s.get("parent") else ""}<span aria-current="page">{E(s["title"])}</span></nav>
    <div class="ph-grid">
      <div>
        <span class="eyebrow">{E(SECTIONS[s["parent"]]["title"]) + L(" · alt başlık", " · subsection") if s.get("parent") else L("Bölüm", "Section")}</span>
        <h1>{E(s["title"])}</h1>
        <p class="lead">{E(s["lead"])}</p>
        <div class="ph-actions">
          <a class="btn btn-{k}" href="#{SLUG[s["groups"][0][0]]}">{L('Araçlara git', 'Go to tools')}{icon("arrow-right")}</a>
        </div>
      </div>
      <div class="ph-stats"><div><b>{ready}</b><span>{L('hazır araç', 'tools')}</span></div><div><b>{ncat}</b><span>{L('kategori', 'categories')}</span></div></div>
    </div>
  </div>
</header>

<section aria-label="{E(s["title"])} {L('araçları', 'tools')}" style="--c:var(--{k}-ink)">
  <div class="container">
    <div>
      {sec_nav}
      {''.join(f'<p><a class="btn btn-ghost" href="../{u}">{icon(ic)}{L(tr, en)}{icon("arrow-right")}</a></p>' for u, tr, en, ic in (FLY_EK['anestezi'][1:2] if slug == 'rejyonel' else FLY_EK.get(slug, ())))}
      <div class="filter">
        {icon("search")}
        <label class="sr-only" for="q">{L(E(s["title"]) + ' araçlarında ara', 'Search ' + E(s["title"]) + ' tools')}</label>
        <input id="q" type="search" placeholder="{L(E(s["title"]) + ' araçlarında ara: ilaç, skor, kısaltma…', 'Search ' + E(s["title"]) + ' tools: drug, score, abbreviation…')}" autocomplete="off" spellcheck="false">
        <button class="clear" type="button" aria-label="{L('Aramayı temizle', 'Clear search')}">{icon("x")}</button>
      </div>
{groups}
      <div class="empty" role="status">
        <div class="e-ic">{icon("search")}</div>
        <h3>{L('“<span data-q-echo></span>” için araç bulunamadı', 'No tools found for “<span data-q-echo></span>”')}</h3>
        <p>{L('Farklı bir ilaç adı, skor veya kısaltma deneyin.', 'Try a different drug name, score or abbreviation.')}</p>
        <button class="btn btn-ghost" type="button" data-clear-filter>{L('Aramayı temizle', 'Clear search')}</button>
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
        <ul aria-label="{L('Öne çıkanlar', 'Highlights')}">{tags}</ul>
        <div class="a-foot"><span class="count">{len(s["ready"])}<small>{L('hazır araç', 'tools')}</small></span><span class="link-arrow">{L('Araçlara git', 'Go to tools')}{icon("arrow-right")}</span></div>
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
        ('blok-zamanlama/', L('Blok zamanlama', 'Block timing'), COL['regional'][0], COL['regional'][1]),
        ('rejyonel/last-protokolu/', L('LAST protokolü', 'LAST protocol'), COL['emergency'][0], COL['emergency'][1]),
        (calc_path('norepinephrineInfusion'), L('Noradrenalin', 'Noradrenaline'), COL['vasoactive'][0], COL['vasoactive'][1]),
        (calc_path('sugammadexReversal'), L('Sugammadeks', 'Sugammadex'), COL['neuromuscular'][0], COL['neuromuscular'][1]),
        ('kan-gazi/', L('Kan gazı', 'Blood gas'), COL['bloodGas'][0], COL['bloodGas'][1]),
        ('kilavuzlar/', L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms'), '#0B7268', '#DDF7F2'),
    ]
    quick = ''.join(f'<a class="tag" href="{u}" style="--c:{c};--cs:{cs}">{E(lbl)}</a>' for u, lbl, c, cs in quick_items)

    def sc_row(cid):
        x = next(x for s in SECTIONS.values() for x in s['items'] if x['id'] == cid)
        c, cs = COL[x['cat']]
        return f'<div class="sc-row"><span class="sc-ic" style="--c:{c};--cs:{cs}">{icon(x["icon"])}</span><span>{E(t("catalog." + cid + ".title"))}<small>{E(t("catalog." + cid + ".subtitle"))}</small></span></div>'

    vc, vcs = COL['vasoactive']
    ic, ics = COL['infusion']
    return head(L('Anestezim — Anestezi ve Yoğun Bakım', 'Anestezim — Anaesthesia and Intensive Care'), L('Anestezi ve yoğun bakım için hesaplayıcılar, skorlar, hasta bilgilendirme ve mesleki yazılar.', 'Calculators and scores for anaesthesia and intensive care.'), root, '') + nav(root, bar=True) + f'''
<main id="icerik">
<header class="hero">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <div class="hero-grid">
    <div class="reveal">
      <span class="pill"><i>{len(unique)}</i>{L('hesaplayıcı tek yerde', 'calculators in one place')}</span>
      <h1>{L('Ameliyathaneden yoğun bakıma, <span class="grad">hızlı ve net hesaplar.</span>', 'From the operating theatre to the ICU, <span class="grad">fast and clear calculations.</span>')}</h1>
      <p class="lead">{L('Anestezi ve yoğun bakım için doz hesaplayıcıları, klinik skorlar ve kan gazı araçları.', 'Dose calculators, clinical scores and blood gas tools for anaesthesia and intensive care.')}</p>
      <button class="hero-search" type="button" data-search-open>{icon("search")}<span>{L('İlaç, skor veya hesaplayıcı ara…', 'Search drugs, scores or calculators…')}</span><kbd data-kbd aria-hidden="true" hidden>Ctrl K</kbd></button>
      <div class="quick"><small>{L('Hızlı erişim:', 'Quick access:')}</small>{quick}</div>
      <div class="stats">
        <div><b>{len(unique)}</b><span>{L('hesaplayıcı', 'calculators')}</span></div>
        <div><b>{len(top_sections())}</b><span>{L('ana başlık', 'sections')}</span></div>
        <div><b>{len(cats_all)}</b><span>{L('kategori', 'categories')}</span></div>
        <div><b>2</b><span>{L('arayüz dili (TR, EN)', 'languages (TR, EN)')}</span></div>
      </div>
    </div>
    <div class="showcase reveal" aria-hidden="true">
      <div class="sc-card sc-main">
        <header><span class="sc-ic" style="--c:{vc};--cs:{vcs}">{icon("heart-plus")}</span><div><b>{E(t("category.vasoactive"))}</b><small>{E(I["title"])}</small></div></header>
        {sc_row("norepinephrine")}{sc_row("vasopressin")}{sc_row("dobutamine")}
      </div>
      <div class="sc-card sc-float">
        <span class="tag" style="--c:{ic};--cs:{ics}">{E(A["title"])}</span>
        <b>{E(t("catalog.propofol.title"))}</b>
        <p>{E(t("catalog.propofol.subtitle"))}</p>
        <svg class="wave" viewBox="0 0 240 42" preserveAspectRatio="none"><path stroke="#0FA89A" d="M0 30h30l5-4 5 4h18l4 6 5-30 5 36 4-12h26l6-6 8 6h30l5-4 5 4h18l4 6 5-30 5 36 4-12h22"/></svg>
      </div>
      <div class="sc-card sc-badge"><i></i>{L('Hasta verisi cihazdan çıkmaz', 'Patient data never leaves the device')}</div>
    </div>
    </div>
  </div>
</header>

<section class="band" aria-labelledby="kat-h">
  <div class="container">
    <div class="section-head reveal"><div>
      <span class="eyebrow" style="--c:var(--icu-ink)">{L('Kategoriler', 'Categories')}</span>
      <h2 id="kat-h">{L('Kategoriye göre göz atın', 'Browse by category')}</h2>
      <p>{L('Her kategori, ilgili başlıktaki araç listesine götürür.', 'Each category takes you to the tool list in the relevant section.')}</p>
    </div></div>
    <div class="cats">
      {"".join(cat_tile(c) for c in cats_all)}
    </div>
  </div>
</section>

<section aria-label="{L('Bilgilendirme notu', 'Information note')}">
  <div class="container">
    <aside class="notice reveal" role="note">
      <span class="n-ic">{icon("triangle-alert")}</span>
      <div><strong>{L('Bu sitedeki bilgiler genel bilgilendirme amaçlıdır.', 'The information on this site is for general information only.')}</strong>
      <p>{L("Muayene, tanı ve tedavinin yerini tutmaz. Kendi durumunuz için hekiminize danışın. Acil durumlarda 112'yi arayın.", 'It does not replace examination, diagnosis or treatment. Consult your doctor about your own situation. In an emergency, call your local emergency number (112 in Türkiye).')}</p></div>
    </aside>
  </div>
</section>

<section id="hakkinda" aria-labelledby="hak-h" class="band">
  <div class="container about">
    <div class="reveal">
      <span class="eyebrow">{L('Hakkında', 'About')}</span>
      <h2 id="hak-h">Dr. Enes Hopan</h2>
      <p class="muted"><strong>{L('Asistan Dr.', 'Resident Physician')}</strong></p>
      <p>{L('Karadeniz Teknik Üniversitesi (KTÜ) Tıp Fakültesi’nde asistan doktorum; asistanlığımın 5. yılını tamamlamak üzereyim. Anestezim.com’u, ameliyathanede ve yoğun bakımda sık başvurulan hesaplama ve kaynakları tek yerde toplamak için yayımlıyorum.', 'I am a resident physician at Karadeniz Technical University (KTÜ) Faculty of Medicine in Türkiye, close to completing the fifth year of my residency. I publish Anestezim.com to bring together the calculations and references often needed in the operating theatre and intensive care.')}</p>
      <p><a class="btn btn-ghost" href="hakkinda/">{L('Site ve içerik ilkeleri', 'About the site and its content policy')}{icon("arrow-right")}</a></p>
    </div>
  </div>
  <div class="container apps-wrap reveal">
    <h3>{L("App Store'daki uygulamalarım", 'My apps on the App Store')}</h3>
    <div class="apps">
      <a class="app" href="https://apps.apple.com/tr/app/yandal-anestezi-ydus-haz%C4%B1rl%C4%B1k/id6840138145" target="_blank" rel="noopener noreferrer"><img src="assets/img/apps/yandal.png" alt="" width="64" height="64" loading="lazy"><span><b>Yandal Anestezi: YDUS Hazırlık</b><small>{L('Anesteziyoloji yan dal sınavı için bilgi kartları ve sorular', 'Flashcards and questions for the Turkish anaesthesiology subspecialty exam (YDUS)')}</small></span>{icon("arrow-right", "ic go")}</a>
      <a class="app" href="https://apps.apple.com/tr/app/folio-notes-colorful-notebook/id6812507667" target="_blank" rel="noopener noreferrer"><img src="assets/img/apps/folio.png" alt="" width="64" height="64" loading="lazy"><span><b>Folio Notes: Colorful Notebook</b><small>{L("Renkli notlar ve widget'lar", 'Colourful notes and widgets')}</small></span>{icon("arrow-right", "ic go")}</a>
      <a class="app" href="https://apps.apple.com/tr/app/lugat-i-ngilizce-kelime/id6813183074" target="_blank" rel="noopener noreferrer"><img src="assets/img/apps/lugat.png" alt="" width="64" height="64" loading="lazy"><span><b>Lugat: İngilizce Kelime</b><small>{L('İngilizce kelime ve akademik tıbbi İngilizce', 'English vocabulary and academic medical English')}</small></span>{icon("arrow-right", "ic go")}</a>
    </div>
  </div>
</section>

<section id="iletisim" aria-labelledby="il-h" style="padding-top:0">
  <div class="container">
    <div class="cta-band reveal">
      <div>
        <h2 id="il-h">{L('Soru ve iş birliği için yazın', 'Get in touch for questions and collaboration')}</h2>
        <p>{L('Bu kanal tıbbi danışmanlık için değildir; öneri, düzeltme ve iş birliği talepleri içindir.', 'This channel is not for medical advice; it is for suggestions, corrections and collaboration requests.')}</p>
      </div>
      <div class="contact">
        <div class="c-item"><small>{L('E-posta', 'Email')}</small><a href="mailto:eneshopan@outlook.com">eneshopan@outlook.com</a></div>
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

def tool_page(slug, title, lead, body, script='', wide=False, direct=False, key='anes', eyebrow=None):
    eyebrow = eyebrow or SECTIONS['rejyonel']['title']
    root = '../' if direct else '../../'
    crumb = '' if direct else f'<a href="../">{E(SECTIONS["rejyonel"]["title"])}</a>{icon("chevron-right")}'
    home_href = '../' if direct else '../../'
    return head(f'{title} — Anestezim', lead, root, slug + '/') + nav(root, slug.split('/')[0]) + f"""
<main id="icerik">
<header class="page-hero {key}">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="{home_href}">{L('Ana sayfa', 'Home')}</a>{icon("chevron-right")}{crumb}<span aria-current="page">{E(title)}</span></nav>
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
    agents = L(['Bupivakain', 'Levobupivakain', 'Ropivakain', 'Lidokain', 'Mepivakain', 'Prilokain'],
               ['Bupivacaine', 'Levobupivacaine', 'Ropivacaine', 'Lidocaine', 'Mepivacaine', 'Prilocaine'])
    opts = ''.join(f'<option{" selected" if a in ("Ropivakain", "Ropivacaine") else ""}>{a}</option>' for a in agents)
    body = f"""    <section class="card calc" id="hesap">
      <h2>{L('Lokal anestezik doz hesaplayıcı', 'Local anaesthetic dose calculator')}</h2>
      <p class="muted">{L('Konsantrasyon ve hacimden toplam miligram ve mg/kg hesaplar. Bilateral bloklarda dozlar toplanır. Yalnızca kilo gerekir; yaş ve boy istenmez.', 'Calculates total milligrams and mg/kg from concentration and volume. Doses are added together for bilateral blocks. Only weight is needed; age and height are not required.')}</p>
      <div class="giris g-la">
        <div class="pd-f"><label for="agent">{L('Ajan', 'Agent')}</label><select id="agent">{opts}</select></div>
        <div class="pd-f"><label for="pct">{L('Konsantrasyon', 'Concentration')} <i>%</i></label><input id="pct" inputmode="decimal" value="0.375" autocomplete="off"></div>
        <div class="pd-f"><label for="vol">{L('Hacim / taraf', 'Volume per side')} <i>mL</i></label><input id="vol" inputmode="decimal" value="20" autocomplete="off"></div>
        <div class="pd-f"><label for="kg">{L('Kilo', 'Weight')} <i>kg</i></label><input id="kg" inputmode="decimal" value="70" autocomplete="off"></div>
        <div class="pd-f"><span id="sd-l">{L('Taraf', 'Sides')}</span>
          <div class="seg" role="group" aria-labelledby="sd-l"><button type="button" data-sides="1" aria-pressed="true">{L('Tek', 'Single')}</button><button type="button" data-sides="2" aria-pressed="false">{L('Bilateral', 'Bilateral')}</button></div></div>
      </div>
      <div class="result" aria-live="polite">
        <div class="metric"><span>{L('Toplam doz', 'Total dose')}</span><b id="r-mg">—</b><span id="r-sub">{L('değerleri girin', 'enter values')}</span></div>
        <div class="metric"><span>{L('Ağırlığa göre', 'Weight-based')}</span><b id="r-kg">—</b><span>mg/kg</span></div>
      </div>
      <div class="callout warn"><strong>{L('Sabit bir "maksimum doz" yoktur', 'There is no fixed "maximum dose"')}</strong>
        {L('Ders kitaplarındaki maksimum doz önerileri kanıta dayalı değildir; güvenli doz bloğun yerine (emilim hızı) ve hastaya ait faktörlere (yaş, kalp/karaciğer/böbrek fonksiyonu, gebelik, kas kütlesi) göre belirlenmelidir. Kurumunuzun protokolünü esas alın.', 'Textbook maximum dose recommendations are not evidence-based; a safe dose should be determined by the block site (rate of absorption) and patient factors (age, cardiac/hepatic/renal function, pregnancy, muscle mass). Follow your institutional protocol.')} {cite('rosenberg2004')}{L('Rosenberg ve ark., 2004', 'Rosenberg et al., 2004')}</a></div>
      <p class="muted small">{L('Formül: mg/mL = % × 10; toplam mg = mg/mL × hacim × taraf sayısı; mg/kg = toplam mg ÷ ağırlık. Kaynak:', 'Formula: mg/mL = % × 10; total mg = mg/mL × volume × number of sides; mg/kg = total mg ÷ weight. Reference:')} <a href="{REF['rosenberg2004'][1]}" target="_blank" rel="noopener noreferrer">{E(REF['rosenberg2004'][0])}</a></p>
      <p><a class="btn btn-ghost" href="../last-protokolu/">{L('LAST protokolü', 'LAST protocol')}{icon("arrow-right")}</a></p>
    </section>"""
    script = '<script src="../../assets/js/regional.js" defer></script>'
    return tool_page('rejyonel/lokal-anestezik-doz', L('Lokal anestezik doz hesaplayıcı', 'Local anaesthetic dose calculator'), L('Konsantrasyon ve hacimden toplam miligram ve mg/kg, yalnızca kilo ile.', 'Total milligrams and mg/kg from concentration and volume, using weight only.'), body, script)

def last_page():
    steps = L(['Enjeksiyonu durdur, yardım çağır.', 'Lipid emülsiyonunu (%20) ve LAST kitini iste.',
             'Havayolu yönetimi: %100 oksijen ile ventilasyon; hipoksi ve asidozu önle.',
             'Nöbet kontrolü: benzodiazepin tercih edilir. Kardiyovasküler instabilite varsa propofolden kaçın.',
             'Kardiyak arrestte KPR başlat; epinefrini düşük dozlarda (≤1 µg/kg) kullan; vazopressin, kalsiyum kanal blokerleri, beta blokerler ve lokal anesteziklerden kaçın.',
             'Lipid emülsiyonu bolus ve infüzyonunu başlat (aşağıdaki doz tablosu).',
             'En yakın kardiyopulmoner bypass / ECMO olanağı olan merkezi bilgilendir.',
             'İzlem: kardiyovasküler olay sonrası en az 4–6 saat, yalnızca sınırlı SSS bulguları sonrası en az 2 saat.'],
            ['Stop injecting and call for help.', 'Ask for lipid emulsion (20%) and the LAST kit.',
             'Airway management: ventilate with 100% oxygen; prevent hypoxia and acidosis.',
             'Seizure control: benzodiazepines are preferred. Avoid propofol if there is cardiovascular instability.',
             'In cardiac arrest, start CPR; use epinephrine in small doses (≤1 µg/kg); avoid vasopressin, calcium channel blockers, beta blockers and local anaesthetics.',
             'Start the lipid emulsion bolus and infusion (see the dosing table below).',
             'Alert the nearest facility with cardiopulmonary bypass / ECMO capability.',
             'Monitoring: at least 4–6 hours after a cardiovascular event, at least 2 hours after limited CNS signs only.'])
    chk = ''.join(f'<li><label><input type="checkbox"><span>{E(x)}</span></label></li>' for x in steps)
    refs = ''.join(f'<li><span class="n">{i+1}</span><span>{E(REF[k][0])}<br><a class="verify" href="{REF[k][1]}" target="_blank" rel="noopener noreferrer">{L('Doğrula', 'Verify')}</a></span></li>'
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
    body_en = f"""    <div class="callout danger"><strong>Emergency</strong> This page does not replace your institution’s LAST protocol or the ASRA checklist; it is for quick reference.</div>
    <div class="card prose">
      <h2>Signs and symptoms</h2>
      <ul>
        <li>CNS: perioral numbness, metallic taste, tinnitus, agitation, confusion, seizures, loss of consciousness.</li>
        <li>Cardiovascular: initially hypertension/tachycardia; then bradycardia, hypotension, conduction disturbances, ventricular arrhythmias, asystole.</li>
        <li>Recent case reports show a trend towards delayed onset (ultrasound guidance, infiltration techniques and continuous infusions); small body size and sarcopenia increase the risk.<sup class="cite">{cite('neal2018')}1</a></sup></li>
      </ul>
      <h2>Management checklist</h2>
      <ul class="checklist">{chk}</ul>
      <h2>20% lipid emulsion</h2>
      <dl class="facts">
        <div class="fact"><dt>&gt; 70 kg</dt><dd>100 mL bolus (over 2–3 min), then 200–250 mL infusion (over 15–20 min)</dd></div>
        <div class="fact"><dt>&lt; 70 kg</dt><dd>1.5 mL/kg bolus (lean body weight, over 2–3 min), then 0.25 mL/kg/min infusion</dd></div>
        <div class="fact"><dt>If still unstable</dt><dd>The bolus may be repeated once or twice and the infusion rate may be doubled. Total upper limit approximately 12 mL/kg.</dd></div>
      </dl>
      <p class="muted">Propofol is not a substitute for lipid emulsion.</p>
      <h2>Prevention</h2>
      <ul>
        <li>The lowest effective dose appropriate for the block and the patient; aspiration and fractionated injection; communication with the patient and monitoring during and after injection.</li>
        <li>Ultrasound guidance: in Australian and New Zealand regional anaesthesia registry data (25,336 peripheral nerve blocks), the incidence of LAST was 0.87 per 1000 blocks, and ultrasound use was associated with a lower incidence of LAST.<sup class="cite">{cite('barrington2013')}2</a></sup></li>
      </ul>
      <h2>References</h2>
      <ol class="ref-list">{refs}</ol>
      <p class="muted small">The management steps and lipid doses are based on the 2020 version of the ASRA LAST checklist (reference 3); the official checklist is published free of charge by ASRA for education and clinical use.</p>
      <p><a class="btn btn-ghost" href="../lokal-anestezik-doz/">Local anaesthetic dose calculator{icon("arrow-right")}</a></p>
    </div>"""
    body = L(body, body_en)
    body = body.replace('<div class="card prose">', f'<div class="callout" role="note"><strong>{L("Ayrıntılı ve kaynaklı protokol", "Detailed protocol with references")}</strong>{L("Tanı, havayolu, nöbet ve aritmi yönetimi, kılavuzlara göre lipid dozlarının karşılaştırması (ASRA, Association of Anaesthetists, ERC 2025, AHA 2025), izlem ve bildirim için", "For recognition, airway, seizure and arrhythmia management, lipid doses compared by guideline (ASRA, Association of Anaesthetists, ERC 2025, AHA 2025), monitoring and reporting, see")} <a href="../../kilavuzlar/last-protokolu/">{L("Kılavuzlar ve Algoritmalar › LAST Protokolü", "Guidelines and Algorithms › LAST Protocol")}</a>.</div>\n    <div class="card prose">', 1)
    return tool_page('rejyonel/last-protokolu', L('LAST protokolü', 'LAST protocol'), L('Lokal anestezik sistemik toksisitesi: tanı, lipid emülsiyonu dozları, resüsitasyon değişiklikleri.', 'Local anaesthetic systemic toxicity: recognition, lipid emulsion doses, modifications to resuscitation.'), body)


# ---------------------------------------------------------------- Kılavuzlar ve Algoritmalar › ERC 2025 ALS
# ERC 2025 Erişkin İleri Yaşam Desteği (Enes, 2026-12-20): kılavuz PDF'i siteye konmaz; Türkçe, sadeleştirilmiş ve
# tablolaştırılmış anlatım. Buradaki her doz, eşik ve öneri yalnızca ALS_REF'teki kılavuzun metninden, Şekil 1, 2, 8, 9
# ve Tablo 1, 6'dan alınmıştır (Soar J ve ark. Resuscitation 2025;215 Suppl 1:110769). Kılavuzda dozu verilmeyen ilaç
# (ör. dopamin, glukagon, glikopirolat) için doz yazılmadı. Yeni bilgi eklemeden önce kılavuz metniyle karşılaştırın.
ALS_TARIH = ('20 Aralık 2026', '20 December 2026')
ALS_REF = ('Soar J, Böttiger BW, Carli P, Jiménez FC, Cimpoesu D, Cole G, Couper K, D’Arrigo S, Deakin CD, Ek JE, Holmberg MJ, Magliocca A, Nikolaou N, Paal P, Pocock H, Sandroni C, Scquizzato T, Skrifvars MB, Verginella F, Yeung J, Nolan JP. European Resuscitation Council Guidelines 2025 Adult Advanced Life Support. Resuscitation. 2025;215(Suppl 1):110769.',
           'https://doi.org/10.1016/j.resuscitation.2025.110769', '41117572')


def _tbl(head, rows, aria, cls=''):
    """Başlık satırı + satırlar (ilk hücre satır başlığı). Telefonda .cmp tablosu kartlara dönüşür (td::before = sütun adı)."""
    lbl = [re.sub(r'<[^>]+>', '', h) for h in head[1:]]
    th = ''.join(f'<th scope="col">{h}</th>' for h in head)
    tb = ''.join('<tr><th scope="row">' + r[0] + '</th>' + ''.join(f'<td data-label="{E(lbl[i])}">{x}</td>' for i, x in enumerate(r[1:])) + '</tr>' for r in rows)
    return f'<div class="cmp-wrap" role="region" aria-label="{E(aria)}" tabindex="0"><table class="cmp {cls}"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>'


def _src(s):
    return f'<p class="als-src">{L("Kaynak", "Source")}: ERC 2025 ALS, {s}</p>'


def als_kilavuz_page():
    root = '../../'
    title = L('ERC 2025 Erişkin İleri Yaşam Desteği', 'ERC 2025 Adult Advanced Life Support')
    lead = L('Avrupa Resüsitasyon Konseyi (ERC) 2025 erişkin ileri yaşam desteği (İYD/ALS) kılavuzunun Türkçe, sadeleştirilmiş özeti: algoritma, ilaç dozları, defibrilasyon, havayolu, geri döndürülebilir nedenler, periarrest taşiaritmi ve bradikardi yönetimi.',
             'A concise summary of the European Resuscitation Council (ERC) 2025 adult advanced life support (ALS) guideline: algorithm, drug doses, defibrillation, airway, reversible causes, peri-arrest tachyarrhythmia and bradycardia management.')

    def ul(items, cls=''):
        return f'<ul{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'

    toc_items = [('ozet', L('Temel mesajlar', 'Key messages')), ('algoritma', L('ALS algoritması', 'ALS algorithm')), ('ilaclar', L('İlaçlar', 'Drugs')),
                 ('nedenler', L('Geri döndürülebilir nedenler', 'Reversible causes')), ('defibrilasyon', L('Defibrilasyon', 'Defibrillation')),
                 ('havayolu', L('Havayolu ve ventilasyon', 'Airway and ventilation')), ('monitorize', L('Monitörize arrest', 'Monitored arrest')),
                 ('diger', L('Diğer girişimler', 'Other interventions')), ('tasiaritmi', L('Taşiaritmi', 'Tachyarrhythmia')),
                 ('bradikardi', L('Bradikardi', 'Bradycardia')), ('hastane', L('Hastane içi arrest', 'In-hospital arrest')),
                 ('yenilikler', L('2025’te neler değişti', 'What changed in 2025')), ('kaynak', L('Kaynak', 'Reference'))]
    toc = ''.join(f'<a class="sss-chip" href="#{i}"><span>{E(t_)}</span></a>' for i, t_ in toc_items)

    # Şekil 1 — temel mesajlar
    ozet = ul([
        L('<b>İleri yaşam desteğini erken başlatın</b>: her saniye önemlidir.', '<b>Start advanced life support early</b>: every second counts.'),
        L('<b>Etkili ventilasyon ve yüksek kaliteli göğüs kompresyonu</b> sağlayın.', 'Ensure <b>effective ventilation and high-quality chest compressions</b>.'),
        L('<b>Şoklanabilir ritimlerde erken defibrilasyon</b>: anterolateral pedleri doğru yerleştirin; 3 şok etkisizse antero-posterior pede geçin.', '<b>Defibrillate early for shockable rhythms</b>: use correct antero-lateral pad placement; switch to antero-posterior pads if 3 shocks are ineffective.'),
        L('<b>Şoklanamayan arrestte erken IV adrenalin</b> verin.', 'Give <b>IV adrenaline early for non-shockable cardiac arrests</b>.'),
        L('<b>Geri döndürülebilir nedenleri gecikmeden</b> tanıyın ve tedavi edin.', 'Identify and treat <b>reversible causes without delay</b>.'),
    ], 'als-key')

    # Şekil 2 — ALS algoritması (HTML akış şeması)
    flow = f'''<div class="als-flow" role="group" aria-label="{L('ERC 2025 ileri yaşam desteği algoritması', 'ERC 2025 advanced life support algorithm')}">
        <div class="af-box af-start">{L('Yanıtsız ve solunumu yok ya da anormal', 'Unresponsive with absent or abnormal breathing')}</div>
        <div class="af-arrow" aria-hidden="true"></div>
        <div class="af-box">{ul([L('KPR 30:2 başlatın', 'Start CPR 30:2'), L('Defibrilatör / monitör bağlayın', 'Attach defibrillator / monitor'), L('112 / resüsitasyon ekibini çağırın', 'Call EMS / resuscitation team')])}</div>
        <div class="af-arrow" aria-hidden="true"></div>
        <div class="af-box af-rhythm">{icon("heart-pulse")}<b>{L('Ritmi değerlendirin', 'Assess rhythm')}</b></div>
        <div class="af-cols">
          <div class="af-col af-shock"><h4 aria-level="3">{L('Şoklanabilir', 'Shockable')}<small>{L('VF / nabızsız VT', 'VF / pulseless VT')}</small></h4>
            <ol><li><b>{L('1 şok', '1 shock')}</b></li><li>{L('İlaçlar*: 3. şoktan sonra adrenalin 1 mg ve amiodaron 300 mg', 'Drugs*: after the 3rd shock adrenaline 1 mg and amiodarone 300 mg')}</li><li><b>{L('Hemen 2 dakika göğüs kompresyonuna dönün', 'Immediately resume chest compressions for 2 minutes')}</b></li></ol></div>
          <div class="af-col af-rosc"><h4 aria-level="3">ROSC<small>{L('Spontan dolaşımın geri dönmesi', 'Return of spontaneous circulation')}</small></h4>
            <p>{L('Aşağıdaki “ROSC’tan hemen sonra” kutusuna geçin.', 'Go to the “Immediately after ROSC” box below.')}</p></div>
          <div class="af-col af-nonshock"><h4 aria-level="3">{L('Şoklanamaz', 'Non-shockable')}<small>{L('NEA / asistoli', 'PEA / asystole')}</small></h4>
            <ol><li><b>{L('Adrenalin 1 mg', 'Adrenaline 1 mg')}</b> {L('en kısa sürede, sonra her 3–5 dakikada', 'as soon as possible, then every 3–5 minutes')}</li><li><b>{L('Hemen 2 dakika göğüs kompresyonuna dönün', 'Immediately resume chest compressions for 2 minutes')}</b></li></ol></div>
        </div>
        <p class="af-loop">{icon("rotate-ccw")}{L('Her 2 dakikalık KPR döngüsünün sonunda ritmi yeniden değerlendirin. Süreç boyunca yüksek kaliteli kompresyon ve ventilasyonu sürdürün; geri döndürülebilir nedenleri arayın.', 'Reassess the rhythm at the end of each 2-minute CPR cycle. Maintain high-quality compressions and ventilation throughout and look for reversible causes.')}</p>
      </div>
      <div class="als-grid">
        <div class="als-card"><h3>{L('KPR sırasında', 'During CPR')}</h3>{ul([
            L('Defibrilatör pedlerinin en uygun yerleşimini sağlayın', 'Ensure optimal defibrillator pad placement'),
            L('Oksijen verin', 'Give oxygen'),
            L('Trakeal tüp veya supraglottik havayolu varsa kompresyonları kesintisiz sürdürün', 'Continuous compressions if tracheal tube or supraglottic airway'),
            L('Dalga formlu kapnografi kullanın', 'Use waveform capnography'),
            L('Kompresyon kesintilerini en aza indirin', 'Minimise interruptions to chest compressions'),
            L('Erken IV damar yolu (IV mümkün değilse IO)', 'Early IV access (IO if IV not possible)')])}
          <p class="small"><b>*{L('İlaçlar', 'Drugs')}:</b> {L('İlk adrenalin 3 şoktan sonra, sonra her 3–5 dakikada; amiodaron 3 şoktan sonra.', 'Give 1st adrenaline after 3 shocks, then every 3–5 minutes; give amiodarone after 3 shocks.')}</p></div>
        <div class="als-card"><h3>{L('Düşünün', 'Consider')}</h3>{ul([
            L('3 şoktan sonra pedleri antero-posterior konuma almak', 'Changing pads to antero-posterior after 3 shocks'),
            L('Transfer / tedaviyi kolaylaştırmak için mekanik göğüs kompresyonu', 'Mechanical chest compressions to facilitate transfer / treatment'),
            L('Geri döndürülebilir nedenleri saptamak için ultrason', 'Ultrasound to identify reversible causes'),
            L('Ekstrakorporeal KPR ve/veya koroner anjiyografi / perkütan koroner girişim', 'Extracorporeal CPR and, or coronary angiography / percutaneous coronary intervention')])}</div>
        <div class="als-card als-ok"><h3>{L('ROSC’tan hemen sonra', 'Immediately after ROSC')}</h3>{ul([
            L('ABCDE yaklaşımını kullanın', 'Use ABCDE approach'),
            L('SpO<sub>2</sub> %94–98 ve normal PaCO<sub>2</sub> hedefleyin', 'Aim for SpO<sub>2</sub> of 94–98% and normal PaCO<sub>2</sub>'),
            L('Sistolik kan basıncı &gt;100 mmHg hedefleyin', 'Aim SBP &gt;100 mmHg'),
            L('12 derivasyonlu EKG', '12-lead ECG'),
            L('Nedeni belirleyin ve tedavi edin', 'Identify and treat cause'),
            L('Vücut sıcaklığı kontrolü', 'Temperature control')])}</div>
      </div>
      {_src(L('Şekil 2 (ALS algoritması).', 'Fig. 2 (ALS algorithm).'))}'''

    ilac = _tbl([L('İlaç', 'Drug'), L('Ne zaman', 'When'), L('Doz', 'Dose'), L('Not', 'Note')], [
        (L('Adrenalin', 'Adrenaline'), L('Şoklanamaz ritim (NEA/asistoli)', 'Non-shockable rhythm (PEA/asystole)'), L('<b>1 mg IV/IO</b>, en kısa sürede', '<b>1 mg IV/IO</b> as soon as possible'), L('ALS sürdükçe her 3–5 dakikada 1 mg tekrarlayın.', 'Repeat 1 mg every 3–5 min while ALS continues.')),
        (L('Adrenalin', 'Adrenaline'), L('Şoklanabilir ritim (VF/nVT)', 'Shockable rhythm (VF/pVT)'), L('<b>1 mg IV/IO</b>, 3. şoktan sonra', '<b>1 mg IV/IO</b> after the 3rd shock'), L('Sonra her 3–5 dakikada 1 mg.', 'Then 1 mg every 3–5 min.')),
        (L('Amiodaron', 'Amiodarone'), L('3 şoktan sonra VF/nVT sürüyorsa', 'VF/pVT persisting after 3 shocks'), L('<b>300 mg IV</b>', '<b>300 mg IV</b>'), L('5 şoktan sonra hâlâ VF/nVT varsa <b>150 mg IV</b> daha. Ritmin kesintisiz (refrakter) ya da aralıklı (tekrarlayan) olması fark etmez.', 'A further <b>150 mg IV</b> if still in VF/pVT after 5 shocks, whether the shockable rhythm is sequential (refractory) or intermittent (recurrent).')),
        (L('Lidokain', 'Lidocaine'), L('Amiodaron yoksa veya yerel kararla onun yerine', 'If amiodarone is unavailable or by local decision instead of amiodarone'), L('<b>100 mg IV</b>', '<b>100 mg IV</b>'), L('5 defibrilasyon girişiminden sonra ek <b>50 mg</b> bolus verilebilir.', 'An additional <b>50 mg</b> bolus can be given after 5 defibrillation attempts.')),
        (L('Trombolitik', 'Thrombolytic'), L('Arrest nedeni şüpheli veya kesin pulmoner emboli', 'Suspected or confirmed pulmonary embolism as the cause'), L('Hemen düşünün', 'Consider immediately'), L('Seçilmiş hastalarda trombolitikten sonra KPR’yi 60–90 dakika sürdürmeyi düşünün.', 'In select patients consider CPR for 60–90 min after thrombolytic administration.')),
        (L('Sıvı', 'Fluids'), L('Yalnızca hipovolemiye bağlı arrest', 'Only if cardiac arrest is caused by hypovolaemia'), L('İzotonik salin veya dengeli kristaloid', 'Isotonic saline or balanced crystalloids'), '—'),
        (L('Kalsiyum, sodyum bikarbonat, kortikosteroid', 'Calcium, sodium bicarbonate, corticosteroids'), L('Rutin değil', 'Not routinely'), '—', L('Arrest sırasında rutin olarak vermeyin; yalnızca çok özel endikasyonlarda yeri vardır.', 'Do not give routinely during cardiac arrest; they have a role only for very specific indications.')),
    ], L('Kardiyak arrestte kullanılan ilaçlar ve dozlar', 'Drugs and doses in cardiac arrest'), 'n4')
    ilac += _src(L('İlaçlar ve sıvılar bölümü; Tablo 1.', 'Medication and fluids section; Table 1.'))

    nedenler = f'''<div class="als-ht">
        <div class="als-card"><h3>{L('4H', '4 Hs')}</h3>{ul([L('<b>H</b>ipoksi', '<b>H</b>ypoxia'), L('<b>H</b>ipovolemi', '<b>H</b>ypovolaemia'), L('<b>H</b>iper-/hipokalemi, metabolik', '<b>H</b>yper-/hypokalaemia, metabolic'), L('<b>H</b>ipotermi, hipertermi', '<b>H</b>ypothermia, hyperthermia')])}</div>
        <div class="als-card"><h3>{L('4T', '4 Ts')}</h3>{ul([L('<b>T</b>oksinler', '<b>T</b>oxins'), L('<b>T</b>amponad (kardiyak)', '<b>T</b>amponade (cardiac)'), L('<b>T</b>ansiyon pnömotoraks', '<b>T</b>ension pneumothorax'), L('<b>T</b>romboz (koroner / pulmoner)', '<b>T</b>hrombosis (coronary / pulmonary)')])}</div>
      </div>
      {ul([L('Becerikli kullanıcı yapıyorsa, kompresyonu ek veya uzun süre kesmeden arrest sırasında POCUS, kardiyak tamponad ve tansiyon pnömotoraks gibi tedavi edilebilir nedenleri göstermeye yardımcı olabilir.', 'In skilled hands and without additional or prolonged interruptions in compressions, intra-arrest POCUS may help identify treatable causes such as cardiac tamponade and tension pneumothorax.'),
           L('Arrest sırasında tek başına sağ ventrikül dilatasyonu pulmoner emboli tanısı için kullanılmamalıdır; miyokard kontraktilitesinin POCUS ile değerlendirilmesi KPR’yi sonlandırmak için tek ölçüt olmamalıdır.', 'Isolated right ventricular dilation during arrest should not be used to diagnose pulmonary embolism; POCUS assessment of myocardial contractility must not be the sole indicator for terminating CPR.')])}
      {_src(L('Şekil 2; ultrason bölümü.', 'Fig. 2; ultrasound section.'))}'''

    defib = _tbl([L('Konu', 'Topic'), L('ERC 2025 önerisi', 'ERC 2025 recommendation')], [
        (L('Strateji', 'Strategy'), L('Defibrilatör getirilirken ve pedler yapıştırılırken KPR sürer. Şarj sırasında kompresyona devam edin; şok için kompresyon kesintisi <b>&lt;5 saniye</b> olsun ve şoktan hemen sonra kompresyona dönün. <b>Her genlikteki VF (ince VF dahil)</b> hemen defibrile edilir.', 'Continue CPR while the defibrillator is retrieved and pads applied. Keep compressing during charging; aim for an interruption of <b>&lt;5 s</b> for the shock and resume compressions immediately. Attempt immediate defibrillation of <b>VF of any amplitude (even fine VF)</b>.')),
        (L('Manuel mi, OED mi?', 'Manual or AED?'), L('Manuel defibrilatörü yalnızca ritmi <b>5 saniye içinde</b> doğru tanıyıp güvenli şoku minimal kesintiyle verebilenler kullanmalıdır. OED zaten bağlıysa uyarılarını izleyin; mümkünse bir 2 dakikalık KPR döngüsünde manuele geçin.', 'Manual defibrillators should only be used by rescuers who can identify the rhythm <b>within 5 s</b> and deliver a safe shock with minimal interruption. If an AED is already in use, follow its prompts; when possible switch to a manual defibrillator during a 2-minute CPR cycle.')),
        (L('Enerji', 'Energy'), L('Bifazik (rektilineer veya kesik eksponansiyel): ilk şok <b>en az 150 J</b>. Pulsed bifazik: ilk şok <b>130–150 J</b>. İlk şok başarısızsa ve cihaz izin veriyorsa sonraki şoklarda enerjiyi artırmak makuldür. Önerilen ayar bilinmiyorsa erişkinde tüm şoklar için <b>en yüksek enerji</b>. Obezlerde standart enerji.', 'Biphasic (rectilinear or truncated exponential): first shock <b>at least 150 J</b>. Pulsed biphasic: first shock <b>130–150 J</b>. If the first shock fails and the device allows, increasing energy for subsequent shocks is reasonable. If the recommended setting is unknown, use the <b>highest energy</b> for all shocks in adults. Standard energy in obese patients.')),
        (L('Şok sayısı', 'Number of shocks'), L('Tek şok + ardından 2 dakika kompresyon. <b>Art arda 3 şok</b> yalnızca tanıklı, monitörize arrestte defibrilatör hazırsa düşünülür (ör. kateter laboratuvarı, yüksek bağımlılık birimi); ilaç zamanlaması açısından bu 3 şok “ilk şok” sayılır.', 'Single shock followed by 2 minutes of compressions. Up to <b>three stacked shocks</b> only for witnessed, monitored VF/pVT with a defibrillator immediately available (e.g. cardiac catheterisation, high dependency area); for drug timing these count as the first shock.')),
        (L('Ped yeri', 'Pad position'), L('İlk tercih <b>anterolateral</b>: apikal (lateral) ped koltuk altının altında, orta aksiller hatta. Ped, kaşığa (paddle) tercih edilir. Pronda bi-aksiller düşünülebilir. ICD/pacemaker varsa pedi cihazdan <b>&gt;8 cm</b> uzağa koyun veya alternatif pozisyon kullanın.', 'First choice is <b>antero-lateral</b>: the apical (lateral) pad below the armpit in the mid-axillary line. Pads are preferable to paddles. Consider bi-axillary in the prone position. With an ICD/pacemaker place the pad <b>&gt;8 cm</b> from the device or use an alternative position.')),
        (L('Refrakter VF', 'Refractory VF'), L('Tanım: <b>art arda 3 şoktan sonra süren VF</b>. Anterolateral yerleşimden emin olduktan sonra vektör değişikliği için <b>antero-posterior</b> pedleri düşünün (ön ped sternumun solunda, arka ped aynı yükseklikte sol skapulanın hemen medialinde). 3. başarısız şoktan sonra yeni ped seti hazırlayın; gerekirse ped bölgesini tıraş edin. Başarısız şoktan sonra enerjiyi artırmayı düşünün. Çift ardışık defibrilasyon (DSD) rutin önerilmez.', 'Definition: <b>VF continuing after three consecutive shocks</b>. After confirming correct antero-lateral placement consider a vector change with <b>antero-posterior</b> pads (anterior pad left of the sternum, posterior pad at the same height just medial to the left scapula). After a failed 3rd shock prepare a fresh set of pads; shave the area if needed. Consider escalating energy after a failed shock. Dual sequential defibrillation (DSD) is not recommended routinely.')),
        (L('Güvenlik', 'Safety'), L('Oksijen maskesi, nazal kanül veya balon-maskeyi göğüsten <b>en az 1 m</b> uzağa koyun; ventilatör egzozunu göğüsten uzağa yönlendirin. Manuel kompresyon sırasında (eldivenle bile) şok vermeyin; mekanik kompresyon cihazı çalışırken şok verilebilir.', 'Place oxygen masks, nasal cannulae or bag-masks <b>at least 1 m</b> from the chest; direct ventilator exhaust away from the chest. Do not shock during manual compressions (even with gloves); a shock can be given during mechanical compressions.')),
        (L('Aktif şok veren ICD', 'Discharging ICD'), L('ICD şoku sonlandıramazsa pedi cihazdan &gt;8 cm uzakta tutarak dış şok verin. ICD uygunsuz şok veriyorsa üzerine konan mıknatıs şokları geçici durdurur (programlıysa pacing’i kapatmaz).', 'If an ICD fails to terminate a shockable rhythm, deliver external shocks with pads &gt;8 cm from the device. If it shocks inappropriately, a magnet over the ICD temporarily stops shocks (pacing, if programmed, is not disabled).')),
    ], L('Defibrilasyon önerileri', 'Defibrillation recommendations'), 'n2')
    defib += _src(L('Defibrilasyon bölümü.', 'Defibrillation section.'))

    havayolu = ul([
        L('Temel havayolu teknikleriyle başlayın; kurtarıcının becerisine göre etkili ventilasyon sağlanana kadar basamaklı ilerleyin. KPR sırasında verilebilecek en yüksek oksijen konsantrasyonunu verin.', 'Start with basic airway techniques and progress stepwise according to the rescuer’s skills until effective ventilation is achieved. Give the highest feasible inspired oxygen during CPR.'),
        L('Balon-maske: maske sızdırmazlığını ve havayolu açıklığını iyileştirin; gerekirse <b>iki kişilik teknik</b>. Her soluğu <b>1 saniyede</b>, göğüs hareketi görülecek şekilde verin.', 'Bag-mask: optimise mask seal and airway patency; use a <b>two-person technique</b> if needed. Give each breath over <b>1 s</b> to achieve visible chest movement.'),
        L('Supraglottik havayolu gerekiyorsa <b>i-gel</b>, laringeal tüpe tercih edilir.', 'For a supraglottic airway, an <b>i-gel</b> is preferred to a laryngeal tube.'),
        L('Entübasyonu yalnızca başarı oranı yüksek olanlar (uzman görüşü: <b>2 girişimde &gt;%95</b>) ve sürekli dalga formlu kapnografiyle yapsın; kompresyon kesintisi <b>&lt;5 saniye</b>. Video laringoskop hemen ulaşılabilirse direkt laringoskopiye tercih edilir.', 'Only rescuers with a high success rate (expert consensus: <b>&gt;95% within two attempts</b>) should intubate, with continuous waveform capnography; interruption <b>&lt;5 s</b>. Where video laryngoscopy is immediately available it is preferable to direct laryngoscopy.'),
        L('Tüpün özofagusta olmadığını göstermek için kapnografide <b>süreklilik gösteren ETCO<sub>2</sub> dalgası</b> şarttır.', 'A <b>sustained ETCO<sub>2</sub> trace</b> on waveform capnography must be used to exclude oesophageal placement.'),
        L('Tüp veya SGA yerleştikten sonra <b>dakikada 10</b> soluk verin ve kompresyona ara vermeyin. SGA’da kaçak nedeniyle ventilasyon yetersizse 30:2’ye dönün.', 'Once a tracheal tube or SGA is in place, ventilate at <b>10 min<sup>−1</sup></b> without pausing compressions. If SGA leak makes ventilation inadequate, return to 30:2.'),
        L('Standart yöntemler (orofaringeal havayolu, balon-maske/SGA/trakeal tüp) başarısızsa eğitimli kişi <b>cerrahi krikotirotomi</b> yapmalıdır.', 'If standard strategies (oropharyngeal airway and bag-mask/SGA/tracheal tube) fail, trained rescuers should perform <b>surgical cricothyroidotomy</b>.'),
    ])
    vent = _tbl([L('Ayar', 'Setting'), L('Kompresyon sırasında mekanik ventilatör', 'Mechanical ventilator during compressions')], [
        (L('Mod', 'Mode'), L('Volüm kontrollü (Tablo 1: veya basınç regüleli)', 'Volume-controlled (Table 1: or pressure-regulated)')),
        (L('Tidal volüm', 'Tidal volume'), L('6–8 mL/kg (öngörülen vücut ağırlığı) veya görünür göğüs hareketi', '6–8 mL/kg (predicted body weight) or visible chest movement')),
        ('FiO<sub>2</sub>', L('En yüksek', 'Maximum')),
        (L('Solunum sayısı', 'Respiratory rate'), L('10/dk', '10 min<sup>−1</sup>')),
        (L('İnspirasyon süresi', 'Inspiratory time'), L('1–2 sn (Tablo 1’de 1–1,5 sn)', '1–2 s (1–1.5 s in Table 1)')),
        ('PEEP', '0–5 cmH<sub>2</sub>O'),
        (L('Tepe basınç alarmı', 'Peak pressure alarm'), '60–70 cmH<sub>2</sub>O'),
        (L('Tetikleme', 'Trigger'), L('Kapalı. Ventilasyon etkili değilse manuel ventilasyona geçin.', 'Off. If ventilation is not effective, use manual ventilation.')),
    ], L('KPR sırasında mekanik ventilatör ayarları', 'Ventilator settings during CPR'), 'n2')
    vent += _src(L('Havayolu ve ventilasyon bölümü; Tablo 1.', 'Airway and ventilation section; Table 1.'))

    monitor = ul([
        L('Damar yolu: önce <b>IV</b> deneyin; <b>2 girişimde</b> hızla açılamazsa <b>IO</b> makul bir alternatiftir.', 'Vascular access: try <b>IV</b> first; if it cannot be achieved rapidly within <b>two attempts</b>, <b>IO</b> is a reasonable alternative.'),
        L('ETCO<sub>2</sub>’de ani düşüş arresti veya çok düşük kalp debisini gösterebilir.', 'A sudden decrease in ETCO<sub>2</sub> may indicate cardiac arrest or a very low cardiac output state.'),
        L('Müdahalelere rağmen sistolik basınç <b>&lt;50 mmHg</b>’ya düşüp orada kalırsa kompresyon başlatmayı düşünün.', 'Consider starting compressions if systolic pressure falls and remains <b>&lt;50 mmHg</b> despite interventions.'),
        L('Sürekli arter basıncı izlenen erişkinde adrenalini önce <b>küçük dozlarla (ör. 50–100 µg IV)</b> verin, 1 mg bolus yerine. Toplam 1 mg’a yanıt yoksa ekstravazasyonu dışlayın ve her 3–5 dakikada 1 mg IV düşünün.', 'With continuous arterial monitoring, give adrenaline initially in <b>small increments (e.g. 50–100 µg IV)</b> rather than a 1 mg bolus. If 1 mg in total has had no response, exclude extravasation and consider 1 mg IV every 3–5 min.'),
        L('Fizyoloji rehberli KPR’de pragmatik hedef: diyastolik basınç <b>≥30 mmHg</b> ve ETCO<sub>2</sub> <b>≥25 mmHg (3,3 kPa)</b>.', 'Pragmatic targets for physiology-guided CPR: diastolic pressure <b>≥30 mmHg</b> and ETCO<sub>2</sub> <b>≥25 mmHg (3.3 kPa)</b>.'),
        L('Kapnografi KPR kalitesini izlemek için kullanılır. ETCO<sub>2</sub> artışı ROSC’u düşündürür, ama tek başına kompresyonu durdurma nedeni değildir: bilinç, amaçlı hareket, arter dalgası ve ETCO<sub>2</sub> artışı birlikte varsa ritim ve gerekirse nabız kontrolü için durun. Düşük ETCO<sub>2</sub> tek başına resüsitasyonu sonlandırma ölçütü değildir.', 'Capnography is used to monitor CPR quality. A rise in ETCO<sub>2</sub> suggests ROSC but is not on its own a reason to stop compressions: pause for rhythm and, if appropriate, pulse check when consciousness, purposeful movement, arterial waveform and rising ETCO<sub>2</sub> are combined. A low ETCO<sub>2</sub> alone must not be used to stop resuscitation.'),
        L('KPR’ye bağlı bilinç (ROSC olmadan): ağrı ve sıkıntıyı önlemek için küçük dozlarda sedatif/analjezik (ör. fentanil, ketamin ve/veya midazolam, yerel protokole göre) düşünülebilir. <b>Bilinci açık hastaya tek başına nöromüsküler bloker vermeyin.</b>', 'CPR-induced consciousness (without ROSC): small doses of sedatives/analgesics (e.g. fentanyl, ketamine and/or midazolam per local protocol) may be considered to prevent pain and distress. <b>Do not give neuromuscular blocking drugs alone to conscious patients.</b>'),
    ])

    diger = _tbl([L('Girişim', 'Intervention'), L('ERC 2025 önerisi', 'ERC 2025 recommendation')], [
        (L('Mekanik göğüs kompresyonu', 'Mechanical chest compression'), L('Yalnızca yüksek kaliteli manuel kompresyon pratik değilse veya personel güvenliğini tehlikeye atıyorsa; cihazı tanıyan eğitimli ekip uygulasın.', 'Only if high-quality manual compressions are impractical or compromise provider safety; applied by trained teams familiar with the device.')),
        ('ECPR', L('Konvansiyonel KPR başarısız olduğunda, uygulanabilen merkezlerde seçilmiş erişkinlerde (hastane içi ve dışı) kurtarma tedavisi olarak düşünülebilir.', 'May be considered as rescue therapy for selected adults (in- and out-of-hospital) when conventional CPR fails, where it can be implemented.')),
        ('REBOA', L('Klinik çalışma dışında rutin önerilmez.', 'Not recommended routinely outside clinical trials.')),
        (L('Arrest sırasında soğutma', 'Intra-arrest cooling'), L('Önerilmez (ağır hipertermi dışında).', 'Not recommended (unless severe hyperthermia).')),
        (L('VF dalga formu analizi', 'VF waveform analysis'), L('Şok zamanlamasını belirlemede şu an yeri yok.', 'Currently no role in timing defibrillation.')),
        (L('Kontrolsüz organ bağışı', 'Uncontrolled organ donation'), L('ROSC sağlanamazsa, yerleşik program ve mevzuat varsa dolaşım ölümü sonrası kontrolsüz organ bağışını düşünün.', 'When there is no ROSC, consider uncontrolled donation after circulatory death where an established programme and legislation exist.')),
    ], L('Diğer girişimler', 'Other interventions'), 'n2')

    # Şekil 8 + Tablo 6 — periarrest taşiaritmi
    tasi_unstable = f'''<div class="als-grid two">
        <div class="als-card als-danger"><h3>{L('Değerlendirme', 'Assessment')}</h3>{ul([
            L('ABCDE; SpO<sub>2</sub>, EKG, kan basıncı izlemi', 'ABCDE; monitor SpO<sub>2</sub>, ECG, BP'),
            L('SpO<sub>2</sub> &lt;%94 ise oksijen, IV yol', 'Oxygen if SpO<sub>2</sub> &lt;94%, IV access'),
            L('12 derivasyonlu EKG; geri döndürülebilir nedenleri tedavi edin', '12-lead ECG; treat reversible causes')])}
          <p class="small"><b>{L('Hayatı tehdit eden bulgular (instabil)', 'Life-threatening features (unstable)')}:</b> {L('şok (ör. sistolik &lt;90 mmHg + hipoperfüzyon), senkop, miyokard iskemisi, ağır kalp yetersizliği (pulmoner ödem/şok) veya ROSC’un hemen sonrası.', 'shock (e.g. systolic &lt;90 mmHg with hypoperfusion), syncope, myocardial ischaemia, severe heart failure (pulmonary oedema/shock) or immediately after ROSC.')}</p></div>
        <div class="als-card als-danger"><h3>{L('İnstabil hasta', 'Unstable patient')}</h3>{ul([
            L('<b>Senkronize şok</b>, en fazla 3 girişim; bilinç açıksa sedasyon/anestezi (hemodinamik bozulma riskine dikkat).', '<b>Synchronised shock</b>, up to 3 attempts; sedation/anaesthesia if conscious (beware haemodynamic deterioration).'),
            L('Başarısızsa: <b>amiodaron 300 mg IV 10–20 dk</b>da veya <b>prokainamid 10–15 mg/kg (en fazla 1 g) 20 dk</b>da; ardından senkronize şoku tekrarlayın.', 'If unsuccessful: <b>amiodarone 300 mg IV over 10–20 min</b> or <b>procainamide 10–15 mg/kg (max 1 g) over 20 min</b>; then repeat the synchronised shock.'),
            L('Amiodaron yüklemesinin ardından 24 saatte 900 mg infüzyon verilebilir.', 'The amiodarone loading dose can be followed by 900 mg over 24 h.')])}</div>
      </div>'''
    enerji = _tbl([L('Ritim', 'Rhythm'), L('Senkronize kardiyoversiyon enerjisi', 'Synchronised cardioversion energy')], [
        (L('Atriyal fibrilasyon', 'Atrial fibrillation'), L('Basamaklı artış yerine <b>maksimum çıkışla</b> ilk şok makul bir stratejidir.', 'An initial shock at <b>maximum output</b> rather than escalation is reasonable.')),
        (L('Atriyal flutter, paroksismal SVT', 'Atrial flutter, paroxysmal SVT'), L('İlk şok <b>70–120 J</b>; sonrakilerde basamaklı artış.', 'Initial shock <b>70–120 J</b>; stepwise increases thereafter.')),
        (L('Nabızlı VT', 'VT with a pulse'), L('İlk şok <b>120–150 J</b>; başarısızsa basamaklı artışı düşünün.', 'Initial shock <b>120–150 J</b>; consider stepwise increases if it fails.')),
    ], L('Senkronize kardiyoversiyon enerjileri', 'Synchronised cardioversion energies'), 'n2')
    qrs = _tbl([L('Stabil hasta: QRS', 'Stable patient: QRS'), L('Olası tanı', 'Likely rhythm'), L('Yaklaşım', 'Approach')], [
        (L('Dar (&lt;0,12 sn), düzenli', 'Narrow (&lt;0.12 s), regular'), 'SVT', L('Vagal manevra → etkisizse <b>adenozin</b> (preeksitasyon yoksa) 6 mg hızlı IV bolus, başarısızsa 12 mg, başarısızsa 18 mg → etkisizse verapamil veya beta bloker → etkisizse senkronize şok.', 'Vagal manoeuvres → if ineffective <b>adenosine</b> (if no pre-excitation) 6 mg rapid IV bolus, then 12 mg, then 18 mg → if ineffective verapamil or a beta-blocker → if ineffective synchronised shock.')),
        (L('Dar, düzensiz', 'Narrow, irregular'), L('Olası AF', 'Probable AF'), L('EF &gt;%40: beta bloker, verapamil, diltiazem veya digoksinle hız kontrolü. EF &lt;%40: beta bloker veya digoksin düşünün (kalp hızı &lt;110/dk için en küçük beta bloker dozu; gerekirse digoksin ekleyin). Süre &gt;24 sa ise antikoagülasyon. Hemodinamik instabilite + ağır düşük EF’de akut hız kontrolü için amiodaron düşünün.', 'EF &gt;40%: rate control with a beta-blocker, verapamil, diltiazem or digoxin. EF &lt;40%: consider a beta-blocker or digoxin (smallest beta-blocker dose for HR &lt;110 min<sup>−1</sup>; add digoxin if needed). Anticoagulate if duration &gt;24 h. Consider amiodarone for acute rate control with haemodynamic instability and severely reduced EF.')),
        (L('Geniş (≥0,12 sn), düzenli', 'Broad (≥0.12 s), regular'), L('Bilinen VT; vagal manevra ve adenozin başarısız; mekanizma belirsiz veya yapısal kalp hastalığı', 'Known VT; vagal manoeuvres and adenosine failed; uncertain mechanism or structural heart disease'), L('Sedasyon/anestezi riski yüksekse <b>prokainamid 10–15 mg/kg 20 dk</b>da. Prokainamid yoksa veya kontrendikeyse (ağır KY, akut Mİ, son dönem böbrek hastalığı) <b>amiodaron 300 mg IV 10–60 dk</b>da, sonra 24 saatte 900 mg. Yapısal kalp hastalığı olan veya belirsiz monomorfik VT’de elektriksel kardiyoversiyon önerilir.', 'If high sedation/anaesthesia risk, <b>procainamide 10–15 mg/kg over 20 min</b>. If unavailable or contraindicated (severe HF, acute MI, end-stage renal disease), <b>amiodarone 300 mg IV over 10–60 min</b>, then 900 mg over 24 h. Electrical cardioversion is recommended for monomorphic VT with structural heart disease or uncertain myocardial damage.')),
        (L('Geniş, düzensiz', 'Broad, irregular'), L('Preeksitasyonlu AF; QT uzamasıyla polimorfik VT', 'AF with pre-excitation; polymorphic VT with QT prolongation'), L('Preeksitasyonlu AF: prokainamid veya kardiyoversiyon (amiodaron kontrendike). QT uzamasıyla polimorfik VT (torsades): <b>Mg<sup>2+</sup> 8 mmol IV 10 dk</b>da; kalp hızını artırmak için izoprenalin veya geçici pacing düşünün; amiodarondan kaçının.', 'Pre-excited AF: procainamide or cardioversion (amiodarone contraindicated). Polymorphic VT with QT prolongation (torsades): <b>Mg<sup>2+</sup> 8 mmol IV over 10 min</b>; consider isoprenaline or temporary pacing to increase HR; avoid amiodarone.')),
    ], L('Stabil hastada QRS genişliğine göre taşiaritmi yaklaşımı', 'Approach to tachyarrhythmia by QRS width in the stable patient'), 'n3')
    tasi_ilac = _tbl([L('İlaç / işlem', 'Drug / procedure'), L('Endikasyon', 'Indication'), L('Doz / uygulama', 'Dose / delivery'), L('Not', 'Note')], [
        (L('Vagal manevra', 'Vagal manoeuvres'), L('Düzenli dar veya geniş QRS taşikardi', 'Regular narrow or wide QRS tachycardia'), L('10 mL’lik enjektöre pistonu itecek güçte üfleme', 'Blow into a 10 mL syringe with enough force to move the plunger'), L('Tercihen sırtüstü, bacaklar kaldırılmış', 'Preferably supine with leg elevation')),
        (L('Adenozin', 'Adenosine'), L('Düzenli dar veya geniş QRS taşikardi; vagal manevra başarısızsa', 'Regular narrow or wide QRS tachycardia; if vagal manoeuvres fail'), L('6 mg → 12 mg IV; sonra 18 mg düşünülmeli', '6 mg → 12 mg IV; then an 18 mg dose should be considered'), L('İstirahat EKG’sinde preeksitasyon yoksa. 18 mg’da hastanın tolerabilitesini gözetin.', 'If no pre-excitation on resting ECG. With 18 mg consider individual tolerability.')),
        (L('Verapamil / diltiazem', 'Verapamil / diltiazem'), L('Düzenli dar QRS; vagal manevra ve adenozin başarısızsa', 'Regular narrow QRS; if vagal manoeuvres and adenosine fail'), L('Verapamil 0,075–0,15 mg/kg IV (ort. 5–10 mg) 2 dk; diltiazem 0,25 mg/kg IV (ort. 20 mg) 2 dk', 'Verapamil 0.075–0.15 mg/kg IV (average 5–10 mg) over 2 min; diltiazem 0.25 mg/kg IV (average 20 mg) over 2 min'), L('Hemodinamik instabilite ve EF’si düşük (&lt;%40) KY’de kaçının.', 'Avoid in haemodynamic instability and HF with reduced EF (&lt;40%).')),
        (L('Esmolol', 'Esmolol'), L('Dar/geniş QRS: AF ve flutter dahil SVT’de hız kontrolü, perioperatif taşikardi, elektriksel fırtına', 'Narrow/wide QRS: rate control in SVT incl. AF and flutter, perioperative tachycardias, electrical storm'), L('İsteğe bağlı 500 µg/kg IV bolus 1 dk, sonra 50–300 µg/kg/dk infüzyon', 'Optional 500 µg/kg IV bolus over 1 min, then 50–300 µg/kg/min infusion'), L('Kısa etkili (yarı ömür 9 dk), beta-1 selektif; hemodinamik instabilitede düşünülebilir.', 'Short acting (half-life 9 min), beta-1 selective; may be considered in haemodynamic instability.')),
        (L('Landiolol', 'Landiolol'), L('Esmolol ile aynı', 'As for esmolol'), L('İsteğe bağlı 100 µg/kg IV yükleme 1 dk, sonra 10–40 µg/kg/dk; sol ventrikül işlevi bozuksa 1–10 µg/kg/dk', 'Optional 100 µg/kg IV loading over 1 min, then 10–40 µg/kg/min; 1–10 µg/kg/min if impaired LV function'), L('Ultra kısa yarı ömür (~4 dk), beta-1 selektif; hemodinamik instabilitede düşünülebilir.', 'Ultra-short half-life (~4 min), beta-1 selective; may be considered in haemodynamic instability.')),
        (L('Metoprolol', 'Metoprolol'), L('Dar QRS; vagal manevra ve adenozin başarısızsa', 'Narrow QRS; if vagal manoeuvres and adenosine fail'), L('2,5–15 mg IV, 2,5 mg’lık boluslarla', '2.5–15 mg IV in 2.5 mg boluses'), L('Esmolol ve landiolol yoksa.', 'Where esmolol and landiolol are not available.')),
        (L('Prokainamid', 'Procainamide'), L('Geniş QRS; vagal manevra ve adenozin başarısızsa', 'Wide QRS; if vagal manoeuvres and adenosine fail'), L('10–15 mg/kg IV 20 dk', '10–15 mg/kg IV over 20 min'), '—'),
        (L('Amiodaron', 'Amiodarone'), L('Dar ve geniş QRS; kesin tanı yokken VT veya geniş QRS taşikardinin akut tedavisi', 'Narrow and wide QRS; acute management of VT or wide QRS tachycardia without an established diagnosis'), L('300 mg IV 10–60 dk (duruma göre), sonra 24 saatte 900 mg', '300 mg IV over 10–60 min according to circumstances, then 900 mg over 24 h'), L('Preeksitasyonlu AF’de kontrendike (hızlı, geniş, düzensiz “FBI” EKG paterni).', 'Contraindicated in pre-excited AF (fast, broad, irregular “FBI” ECG pattern).')),
        (L('Lidokain', 'Lidocaine'), L('Geniş QRS taşikardi', 'Wide QRS tachycardia'), L('50–200 mg bolus, sonra 2–4 mg/dk', '50–200 mg bolus, then 2–4 mg/min'), L('Şokta dozu azaltın.', 'Reduce dose in shock states.')),
        (L('Magnezyum', 'Magnesium'), L('Polimorfik geniş QRS taşikardi (torsades de pointes)', 'Polymorphic wide QRS tachycardia (torsades de pointes)'), L('8 mmol IV 10 dk; gerekirse bir kez tekrarlanabilir', '8 mmol IV over 10 min; may be repeated once'), L('Serum magnezyumu normal olsa bile, QT’yi kısaltmadan TdP ataklarını baskılayabilir.', 'Can suppress TdP episodes without necessarily shortening QT, even with normal serum magnesium.')),
    ], L('Taşikardide ilaç ve dozlar (ERC 2025 Tablo 6)', 'Drugs and doses in tachycardia (ERC 2025 Table 6)'), 'n4')

    bradi = f'''<ol class="last-steps">
        <li>{L('ABCDE; SpO<sub>2</sub>, EKG, kan basıncı izlemi; SpO<sub>2</sub> &lt;%94 ise oksijen, IV yol; 12 derivasyonlu EKG; geri döndürülebilir nedenleri (ör. miyokard enfarktüsü, elektrolit bozukluğu) tedavi edin.', 'ABCDE; monitor SpO<sub>2</sub>, ECG, BP; oxygen if SpO<sub>2</sub> &lt;94% and IV access; 12-lead ECG; treat reversible causes (e.g. myocardial infarction, electrolyte abnormalities).')}</li>
        <li>{L('<b>Hayatı tehdit eden bulgu</b> (şok, senkop, miyokard iskemisi, ağır kalp yetersizliği veya ROSC’un hemen sonrası) <b>varsa</b>: <b>atropin 500 µg IV (IO)</b>.', 'If <b>life-threatening features</b> (shock, syncope, myocardial ischaemia, severe heart failure or immediately after ROSC): <b>atropine 500 µg IV (IO)</b>.')}</li>
        <li>{L('Yanıt yetersizse ara önlemler: atropin 500 µg her 3–5 dakikada, <b>toplam 3 mg</b>’a kadar; <b>izoprenalin 5 µg/dk</b> IV; <b>adrenalin 2–10 µg/dk</b> IV; alternatif ilaçlar ve/veya <b>transkutan pacing</b> → uzman yardımı, transvenöz pacing ayarlayın.', 'If the response is unsatisfactory, interim measures: atropine 500 µg every 3–5 min to a <b>total of 3 mg</b>; <b>isoprenaline 5 µg min<sup>−1</sup></b> IV; <b>adrenaline 2–10 µg min<sup>−1</sup></b> IV; alternative drugs and/or <b>transcutaneous pacing</b> → seek expert help, arrange transvenous pacing.')}</li>
        <li>{L('Hayatı tehdit eden bulgu yoksa ya da atropine yanıt yeterliyse <b>asistoli riski</b>ni sorun: yakın zamanda asistoli, Mobitz II AV blok, geniş QRS’li tam blok, &gt;3 sn ventriküler duraklama. <b>Evet</b> → ara önlemler ve uzman yardımı; <b>hayır</b> → gözlem.', 'If no life-threatening features, or after a satisfactory response to atropine, ask about <b>risk of asystole</b>: recent asystole, Mobitz II AV block, complete heart block with broad QRS, ventricular pause &gt;3 s. <b>Yes</b> → interim measures and expert help; <b>no</b> → observe.')}</li>
      </ol>'''
    bradi_t = _tbl([L('Durum', 'Situation'), L('ERC 2025 önerisi', 'ERC 2025 recommendation')], [
        (L('Kalp nakli, omurilik yaralanması', 'Cardiac transplant, spinal cord injury'), L('<b>Aminofilin 100–200 mg</b> yavaş IV. Kalp naklili hastaya atropin vermeyin (yüksek dereceli AV blok, hatta sinüs arresti yapabilir).', '<b>Aminophylline 100–200 mg</b> slow IV. Do not give atropine after cardiac transplant (it can cause high-degree AV block or even sinus arrest).')),
        (L('Beta bloker / kalsiyum kanal blokeri', 'Beta-blocker / calcium channel blocker'), L('<b>Glukagon</b> vermeyi düşünün (kılavuzda doz verilmemiştir).', 'Consider <b>glucagon</b> (no dose given in the guideline).')),
        (L('Yüksek dereceli AV blok + geniş QRS', 'High-degree AV block with wide QRS'), L('Atropin vermeyin: etkisizdir ve bloğu kötüleştirebilir.', 'Do not give atropine: it is ineffective and may worsen the block.')),
        (L('Pacing', 'Pacing'), L('İlaca dirençli semptomatik, instabil bradikardide düşünün; instabil hastada <b>erken transvenöz pacing</b>. Transkutan pacing köprü olarak veya transvenöz hemen yoksa. Pacing hemen yoksa ve atropin etkisizse ekipman beklenirken yumruk pacing’i denenebilir.', 'Consider in unstable symptomatic bradycardia refractory to drugs; <b>early transvenous pacing</b> in unstable patients. Transcutaneous pacing as a bridge or when transvenous is not readily available. If atropine fails and pacing is not immediately available, fist pacing can be attempted while waiting.')),
        (L('“Asistoli” görünümü', 'Apparent “asystole”'), L('EKG’de P dalgası arayın; gerçek asistoliden farklı olarak pacing’e yanıt verme olasılığı daha yüksektir.', 'Look carefully for P waves; unlike true asystole this is more likely to respond to pacing.')),
        (L('Alternatif ilaçlar', 'Alternative drugs'), L('Aminofilin, dopamin, glukagon (beta bloker/KKB kaynaklıysa), glikopirolat (atropin yerine kullanılabilir).', 'Aminophylline, dopamine, glucagon (if caused by beta-blocker/CCB), glycopyrrolate (may be used instead of atropine).')),
    ], L('Bradikardide özel durumlar', 'Special situations in bradycardia'), 'n2')

    hastane = ul([
        L('Hedef: arresti hızla tanımak, KPR’yi hemen başlatmak, şoklanabilir ritimde <b>&lt;3 dakikada</b> defibrile etmek, şoklanamaz ritimde adrenalini hızla vermek ve geri döndürülebilir nedenleri tedavi etmek.', 'Aim: recognise arrest rapidly, start CPR immediately, defibrillate shockable rhythms rapidly (<b>&lt;3 min</b>), give adrenaline rapidly for non-shockable rhythms and treat reversible causes.'),
        L('Tüm personel arresti tanıyabilmeli, yardım çağırabilmeli, KPR başlatabilmeli ve defibrile edebilmeli (OED veya manuel). Standart bir kardiyak arrest çağrı numarası kullanılmalı (ERC: 2222).', 'All staff should be able to recognise arrest, call for help, start CPR and defibrillate (AED or manual). A standard cardiac arrest call number should be used (ERC: 2222).'),
        L('Akredite erişkin ALS kursunu tamamlamış üyelerden oluşan, hemen yanıt veren bir resüsitasyon ekibi; ekip vardiya başında tanışıp görev dağılımı yapmalı. Ekipman standartlaştırılmalı.', 'A resuscitation team that responds immediately, with members who completed an accredited adult ALS course; the team should meet at the start of each shift to allocate roles. Equipment should be standardised.'),
        L('Önleme: erken uyarı skoru (izle ve tetikle) sistemi, klinik endişe nedeniyle de yardım çağırma yetkisi, yapılandırılmış iletişim araçları ve KPR kararlarını içeren ortak karar verme / ileri bakım planlaması.', 'Prevention: a track-and-trigger early warning score, empowering staff to call for help based on clinical concern, structured communication tools, and shared decision making / advance care planning that includes CPR decisions.'),
        L('Sonlandırma kuralları (TOR) hastane içinde tek başına sonlandırma stratejisi olarak kullanılmamalıdır. Kurtarıcılarla veriye dayalı, performans odaklı debriefing yapın.', 'Termination of resuscitation (TOR) rules should not be used as the sole strategy in hospital. Use data-driven, performance-focused debriefing of rescuers.'),
    ])

    yeni = _tbl([L('Konu', 'Topic'), L('2025’te yeni veya değişen', 'New or changed in 2025')], [
        (L('Vurgu', 'Emphasis'), L('ALS’yi mümkün olan en erken başlatmak; yüksek kaliteli kompresyonla birlikte etkili oksijenasyon ve ventilasyon; doğru apikal (lateral) ped yeri; tüp yerini kapnografiyle doğrulamak.', 'Starting ALS as early as possible; effective oxygenation and ventilation with high-quality compressions; correct apical (lateral) pad position; confirming tube placement with capnography.')),
        (L('Çıkarılanlar', 'What’s out'), L('Kalsiyum ve sodyum bikarbonatın çok özel endikasyonlar dışında KPR’de yeri yok. Prekordiyal yumruk artık kılavuzda yer almıyor.', 'Calcium and sodium bicarbonate have no role during CPR except for very specific indications. The precordial thump is no longer included.')),
        (L('İnce VF', 'Fine VF'), L('Her genlikteki VF (ince VF dahil) hemen defibrile edilir.', 'VF of any amplitude (even fine VF) should be defibrillated immediately.')),
        (L('Refrakter VF', 'Refractory VF'), L('Art arda 3 şoktan sonra süren VF olarak tanımlandı; antero-posterior ped ile vektör değişikliği; DSD rutin önerilmiyor.', 'Defined as VF after three consecutive shocks; vector change with antero-posterior pads; DSD not recommended routinely.')),
        (L('Havayolu', 'Airway'), L('Balon-maskede iki kişilik teknik; SGA olarak i-gel; özofageal yerleşimi dışlamak için süreklilik gösteren ETCO<sub>2</sub>; KPR’de ventilatör ayarları tanımlandı.', 'Two-person bag-mask technique; i-gel as SGA; sustained ETCO<sub>2</sub> to exclude oesophageal placement; ventilator settings during CPR defined.')),
        (L('Damar yolu', 'Vascular access'), L('Önce IV; 2 girişimde olmazsa IO.', 'IV first; IO if not achieved within two attempts.')),
        (L('Yeni başlıklar', 'New topics'), L('Kısıtlı kaynaklı ortamlarda ALS, KPR’ye bağlı bilinç, monitörize arrest ve fizyoloji rehberli KPR; taşikardi bölümü “taşiaritmiler” oldu.', 'ALS in low-resource settings, CPR-induced consciousness, monitored arrest and physiology-guided CPR; the tachycardia section was renamed tachyarrhythmias.')),
    ], L('ERC 2025 ALS yenilikleri', 'What is new in ERC 2025 ALS'), 'n2')
    yeni += _src(L('Tablo 1.', 'Table 1.'))

    cit, url, pm = ALS_REF
    ref = (f'<ol class="ref-list"><li id="k1"><span class="n">1</span><span>{E(cit)}<br>'
           f'<a class="verify" href="{url}" target="_blank" rel="noopener noreferrer">DOI: {url.split("doi.org/")[1]}</a> · '
           f'<a class="verify" href="https://pubmed.ncbi.nlm.nih.gov/{pm}/" target="_blank" rel="noopener noreferrer">PMID: {pm}</a></span></li></ol>')

    body = f'''    <div class="callout danger" role="note"><strong>{L('Klinik karar yerine geçmez · orijinal kılavuz esastır', 'Does not replace clinical judgement · the original guideline prevails')}</strong>{L('Bu sayfa, ERC 2025 Erişkin İleri Yaşam Desteği kılavuzunun eğitim amaçlı, sadeleştirilmiş Türkçe özetidir; resmi bir çeviri değildir. Uygulamada orijinal kılavuz metni, kurum protokolleri ve hekimin klinik değerlendirmesi esastır.', 'This page is a simplified educational summary of the ERC 2025 Adult Advanced Life Support guideline, not an official translation. In practice, the original guideline, institutional protocols and the clinician’s judgement prevail.')}</div>
    <nav class="sss-toc last-toc" aria-label="{L('Bu sayfada', 'On this page')}">{toc}</nav>
    <div class="card prose last als">
      <h2 id="ozet">{L('Temel mesajlar', 'Key messages')}</h2>
      {ozet}

      <h2 id="algoritma">{L('ALS algoritması', 'ALS algorithm')}</h2>
      {flow}

      <h2 id="ilaclar">{L('Arrestte ilaçlar ve sıvılar', 'Drugs and fluids in cardiac arrest')}</h2>
      {ilac}

      <h2 id="nedenler">{L('Geri döndürülebilir nedenler (4H–4T)', 'Reversible causes (4 Hs and 4 Ts)')}</h2>
      {nedenler}

      <h2 id="defibrilasyon">{L('Defibrilasyon', 'Defibrillation')}</h2>
      {defib}

      <h2 id="havayolu">{L('Havayolu ve ventilasyon', 'Airway and ventilation')}</h2>
      {havayolu}
      {vent}

      <h2 id="monitorize">{L('Damar yolu, monitörize arrest ve kapnografi', 'Vascular access, monitored arrest and capnography')}</h2>
      {monitor}
      {_src(L('Damar yolu, yüksek düzeyde monitörize arrest, kapnografi ve KPR’ye bağlı bilinç bölümleri.', 'Vascular access, highly monitored arrest, capnography and CPR-induced consciousness sections.'))}

      <h2 id="diger">{L('Diğer girişimler', 'Other interventions')}</h2>
      {diger}

      <h2 id="tasiaritmi">{L('Periarrest taşiaritmi', 'Peri-arrest tachyarrhythmia')}</h2>
      <p class="small">{L('Algoritma anormal kaynaklı taşiaritmiler içindir; sinüs taşikardisinde altta yatan nedeni tedavi edin, antiaritmik veya kardiyoversiyonla hızı düşürmeye çalışmayın. Taşiaritmi veya hayatı tehdit eden bulgular sürerse uzman yardımı isteyin.', 'The algorithm is for tachyarrhythmias of abnormal origin; in sinus tachycardia treat the underlying cause and do not try to normalise the rate with antiarrhythmics or cardioversion. Seek expert help if the tachyarrhythmia or life-threatening features persist.')}</p>
      {tasi_unstable}
      <h3>{L('Senkronize kardiyoversiyon', 'Synchronised cardioversion')}</h3>
      {enerji}
      <h3>{L('Stabil hasta: QRS’e göre yaklaşım', 'Stable patient: approach by QRS')}</h3>
      {qrs}
      <h3>{L('İlaç ve dozlar', 'Drugs and doses')}</h3>
      <p class="small">{L('Acil durumda ilaçlar periferik IV yoldan verilebilir.', 'Drugs may be given via peripheral IV in an emergency.')}</p>
      {tasi_ilac}
      {_src(L('Şekil 8 (periarrest taşiaritmi algoritması) ve Tablo 6.', 'Fig. 8 (peri-arrest tachyarrhythmia algorithm) and Table 6.'))}

      <h2 id="bradikardi">{L('Bradikardi', 'Bradycardia')}</h2>
      {bradi}
      {bradi_t}
      {_src(L('Şekil 9 (bradikardi algoritması) ve bradikardi bölümü.', 'Fig. 9 (bradycardia algorithm) and bradycardia section.'))}

      <h2 id="hastane">{L('Hastane içi arrest ve önleme', 'In-hospital cardiac arrest and prevention')}</h2>
      {hastane}

      <h2 id="yenilikler">{L('2021’den 2025’e neler değişti', 'What changed from 2021 to 2025')}</h2>
      {yeni}

      <h2 id="kaynak">{L('Kaynak', 'Reference')}</h2>
      {ref}
      <p class="muted small">{L('Bu özet yalnızca yukarıdaki kılavuza dayanır; orijinal metindeki kanıt düzeyleri ve ayrıntılar için kılavuzun tamamına başvurun. Özel durumlarda (ör. LAST, travma, gebelik) ERC 2025 Özel Durumlar bölümü geçerlidir.', 'This summary is based only on the guideline above; see the full text for levels of evidence and details. For special circumstances (e.g. LAST, trauma, pregnancy) the ERC 2025 Special Circumstances section applies.')} {L('Son güncelleme', 'Last updated')}: {L(*ALS_TARIH)}.</p>
      <p class="last-links"><a class="btn btn-ghost" href="../last-protokolu/">{L('LAST Protokolü', 'LAST Protocol')}{icon("arrow-right")}</a> <a class="btn btn-ghost" href="../">{L('Tüm kılavuzlar', 'All guidelines')}{icon("arrow-right")}</a></p>
    </div>'''

    return head(f'{title} — Anestezim', lead, root, 'kilavuzlar/erc-2025-als/') + nav(root, 'kilavuzlar') + f'''
<main id="icerik">
<header class="page-hero anes">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="../../">{L('Ana sayfa', 'Home')}</a>{icon("chevron-right")}<a href="../">{L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms')}</a>{icon("chevron-right")}<span aria-current="page">{E(title)}</span></nav>
    <span class="eyebrow">{L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms')}</span>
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
''' + footer(root)


# ---------------------------------------------------------------- Kılavuzlar ve Algoritmalar › LAST Protokolü
# Ayrıntılı, kaynaklı LAST protokolü (Enes, 2026-12-20). Hızlı başvuru kontrol listesi /rejyonel/last-protokolu/
# sayfasında aynen kalır; iki sayfa birbirine bağlantı verir. Buradaki her doz ve öneri aşağıdaki LAST_REF
# kaynaklarının birincil metninden doğrulanmıştır (ASRA 2020 kontrol listesi PDF'i, Association of Anaesthetists
# QRH 3-10 v2 2023, ERC 2025, AHA 2025, Macfarlane 2021). Doğrulanamayan öneri (ör. amiodaron dozu, 12 saat izlem)
# eklenmedi. Yeni bilgi eklerken önce kaynağı doğrulayın, sonra LAST_REF'e DOI/PMID ile ekleyin.
LAST_TARIH = ('20 Aralık 2026', '20 December 2026')
LAST_REF = [  # (anahtar, künye, DOI/URL, PMID)
    ('asra2020', 'Neal JM, Neal EJ, Weinberg GL. American Society of Regional Anesthesia and Pain Medicine Local Anesthetic Systemic Toxicity checklist: 2020 version. Reg Anesth Pain Med. 2021;46(1):81–82. (Kontrol listesi: ASRA Pain Medicine, sürüm 1.1, Kasım 2020.)|Neal JM, Neal EJ, Weinberg GL. American Society of Regional Anesthesia and Pain Medicine Local Anesthetic Systemic Toxicity checklist: 2020 version. Reg Anesth Pain Med. 2021;46(1):81–82. (Checklist: ASRA Pain Medicine, version 1.1, November 2020.)',
     'https://doi.org/10.1136/rapm-2020-101986', '33148630'),
    ('asra2017', 'Neal JM, Barrington MJ, Fettiplace MR, Gitman M, Memtsoudis SG, Mörwald EE, Rubin DS, Weinberg G. The Third American Society of Regional Anesthesia and Pain Medicine Practice Advisory on Local Anesthetic Systemic Toxicity: executive summary 2017. Reg Anesth Pain Med. 2018;43(2):113–123.',
     'https://doi.org/10.1097/AAP.0000000000000720', '29356773'),
    ('aoa2023', 'Association of Anaesthetists. Quick Reference Handbook, 3-10 Local anaesthetic toxicity, sürüm 2, Haziran 2023 (CC BY-NC-SA 4.0). AAGBI 2010 “Management of severe local anaesthetic toxicity” rehberi geri çekilmiş ve yerini bu sayfaya bırakmıştır.|Association of Anaesthetists. Quick Reference Handbook, 3-10 Local anaesthetic toxicity, version 2, June 2023 (CC BY-NC-SA 4.0). The AAGBI 2010 “Management of severe local anaesthetic toxicity” guideline has been withdrawn and replaced by this page.',
     'https://anaesthetists.org/Portals/0/PDFs/QRH/QRH_3-10_Local_anaesthetic_toxicity_v2_June%202023.pdf', None),
    ('erc2025', 'Lott C, Karageorgos V, Abelairas-Gomez C, et al. European Resuscitation Council Guidelines 2025 Special Circumstances in Resuscitation. Resuscitation. 2025;215(Suppl 1):110753.',
     'https://doi.org/10.1016/j.resuscitation.2025.110753', '41117569'),
    ('aha2025', 'Cao D, Arens AM, Chow SL, et al. Part 10: Adult and Pediatric Special Circumstances of Resuscitation: 2025 American Heart Association Guidelines for Cardiopulmonary Resuscitation and Emergency Cardiovascular Care. Circulation. 2025;152(16 Suppl 2):S578–S672.',
     'https://doi.org/10.1161/CIR.0000000000001380', '41122889'),
    ('macfarlane2021', 'Macfarlane AJR, Gitman M, Bornstein KJ, El-Boghdadly K, Weinberg G. Updates in our understanding of local anaesthetic systemic toxicity: a narrative review. Anaesthesia. 2021;76(Suppl 1):27–39.',
     'https://doi.org/10.1111/anae.15282', '33426662'),
    ('gitman2018', 'Gitman M, Barrington MJ. Local anesthetic systemic toxicity: a review of recent case reports and registries. Reg Anesth Pain Med. 2018;43(2):124–130.',
     'https://doi.org/10.1097/AAP.0000000000000721', '29303925'),
    ('barrington2013', 'Barrington MJ, Kluger R. Ultrasound guidance reduces the risk of local anesthetic systemic toxicity following peripheral nerve blockade. Reg Anesth Pain Med. 2013;38(4):289–299.',
     'https://doi.org/10.1097/AAP.0b013e318292669b', '23788067'),
]
LAST_N = {k: i + 1 for i, (k, *_) in enumerate(LAST_REF)}

def _lc(*keys):
    """Metin içi kaynak numarası: <sup>1,3</sup> (her numara kaynakçadaki satıra gider)."""
    return '<sup class="cite">' + ','.join(f'<a href="#k{LAST_N[k]}">{LAST_N[k]}</a>' for k in keys) + '</sup>'

def _lt(s):
    """'TR|EN' biçimindeki künyeden o anki dili seçer."""
    return s.split('|')[1 if LANG == 'en' else 0] if '|' in s else s

# Kılavuzlar ve Algoritmalar altındaki ayrıntılı sayfalar (açılır panel, ☰ menü): (adres, TR, EN)
KIL_SAYFALAR = [('last-protokolu/', 'LAST Protokolü', 'LAST Protocol'),
                ('erc-2025-als/', 'ERC 2025 İleri Yaşam Desteği', 'ERC 2025 Advanced Life Support'),
                ('malign-hipertermi/', 'Malign Hipertermi', 'Malignant Hyperthermia'),
                ('pediatrik-intraoperatif-arrest/', 'Pediatrik İntraoperatif Arrest', 'Paediatric Intraoperative Arrest')]

def kil_fly(root):
    """Üst menüde ve başlık bandında Kılavuzlar ve Algoritmalar'ın açılır paneli."""
    return (f'<div class="fly flat kil-fly" role="group" aria-label="{L("Kılavuzlar ve Algoritmalar alt sayfaları", "Guidelines and Algorithms pages")}">'
            f'<a class="fly-all" href="{root}kilavuzlar/">{L("Tüm kılavuzlar (PDF)", "All guidelines (PDF)")}{icon("arrow-right")}</a>'
            f'<ul style="--c:#0B7268;--cs:#DDF7F2">'
            + ''.join(f'<li><a href="{root}kilavuzlar/{u}">{L(tr, en)}</a></li>' for u, tr, en in KIL_SAYFALAR) + '</ul></div>')

def last_kilavuz_page():
    root = '../../'
    c = _lc
    title = L('LAST Protokolü', 'LAST Protocol')
    lead = L('Lokal anestezik sistemik toksisitesi: tanı, ilk müdahale, havayolu, nöbet ve aritmi yönetimi, %20 lipid emülsiyonu dozları, KPB/ECMO, izlem ve bildirim. ASRA, Association of Anaesthetists (eski AAGBI), ERC 2025 ve AHA 2025 önerileri karşılaştırmalı.',
             'Local anaesthetic systemic toxicity: recognition, first response, airway, seizure and arrhythmia management, 20% lipid emulsion doses, CPB/ECMO, monitoring and reporting. ASRA, Association of Anaesthetists (formerly AAGBI), ERC 2025 and AHA 2025 recommendations compared.')
    def ul(items):
        return '<ul>' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'
    def ol(items):
        return '<ol class="last-steps">' + ''.join(f'<li>{x}</li>' for x in items) + '</ol>'
    toc_items = [('ozet', L('Kısa özet', 'Summary')), ('tani', L('Tanı ve bulgular', 'Recognition')), ('ilk', L('İlk müdahale', 'First response')),
                 ('havayolu', L('Havayolu', 'Airway')), ('nobet', L('Nöbet', 'Seizures')), ('kardiyak', L('Aritmi ve arrest', 'Arrhythmia and arrest')),
                 ('lipid', L('Lipid emülsiyonu', 'Lipid emulsion')), ('kpb', L('KPB / ECMO', 'CPB / ECMO')), ('izlem', L('İzlem ve bildirim', 'Monitoring and reporting')),
                 ('farklar', L('Kılavuz farkları', 'Differences')), ('kaynaklar', L('Kaynaklar', 'References'))]
    toc = ''.join(f'<a class="sss-chip" href="#{i}"><span>{E(t_)}</span></a>' for i, t_ in toc_items)

    tbl_rows = [
        (L('Bolus', 'Bolus'),
         L('&gt;70 kg: ~100 mL, 2–3 dk<br>&lt;70 kg: ~1,5 mL/kg, 2–3 dk', '&gt;70 kg: ~100 mL over 2–3 min<br>&lt;70 kg: ~1.5 mL/kg over 2–3 min'),
         L('1,5 mL/kg, 2–3 dk (70 kg için ~100 mL)', '1.5 mL/kg over 2–3 min (~100 mL for 70 kg)'),
         L('1,5 mL/kg, 1 dk', '1.5 mL/kg over 1 min'),
         L('&lt;70 kg: 1,5 mL/kg<br>&gt;70 kg: 100 mL, 2–3 dk', '&lt;70 kg: 1.5 mL/kg<br>&gt;70 kg: 100 mL over 2–3 min')),
        (L('İnfüzyon', 'Infusion'),
         L('&gt;70 kg: ~250 mL, 15–20 dk<br>&lt;70 kg: ~0,25 mL/kg/dk (&lt;40 kg ise pompa kullanmayı düşünün)', '&gt;70 kg: ~250 mL over 15–20 min<br>&lt;70 kg: ~0.25 mL/kg/min (consider a pump if &lt;40 kg)'),
         L('15 mL/kg/sa (70 kg için ~17,5 mL/dk)', '15 mL/kg/h (~17.5 mL/min for 70 kg)'),
         L('0,25 mL/kg/dk', '0.25 mL/kg/min'),
         L('&lt;70 kg: 0,25 mL/kg/dk, 30 dk’ya kadar<br>&gt;70 kg: 200–250 mL, 15–20 dk', '&lt;70 kg: 0.25 mL/kg/min for up to 30 min<br>&gt;70 kg: 200–250 mL over 15–20 min')),
        (L('Stabilite sağlanmazsa', 'If not stable'),
         L('Bolusu tekrarlayın, infüzyonu iki katına çıkarın', 'Repeat the bolus, double the infusion'),
         L('Dolaşım dönmezse veya kötüleşirse 5. ve 10. dakikada bolusu tekrarlayın; 5 dk sonra gerekirse infüzyonu 30 mL/kg/sa’e çıkarın', 'Repeat the bolus at 5 and 10 min if circulation is not restored or deteriorates; after 5 min double the infusion to 30 mL/kg/h if needed'),
         L('5. dakikada ROSC yoksa infüzyon hızını iki katına çıkarın; 5 dk arayla en fazla 2 ek bolus', 'If no ROSC at 5 min, double the infusion rate; at most 2 additional boluses at 5-min intervals'),
         L('Belirtilmemiş', 'Not stated')),
        (L('Süre', 'Duration'),
         L('Hemodinamik stabiliteden sonra &gt;15 dk sürdürün', 'Continue for &gt;15 min after haemodynamic stability'),
         L('Belirtilmemiş', 'Not stated'), L('ROSC sağlanana kadar', 'Until ROSC'), L('Bkz. infüzyon satırı', 'See infusion row')),
        (L('Üst sınır', 'Upper limit'),
         L('12 mL/kg', '12 mL/kg'), L('Kümülatif 12 mL/kg (70 kg için 840 mL)', 'Cumulative 12 mL/kg (840 mL for 70 kg)'),
         L('Kümülatif 12 mL/kg (yağ yüklenmesini önlemek için)', 'Cumulative 12 mL/kg (to avoid fat overload)'), L('Belirtilmemiş', 'Not stated')),
    ]
    th = ''.join(f'<th scope="col">{h}</th>' for h in (L('%20 lipid', '20% lipid'), 'ASRA 2020' + c('asra2020'), L('Association of Anaesthetists 2023', 'Association of Anaesthetists 2023') + c('aoa2023'), 'ERC 2025' + c('erc2025'), 'AHA 2025' + c('aha2025')))
    lbl = ('ASRA 2020', 'Association of Anaesthetists 2023', 'ERC 2025', 'AHA 2025')  # telefonda tablo kartlara dönüşür (td::before)
    tb = ''.join('<tr><th scope="row">' + r[0] + '</th>' + ''.join(f'<td data-label="{lbl[i]}">{x}</td>' for i, x in enumerate(r[1:])) + '</tr>' for r in tbl_rows)
    table = f'<div class="cmp-wrap" role="region" aria-label="{L("Lipid emülsiyonu dozlarının kılavuzlara göre karşılaştırması", "Lipid emulsion doses compared by guideline")}" tabindex="0"><table class="cmp"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>'

    refs = ''.join(
        f'<li id="k{i + 1}"><span class="n">{i + 1}</span><span>{E(_lt(cit))}<br>'
        f'<a class="verify" href="{url}" target="_blank" rel="noopener noreferrer">{"DOI: " + url.split("doi.org/")[1] if "doi.org/" in url else L("Resmi sayfa", "Official page")}</a>'
        f'{f" · <a class=\"verify\" href=\"https://pubmed.ncbi.nlm.nih.gov/{pm}/\" target=\"_blank\" rel=\"noopener noreferrer\">PMID: {pm}</a>" if pm else ""}'
        + (f' · <a class="verify" href="https://asra.com/docs/default-source/guidelines-articles/local-anesthetic-systemic-toxicity-rgb.pdf" target="_blank" rel="noopener noreferrer">{L("ASRA kontrol listesi (PDF)", "ASRA checklist (PDF)")}</a>' if k == 'asra2020' else '')
        + '</span></li>'
        for i, (k, cit, url, pm) in enumerate(LAST_REF))

    body = f'''    <div class="callout danger" role="note"><strong>{L('Acil durum · klinik karar yerine geçmez', 'Emergency · does not replace clinical judgement')}</strong>{L('Bu sayfa eğitim ve hızlı başvuru amaçlıdır; kurumunuzun LAST protokolünün, resmi kontrol listelerinin ve hekimin klinik değerlendirmesinin yerine geçmez. Lipid emülsiyonunun LAST tedavisinde kullanımı endikasyon dışıdır (off-label).', 'This page is for education and quick reference; it does not replace your institution’s LAST protocol, the official checklists or the clinician’s judgement. The use of lipid emulsion for LAST is off-label.')}{c('asra2017', 'macfarlane2021')} <a href="../../rejyonel/last-protokolu/">{L('Yazdırılabilir hızlı kontrol listesi', 'Printable quick checklist')}</a></div>
    <nav class="sss-toc last-toc" aria-label="{L('Bu sayfada', 'On this page')}">{toc}</nav>
    <div class="card prose last">
      <h2 id="ozet">{L('Kısa özet', 'Summary')}</h2>
      {ol([
        L('Lokal anestezik enjeksiyonunu/infüzyonunu durdurun, yardım çağırın, lipid (LAST) kitini ve arrest arabasını isteyin.', 'Stop the local anaesthetic injection/infusion, call for help, ask for the lipid (LAST) kit and the arrest trolley.') + c('asra2020', 'aoa2023'),
        L('Havayolunu güvenceye alın, %100 oksijen verin; hipoksi ve hiperkarbiden kaçının.', 'Secure the airway and give 100% oxygen; avoid hypoxia and hypercarbia.') + c('aoa2023', 'macfarlane2021'),
        L('Nöbette benzodiazepin tercih edin.', 'Prefer benzodiazepines for seizures.') + c('asra2020', 'aoa2023', 'erc2025'),
        L('%20 lipid emülsiyonunu erken başlatın: 1,5 mL/kg bolus, ardından infüzyon; kümülatif üst sınır 12 mL/kg. Propofol lipidin yerine geçmez.', 'Start 20% lipid emulsion early: 1.5 mL/kg bolus, then an infusion; cumulative upper limit 12 mL/kg. Propofol is not a substitute.') + c('asra2020', 'aoa2023', 'erc2025'),
        L('Arrestte KPR; adrenalin (epinefrin) ≤1 µg/kg gibi düşük dozlarda; vazopressin, beta bloker, kalsiyum kanal blokeri ve lokal anesteziklerden kaçının.', 'In cardiac arrest, start CPR; give adrenaline (epinephrine) in small doses such as ≤1 µg/kg; avoid vasopressin, beta blockers, calcium channel blockers and local anaesthetics.') + c('asra2020', 'aoa2023', 'erc2025'),
        L('Erken dönemde kardiyopulmoner bypass/ECMO ekibini düşünün; resüsitasyon 1 saatten uzun sürebilir.', 'Consider the cardiopulmonary bypass/ECMO team early; resuscitation may take more than an hour.') + c('asra2020', 'aoa2023', 'erc2025'),
        L('Stabilizasyondan sonra izleyin: nöbet sonrası en az 2 saat, kardiyovasküler instabilite sonrası 4–6 saat (bazı kaynaklarda en az 6 saat). Olayı bildirin.', 'Monitor after stabilisation: at least 2 hours after a seizure, 4–6 hours after cardiovascular instability (at least 6 hours in some sources). Report the event.') + c('asra2020', 'macfarlane2021', 'aoa2023'),
      ])}

      <h2 id="tani">{L('Tanı ve klinik bulgular', 'Recognition and clinical features')}</h2>
      {ul([
        L('Erken belirtiler: perioral uyuşma, metalik tat, baş dönmesi, kulak çınlaması ve bulanık görme; bunları belirgin hipotansiyon, ritim bozuklukları ve jeneralize nöbetler izleyebilir.', 'Early symptoms: perioral numbness, metallic taste, dizziness, tinnitus and blurred vision, which may be followed by marked hypotension, dysrhythmias and generalised seizures.') + c('erc2025'),
        L('Santral sinir sistemi (SSS): ajitasyon, konfüzyon, bilinç bulanıklığı, nöbet. Kardiyovasküler: hipertansiyon, hipotansiyon, bradikardi, ileti gecikmeleri, ventriküler aritmiler, asistoli ve kardiyak kollaps. SSS ve kardiyovasküler toksisite tek başına ya da birlikte görülebilir.', 'Central nervous system (CNS): agitation, confusion, obtundation, seizures. Cardiovascular: hypertension, hypotension, bradycardia, conduction delays, ventricular arrhythmias, asystole and cardiac collapse. CNS and cardiovascular toxicity can occur alone or together.') + c('aha2025'),
        L('Ağır toksisite: mental durumda ani değişiklik, ileri ajitasyon veya bilinç kaybı (konvülziyonlu ya da konvülziyonsuz); bradikardi, ileti bloğu, asistoli veya ventriküler aritmi ile kardiyovasküler kollaps. Toksisite enjeksiyondan bir süre sonra ortaya çıkabilir.', 'Severe toxicity: sudden change in mental status, severe agitation or loss of consciousness (with or without convulsions); cardiovascular collapse with bradycardia, conduction block, asystole or ventricular arrhythmias. Toxicity may appear some time after the injection.') + c('aoa2023'),
        L('Kardiyovasküler kollaps genellikle 1–5 dakika içinde gelişir; 30 saniye ile 60 dakika arasında başlangıç bildirilmiştir. Acil tanı çoğunlukla diğer nedenlerin dışlanmasına dayanır.', 'Cardiovascular collapse usually develops within 1–5 minutes; onset from 30 seconds to 60 minutes has been reported. The emergency diagnosis is often based on excluding other causes.') + c('erc2025'),
        L('Güncel olgu bildirimleri gecikmiş başlangıca doğru bir eğilim gösterir (ultrason rehberliği, infiltrasyon teknikleri ve sürekli infüzyonlar); küçük vücut yapısı ve sarkopeni riski artırır; olayların giderek artan bir kısmı hastane dışında ve anestezist olmayan uygulayıcılarla ilişkilidir.', 'Recent case reports show a trend towards delayed presentation (ultrasound guidance, infiltration techniques and continuous infusions); small patient size and sarcopenia increase the risk; a growing share of events occur outside the hospital and involve non-anaesthetists.') + c('asra2017'),
        L('Sıklık: kayıt verilerinde 1000 periferik sinir bloğunda 0,27 (251.325 blok); olgu bildirimlerinde ve kayıtlarda en sık başvuru bulgusu nöbettir (sırasıyla %53 ve %61). ANZ kayıt verilerinde (25.336 periferik blok) 1000 blokta 0,87 bulunmuş ve ultrason kullanımı daha düşük LAST sıklığıyla ilişkili saptanmıştır.', 'Frequency: 0.27 per 1000 peripheral nerve blocks in registry data (251,325 blocks); seizure is the most common presenting feature in case reports and registries (53% and 61%, respectively). In Australian and New Zealand registry data (25,336 peripheral blocks) the incidence was 0.87 per 1000 blocks, and ultrasound use was associated with a lower incidence of LAST.') + c('gitman2018', 'barrington2013'),
        L('Eşit mg/kg dozda bupivakain, lidokain ve ropivakaine göre daha güçlü bir kardiyotoksindir; ancak eşdeğer potent dozlarda tüm lokal anestezikler toksisiteye yol açabilir. Hayvan modellerinde hipoksi ve asidemi bupivakain toksisitesini artırır.', 'At equal doses (mg/kg) bupivacaine is a more potent cardiotoxin than lidocaine and ropivacaine, but at equipotent doses all local anaesthetics can cause toxicity. In animal models hypoxia and acidaemia increase bupivacaine toxicity.') + c('aha2025'),
      ])}

      <h2 id="ilk">{L('İlk müdahale', 'First response')}</h2>
      {ol([
        L('Lokal anestezik enjeksiyonunu ve tüm infüzyonları (pompalar dahil) durdurun.', 'Stop the local anaesthetic injection and all infusions (including pumps).') + c('aoa2023', 'erc2025'),
        L('Yardım çağırın ve ekibi bilgilendirin; LAST/lipid kurtarma kitini ve kardiyak arrest arabasını isteyin.', 'Call for help and inform the team; ask for the LAST/lipid rescue kit and the cardiac arrest trolley.') + c('asra2020', 'aoa2023'),
        L('Kardiyopulmoner bypass ekibini (veya ECMO olanağı olan merkezi) erkenden düşünün.', 'Consider the cardiopulmonary bypass team (or a centre with ECMO capability) early.') + c('asra2020'),
        L('%100 oksijen verin, gerekirse havayolunu güvenceye alın; damar yolunu doğrulayın veya açın.', 'Give 100% oxygen and secure the airway if needed; confirm or establish intravenous access.') + c('aoa2023'),
        L('%20 lipid emülsiyonunu erken dönemde vermeyi düşünün; kardiyak arrest gelişmemiş olsa da hipotansiyon ve aritmiler konvansiyonel olarak tedavi edilir ve lipid düşünülür.', 'Consider giving 20% lipid emulsion early; even without cardiac arrest, hypotension and arrhythmias are treated conventionally and lipid is considered.') + c('asra2020', 'aoa2023'),
      ])}
      <p class="muted small">{L('LAST resüsitasyonu standart ileri yaşam desteğinden farklıdır.', 'LAST resuscitation is different from standard advanced life support.')}{c('asra2020')} {L('Yüksek doz lokal anestezik kullanılan alanlarda (ameliyathane, doğumhane, acil servis) en az 4 adet 250 mL’lik %20 lipid emülsiyonu bulundurulmalıdır.', 'Where large doses of local anaesthetics are used (operating theatres, labour wards, emergency departments), at least 4 × 250 mL bags of 20% lipid emulsion should be available.')}{c('erc2025')}</p>

      <h2 id="havayolu">{L('Havayolu ve ventilasyon', 'Airway and ventilation')}</h2>
      {ul([
        L('Yeterli havayolunu sağlayın; %100 oksijen verin ve gerekirse havayolunu güvenceye alın.', 'Ensure an adequate airway; give 100% oxygen and secure the airway if needed.') + c('asra2020', 'aoa2023'),
        L('Hiperkarbiden kaçının: hiperkarbi serebral kan akımını ve beyne ulaşan lokal anestezik miktarını artırır. Narratif derlemeye göre kalp debisini azaltabileceği için hiperventilasyondan da kaçınılmalıdır.', 'Avoid hypercarbia: it increases cerebral blood flow and the amount of local anaesthetic delivered to the brain. According to a narrative review, hyperventilation should also be avoided because it can reduce cardiac output.') + c('aoa2023', 'macfarlane2021'),
        L('ERC 2025 ise metabolik asidoz varsa plazma pH’ını yükseltmek için hastanın hiperventile edilmesini önerir (bkz. Kılavuz farkları).', 'ERC 2025, by contrast, recommends hyperventilating the patient to increase plasma pH if metabolic acidosis is present (see Differences).') + c('erc2025'),
        L('Nöbet sırasında ve sedatif ilaç verirken (özellikle propofol) havayolu ve ventilasyonun sürdürülmesine dikkat edilmelidir; nöbetler hipoksi ve asidemiyi ağırlaştırarak kardiyotoksisite riskini artırabilir.', 'Attention should be paid to maintaining the airway and ventilation during seizures and while giving sedative drugs (especially propofol); seizures can worsen hypoxia and acidaemia and increase the risk of cardiotoxicity.') + c('erc2025', 'aha2025'),
      ])}

      <h2 id="nobet">{L('Nöbet kontrolü', 'Seizure control')}</h2>
      {ul([
        L('Benzodiazepinler tercih edilir; küçük, artan dozlarda verilir.', 'Benzodiazepines are preferred, given in small incremental doses.') + c('asra2020', 'aoa2023'),
        L('ERC 2025 örnek dozlar: lorazepam 0,1 mg/kg IV veya midazolam 0,05–0,1 mg/kg IV; gerekirse propofol veya tiyopental kademeli dozlarda (indüksiyon dozuna kadar).', 'ERC 2025 example doses: lorazepam 0.1 mg/kg IV or midazolam 0.05–0.1 mg/kg IV; if needed, propofol or thiopental in stepwise doses (up to induction doses).') + c('erc2025'),
        L('Propofol: ASRA yalnızca propofol varsa düşük doz (ör. 20 mg’lık artışlarla) önerir; Association of Anaesthetists negatif inotropi nedeniyle tiyopental ve propofolün dikkatle kullanılabileceğini belirtir.', 'Propofol: ASRA advises a low dose (e.g. 20 mg increments) only if propofol is the only drug available; the Association of Anaesthetists states that thiopental and propofol can be used with caution because of negative inotropy.') + c('asra2020', 'aoa2023'),
        L('Nöbetler sürerse nöromüsküler blokaj düşünülebilir (sürekli kas kasılması hipoksi ve asidozu ağırlaştırır).', 'If seizures persist, neuromuscular blockade can be considered (ongoing muscle contraction worsens hypoxia and acidosis).') + c('aoa2023', 'macfarlane2021'),
        L('Propofol lipid emülsiyonunun yerine geçmez: %10 lipid içinde 10 mg/mL propofol içerdiğinden, lipid dozuna ulaşmak genel anestezi indüksiyon dozunun 10–20 katını gerektirir ve ciddi SSS ve kardiyovasküler yan etkilere yol açar.', 'Propofol is not a substitute for lipid emulsion: it contains 10 mg/mL propofol in 10% lipid, so matching the lipid dose would require 10–20 times the induction dose for general anaesthesia and cause serious CNS and cardiovascular adverse effects.') + c('aoa2023', 'aha2025'),
      ])}

      <h2 id="kardiyak">{L('Aritmi, hipotansiyon ve kardiyak arrest', 'Arrhythmia, hypotension and cardiac arrest')}</h2>
      {ul([
        L('Kardiyak arrest gelişirse standart protokollere göre KPR başlatın ve lipid emülsiyonu verin.', 'If cardiac arrest occurs, start CPR according to standard protocols and give lipid emulsion.') + c('aoa2023'),
        L('Adrenalin (epinefrin): normalden küçük dozlar tercih edilir. ASRA &lt;1 µg/kg ile başlamayı, Association of Anaesthetists ve ERC 2025 1 mg yerine ≤1 µg/kg kullanmayı önerir. Gerekçe: standart 1 mg doz aritmojeniktir, gaz değişimini bozar, ardyükü ve laktatı artırır ve lipid tedavisini olumsuz etkileyebilir (hayvan çalışmaları).', 'Adrenaline (epinephrine): smaller-than-normal doses are preferred. ASRA advises starting with &lt;1 µg/kg; the Association of Anaesthetists and ERC 2025 recommend ≤1 µg/kg instead of 1 mg. Rationale: the standard 1 mg dose is arrhythmogenic, impairs gas exchange, increases afterload and lactate and can interfere with lipid therapy (animal studies).') + c('asra2020', 'aoa2023', 'erc2025', 'macfarlane2021'),
        L('Kaçının: vazopressin, beta blokerler, kalsiyum kanal blokerleri ve lokal anestezikler. Vazopressinin yoğun sistemik vazokonstriksiyonu kalp debisini ve doku perfüzyonunu azaltır; LAST hayvan modellerinde olumsuz sonuçlar bildirilmiştir.', 'Avoid: vasopressin, beta blockers, calcium channel blockers and local anaesthetics. The intense systemic vasoconstriction of vasopressin reduces cardiac output and tissue perfusion; adverse outcomes have been reported in animal models of LAST.') + c('asra2020', 'aoa2023', 'macfarlane2021'),
        L('Arrest yoksa hipotansiyon, bradikardi ve aritmiler konvansiyonel yöntemlerle tedavi edilir ve lipid emülsiyonu düşünülür.', 'Without arrest, hypotension, bradycardia and arrhythmias are treated conventionally and lipid emulsion is considered.') + c('aoa2023', 'macfarlane2021'),
        L('Amiodaron: incelenen güncel kaynaklarda (ASRA 2020 kontrol listesi, Association of Anaesthetists 2023, ERC 2025) LAST’a özgü amiodaron önerisi veya dozu yer almadığı için bu sayfada verilmemiştir; ventriküler aritmilerde kurum protokolünüzü izleyin.', 'Amiodarone: the current sources reviewed (ASRA 2020 checklist, Association of Anaesthetists 2023, ERC 2025) contain no LAST-specific amiodarone recommendation or dose, so none is given here; follow your institutional protocol for ventricular arrhythmias.'),
        L('Sodyum bikarbonat: lokal anestezik kaynaklı sodyum kanalı blokajını ve asidemiyi düzeltebilir; insanlarda kanıt olgu sunumlarıyla sınırlıdır (AHA 2025 tablosunda erişkin başlangıç dozu 50–150 mEq).', 'Sodium bicarbonate: may overcome local anaesthetic sodium channel blockade and correct acidaemia; human evidence is limited to case reports (initial adult dose 50–150 mEq in the AHA 2025 table).') + c('aha2025'),
        L('Uzamış resüsitasyon gerekebilir: iyileşme 1 saatten uzun sürebilir; ERC 2025 uzamış resüsitasyonu (&gt;1 saat) ve ECPR’yi düşünmeyi önerir.', 'Prolonged resuscitation may be needed: recovery can take more than an hour; ERC 2025 advises considering prolonged resuscitation (&gt;1 h) and ECPR.') + c('aoa2023', 'erc2025'),
      ])}

      <h2 id="lipid">{L('%20 lipid emülsiyonu', '20% lipid emulsion')}</h2>
      <p>{L('Kılavuzlar arasında bolus süresi, infüzyonun ifade biçimi ve tekrar dozlar farklıdır; kümülatif üst sınır hepsinde 12 mL/kg’dır (AHA tablosunda üst sınır yer almaz).', 'The guidelines differ in bolus duration, how the infusion is expressed and repeat doses; the cumulative upper limit is 12 mL/kg in all of them (the AHA table gives no upper limit).')}</p>
      {table}
      {ul([
        L('15 mL/kg/sa ile 0,25 mL/kg/dk aynı hızdır (15 ÷ 60 = 0,25).', '15 mL/kg/h and 0.25 mL/kg/min are the same rate (15 ÷ 60 = 0.25).'),
        L('Ağırlık esası: ASRA kontrol listesinde belirtilmez; Macfarlane ve ark. derlemesinde dozlar ideal vücut ağırlığına göre verilmiştir. Aynı derlemede stabilite sağlanmazsa ek bolus ve infüzyonun artırılması (ör. 0,5 mL/kg/dk), başlangıç tedavisinde 10–12 mL/kg üst sınırına dikkat edilmesi önerilir.', 'Weight basis: not specified in the ASRA checklist; the review by Macfarlane et al. gives doses by ideal body weight. The same review suggests a further bolus and an increased infusion rate (e.g. 0.5 mL/kg/min) if stability is not regained, observing the 10–12 mL/kg upper limit during initial treatment.') + c('asra2020', 'macfarlane2021'),
        L('Kanıt düzeyi: ERC 2025’e göre lipid tedavisi çok düşük kesinlikte kanıta dayanır, ancak belgelenmiş zararı yoktur; AHA 2025 kanıta dayalı doz önerisi bulunmadığını ve çalışmaların çoğunun %20 lipid kullandığını belirtir.', 'Level of evidence: according to ERC 2025, lipid therapy is based on very low-certainty evidence but without documented harm; AHA 2025 notes that evidence-based dosing recommendations are lacking and most studies use 20% lipid.') + c('erc2025', 'aha2025'),
        L('Etki mekanizmaları: hızlı dağılım (partitioning), doğrudan inotropik etki ve postkondisyonlama.', 'Mechanisms: rapid partitioning, direct inotropy and post-conditioning.') + c('asra2017'),
      ])}

      <h2 id="kpb">{L('Kardiyopulmoner bypass ve ECMO', 'Cardiopulmonary bypass and ECMO')}</h2>
      {ul([
        L('ASRA kontrol listesi en baştan kardiyopulmoner bypass ekibinin düşünülmesini önerir; Association of Anaesthetists olanak varsa kardiyopulmoner bypass düşünülmesini belirtir.', 'The ASRA checklist advises considering the cardiopulmonary bypass team from the start; the Association of Anaesthetists advises considering cardiopulmonary bypass if available.') + c('asra2020', 'aoa2023'),
        L('Tedaviye dirençli hastada kardiyopulmoner bypass veya ECMO düşünülmelidir; ERC 2025 ECPR’yi düşünmeyi önerir.', 'Cardiopulmonary bypass or ECMO should be considered in patients refractory to treatment; ERC 2025 advises considering ECPR.') + c('macfarlane2021', 'erc2025'),
        L('Dirençli kardiyojenik şokta KPB veya VA-ECMO ile başarılı tedaviyi bildiren olgu sunumları vardır; yaygın erişilememesi kullanımı sınırlar.', 'Case reports describe successful use of CPB or VA-ECMO in refractory cardiogenic shock; limited availability restricts its use.') + c('aha2025'),
      ])}

      <h2 id="izlem">{L('Stabilizasyon sonrası izlem ve bildirim', 'Monitoring after stabilisation and reporting')}</h2>
      {ul([
        L('ASRA: nöbet sonrası 2 saat, kardiyovasküler instabilite sonrası 4–6 saat, kardiyak arrest sonrası duruma uygun süre izleyin.', 'ASRA: observe for 2 hours after a seizure, 4–6 hours after cardiovascular instability and as appropriate after cardiac arrest.') + c('asra2020'),
        L('Macfarlane ve ark.: kardiyovasküler etkilenme varsa lokal anestezik doku depolarından yeniden dağılabileceği için en az 6 saat, yalnızca nörolojik belirtilerde 2 saat. Tanı net, olay kısa ve kardiyovasküler etkilenme yoksa lipid tedavisinden sonra ek 30–40 dakika gözlemle planlı cerrahiye devam etmek kabul edilebilir.', 'Macfarlane et al.: at least 6 hours if there was cardiovascular compromise, because local anaesthetic can redistribute from tissue depots, and 2 hours for neurological symptoms only. If the diagnosis is clear, the event was brief and without cardiovascular compromise, proceeding with planned surgery after lipid treatment and a further 30–40 minutes of observation may be acceptable.') + c('macfarlane2021'),
        L('Association of Anaesthetists: hastayı uygun klinik alana güvenle nakledin; düzenli klinik değerlendirme ve günlük amilaz veya lipaz ile pankreatiti dışlayın.', 'Association of Anaesthetists: arrange safe transfer to an appropriate clinical area; exclude pancreatitis with regular clinical review and daily amylase or lipase.') + c('aoa2023'),
        L('Bildirim: olayı yerel ve ulusal kritik olay bildirim sistemlerine bildirin; derlemede olguların lipid kullanılsın ya da kullanılmasın ulusal kayıtlara ve www.lipidrescue.org’a bildirilmesi önerilir.', 'Reporting: report the event through local and national critical incident systems; the review recommends reporting cases to national registries and to www.lipidrescue.org whether or not lipid was used.') + c('aoa2023', 'macfarlane2021'),
      ])}

      <h2 id="onleme">{L('Önleme', 'Prevention')}</h2>
      {ul([
        L('LAST’ın ciddiyeti ve riski; kullanılan lokal anesteziğe ve doza, enjeksiyon yerine, blok tekniğine ve hasta faktörlerine bağlıdır. Yaşın uç noktalarındaki hastalar, kardiyak, hepatik ve bazı metabolik hastalıkları olanlar ve gebeler risk grubundadır.', 'The severity and risk of LAST depend on the local anaesthetic and dose, injection site, block technique and patient factors. Patients at the extremes of age, those with cardiac, hepatic and specific metabolic diseases, and pregnant women are at-risk groups.') + c('macfarlane2021'),
        L('Ultrason rehberliği daha düşük LAST sıklığıyla ilişkilidir.', 'Ultrasound guidance is associated with a lower incidence of LAST.') + c('barrington2013', 'macfarlane2021'),
        L('Lokal anestezik dozunu hesaplamak için:', 'To calculate a local anaesthetic dose:') + f' <a href="../../rejyonel/lokal-anestezik-doz/">{L("Lokal anestezik doz hesaplayıcı", "Local anaesthetic dose calculator")}</a>.',
      ])}

      <h2 id="farklar">{L('Kılavuzlar arasındaki farklar', 'Differences between guidelines')}</h2>
      {ul([
        L('<b>Lipid bolus süresi:</b> ASRA ve Association of Anaesthetists 2–3 dakika, ERC 2025 1 dakika. Association of Anaesthetists’in 2023 güncellemesinde başlangıç bolusunun daha yavaş verilmesi değişiklikler arasındadır.', '<b>Lipid bolus duration:</b> 2–3 minutes in ASRA and the Association of Anaesthetists, 1 minute in ERC 2025. A slower initial bolus is among the changes in the Association of Anaesthetists’ 2023 update.') + c('asra2020', 'aoa2023', 'erc2025'),
        L('<b>İnfüzyon ve tekrar dozlar:</b> ASRA &gt;70 kg için sabit hacim (~250 mL/15–20 dk) önerir; Association of Anaesthetists mL/kg/sa, ERC mL/kg/dk kullanır. Tekrar bolus zamanlaması (5. ve 10. dk) Association of Anaesthetists ve ERC’de tanımlıdır.', '<b>Infusion and repeat doses:</b> ASRA gives a fixed volume for &gt;70 kg (~250 mL over 15–20 min); the Association of Anaesthetists uses mL/kg/h and ERC mL/kg/min. Repeat bolus timing (at 5 and 10 min) is defined by the Association of Anaesthetists and ERC.') + c('asra2020', 'aoa2023', 'erc2025'),
        L('<b>Ventilasyon:</b> ERC 2025 metabolik asidozda hiperventilasyon önerirken, Macfarlane ve ark. derlemesi kalp debisini azaltabileceği için hiperventilasyondan kaçınılmasını önerir; her iki kaynak da hipoksi/hiperkarbiden kaçınmayı vurgular.', '<b>Ventilation:</b> ERC 2025 recommends hyperventilation in metabolic acidosis, whereas the review by Macfarlane et al. advises avoiding hyperventilation because it can reduce cardiac output; both stress avoiding hypoxia/hypercarbia.') + c('erc2025', 'macfarlane2021'),
        L('<b>Propofol:</b> ASRA yalnızca başka seçenek yoksa düşük doz; Association of Anaesthetists dikkatle; ERC 2025 benzodiazepin sonrası kademeli doz (indüksiyon dozuna kadar).', '<b>Propofol:</b> ASRA low dose only if nothing else is available; the Association of Anaesthetists with caution; ERC 2025 stepwise doses after benzodiazepines (up to induction doses).') + c('asra2020', 'aoa2023', 'erc2025'),
        L('<b>İzlem:</b> ASRA kardiyovasküler instabilite sonrası 4–6 saat, Macfarlane ve ark. en az 6 saat; pankreatit taraması yalnızca Association of Anaesthetists’te yer alır.', '<b>Monitoring:</b> ASRA 4–6 hours after cardiovascular instability, Macfarlane et al. at least 6 hours; pancreatitis screening appears only in the Association of Anaesthetists’ guidance.') + c('asra2020', 'macfarlane2021', 'aoa2023'),
        L('<b>AAGBI 2010:</b> Association of Anaesthetists 2010 tarihli laminasyon rehberini geri çekmiş ve yerine Quick Reference Handbook 3-10’u önermektedir; başlıca değişiklikler daha düşük adrenalin dozu, vazopressinden kaçınma ve daha yavaş lipid bolusudur.', '<b>AAGBI 2010:</b> the Association of Anaesthetists has withdrawn its 2010 laminate guideline and recommends Quick Reference Handbook 3-10 instead; the main changes are a lower adrenaline dose, avoidance of vasopressin and a slower lipid bolus.') + c('aoa2023'),
        L('<b>ESAIC/ESRA:</b> Bu sayfa hazırlanırken ESAIC veya ESRA’nın LAST’a özgü ayrı bir kılavuzu bulunamamıştır; Avrupa yaklaşımı için ERC 2025 Özel Durumlar bölümü kullanılmıştır.', '<b>ESAIC/ESRA:</b> no separate LAST-specific ESAIC or ESRA guideline was found when this page was prepared; the ERC 2025 Special Circumstances chapter was used for the European approach.'),
      ])}

      <h2 id="kaynaklar">{L('Kaynaklar', 'References')}</h2>
      <ol class="ref-list">{refs}</ol>
      <p class="muted small">{L('Son güncelleme', 'Last updated')}: {LAST_TARIH[1 if LANG == 'en' else 0]}. {L('Kontrol listeleri ve yönergeler güncellendikçe bu sayfa yenilenir; kullanmadan önce kaynağın güncel sürümünü kontrol edin.', 'This page is revised as checklists and guidelines are updated; check the current version of each source before use.')}</p>
      <p class="last-links"><a class="btn btn-ghost" href="../../rejyonel/last-protokolu/">{L('Hızlı LAST kontrol listesi', 'Quick LAST checklist')}{icon("arrow-right")}</a> <a class="btn btn-ghost" href="../">{L('Tüm kılavuzlar', 'All guidelines')}{icon("arrow-right")}</a></p>
    </div>'''
    return head(f'{title} — Anestezim', lead, root, 'kilavuzlar/last-protokolu/') + nav(root, 'kilavuzlar') + f'''
<main id="icerik">
<header class="page-hero anes">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="../../">{L('Ana sayfa', 'Home')}</a>{icon("chevron-right")}<a href="../">{L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms')}</a>{icon("chevron-right")}<span aria-current="page">{E(title)}</span></nav>
    <span class="eyebrow">{L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms')}</span>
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
''' + footer(root)


# ---------------------------------------------------------------- Kılavuzlar ve Algoritmalar › Malign Hipertermi
# Malign hipertermi (MH) kriz algoritması (Enes, 2026-12-20). Her doz ve öneri aşağıdaki MH_REF kaynaklarının
# birincil metninden doğrulanmıştır: EMHG 2024 kriz kılavuzu (emhg.org v2024 metni; BJA 2025 yayını), MHAUS kriz ve
# kriz sonrası sayfaları, JSA 2025 (PMC tam metin), EMHG 2020 dantrolen bulunabilirliği ve EMHG 2021 perioperatif
# kılavuz (özet), BJA Education 2021, Burkman 2007, Larach 2010. Association of Anaesthetists 2020 kılavuzunun tam
# metni okunamadığı için yalnızca özetindeki bilgiler kullanıldı. Doğrulanamayan öneri eklenmedi.
MH_TARIH = ('20 Aralık 2026', '20 December 2026')
MH_REF = [  # (anahtar, künye 'TR|EN' ya da tek dil, DOI/URL, PMID, ek bağlantı (etiket TR, etiket EN, URL) ya da None)
    ('emhg2024', 'Glahn KPE, Girard T, Hellblom A, Hopkins PM, Johannsen S, Rüffert H, Snoeck MM, Urwyler A; European Malignant Hyperthermia Group. Recognition and management of a malignant hyperthermia crisis: updated 2024 guideline from the European Malignant Hyperthermia Group. Br J Anaesth. 2025;134(1):221–223.',
     'https://doi.org/10.1016/j.bja.2024.09.022', '39482150',
     ('EMHG kriz kılavuzu v2024 (web)', 'EMHG crisis guideline v2024 (web)', 'https://www.emhg.org/recommendations-1/2024/11/4/recognising-and-managing-a-malignant-hyperthermia-crisis-v2024')),
    ('mhaus', 'Malignant Hyperthermia Association of the United States (MHAUS). Managing an MH crisis (sağlık profesyonelleri için acil tedavi sayfası). Erişim: 20 Aralık 2026.|Malignant Hyperthermia Association of the United States (MHAUS). Managing an MH crisis (emergency therapy page for healthcare professionals). Accessed 20 December 2026.',
     'https://www.mhaus.org/healthcare-professionals/managing-a-crisis/', None, None),
    ('mhaus2', 'MHAUS. Post-acute phase; Dantrolene administration after an MH event (MHAUS önerisi). Erişim: 20 Aralık 2026.|MHAUS. Post-acute phase; Dantrolene administration after an MH event (MHAUS recommendation). Accessed 20 December 2026.',
     'https://www.mhaus.org/healthcare-professionals/after-a-crisis/post-acute-phase/', None,
     ('Kriz sonrası dantrolen önerisi', 'Dantrolene after an MH event', 'https://www.mhaus.org/healthcare-professionals/mhaus-recommendations/dantrolene-administration-after-an-mh-event/')),
    ('jsa2025', 'Tsutsumi YM, Nagasaka H, Mukaida K, Ichihara Y, Yasuda T, Miyoshi H; Safety Committee of the Japanese Society of Anesthesiologists. JSA guideline for management of malignant hyperthermia in 2025. J Anesth. 2026;40(1):4–12.',
     'https://doi.org/10.1007/s00540-025-03647-y', '41504952', None),
    ('emhg2020', 'Glahn KPE, Bendixen D, Girard T, Hopkins PM, Johannsen S, Rüffert H, Snoeck MM, Urwyler A; European Malignant Hyperthermia Group. Availability of dantrolene for the management of malignant hyperthermia crises: European Malignant Hyperthermia Group guidelines. Br J Anaesth. 2020;125(2):133–140.',
     'https://doi.org/10.1016/j.bja.2020.04.089', '32591088', None),
    ('emhg2021', 'Rüffert H, Bastian B, Bendixen D, Girard T, Heiderich S, Hellblom A, Hopkins PM, Johannsen S, Snoeck MM, Urwyler A, Glahn KPE; European Malignant Hyperthermia Group. Consensus guidelines on perioperative management of malignant hyperthermia suspected or susceptible patients from the European Malignant Hyperthermia Group. Br J Anaesth. 2021;126(1):120–130.',
     'https://doi.org/10.1016/j.bja.2020.09.029', '33131754', None),
    ('aoa2020', 'Hopkins PM, Girard T, Dalay S, Jenkins B, Thacker A, Patteril M, McGrady E. Malignant hyperthermia 2020: Guideline from the Association of Anaesthetists. Anaesthesia. 2021;76(5):655–664.',
     'https://doi.org/10.1111/anae.15317', '33399225', None),
    ('gupta2021', 'Gupta PK, Bilmen JG, Hopkins PM. Anaesthetic management of a known or suspected malignant hyperthermia susceptible patient. BJA Educ. 2021;21(6):218–224.',
     'https://doi.org/10.1016/j.bjae.2021.01.003', '34026275', None),
    ('burkman2007', 'Burkman JM, Posner KL, Domino KB. Analysis of the clinical variables associated with recrudescence after malignant hyperthermia reactions. Anesthesiology. 2007;106(5):901–906.',
     'https://doi.org/10.1097/01.anes.0000265148.86566.68', '17457120', None),
    ('larach2010', 'Larach MG, Gronert GA, Allen GC, Brandom BW, Lehman EB. Clinical presentation, treatment, and complications of malignant hyperthermia in North America from 1987 to 2006. Anesth Analg. 2010;110(2):498–507.',
     'https://doi.org/10.1213/ANE.0b013e3181c6b9b2', '20081135', None),
    ('larach1994', 'Larach MG, Localio AR, Allen GC, et al. A clinical grading scale to predict malignant hyperthermia susceptibility. Anesthesiology. 1994;80(4):771–779.',
     'https://doi.org/10.1097/00000542-199404000-00008', '8024130', None),
]
MH_N = {k: i + 1 for i, (k, *_) in enumerate(MH_REF)}

def _mc(*keys):
    """MH sayfası metin içi kaynak numarası."""
    return '<sup class="cite">' + ','.join(f'<a href="#k{n}">{n}</a>' for n in sorted(MH_N[k] for k in keys)) + '</sup>'

def mh_kilavuz_page():
    root = '../../'
    c = _mc
    title = L('Malign Hipertermi', 'Malignant Hyperthermia')
    lead = L('Malign hipertermi krizinde adım adım algoritma: tanı ve ayırıcı tanı, tetikleyicilerin kesilmesi, dantrolen dozları, soğutma, hiperkalemi, asidoz ve aritmi tedavisi, yoğun bakım izlemi, nüks, sevk ve MH’ye yatkın hastanın hazırlığı. EMHG 2024, MHAUS ve JSA 2025 karşılaştırmalı.',
             'Step-by-step algorithm for a malignant hyperthermia crisis: recognition and differential diagnosis, stopping triggers, dantrolene doses, cooling, treatment of hyperkalaemia, acidosis and arrhythmias, ICU monitoring, recrudescence, referral and preparing for an MH-susceptible patient. EMHG 2024, MHAUS and JSA 2025 compared.')
    def ul(items):
        return '<ul>' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'
    def table(label, heads, rows, wrap_label=None):
        th = ''.join(f'<th scope="col">{h}</th>' for h in heads)
        lbl = [re.sub(r'<[^>]+>', '', re.sub(r'<sup.*?</sup>', '', h)).strip() for h in heads[1:]]
        tb = ''.join('<tr><th scope="row">' + r[0] + '</th>' + ''.join(f'<td data-label="{E(lbl[i])}">{x}</td>' for i, x in enumerate(r[1:])) + '</tr>' for r in rows)
        return f'<div class="cmp-wrap" role="region" aria-label="{E(label)}" tabindex="0"><table class="cmp">{f"<thead><tr>{th}</tr></thead>"}<tbody>{tb}</tbody></table></div>'

    toc_items = [('algoritma', L('Algoritma', 'Algorithm')), ('tani', L('Tanı', 'Recognition')), ('ayirici', L('Ayırıcı tanı', 'Differential')),
                 ('dantrolen', L('Dantrolen', 'Dantrolene')), ('sogutma', L('Soğutma', 'Cooling')), ('komplikasyon', L('K⁺, asidoz, aritmi', 'K⁺, acidosis, arrhythmia')),
                 ('ybu', L('YBÜ ve nüks', 'ICU and recrudescence')), ('sevk', L('Sevk ve bildirim', 'Referral and reporting')),
                 ('hazirlik', L('Yatkın hasta', 'Susceptible patient')), ('farklar', L('Kılavuz farkları', 'Differences')), ('kaynaklar', L('Kaynaklar', 'References'))]
    toc = ''.join(f'<a class="sss-chip" href="#{i}"><span>{E(t_)}</span></a>' for i, t_ in toc_items)

    # Akış kutuları: (renk sınıfı, zaman etiketi, başlık, maddeler)
    flow = [
        ('f-red', L('0. dakika', 'Minute 0'), L('Şüphelen ve kriz ilan et', 'Suspect and declare a crisis'), [
            L('Açıklanamayan ETCO₂ artışı (dakika ventilasyonu artırılmasına rağmen), açıklanamayan taşikardi, masseter spazmı / jeneralize rijidite, hızlı ısı artışı.', 'Unexplained rise in ETCO₂ (despite increased minute ventilation), unexplained tachycardia, masseter spasm / generalised rigidity, rapid temperature rise.') + c('emhg2024', 'jsa2025'),
            L('Yardım çağırın, “MH acil durumu” ilan edin, dantrolen ve MH arabasını isteyin; cerrahı bilgilendirin, işlemi en kısa sürede bitirmesini/durdurmasını isteyin.', 'Call for help, declare an “MH emergency”, ask for dantrolene and the MH cart; inform the surgeon and ask them to finish or stop the procedure as soon as possible.') + c('mhaus', 'jsa2025'),
            L('Kesin tanıyı beklemeyin: yeterli dozda dantrolenle hemen başlayın.', 'Do not wait for a definitive diagnosis: start promptly with an adequate dose of dantrolene.') + c('jsa2025')]),
        ('f-red', L('Hemen', 'Immediately'), L('Tetikleyicileri kes, oksijenle yıka', 'Stop triggers, wash out with oxygen'), [
            L('Tüm volatil ajanları ve süksinilkolini kesin; gerekiyorsa anesteziye TİVA ve nondepolarizan kas gevşetici ile devam edin.', 'Stop all volatile agents and succinylcholine; if needed, continue anaesthesia with TIVA and a non-depolarising neuromuscular blocker.') + c('emhg2024', 'mhaus', 'jsa2025'),
            L('%100 O₂ ile yüksek akımda (≥10 L/dk) hiperventile edin (JSA: dakika ventilasyonunu en az iki katına çıkarın).', 'Hyperventilate with 100% O₂ at high flow (≥10 L/min) (JSA: at least double the minute ventilation).') + c('emhg2024', 'mhaus', 'jsa2025'),
            L('Vaporizatörü çıkarın; varsa inspiratuvar ve ekspiratuvar kollara aktif kömür filtresi takın (MHAUS: filtreleri saatte bir değiştirin). Devreyi değiştirmek zorunlu değildir ve zaman/ek personel gerektirir.', 'Remove the vaporiser; if available, place activated charcoal filters on the inspiratory and expiratory limbs (MHAUS: change them hourly). Changing the circuit is not mandatory and costs time and staff.') + c('emhg2024', 'mhaus', 'jsa2025')]),
        ('f-teal', L('İlk dakikalar', 'First minutes'), L('Dantrolen ver, 10 dakikada bir değerlendir', 'Give dantrolene, reassess every 10 minutes'), [
            L('Dantrolen 2–2,5 mg/kg IV (gerçek vücut ağırlığına göre; EMHG: doz başına en fazla 300 mg), geniş lümenli damar yolundan hızla.', 'Dantrolene 2–2.5 mg/kg IV (by actual body weight; EMHG: maximum 300 mg per dose), rapidly through a large-bore line.') + c('emhg2024', 'mhaus', 'emhg2020'),
            L('Hedefe ulaşılana kadar 10 dakikada bir tekrarlayın (EMHG hedefi: normal dakika ventilasyonunda PaCO₂ &lt;6 kPa ve düşen santral ısı).', 'Repeat every 10 minutes until the target is reached (EMHG target: PaCO₂ &lt;6 kPa at normal minute ventilation and falling core temperature).') + c('emhg2024'),
            L('Toplam 10 mg/kg aşılabilir; yüksek dozlara yanıt yoksa tanıyı yeniden gözden geçirin.', 'The total of 10 mg/kg may be exceeded; if large doses do not work, reconsider the diagnosis.') + c('emhg2024', 'mhaus')]),
        ('f-sky', L('Eşzamanlı', 'In parallel'), L('Soğut, izle, örnek al', 'Cool, monitor, sample'), [
            L('Soğutma: soğuk kristaloid (EMHG: 4–8 °C, 2–3 L IV) ve yüzeyel soğutma; santral ısı 38,5 °C’nin (EMHG) / 38 °C’nin (MHAUS, JSA) altına inince bırakın.', 'Cooling: cold crystalloid (EMHG: 4–8 °C, 2–3 L IV) and surface cooling; stop once core temperature is below 38.5 °C (EMHG) / 38 °C (MHAUS, JSA).') + c('emhg2024', 'mhaus', 'jsa2025'),
            L('Santral ısı, arter kanülü, idrar sondası, geniş damar yolları; santral venöz kateter düşünün.', 'Core temperature, arterial line, urinary catheter, wide-bore IV access; consider a central venous line.') + c('emhg2024'),
            L('Sık aralıklarla kan gazı, K⁺, CK, miyoglobin, glukoz; böbrek, karaciğer ve koagülasyon (DİK) testleri.', 'Frequent blood gases, K⁺, CK, myoglobin, glucose; renal, hepatic and coagulation (DIC) tests.') + c('emhg2024', 'jsa2025')]),
        ('f-amber', L('Gerektikçe', 'As needed'), L('Komplikasyonları tedavi et', 'Treat complications'), [
            L('Hiperkalemi: kalsiyum, insülin + glukoz, bikarbonat; dirençli olguda β₂-agonist, diyaliz (MHAUS: ECMO).', 'Hyperkalaemia: calcium, insulin + glucose, bicarbonate; if refractory, β₂-agonist, dialysis (MHAUS: ECMO).') + c('emhg2024', 'mhaus'),
            L('Asidoz: normokapniye ventile edin; pH &lt;7,2 ise bikarbonat (EMHG).', 'Acidosis: ventilate to normocapnia; bicarbonate if pH &lt;7.2 (EMHG).') + c('emhg2024'),
            L('Aritmi: amiodaron / magnezyum; süren taşikardide beta bloker. Kalsiyum kanal blokeri vermeyin.', 'Arrhythmia: amiodarone / magnesium; beta blocker for persistent tachycardia. Do not give calcium channel blockers.') + c('emhg2024', 'mhaus', 'jsa2025'),
            L('İdrar çıkışı &gt;1 mL/kg/sa; miyoglobinüride idrar alkalinizasyonu; kompartman sendromunu kontrol edin.', 'Urine output &gt;1 mL/kg/h; alkalinise urine for myoglobinuria; check for compartment syndrome.') + c('mhaus', 'jsa2025', 'emhg2024')]),
        ('f-violet', L('Stabil olunca', 'Once stable'), L('Yoğun bakım, nüks izlemi, sevk', 'ICU, watch for recrudescence, refer'), [
            L('En az 24 saat yoğun bakım/derlenme ünitesinde izleyin; nüks olursa 10 dakikada bir 2–2,5 mg/kg dantrolene dönün.', 'Monitor for at least 24 hours in critical care or a recovery unit; if signs recur, go back to dantrolene 2–2.5 mg/kg every 10 minutes.') + c('emhg2024', 'mhaus2'),
            L('MHAUS: dantrolen 1 mg/kg IV 4–6 saatte bir, en az 24 saat.', 'MHAUS: dantrolene 1 mg/kg IV every 4–6 hours for at least 24 hours.') + c('mhaus2'),
            L('Hastayı ve ailesini bilgilendirin; tanı doğrulaması için bir MH merkezine/laboratuvarına sevk edin; olayı bildirin.', 'Inform the patient and family; refer to an MH unit/laboratory for confirmation; report the event.') + c('emhg2024', 'mhaus2')]),
    ]
    flow_html = '<ol class="mh-flow">' + ''.join(
        f'<li class="{cls}"><span class="fl-when">{when}</span><b class="fl-t">{t_}</b>{ul(items)}</li>' for cls, when, t_, items in flow) + '</ol>'

    sign_tbl = table(L('Malign hipertermi bulguları', 'Signs of malignant hyperthermia'),
        (L('Evre', 'Stage'), L('Bulgular', 'Signs'), L('Kaynak', 'Source')),
        [(L('Erken', 'Early'), L('ETCO₂ artışı, O₂ tüketiminde artış, mikst metabolik ve respiratuvar asidoz, terleme ve alacalı cilt, uygunsuz taşikardi, aritmiler, değişken kan basıncı, süksinilkolin sonrası masseter spazmı, jeneralize rijidite', 'Raised ETCO₂, increased O₂ consumption, mixed metabolic and respiratory acidosis, sweating and mottled skin, inappropriate tachycardia, arrhythmias, unstable blood pressure, masseter spasm after succinylcholine, generalised rigidity'), 'EMHG 2024' + c('emhg2024')),
         (L('Geç', 'Late'), L('Hiperkalemi, hızlı ısı artışı, çok yüksek CK ve miyoglobin, koyu (kola renkli) idrar, ciddi aritmi veya kardiyak arrest, DİK', 'Hyperkalaemia, rapid temperature rise, very high CK and myoglobin, dark (cola-coloured) urine, severe arrhythmia or cardiac arrest, DIC'), 'EMHG 2024' + c('emhg2024')),
         (L('Sayısal ipuçları', 'Numeric clues'), L('ETCO₂ &gt;55 mmHg, 15 dakikada ≥0,5 °C ısı artışı, ≥38,8 °C, baz açığı ≤ −8', 'ETCO₂ &gt;55 mmHg, temperature rise ≥0.5 °C in 15 min, ≥38.8 °C, base excess ≤ −8'), 'JSA 2025' + c('jsa2025'))])

    dd_list = ul([L('Yetersiz anestezi / analjezi', 'Inadequate anaesthesia / analgesia'), L('Sepsis', 'Sepsis'),
                  L('Ventilasyon veya anestezi cihazı arızası', 'Ventilation or anaesthetic machine fault'), L('Anafilaksi', 'Anaphylaxis'),
                  L('Feokromositoma', 'Phaeochromocytoma'), L('Tiroid krizi', 'Thyroid crisis'), L('Serotonin sendromu', 'Serotonin syndrome')])

    dan_tbl = table(L('Dantrolen dozlarının kılavuzlara göre karşılaştırması', 'Dantrolene doses compared by guideline'),
        (L('Dantrolen', 'Dantrolene'), 'EMHG 2024' + c('emhg2024'), 'MHAUS' + c('mhaus', 'mhaus2'), 'JSA 2025' + c('jsa2025')),
        [(L('Başlangıç', 'Initial'), L('2–2,5 mg/kg IV, gerçek ağırlık; doz başına en fazla 300 mg', '2–2.5 mg/kg IV, actual body weight; max 300 mg per dose'),
          L('2,5 mg/kg IV, hızla, geniş lümenli yoldan', '2.5 mg/kg IV, rapidly, through a large-bore line'),
          L('En az 1 mg/kg, tercihen 2 mg/kg (gerçek ağırlık), ~10 dakikada', 'At least 1 mg/kg, preferably 2 mg/kg (actual weight), over ~10 min')),
         (L('Tekrar', 'Repeat'), L('10 dakikada bir', 'Every 10 min'), L('Yanıt alınana kadar gerektikçe', 'As often as needed until response'), L('Gerektikçe; 10 dakikada bir değerlendirme', 'As needed; reassess every 10 min')),
         (L('Yanıt / hedef', 'Response / target'), L('Normal dakika ventilasyonunda PaCO₂ &lt;6 kPa ve düşen santral ısı', 'PaCO₂ &lt;6 kPa at normal minute ventilation and falling core temperature'),
          L('ETCO₂ düşmesi, rijiditenin azalması ve/veya kalp hızının düşmesi', 'Falling ETCO₂, decreasing rigidity and/or falling heart rate'),
          L('ETCO₂ ve santral ısının düşmesi, rijiditenin düzelmesi', 'Falling ETCO₂ and core temperature, improving rigidity')),
         (L('Toplam doz', 'Total dose'), L('Erişkinde 1200 mg’a kadar gerekebilir; 10 mg/kg aşılabilir (tanıyı yeniden düşünün)', 'Up to 1,200 mg may be needed in an adult; 10 mg/kg may be exceeded (reconsider the diagnosis)'),
          L('Süren kontraktür/rijiditede &gt;10 mg/kg gerekebilir', '&gt;10 mg/kg may be needed for persistent contracture/rigidity'),
          L('Japon prospektüsü en fazla 7 mg/kg; Batı kılavuzları etkiliyse &gt;10 mg/kg', 'Japanese package insert max 7 mg/kg; Western guidelines &gt;10 mg/kg if effective')),
         (L('Kriz sonrası', 'After the crisis'), L('Nüks olursa 10 dakikada bir 2–2,5 mg/kg', 'If signs recur, 2–2.5 mg/kg every 10 min'),
          L('1 mg/kg IV 4–6 saatte bir, en az 24 saat', '1 mg/kg IV every 4–6 h for at least 24 h'),
          L('Belirtilmemiş (en az 24 saat izlem)', 'Not stated (monitor for at least 24 h)'))])

    k_tbl = table(L('Hiperkalemi, asidoz ve aritmi tedavisi', 'Treatment of hyperkalaemia, acidosis and arrhythmia'),
        (L('Sorun', 'Problem'), L('Tedavi ve doz', 'Treatment and dose'), L('Kaynak', 'Source')),
        [(L('Hiperkalemi<br><small>MHAUS: K⁺ &gt;5,9 mmol/L veya daha düşük K⁺ ile EKG değişikliği</small>', 'Hyperkalaemia<br><small>MHAUS: K⁺ &gt;5.9 mmol/L, or lower with ECG changes</small>'),
          L('Kalsiyum klorür 10 mg/kg (en fazla 2000 mg) veya kalsiyum glukonat 10–50 mg/kg (en fazla 3000 mg)<br>'
            'İnsülin + glukoz: erişkin 10 Ü kristalize (regüler) insülin IV + 50 mL %50 dekstroz; çocuk 0,1 Ü/kg insülin IV + 2 mL/kg %25 dekstroz; kan şekerini saatlik izleyin<br>'
            'Sodyum bikarbonat 1–2 mEq/kg IV<br>Dirençli olguda β₂-agonist (salbutamol), diyaliz veya ECMO',
            'Calcium chloride 10 mg/kg (max 2,000 mg) or calcium gluconate 10–50 mg/kg (max 3,000 mg)<br>'
            'Insulin + glucose: adult 10 units regular insulin IV + 50 mL 50% dextrose; child 0.1 units/kg insulin IV + 2 mL/kg 25% dextrose; check glucose hourly<br>'
            'Sodium bicarbonate 1–2 mEq/kg IV<br>If refractory, β₂-agonist (salbutamol), dialysis or ECMO'), 'MHAUS' + c('mhaus') + ', EMHG' + c('emhg2024')),
         (L('Metabolik asidoz', 'Metabolic acidosis'), L('Normokapniye ventile edin. EMHG: pH &lt;7,2 ise sodyum bikarbonat (veya başka tampon). MHAUS: baz açığı −8’den kötüyse bikarbonat 1–2 mEq/kg.', 'Ventilate to normocapnia. EMHG: sodium bicarbonate (or another buffer) if pH &lt;7.2. MHAUS: bicarbonate 1–2 mEq/kg if base excess is worse than −8.'), 'EMHG' + c('emhg2024') + ', MHAUS' + c('mhaus')),
         (L('Aritmi', 'Arrhythmia'), L('Amiodaron veya magnezyum; taşikardi sürerse beta bloker (propranolol, metoprolol, esmolol). Kalsiyum kanal blokerlerinden kaçının: dantrolenle birlikte hiperkalemi, derin hipotansiyon ve kardiyak arreste yol açabilir.', 'Amiodarone or magnesium; beta blocker (propranolol, metoprolol, esmolol) if tachycardia persists. Avoid calcium channel blockers: with dantrolene they may cause hyperkalaemia, profound hypotension and cardiac arrest.'), 'EMHG' + c('emhg2024') + ', MHAUS' + c('mhaus') + ', JSA' + c('jsa2025')),
         (L('Miyoglobinüri / böbrek', 'Myoglobinuria / kidney'), L('İdrar çıkışı &gt;1 mL/kg/sa (kriz sırasında; JSA: gerekirse furosemid); CK veya K⁺ yükseliyorsa bikarbonatla idrar alkalinizasyonu. Kriz sonrası MHAUS hedefi &gt;2 mL/kg/sa.', 'Urine output &gt;1 mL/kg/h (during the crisis; JSA: furosemide if needed); alkalinise urine with bicarbonate if CK or K⁺ rises. MHAUS target after the crisis &gt;2 mL/kg/h.'), 'MHAUS' + c('mhaus', 'mhaus2') + ', JSA' + c('jsa2025'))])

    refs = ''.join(
        f'<li id="k{i + 1}"><span class="n">{i + 1}</span><span>{E(_lt(cit))}<br>'
        f'<a class="verify" href="{url}" target="_blank" rel="noopener noreferrer">{"DOI: " + url.split("doi.org/")[1] if "doi.org/" in url else L("Resmi sayfa", "Official page")}</a>'
        f'{f" · <a class=\"verify\" href=\"https://pubmed.ncbi.nlm.nih.gov/{pm}/\" target=\"_blank\" rel=\"noopener noreferrer\">PMID: {pm}</a>" if pm else ""}'
        + (f' · <a class="verify" href="{ex[2]}" target="_blank" rel="noopener noreferrer">{L(ex[0], ex[1])}</a>' if ex else '')
        + '</span></li>'
        for i, (k, cit, url, pm, ex) in enumerate(MH_REF))

    body = f'''    <div class="callout danger" role="note"><strong>{L('Acil durum · klinik karar yerine geçmez', 'Emergency · does not replace clinical judgement')}</strong>{L('Bu sayfa eğitim ve hızlı başvuru amaçlıdır; kurumunuzun MH protokolünün, resmi kriz kartlarının, ilaç prospektüsünün ve hekimin klinik değerlendirmesinin yerine geçmez. Dozları kullanmadan önce kaynağın güncel sürümünden kontrol edin.', 'This page is for education and quick reference; it does not replace your institution’s MH protocol, the official crisis cards, the product information or the clinician’s judgement. Check doses against the current version of each source before use.')}</div>
    <nav class="sss-toc last-toc" aria-label="{L('Bu sayfada', 'On this page')}">{toc}</nav>
    <div class="card prose last mh">
      <h2 id="algoritma">{L('Kriz algoritması', 'Crisis algorithm')}</h2>
      <p class="muted small">{L('Adımlar sırayla başlar ama çoğu eşzamanlı yürütülür; görevleri ekip üyelerine dağıtın.', 'Steps start in order but most run in parallel; delegate tasks to team members.')}</p>
      {flow_html}

      <h2 id="tani">{L('Tanı: tetikleyiciler ve bulgular', 'Recognition: triggers and signs')}</h2>
      {ul([
        L('Tetikleyiciler: tüm volatil anestezikler (sevofluran, desfluran, izofluran vb.) ve süksinilkolin. Özgül bir klinik bulgu yoktur; erken tanınıp hızla tedavi edilmezse ölümcül olabilir.', 'Triggers: all volatile anaesthetics (sevoflurane, desflurane, isoflurane, etc.) and succinylcholine. There is no specific clinical feature; it may be fatal unless recognised early and treated promptly.') + c('emhg2024', 'aoa2020'),
        L('Sedatifler, opioidler ve intravenöz anestezikler güvenli kabul edilir.', 'Sedatives, opioids and intravenous anaesthetics are considered safe.') + c('jsa2025'),
        L('Kuzey Amerika kayıt verisinde (286 olay) en sık ilk bulgular hiperkarbi, sinüs taşikardisi veya masseter spazmıdır; olguların %63,5’inde ısı anormalliği ilk üç bulgudan biridir. Hastaların %78,6’sında hem kas bulguları hem respiratuvar asidoz varken metabolik asidoz yalnızca %26’sında görülmüştür.', 'In North American registry data (286 events) the most frequent initial signs were hypercarbia, sinus tachycardia or masseter spasm; a temperature abnormality was among the first three signs in 63.5%. 78.6% had both muscular signs and respiratory acidosis, but only 26% had metabolic acidosis.') + c('larach2010'),
        L('MH anestezi sonrasında da başlayabilir; JSA’ya göre olguların çoğunda belirtiler cerrahiden sonraki 40 dakika içinde ortaya çıkar.', 'MH can also start after anaesthesia; according to JSA most cases present within 40 minutes of surgery.') + c('jsa2025'),
        L('Sıklık: 100.000 genel anestezide 0,18–3,9 olgu; genetik yatkınlık taşıyıcılığı yaklaşık 1/856–1/1075.', 'Incidence: 0.18–3.9 cases per 100,000 general anaesthetics; carriers of a causative variant about 1 in 856 to 1 in 1,075.') + c('jsa2025'),
        L('Larach klinik derecelendirme ölçeği, bir olayın MH olma olasılığını geriye dönük sıralamak için kullanılır; akut tedaviyi geciktirmemelidir.', 'The Larach clinical grading scale ranks the likelihood that an event was MH, retrospectively; it must not delay acute treatment.') + c('larach1994'),
      ])}
      {sign_tbl}

      <h2 id="ayirici">{L('Ayırıcı tanı', 'Differential diagnosis')}</h2>
      <p>{L('EMHG 2024 kılavuzunun ayırıcı tanıda saydığı durumlar:', 'Conditions listed in the differential diagnosis of the EMHG 2024 guideline:')}{c('emhg2024')}</p>
      {dd_list}

      <h2 id="dantrolen">{L('Dantrolen', 'Dantrolene')}</h2>
      <p>{L('Dantrolen iskelet kasında RYR1 üzerinden sarkoplazmik retikulumdan kalsiyum salınımını baskılar; MH’nin özgül tedavisidir.', 'Dantrolene suppresses calcium release from the sarcoplasmic reticulum via RYR1 in skeletal muscle; it is the specific treatment for MH.')}{c('jsa2025')}</p>
      {dan_tbl}
      {ul([
        L('Hazırlama: 20 mg’lık dantrolen flakonu 60 mL steril (enjeksiyonluk) su ile, berraklaşana kadar çalkalanarak sulandırılır. Ryanodex 250 mg flakon 5 mL steril su ile sulandırılır.', 'Preparation: each 20 mg dantrolene vial is reconstituted with 60 mL sterile water for injection and shaken until clear. Ryanodex 250 mg vials are reconstituted with 5 mL sterile water.') + c('mhaus', 'jsa2025'),
        L('Ağırlık esası: gerçek (aktüel) vücut ağırlığı.', 'Weight basis: actual body weight.') + c('emhg2020', 'emhg2024'),
        L('Gecikme zararlıdır: kayıt verisinde komplikasyon olasılığı dantrolendeki her 30 dakikalık gecikmede 1,6 kat, maksimum ısıdaki her 2 °C artışta 2,9 kat artmıştır (komplikasyon oranı %34,8; medyan toplam dantrolen 5,9 mg/kg).', 'Delay harms: in registry data the likelihood of complications rose 1.6-fold per 30-minute delay in dantrolene and 2.9-fold per 2 °C increase in maximum temperature (complication rate 34.8%; median total dantrolene 5.9 mg/kg).') + c('larach2010'),
        L('Stok: EMHG, volatil anestezik veya süksinilkolin kullanılan her yerde dantrolen bulunmasını; 36 flakonun hemen, 24 flakonun 1 saat içinde erişilebilir olmasını önerir. JSA belirli bir sayı vermez ve toplam 7 mg/kg’a yetecek miktarın sağlanmasını ister.', 'Stock: EMHG recommends dantrolene wherever volatile anaesthetics or succinylcholine are used, with 36 vials immediately available and a further 24 within 1 hour. JSA gives no fixed number and asks for enough for a total of 7 mg/kg.') + c('emhg2020', 'jsa2025'),
      ])}

      <h2 id="sogutma">{L('Soğutma', 'Cooling')}</h2>
      {table(L('Soğutma önerileri', 'Cooling recommendations'),
        (L('Soğutma', 'Cooling'), 'EMHG 2024' + c('emhg2024'), 'MHAUS' + c('mhaus'), 'JSA 2025' + c('jsa2025')),
        [(L('Ne zaman', 'When'), L('Kriz tedavisinin parçası olarak', 'As part of crisis treatment'), L('Santral ısı &gt;39 °C ise veya hızla yükseliyorsa daha düşükte', 'If core temperature &gt;39 °C, or lower if rising rapidly'), L('Kriz tedavisinin parçası olarak', 'As part of crisis treatment')),
         (L('Yöntem', 'Method'), L('Soğuk (4–8 °C) kristaloid 2000–3000 mL IV; yüzeyel veya diğer soğutma cihazları', 'Chilled (4–8 °C) crystalloid 2,000–3,000 mL IV; surface or other cooling devices'), L('Yöntem belirtilmemiş', 'Method not specified'), L('Soğuk serum fizyolojik IV (en fazla 50–60 mL/kg); oda ısısını düşürme, oda ısısında hava akımıyla yüzeyel soğutma', 'Chilled normal saline IV (max 50–60 mL/kg); lower room temperature, surface cooling with room-temperature airflow')),
         (L('Bırakma', 'Stop'), L('&lt;38,5 °C', '&lt;38.5 °C'), L('&lt;38 °C', '&lt;38 °C'), L('&lt;38 °C', '&lt;38 °C'))])}

      <h2 id="komplikasyon">{L('Hiperkalemi, asidoz, aritmi ve böbrek', 'Hyperkalaemia, acidosis, arrhythmia and kidney')}</h2>
      {k_tbl}

      <h2 id="ybu">{L('Yoğun bakım izlemi ve nüks', 'ICU monitoring and recrudescence')}</h2>
      {ul([
        L('En az 24 saat yoğun bakım veya derlenme ünitesinde izlem (EMHG); MHAUS, MH bulguları geçtikten sonra en az 24 saat sürekli değerlendirme önerir.', 'Monitor for at least 24 hours in critical care or a recovery unit (EMHG); MHAUS advises continuous evaluation for at least 24 hours after signs of MH have resolved.') + c('emhg2024', 'mhaus2'),
        L('Stabilite ölçütleri: ETCO₂ düşüyor veya normal, kalp hızı stabil/azalıyor ve tehlikeli aritmi yok, hipertermi geriliyor, varsa jeneralize rijidite düzelmiş.', 'Signs of stability: ETCO₂ falling or normal, heart rate stable or falling with no ominous arrhythmia, hyperthermia resolving, generalised rigidity (if present) resolved.') + c('mhaus'),
        L('Laboratuvar (MHAUS): kan pH’ı, laktat, K⁺ ve CK (düşene dek) 8 saatte bir; koagülasyon başlangıçta ve kanama bulgusunda; miyoglobinüri olduysa kreatinin en az 24 saatte bir.', 'Laboratory (MHAUS): blood pH, lactate, K⁺ and CK (until decreasing) every 8 hours; coagulation at baseline and if there is bleeding; creatinine at least every 24 hours if myoglobinuria occurred.') + c('mhaus2'),
        L('Dantrolen kesme (MHAUS): 24 saat metabolik stabilite, santral ısı &lt;38 °C, CK düşüyor, miyoglobinüri yok ve rijidite düzelmişse kesilebilir veya aralık 8–12 saate uzatılabilir.', 'Stopping dantrolene (MHAUS): may be stopped, or the interval extended to 8–12 hours, once there has been 24 hours of metabolic stability, core temperature &lt;38 °C, falling CK, no ongoing myoglobinuria and resolved rigidity.') + c('mhaus2'),
        L('Nüks (rekrudesans): kayıt verisinde 308 hastanın %20’sinde, ilk reaksiyondan ortalama 13 saat sonra; kaslı vücut yapısı, ısı artışı ve indüksiyondan reaksiyona kadar geçen sürenin uzun olması riskle ilişkili. MHAUS olayların %25’inde nüks bildirir ve nüksün ölümcül olabileceğini vurgular.', 'Recrudescence: 20% of 308 patients in registry data, a mean of 13 hours after the initial reaction; muscular body type, a temperature increase and a longer time from induction to reaction were associated with risk. MHAUS reports relapse in 25% of MH events and stresses that it can be fatal.') + c('burkman2007', 'mhaus2'),
        L('Kompartman sendromunu ve DİK’i izleyin.', 'Watch for compartment syndrome and DIC.') + c('emhg2024', 'jsa2025'),
      ])}

      <h2 id="sevk">{L('Sevk, test, bildirim ve aile', 'Referral, testing, reporting and family')}</h2>
      {ul([
        L('Olguyu bir MH merkezi ile görüşün ve şüpheli hastayı tanı doğrulaması için MH laboratuvarına sevk edin.', 'Discuss the case with an MH investigation unit and refer the suspected patient to an MH laboratory for confirmation.') + c('emhg2024'),
        L('Tanı yöntemleri: kas biyopsisinde in vitro kontraktür testi (IVCT) / kafein-halotan kontraktür testi (CHCT) ve genetik test (RYR1, CACNA1S). Genetik testle yatkınlık olguların yaklaşık %50–70’inde gösterilebilir; negatif sonuç MH’yi dışlamaz.', 'Diagnostic methods: in vitro contracture test (IVCT) / caffeine–halothane contracture test (CHCT) on muscle biopsy, and genetic testing (RYR1, CACNA1S). Susceptibility is detected in about 50–70%; a negative result does not exclude MH.') + c('jsa2025'),
        L('Aileyi bilgilendirin; kan akrabalarını teste yönlendirin. Kan akrabasında MH veya MH yatkınlığı saptanan kişi MH’ye yatkın kabul edilir.', 'Inform the family and refer blood relatives for testing. A person whose blood relative has MH or MH susceptibility is treated as MH susceptible.') + c('jsa2025', 'mhaus2'),
        L('Bildirim: kurum içi olay bildirimi. ABD’de MHAUS kayıt sistemine AMRA formu ile bildirim yapılır.', 'Reporting: institutional incident reporting. In the USA, events are reported to the MHAUS registry on the AMRA form.') + c('mhaus2'),
        L('MHAUS MH danışma hattı: ABD içinden 1-800-644-9737, ABD dışından 001-209-417-3722. Bu sayfa hazırlanırken Türkiye için doğrulanabilen ulusal bir MH danışma hattı bulunamadı.', 'MHAUS MH hotline: from the USA 1-800-644-9737, from outside the USA 001-209-417-3722. No verifiable national MH hotline for Türkiye was found when this page was prepared.') + c('mhaus'),
      ])}

      <h2 id="hazirlik">{L('MH’ye yatkın veya şüpheli hastanın anestezisi', 'Anaesthesia for an MH-susceptible or suspected patient')}</h2>
      {ul([
        L('En önemli öneri tetikleyicisiz anestezidir. Profilaktik dantrolen önerilmez (kas güçsüzlüğü ve bulantı); preoperatif yönetim, intraoperatif izlem ve derlenme MH yatkınlığı nedeniyle değişmez; hasta günübirlik cerrahide anestezi alabilir.', 'The key recommendation is trigger-free anaesthesia. Prophylactic dantrolene is not recommended (muscle weakness and nausea); preoperative management, intraoperative monitoring and PACU care are unchanged by MH susceptibility; patients may be anaesthetised as day cases.') + c('emhg2021', 'gupta2021'),
        L('Güvenli seçenekler: rejyonel/lokal anestezi (tüm lokal anestezikler), TİVA; gerekirse roküronyum veya veküronyum ve geri döndürmede sugammadeks.', 'Safe options: regional/local anaesthesia (any local anaesthetic), TIVA; rocuronium or vecuronium if neuromuscular block is needed, with sugammadex for reversal.') + c('gupta2021', 'jsa2025'),
        L('Anestezi makinesi: vaporizatörü çıkarın, devreyi, balonu ve CO₂ absorbanını yenileyin, yüksek akımla yıkayın. 10 L/dk taze gazla &lt;5 ppm’e inme süresi modele göre yaklaşık 5–104 dakikadır (yeni modellerde 60–100 dk). Akımı düşürmeyin veya beklemeye almayın (geri tepme).', 'Anaesthetic machine: remove the vaporiser, replace the circuit, bag and CO₂ absorbent, flush at high flow. Time to &lt;5 ppm at 10 L/min fresh gas varies by model from about 5 to 104 minutes (60–100 min in newer models). Do not reduce flow or put the machine on standby (rebound).') + c('gupta2021', 'jsa2025'),
        L('Aktif kömür filtreleri ajan konsantrasyonunu 3 dakika içinde &lt;5 ppm’e indirir; &gt;1 L/dk taze gaz akımıyla en az 24 saat &lt;5 ppm’de tutar. Pratik öneri: 3 L/dk akım ve 12 saat sonra filtre değişimi.', 'Activated charcoal filters reduce agent concentration to &lt;5 ppm within 3 minutes and keep it there for at least 24 hours with fresh gas flow &gt;1 L/min. Practical advice: 3 L/min and change the filters after 12 hours.') + c('gupta2021'),
        L('Sürekli ETCO₂ ve santral ısı izlemi yapın; tetikleyici kullanılmadan da MH bildirilmiştir (477 olgunun 7’si).', 'Monitor ETCO₂ and core temperature continuously; MH has been reported without triggering agents (7 of 477 cases).') + c('jsa2025'),
      ])}

      <h2 id="farklar">{L('Kılavuzlar arasındaki farklar', 'Differences between guidelines')}</h2>
      {ul([
        L('<b>Başlangıç dantrolen dozu:</b> EMHG 2–2,5 mg/kg (doz başına en fazla 300 mg), MHAUS 2,5 mg/kg. JSA 2025 Japon prospektüsüne uyarak en az 1 mg/kg, tercihen 2 mg/kg önerir ve uluslararası standartlara göre daha yüksek başlangıç dozunu benimsediğini belirtir.', '<b>Initial dantrolene dose:</b> EMHG 2–2.5 mg/kg (max 300 mg per dose), MHAUS 2.5 mg/kg. JSA 2025 follows the Japanese package insert with at least 1 mg/kg, preferably 2 mg/kg, and states that it moved to a higher initial dose in line with international standards.') + c('emhg2024', 'mhaus', 'jsa2025'),
        L('<b>Soğutmayı bırakma:</b> EMHG &lt;38,5 °C; MHAUS ve JSA &lt;38 °C.', '<b>Stopping cooling:</b> EMHG &lt;38.5 °C; MHAUS and JSA &lt;38 °C.') + c('emhg2024', 'mhaus', 'jsa2025'),
        L('<b>Kriz sonrası dantrolen:</b> MHAUS düzenli idame (1 mg/kg 4–6 saatte bir, ≥24 saat) önerir; EMHG 2024 metni idame dozu vermez, nüks olursa yeniden 2–2,5 mg/kg önerir.', '<b>Dantrolene after the crisis:</b> MHAUS advises regular maintenance (1 mg/kg every 4–6 h for ≥24 h); the EMHG 2024 text gives no maintenance dose and advises 2–2.5 mg/kg again if signs recur.') + c('mhaus2', 'emhg2024'),
        L('<b>Dantrolen stoku:</b> EMHG sabit sayı verir (36 + 24 flakon); JSA kurumlara esneklik tanır.', '<b>Dantrolene stock:</b> EMHG gives a fixed number (36 + 24 vials); JSA leaves it to each institution.') + c('emhg2020', 'jsa2025'),
        L('<b>Nüks oranı:</b> kayıt analizi %20, MHAUS sayfası %25.', '<b>Recrudescence rate:</b> 20% in the registry analysis, 25% on the MHAUS page.') + c('burkman2007', 'mhaus2'),
        L('<b>Association of Anaesthetists 2020:</b> kriz yönetimi, kriz sonrası bakım, danışmanlık ve sevki kapsayan güncel İngiliz kılavuzudur; tam metni bu sayfa hazırlanırken incelenemediği için dozları ayrıca listelenmemiştir.', '<b>Association of Anaesthetists 2020:</b> the current UK guideline covering crisis management, post-crisis care, counselling and referral; its full text could not be reviewed when this page was prepared, so its doses are not listed separately.') + c('aoa2020'),
      ])}

      <h2 id="kaynaklar">{L('Kaynaklar', 'References')}</h2>
      <ol class="ref-list">{refs}</ol>
      <p class="muted small">{L('Son güncelleme', 'Last updated')}: {MH_TARIH[1 if LANG == 'en' else 0]}. {L('Kılavuzlar güncellendikçe bu sayfa yenilenir; kullanmadan önce kaynağın güncel sürümünü kontrol edin.', 'This page is revised as guidelines are updated; check the current version of each source before use.')}</p>
      <p class="last-links"><a class="btn btn-ghost" href="../last-protokolu/">{L('LAST Protokolü', 'LAST Protocol')}{icon("arrow-right")}</a> <a class="btn btn-ghost" href="../">{L('Tüm kılavuzlar', 'All guidelines')}{icon("arrow-right")}</a></p>
    </div>'''
    return head(f'{title} — Anestezim', lead, root, 'kilavuzlar/malign-hipertermi/') + nav(root, 'kilavuzlar') + f'''
<main id="icerik">
<header class="page-hero anes">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="../../">{L('Ana sayfa', 'Home')}</a>{icon("chevron-right")}<a href="../">{L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms')}</a>{icon("chevron-right")}<span aria-current="page">{E(title)}</span></nav>
    <span class="eyebrow">{L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms')}</span>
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
''' + footer(root)


def pediatrik_arrest_kilavuz_page():
    root = '../../'
    title = L('Pediatrik İntraoperatif Kardiyak Arrest', 'Paediatric Intraoperative Cardiac Arrest')
    lead = L('AHA 2025 PALS, ERC 2025 PLS ve PeRLS 2025 (Perioperatif Resüsitasyon) kılavuzları temelinde ameliyathanede pediatrik kardiyak arrest yönetimi: acil adımlar, yaşa göre KPR hedefleri, ilaç ve defibrilasyon dozları, ameliyathaneye özgü geri döndürülebilir nedenler ve ROSC sonrası bakım.',
             'Paediatric intraoperative cardiac arrest management based on AHA 2025 PALS, ERC 2025 PLS and PeRLS 2025: immediate actions, age-specific CPR targets, drug and defibrillation doses, operating room reversible causes and post-ROSC care.')
    refs_data = [  # (anahtar, künye 'TR|EN' ya da tek dil, DOI/URL, PMID) — künyeler PubMed kaydıyla doğrulandı (22 Aralık 2026)
        ('aha2025', 'Lasa JJ, Dhillon GS, Duff JP, et al. Part 8: Pediatric Advanced Life Support: 2025 American Heart Association and American Academy of Pediatrics Guidelines for Cardiopulmonary Resuscitation and Emergency Cardiovascular Care. <em>Circulation</em>. 2025;152(16 Suppl 2):S479–S537.', 'https://doi.org/10.1161/CIR.0000000000001368', '41122885'),
        ('erc2025', 'Djakow J, Turner NM, Skellett S, et al. European Resuscitation Council Guidelines 2025 Paediatric Life Support. <em>Resuscitation</em>. 2025;215(Suppl 1):110767.', 'https://doi.org/10.1016/j.resuscitation.2025.110767', '41117571'),
        ('perls2025', 'Moitra VK, Banerjee A, Ben-Jacob TK, et al. Perioperative Resuscitation and Life Support (PeRLS): An Update. <em>Anesthesiology</em>. 2025;143(6):1453–1483.', 'https://doi.org/10.1097/ALN.0000000000005728', '41537508'),
        ('spa', 'Society for Pediatric Anesthesia (SPA). Pedi Crisis: Critical Events Checklists, Ocak 2025 sürümü. <em>pedsanesthesia.org</em>.|Society for Pediatric Anesthesia (SPA). Pedi Crisis: Critical Events Checklists, January 2025 version. <em>pedsanesthesia.org</em>.', 'https://pedsanesthesia.org/wp-content/uploads/2025/01/SPAPediCrisisChecklistJan2025v2.pdf', None),
        ('poca', 'Bhananker SM, Ramamoorthy C, Geiduschek JM, et al. Anesthesia-related cardiac arrest in children: update from the Pediatric Perioperative Cardiac Arrest Registry. <em>Anesth Analg</em>. 2007;105(2):344–350.', 'https://doi.org/10.1213/01.ane.0000268712.00756.dd', '17646488'),
        ('pbls2025', 'Joyner BL Jr, Dewan M, Bavare A, et al. Part 6: Pediatric Basic Life Support: 2025 American Heart Association and American Academy of Pediatrics Guidelines for Cardiopulmonary Resuscitation and Emergency Cardiovascular Care. <em>Circulation</em>. 2025;152(16 Suppl 2):S424–S447.', 'https://doi.org/10.1161/CIR.0000000000001370', '41122891'),
        ('ahaozel', 'Cao D, Arens AM, Chow SL, et al. Part 10: Adult and Pediatric Special Circumstances of Resuscitation: 2025 American Heart Association Guidelines for Cardiopulmonary Resuscitation and Emergency Cardiovascular Care. <em>Circulation</em>. 2025;152(16 Suppl 2):S578–S672.', 'https://doi.org/10.1161/CIR.0000000000001380', '41122889'),
        ('aha2020', 'Topjian AA, Raymond TT, Atkins D, et al. Part 4: Pediatric Basic and Advanced Life Support: 2020 American Heart Association Guidelines for Cardiopulmonary Resuscitation and Emergency Cardiovascular Care. <em>Circulation</em>. 2020;142(16 Suppl 2):S469–S523.', 'https://doi.org/10.1161/CIR.0000000000000901', '33081526'),
        ('asra2020', 'Neal JM, Neal EJ, Weinberg GL. American Society of Regional Anesthesia and Pain Medicine Local Anesthetic Systemic Toxicity checklist: 2020 version. <em>Reg Anesth Pain Med</em>. 2021;46(1):81–82.', 'https://doi.org/10.1136/rapm-2020-101986', '33148630'),
        ('emhg2024', 'Glahn KPE, Girard T, Hellblom A, et al. Recognition and management of a malignant hyperthermia crisis: updated 2024 guideline from the European Malignant Hyperthermia Group. <em>Br J Anaesth</em>. 2025;134(1):221–223.', 'https://doi.org/10.1016/j.bja.2024.09.022', '39482150'),
    ]
    n_map = {k: i + 1 for i, (k, *_) in enumerate(refs_data)}
    c = lambda *ks: '<sup class="cite">' + ','.join(f'<a href="#pk{n_map[k]}">{n_map[k]}</a>' for k in ks) + '</sup>'
    refs = ''.join(
        f'<li id="pk{i + 1}"><span>{_lt(txt)} <a class="verify" href="{url}" target="_blank" rel="noopener noreferrer">{"DOI: " + url.split("doi.org/")[1] if "doi.org/" in url else "PDF"}</a>'
        + (f' · <a class="verify" href="https://pubmed.ncbi.nlm.nih.gov/{pm}/" target="_blank" rel="noopener noreferrer">PMID: {pm}</a>' if pm else '')
        + '</span></li>' for i, (_, txt, url, pm) in enumerate(refs_data))
    toc = [
        ('ozet', L('Temel ilkeler', 'Key principles')),
        ('algoritma', L('Kriz algoritması', 'Crisis algorithm')),
        ('kpr', L('Yüksek kaliteli KPR', 'High-quality CPR')),
        ('ilaclar', L('İlaçlar ve defibrilasyon', 'Drugs and defibrillation')),
        ('nedenler', L('İntraoperatif nedenler', 'Intraoperative causes')),
        ('ozel', L('Özel senaryolar', 'Special scenarios')),
        ('rosc', L('ROSC sonrası bakım', 'Post-ROSC care')),
        ('farklar', L('AHA 2025 · ERC 2025 · SPA', 'AHA 2025 · ERC 2025 · SPA')),
        ('kaynaklar', L('Kaynaklar', 'References')),
    ]
    chips = ''.join(f'<a class="sss-chip" href="#{i}"><span>{E(l)}</span></a>' for i, l in toc)
    ul = lambda xs: '<ul>' + ''.join(f'<li>{x}</li>' for x in xs) + '</ul>'
    tbl = lambda lbl, cols, rows: (
        f'<div class="cmp-wrap" role="region" aria-label="{E(lbl)}" tabindex="0">'
        f'<table class="cmp n{len(cols)}"><thead><tr>'
        + ''.join(f'<th scope="col">{E(html.unescape(h))}</th>' for h in cols)
        + '</tr></thead><tbody>'
        + ''.join('<tr>' + f'<th scope="row">{r[0]}</th>' + ''.join(f'<td data-label="{E(html.unescape(cols[i + 1]))}">{cell}</td>' for i, cell in enumerate(r[1:])) + '</tr>' for r in rows)
        + '</tbody></table></div>'
    )
    body = f'''    <div class="callout danger" role="note"><strong>{L('Klinik karar yerine geçmez · orijinal kılavuz esastır', 'Does not replace clinical judgement · follow the original guidelines')}</strong>{L('Bu sayfa, AHA 2025 PALS, ERC 2025 PLS ve PeRLS 2025 kılavuzlarının pediatrik intraoperatif kardiyak arrest için eğitim amaçlı özetidir. Uygulamada güncel kurum protokolleri ve hekimin klinik değerlendirmesi esastır.', 'This page is an educational summary of AHA 2025 PALS, ERC 2025 PLS and PeRLS 2025 for paediatric intraoperative cardiac arrest. In practice, institutional protocols and the clinician’s assessment apply.')}</div>
    <nav class="sss-toc last-toc" aria-label="{L('Bu sayfada', 'On this page')}">{chips}</nav>
    <div class="card prose last als">
      <h2 id="ozet">{L('Temel ilkeler', 'Key principles')}</h2>
      <ul class="als-key">
        <li><b>{L('Ameliyathanede ilk 10 saniye:', 'First 10 seconds in the OR:')}</b> {L('Yardım çağırın, cerrahi ekibe haber verin, <b>volatil anesteziği 0’a kapatın</b>, <b>%100 O₂</b> verin ve endotrakeal tüp, solunum devresi ile ETCO₂’yi hemen kontrol edin.', 'Call for help, alert the surgical team, <b>turn volatile anaesthetics to 0</b>, give <b>100% O₂</b>, and immediately check the ETT, breathing circuit and ETCO₂.')}{c('perls2025', 'spa')}</li>
        <li><b>{L('Havayolu, kanama ve potasyumu birlikte düşünün:', 'Think airway, bleeding and potassium together:')}</b> {L('POCA kayıtlarında (1998–2004) anesteziye bağlı arrestlerin <b>%41’i kardiyovasküler</b> (en sık kan kaybına bağlı hipovolemi ve depolanmış kan transfüzyonuna bağlı hiperkalemi), <b>%27’si solunumsal</b> nedenliydi (en sık laringospazm). Önce havayolu ve ventilasyonu doğrulayın, eş zamanlı kanama ve potasyumu düşünün.', 'In the POCA registry (1998–2004), <b>41%</b> of anaesthesia-related arrests were <b>cardiovascular</b> (most often hypovolaemia from blood loss and hyperkalaemia from stored blood) and <b>27% respiratory</b> (most often laryngospasm). Verify airway and ventilation first, and think of bleeding and potassium at the same time.')}{c('poca')}</li>
        <li><b>{L('Ciddi bradikardi = KPR başlat:', 'Severe bradycardia = start CPR:')}</b> {L('Oksijenasyon ve ventilasyona rağmen <b>KAH &lt;60/dk</b> ve hipoperfüzyon sürüyorsa nabızsızlığı beklemeden göğüs kompresyonu başlatın.', 'If <b>HR &lt;60/min</b> with poor perfusion persists despite oxygenation and ventilation, start chest compressions without waiting for pulselessness.')}{c('aha2025', 'erc2025')}</li>
        <li><b>{L('Bebeklerde 2025 kompresyon tekniği:', '2025 infant compression technique:')}</b> {L('Geleneksel iki parmak tekniği artık önerilmez; <b>iki başparmakla göğsü sarma</b> (göğüs sarılamıyorsa tek el topuğu) kullanılır.', 'The traditional two-finger technique is no longer recommended; use the <b>two-thumb encircling hands</b> technique (or heel of one hand if the chest cannot be encircled).')}{c('pbls2025', 'erc2025')}</li>
        <li><b>{L('Fizyoloji rehberli KPR:', 'Physiology-guided CPR:')}</b> {L('Arter kateteri varsa diyastolik basıncı (bebek <b>≥25 mmHg</b>, çocuk <b>≥30 mmHg</b>) hedefleyin. ETCO₂’yi kompresyon kalitesini izlemek için kullanın: AHA 2025 <b>≥20 mmHg</b> değerlerinin daha iyi sonuçla ilişkili olduğunu bildirir ama tek bir eşikle resüsitasyonun sonlandırılmamasını ister; SPA kontrol listesi <b>&gt;10 mmHg</b> der.', 'If an arterial line is present, target diastolic BP (infant <b>≥25 mmHg</b>, child <b>≥30 mmHg</b>) during CPR. Use ETCO₂ to follow compression quality: AHA 2025 notes that values <b>≥20 mmHg</b> are associated with better outcomes but that no single cut-off should be used to stop resuscitation; the SPA checklist uses <b>&gt;10 mmHg</b>.')}{c('aha2025', 'erc2025', 'spa')}</li>
      </ul>

      <h2 id="algoritma">{L('Pediatrik intraoperatif kardiyak arrest algoritması', 'Paediatric intraoperative cardiac arrest algorithm')}</h2>
      <div class="als-flow" role="group" aria-label="{L('Pediatrik intraoperatif kardiyak arrest algoritması', 'Paediatric intraoperative cardiac arrest algorithm')}">
        <div class="af-box af-start">{L('İntraoperatif arrest: Nabız yok VEYA KAH &lt;60/dk + hipoperfüzyon', 'Intraoperative arrest: No pulse OR HR &lt;60/min + poor perfusion')}</div>
        <div class="af-arrow" aria-hidden="true"></div>
        <div class="af-box">{ul([
          L('<b>Yardım çağırın</b> ve cerraha cerrahiyi durdurmasını/hemostaz sağlamasını söyleyin', '<b>Call for help</b> and alert the surgeon to pause surgery / secure haemostasis'),
          L('<b>Volatil anestezikleri KAPATIN</b> · <b>FiO₂ %100</b> verin · ETT, devre ve ETCO₂’yi doğrulayın', '<b>Turn OFF volatile anaesthetics</b> · Give <b>100% O₂</b> · Verify ETT, circuit and ETCO₂'),
          L('<b>Yüksek kaliteli KPR başlatın</b> (100–120/dk, ≥1/3 AP çap) · Defibrilatör pedlerini bağlayın (&lt;25 kg’da ön-arka)', '<b>Start high-quality CPR</b> (100–120/min, ≥1/3 AP depth) · Attach pads (AP if &lt;25 kg)'),
        ])}</div>
        <div class="af-arrow" aria-hidden="true"></div>
        <div class="af-box af-rhythm">{icon('activity')}<b>{L('Ritmi değerlendirin', 'Assess rhythm')}</b></div>
        <div class="af-cols">
          <div class="af-col af-shock"><h4 aria-level="3">{L('Şoklanabilir', 'Shockable')}<small>{L('VF / nabızsız VT', 'VF / pulseless VT')}</small></h4>
            <ol>
              <li><b>{L('1 şok verin:', 'Deliver 1 shock:')}</b> {L('AHA 2 J/kg → 4 J/kg; ERC 4 J/kg', 'AHA 2 J/kg → 4 J/kg; ERC 4 J/kg')}</li>
              <li><b>{L('Hemen 2 dakika KPR’ye dönün', 'Immediately resume CPR for 2 minutes')}</b></li>
              <li>{L('<b>Adrenalin 0,01 mg/kg (10 µg/kg)</b> IV/IO (AHA: 2. şoktan sonra; ERC: 3. şoktan sonra), sonra her 3–5 dk (ERC: 4 dk)', '<b>Adrenaline 0.01 mg/kg (10 µg/kg)</b> IV/IO (AHA: after 2nd shock; ERC: after 3rd shock), then every 3–5 min (ERC: 4 min)')}</li>
              <li>{L('Refrakter VF/nVT: <b>Amiodaron 5 mg/kg</b> (maks. 300 mg) veya <b>Lidokain 1 mg/kg</b> IV/IO', 'Refractory VF/pVT: <b>Amiodarone 5 mg/kg</b> (max 300 mg) or <b>Lidocaine 1 mg/kg</b> IV/IO')}</li>
            </ol></div>
          <div class="af-col af-rosc"><h4 aria-level="3">ROSC<small>{L('Spontan dolaşımın dönüşü', 'Return of spontaneous circulation')}</small></h4>
            <p>{L('Ani ETCO₂ artışı, arter dalgası ve nabız dönüşü → Aşağıdaki <b>ROSC sonrası bakım</b> bölümüne geçin.', 'Sudden ETCO₂ rise, arterial waveform and pulse return → Move to <b>Post-ROSC care</b> below.')}</p></div>
          <div class="af-col af-nonshock"><h4 aria-level="3">{L('Şoklanamaz', 'Non-shockable')}<small>{L('Asistoli / NEA / Ağır bradikardi', 'Asystole / PEA / Severe bradycardia')}</small></h4>
            <ol>
              <li>{L('<b>Adrenalin 0,01 mg/kg (10 µg/kg) IV/IO</b> en kısa sürede, sonra her 3–5 dakikada (ERC: 4 dk)', '<b>Adrenaline 0.01 mg/kg (10 µg/kg) IV/IO</b> as soon as possible, then every 3–5 min (ERC: 4 min)')}</li>
              <li><b>{L('Hemen 2 dakika KPR’ye dönün', 'Immediately resume CPR for 2 minutes')}</b></li>
              <li>{L('İntraoperatif neden-odaklı tedavi (hipoksi, kanama, vagal, hiperkalemi, LAST, MH, pnömotoraks, emboli)', 'Treat intraoperative causes immediately (hypoxia, haemorrhage, vagal, hyperkalaemia, LAST, MH, pneumothorax, embolism)')}</li>
            </ol></div>
        </div>
        <p class="af-loop">{icon('rotate-ccw')}{L('Her 2 dakikalık döngünün sonunda ritmi kontrol edin (kesinti &lt;10 sn; ERC &lt;5 sn). Süreç boyunca geri döndürülebilir nedenleri ve anestezik/cerrahi tetikleyicileri aktif olarak arayın.', 'Check rhythm every 2 minutes (pause &lt;10 s; ERC &lt;5 s). Continuously search for and treat reversible causes and anaesthetic/surgical triggers.')}</p>
      </div>
      <div class="als-grid">
        <div class="als-card"><h3>{L('Ameliyathanede KPR sırasında', 'During CPR in the OR')}</h3>{ul([
          L('ETT varsa kompresyonu kesmeden AHA’ya göre dakikada <b>20–30 soluk (2–3 sn’de 1)</b>, ERC’ye göre yaşa göre <b>10–25 soluk</b> verin; hiperventilasyondan kaçının', 'With an ETT, compress continuously and give <b>20–30 breaths/min (1 every 2–3 s)</b> per AHA, or <b>10–25/min by age</b> per ERC; avoid hyperventilation'),
          L('IV yol yoksa veya yetersizse gecikmeden <b>intraosseöz (IO)</b> yol açın', 'If IV access is absent or inadequate, establish <b>intraosseous (IO)</b> access without delay'),
          L('Prone cerrahide sırtüstü çevirme güvenli değilse <b>prone KPR</b> başlatın', 'In prone surgery, start <b>prone CPR</b> if turning supine is unsafe or delayed'),
          L('Kompresyonu uzatmadan <b>POCUS</b> ile tamponad, pnömotoraks ve hipovolemiyi kontrol edin', 'Use <b>POCUS</b> without prolonging pauses to check for tamponade, pneumothorax and hypovolaemia'),
        ])}</div>
        <div class="als-card"><h3>{L('Fizyoloji ve ileri destek', 'Physiology and advanced support')}</h3>{ul([
          L('Arter diyastolik basıncı: bebek <b>≥25 mmHg</b>, çocuk <b>≥30 mmHg</b>', 'Arterial diastolic BP: infant <b>≥25 mmHg</b>, child <b>≥30 mmHg</b>'),
          L('ETCO₂ düşükse (SPA: <b>≤10 mmHg</b>) kompresyon derinliğini, hızını ve göğüs geri dönüşünü düzeltin', 'If ETCO₂ is low (SPA: <b>≤10 mmHg</b>), optimise compression depth, rate and recoil'),
          L('Olanak varsa refrakter arrestte <b>ECPR</b> ekibini erken uyarın (SPA: 2. adrenalin dozundan sonra ROSC yoksa)', 'Where available, alert the <b>ECPR</b> team early in refractory arrest (SPA: if no ROSC after the 2nd adrenaline dose)'),
        ])}</div>
        <div class="als-card als-ok"><h3>{L('ROSC’tan hemen sonra', 'Immediately after ROSC')}</h3>{ul([
          L('<b>SpO₂ %94–99</b> (ERC: %94–98) hedefleyin; hiperoksemiden kaçının', 'Target <b>SpO₂ 94–99%</b> (ERC: 94–98%); avoid hyperoxia'),
          L('<b>PaCO₂ 35–45 mmHg</b> (normokapni) sağlayın', 'Maintain normocapnia (<b>PaCO₂ 35–45 mmHg</b>)'),
          L('Sistolik ve ortalama basıncı yaşa göre <b>&gt;10. persentil</b> tutun (sıvı / vazoaktif infüzyon)', 'Keep systolic and mean BP <b>&gt;10th percentile</b> for age (fluids / vasoactive infusion)'),
          L('Ateşi (&gt;37,5 °C) önleyin, sıcaklığı sürekli izleyin; hipoglisemiyi tedavi edin', 'Prevent fever (&gt;37.5 °C) with continuous temperature monitoring; treat hypoglycaemia'),
        ])}</div>
      </div>

      <h2 id="kpr">{L('Yüksek kaliteli KPR parametreleri (AHA 2025 &amp; ERC 2025)', 'High-quality CPR metrics (AHA 2025 &amp; ERC 2025)')}</h2>
      {tbl(L('Yaş grubuna göre pediatrik KPR parametreleri', 'Paediatric CPR parameters by age'),
           [L('Parametre', 'Parameter'), L('Bebek (&lt;1 yaş)', 'Infant (&lt;1 year)'), L('Çocuk (1 yaş – Ergen)', 'Child (1 year – Puberty)')],
           [
               [L('Kompresyon tekniği', 'Compression technique'), L('<b>İki başparmakla göğsü sarma</b> (sarılamıyorsa tek el topuğu; 2 parmak tekniği önerilmez)', '<b>Two-thumb encircling</b> (if cannot encircle, heel of one hand; 2-finger no longer recommended)'), L('<b>Tek el veya iki el</b> topuğu (göğüs boyutuna göre)', '<b>One- or two-hand</b> heel technique (depending on chest size)')],
               [L('Hız ve derinlik', 'Rate and depth'), L('<b>100–120/dk</b> · AP çapın ≥1/3’ü (~4 cm)', '<b>100–120/min</b> · ≥1/3 AP depth (~4 cm)'), L('<b>100–120/dk</b> · AP çapın ≥1/3’ü (~5 cm)', '<b>100–120/min</b> · ≥1/3 AP depth (~5 cm)')],
               [L('Ventilasyon (ETT yoksa)', 'Ventilation (no ETT)'), *[L('<b>15:2</b> (iki kurtarıcı)', '<b>15:2</b> (two rescuers)')] * 2],
               [L('Ventilasyon (ETT varsa)', 'Ventilation (with ETT)'), L('Kesintisiz kompresyon + AHA: <b>2–3 sn’de 1 soluk (20–30/dk)</b><br>ERC: <b>25/dk</b>', 'Continuous compressions + AHA: <b>1 breath every 2–3 s (20–30/min)</b><br>ERC: <b>25/min</b>'), L('Kesintisiz kompresyon + AHA: <b>2–3 sn’de 1 soluk (20–30/dk)</b><br>ERC: &gt;1 yaş <b>20/dk</b>, &gt;8 yaş <b>15/dk</b>, &gt;12 yaş <b>10/dk</b>', 'Continuous compressions + AHA: <b>1 breath every 2–3 s (20–30/min)</b><br>ERC: &gt;1 y <b>20/min</b>, &gt;8 y <b>15/min</b>, &gt;12 y <b>10/min</b>')],
               [L('Ped yerleşimi', 'Pad placement'), L('<b>Ön-arka (AP)</b> tercih edilir (&lt;25 kg / küçük çocuk)', '<b>Anteroposterior (AP)</b> preferred (&lt;25 kg / small child)'), L('<b>Ön-arka (AP)</b> (&lt;25 kg) veya anterolateral (≥25 kg)', '<b>Anteroposterior (AP)</b> (&lt;25 kg) or anterolateral (≥25 kg)')],
               [L('Diyastolik KB hedefi', 'Diastolic BP target'), '<b>≥25 mmHg</b>', '<b>≥30 mmHg</b>'],
           ])}{c('aha2025', 'pbls2025', 'erc2025')}

      <h2 id="ilaclar">{L('İlaç dozları ve defibrilasyon', 'Drug doses and defibrillation')}</h2>
      {tbl(L('Pediatrik intraoperatif arrestte ilaçlar ve defibrilasyon', 'Drugs and defibrillation in paediatric intraoperative arrest'),
           [L('İlaç / Girişim', 'Drug / Intervention'), L('Doz', 'Dose'), L('Zamanlama ve kritik not', 'Timing and critical note')],
           [
               [L('Adrenalin (IV/IO)', 'Adrenaline (IV/IO)'), L('<b>0,01 mg/kg</b> (0,1 mg/mL’lik [1:10.000] çözeltiden 0,1 mL/kg; maks. 1 mg)', '<b>0.01 mg/kg</b> (0.1 mL/kg of 0.1 mg/mL [1:10,000]; max 1 mg)') + c('aha2025', 'erc2025'), L('Şoklanamazda <b>hemen</b>; şoklanabilirde 2. şok (AHA) veya 3. şok (ERC) sonrası; AHA 3–5 dk’da, ERC 4 dk’da bir tekrarlar. <b>LAST’ta ≤1 µg/kg</b> kullanın.', 'Non-shockable: <b>immediately</b>; shockable: after the 2nd (AHA) or 3rd shock (ERC); repeat every 3–5 min (AHA) or 4 min (ERC). In <b>LAST use ≤1 µg/kg</b>.') + c('asra2020', 'perls2025')],
               [L('Adrenalin (ETT)', 'Adrenaline (ETT)'), L('<b>0,1 mg/kg</b> (1 mg/mL’lik [1:1.000] çözeltiden 0,1 mL/kg)', '<b>0.1 mg/kg</b> (0.1 mL/kg of 1 mg/mL [1:1,000])') + c('aha2020'), L('Doz AHA 2020 algoritmasındandır; 2025 algoritmasında ETT dozu yer almaz. Yalnızca IV/IO yol yoksa; IV/IO tercih edilir.', 'Dose from the AHA 2020 algorithm; the 2025 algorithm gives no ETT dose. Only without IV/IO access; IV/IO is preferred.') + c('aha2025')],
               [L('Defibrilasyon', 'Defibrillation'), L('AHA: <b>2 J/kg → 4 J/kg → ≥4 J/kg</b> (maks. 10 J/kg veya erişkin dozu)<br>ERC: <b>4 J/kg</b> (5 şoktan sonra kademeli 8 J/kg’a dek, maks. 360 J)', 'AHA: <b>2 J/kg → 4 J/kg → ≥4 J/kg</b> (max 10 J/kg or adult dose)<br>ERC: <b>4 J/kg</b> (stepwise up to 8 J/kg after 5 shocks, max 360 J)') + c('aha2025', 'erc2025'), L('Şok için kompresyon kesintisi &lt;5 sn (ERC); hemen ardından 2 dk KPR.', 'Shock pause &lt;5 s (ERC); resume CPR immediately for 2 min.')],
               [L('Amiodaron', 'Amiodarone'), L('<b>5 mg/kg IV/IO</b> bolus (ilk doz maks. 300 mg, sonraki dozlar maks. 150 mg)', '<b>5 mg/kg IV/IO</b> bolus (first dose max 300 mg, later doses max 150 mg)') + c('aha2025', 'erc2025'), L('Şoka dirençli VF/nVT’de. ERC: 3. ve 5. şoktan sonra; AHA: toplam 3 doza dek.', 'For shock-refractory VF/pVT. ERC: after the 3rd and 5th shocks; AHA: up to 3 doses in total.')],
               [L('Lidokain', 'Lidocaine'), L('<b>1 mg/kg IV/IO</b> (SPA: maks. 100 mg, en çok 2 doz)', '<b>1 mg/kg IV/IO</b> (SPA: max 100 mg, up to 2 doses)') + c('aha2025', 'erc2025', 'spa'), L('Amiodaronun alternatifi. <b>LAST kaynaklı arrestte kullanmayın.</b>', 'Alternative to amiodarone. <b>Do not use in LAST arrest.</b>') + c('asra2020')],
               [L('Atropin', 'Atropine'), L('<b>0,02 mg/kg IV/IO</b> (AHA: min. 0,1 mg, tek doz maks. 0,5 mg, bir kez tekrarlanabilir)', '<b>0.02 mg/kg IV/IO</b> (AHA: min 0.1 mg, max single dose 0.5 mg, may repeat once)') + c('aha2025', 'erc2025'), L('Yalnızca vagal tonus artışı / AV blok kaynaklı, nabızlı bradikardide; oksijenasyon ilk adımdır.', 'Only for bradycardia with a pulse due to vagal tone / AV block; oxygenation remains first-line.')],
               [L('Kalsiyum', 'Calcium'), L('Kalsiyum klorür <b>20 mg/kg</b> (%10’luktan 0,2 mL/kg) <b>veya</b> kalsiyum glukonat <b>60–100 mg/kg</b> IV/IO', 'Calcium chloride <b>20 mg/kg</b> (0.2 mL/kg of 10%) <b>or</b> calcium gluconate <b>60–100 mg/kg</b> IV/IO') + c('spa'), L('Rutin değil. AHA: hipokalsemi, KKB toksisitesi veya hiperkalemide düşünülebilir. <b>ERC 2025: çocukta arrest sırasında kalsiyum vermeyin.</b>', 'Not routine. AHA: may be considered for hypocalcaemia, CCB toxicity or hyperkalaemia. <b>ERC 2025: do not give calcium to children in cardiac arrest.</b>') + c('aha2025', 'ahaozel', 'erc2025')],
               [L('İnsülin + glukoz (hiperkalemi)', 'Insulin + glucose (hyperkalaemia)'), L('Kısa etkili insülin <b>0,1 Ü/kg</b> (maks. 10 Ü) + %10 glukoz <b>5 mL/kg</b> (ERC: maks. 250 mL) IV', 'Short-acting insulin <b>0.1 U/kg</b> (max 10 U) + 10% glucose <b>5 mL/kg</b> (ERC: max 250 mL) IV') + c('erc2025', 'ahaozel'), L('Ağır hiperkalemide; potasyum ve glukozu 15 dk’da bir izleyin (ERC).', 'For severe hyperkalaemia; check potassium and glucose every 15 min (ERC).')],
               [L('Sodyum bikarbonat', 'Sodium bicarbonate'), L('<b>1–2 mEq/kg</b> IV/IO (%8,4’lükten 1–2 mL/kg)', '<b>1–2 mEq/kg</b> IV/IO (1–2 mL/kg of 8.4%)') + c('spa'), L('Rutin değil. AHA: Na-kanal blokeri toksisitesi veya hiperkalemide düşünülebilir. <b>ERC 2025 hiperkalemik arrestte önermez.</b>', 'Not routine. AHA: may be considered for Na-channel blocker toxicity or hyperkalaemia. <b>ERC 2025 advises against it in hyperkalaemic arrest.</b>') + c('aha2025', 'ahaozel', 'erc2025')],
               [L('%20 Lipid emülsiyonu (LAST)', '20% Lipid emulsion (LAST)'), L('<b>1,5 mL/kg IV bolus</b> → 0,25 mL/kg/dk infüzyon (SPA: ilk 30 dk’da maks. 10 mL/kg)', '<b>1.5 mL/kg IV bolus</b> → 0.25 mL/kg/min infusion (SPA: max 10 mL/kg in the first 30 min)') + c('spa', 'asra2020'), L('Lokal anestezik sistemik toksisitesinde derhal (<a href="../last-protokolu/">LAST Protokolü</a>).', 'Immediately in local anaesthetic toxicity (<a href="../last-protokolu/">LAST Protocol</a>).')],
               [L('Dantrolen (MH)', 'Dantrolene (MH)'), L('SPA: <b>2,5 mg/kg IV</b> hızlı, 5 dk’da bir (10 mg/kg’a dek)<br>EMHG: <b>2–2,5 mg/kg IV</b>, 10 dk’da bir', 'SPA: <b>2.5 mg/kg IV</b> rapidly, every 5 min (up to 10 mg/kg)<br>EMHG: <b>2–2.5 mg/kg IV</b>, every 10 min') + c('spa', 'emhg2024'), L('Malign hipertermi şüphesinde (<a href="../malign-hipertermi/">Malign Hipertermi Algoritması</a>).', 'If malignant hyperthermia suspected (<a href="../malign-hipertermi/">MH Algorithm</a>).')],
           ])}

      <h2 id="nedenler">{L('İntraoperatif geri döndürülebilir nedenler (PeRLS &amp; POCA)', 'Intraoperative reversible causes (PeRLS &amp; POCA)')}</h2>
      <div class="als-ht">
        <div class="als-card"><h3>{L('Perioperatif H’ler', 'Perioperative Hs')}</h3>{ul([
          L('<b>Hipoksi:</b> Laringospazm, bronkospazm, ETT çıkması/tıkanması, devre bağlantısı kesilmesi, aspirasyon', '<b>Hypoxia:</b> Laryngospasm, bronchospasm, ETT displacement/obstruction, circuit disconnection, aspiration'),
          L('<b>Hipovolemi:</b> Gizli/açık cerrahi kanama, yetersiz sıvı', '<b>Hypovolaemia:</b> Occult/overt surgical haemorrhage, under-resuscitation'),
          L('<b>Hipervagal:</b> Periton/göz/laringeal traksiyon, laparoskopik insüflasyon', '<b>Hypervagal:</b> Peritoneal/ocular/airway traction, laparoscopic insufflation'),
          L('<b>Hiper-/Hipokalemi:</b> Miyopatide süksinilkolin, masif transfüzyon (eski/ışınlanmış kan), ABY', '<b>Hyper-/Hypokalaemia:</b> Succinylcholine in myopathy, massive transfusion (stored/irradiated blood), AKI'),
          L('<b>Hidrojen (asidoz), Hipotermi, Hipoglisemi, Hipokalsemi</b> (masif transfüzyon)', '<b>Hydrogen ion (acidosis), Hypothermia, Hypoglycaemia, Hypocalcaemia</b> (massive transfusion)'),
        ])}</div>
        <div class="als-card"><h3>{L('Perioperatif T’ler', 'Perioperative Ts')}</h3>{ul([
          L('<b>Toksinler:</b> Volatil aşırı dozu, LAST, Anafilaksi, Malign hipertermi, Yüksek spinal blok', '<b>Toxins:</b> Volatile overdose, LAST, Anaphylaxis, Malignant hyperthermia, High spinal'),
          L('<b>Tansiyon pnömotoraks:</b> Santral kateter, pozitif basınç, laparoskopi', '<b>Tension pneumothorax:</b> Central line, high airway pressure, laparoscopy'),
          L('<b>Tamponad (kardiyak):</b> Santral kateter perforasyonu, kardiyak/torasik cerrahi', '<b>Tamponade (cardiac):</b> CVC perforation, cardiac/thoracic surgery'),
          L('<b>Tromboz / Emboli:</b> Venöz hava embolisi (oturur/prone/kraniyotomi), CO₂ embolisi, pulmoner emboli', '<b>Thrombosis / Embolism:</b> Venous air embolism (sitting/prone/craniotomy), CO₂ embolism, PE'),
        ])}</div>
      </div>{c('perls2025', 'poca')}

      <h2 id="ozel">{L('Ameliyathaneye özgü kritik senaryolar', 'Operating-room-specific critical scenarios')}</h2>
      {ul([
        L('<b>Laringospazm / Hipoksemik bradikardi:</b> Pozitif basınçlı %100 O₂ + çene itme (jaw thrust), cerrahi uyaranı durdurun, gerekirse propofol (1–3 mg/kg) veya süksinilkolin (0,1–2 mg/kg IV; damar yolu yoksa 2–4 mg/kg IM), bradikardide atropin (0,02 mg/kg IV) ile havayolunu açın; KAH &lt;60/dk ise KPR’yi geciktirmeyin.', '<b>Laryngospasm / Hypoxaemic bradycardia:</b> 100% O₂ CPAP + jaw thrust, stop surgical stimulus, deepen with propofol (1–3 mg/kg) or give succinylcholine (0.1–2 mg/kg IV; 2–4 mg/kg IM without IV access), atropine (0.02 mg/kg IV) for bradycardia; do not delay CPR if HR &lt;60/min.') + c('spa'),
        L('<b>Masif kanama ve transfüzyona bağlı hiperkalemi:</b> Cerrahiden derhal hemostaz isteyin; dengeli transfüzyon (ES:TDP:Trombosit 2:1:1 veya 1:1:1) yapın, hiperkalemide taze/yıkanmış eritrosit seçin, iyonize kalsiyumu izleyin, eritrosit ve plazmayı ısıtın. Hiperkalemik arrestte <b>insülin + glukoz</b> verin; <b>kalsiyum konusunda kılavuzlar ayrışır</b> (aşağıdaki farklar bölümüne bakın).', '<b>Massive haemorrhage &amp; transfusion hyperkalaemia:</b> Demand immediate surgical haemostasis; balanced transfusion (RBC:FFP:Platelets 2:1:1 or 1:1:1), use fresh/washed RBCs in hyperkalaemia, monitor ionised calcium, and warm RBC and FFP. In hyperkalaemic arrest give <b>insulin + glucose</b>; <b>guidelines disagree on calcium</b> (see the differences section below).') + c('spa', 'erc2025'),
        L('<b>LAST ve Malign Hipertermi:</b> Rejyonel blok sonrası ani konvülsiyon/kollapsta <a href="../last-protokolu/">LAST Protokolünü</a> (düşük doz adrenalin ≤1 µg/kg + %20 lipid emülsiyonu), açıklanamayan ETCO₂ artışı + rijidite + taşikardide <a href="../malign-hipertermi/">Malign Hipertermi Algoritmasını</a> (dantrolen 2–2,5 mg/kg) başlatın.', '<b>LAST and Malignant Hyperthermia:</b> For sudden seizure/collapse after a block, follow the <a href="../last-protokolu/">LAST Protocol</a> (low-dose adrenaline ≤1 µg/kg + 20% lipid emulsion); for unexplained ETCO₂ rise + rigidity + tachycardia, start the <a href="../malign-hipertermi/">MH Algorithm</a> (dantrolene 2–2.5 mg/kg).') + c('asra2020', 'spa', 'emhg2024'),
        L('<b>Venöz hava / CO₂ embolisi:</b> Cerrahi sahayı salinle ıslatın/kapatın, N₂O’yu kesin, %100 O₂ verin, cerrahi alanı kalp seviyesinin altına alın, hemodinamik destek/KPR uygulayın. Kateterden hava aspirasyonunu AHA yalnızca erişkinde, gazın yeri biliniyor ve ulaşılabiliyorsa makul bulur.', '<b>Venous air / CO₂ embolism:</b> Flood/pack surgical field with saline, stop N₂O, give 100% O₂, position the surgical site below the heart, and support circulation / start CPR. AHA considers catheter aspiration of gas reasonable only in adults, when its location is known and accessible.') + c('spa', 'ahaozel'),
      ])}

      <h2 id="rosc">{L('ROSC sonrası bakım hedefleri (PCAC)', 'Post-ROSC care targets (PCAC)')}</h2>
      {tbl(L('Pediatrik ROSC sonrası bakım hedefleri', 'Paediatric post-ROSC care targets'),
           [L('Alan', 'Domain'), L('Hedef', 'Target'), L('Klinik uygulama', 'Clinical action')],
           [
               [L('Oksijenasyon', 'Oxygenation'), L('<b>SpO₂ %94–99</b> (AHA)<br><b>%94–98</b> (ERC)', '<b>SpO₂ 94–99%</b> (AHA)<br><b>94–98%</b> (ERC)'), L('ROSC sonrası FiO₂’yi titre edin; hem hipoksemiden hem hiperoksemiden kaçının.', 'Titrate FiO₂ after ROSC; avoid both hypoxaemia and hyperoxia.')],
               [L('Ventilasyon', 'Ventilation'), L('<b>PaCO₂ 35–45 mmHg</b>', '<b>PaCO₂ 35–45 mmHg</b>'), L('Yaşa uygun normokapni; hipokapni serebral vazokonstriksiyon yapar.', 'Age-appropriate normocapnia; hypocapnia causes cerebral vasoconstriction.')],
               [L('Hemodinami', 'Haemodynamics'), L('<b>Sistolik ve ortalama KB &gt;10. persentil</b> (yaşa göre)', '<b>Systolic and mean BP &gt;10th percentile</b> for age'), L('Sürekli arteriyel izlem yapın; sıvı ve vazoaktif infüzyonu titre edin. ERC en az 24 saat sürdürülmesini önerir.', 'Monitor arterial pressure continuously; titrate fluids and vasoactive infusions. ERC advises maintaining this for at least 24 h.')],
               [L('Vücut sıcaklığı', 'Temperature'), L('<b>&gt;37,5 °C’den kaçının</b>', '<b>Avoid &gt;37.5 °C</b>'), L('Komatöz çocukta AHA 5 günlük sıcaklık kontrolünü makul bulur: 32–34 °C ardından 36–37,5 °C ya da yalnızca 36–37,5 °C. ERC: en az 24 saat sıcaklık kontrolü, en az 72 saat ateşten kaçınma.', 'In comatose children AHA finds a 5-day course reasonable: 32–34 °C followed by 36–37.5 °C, or 36–37.5 °C alone. ERC: temperature control for at least 24 h and no fever for at least 72 h.')],
               [L('Glukoz ve nöroloji', 'Glucose &amp; neurology'), L('Hipoglisemi yok · <b>sürekli EEG</b>', 'No hypoglycaemia · <b>continuous EEG</b>'), L('Glukozu ölçün, hipoglisemiyi tedavi edin. Ensefalopatisi süren çocukta olanak varsa nöbet için sürekli EEG (AHA). 72 saate kadarki EEG prognozda yalnızca diğer ölçütlerle birlikte kullanılır; ERC prognoz kararını en az 72 saat ertelemeyi önerir.', 'Check glucose and treat hypoglycaemia. Where available, continuous EEG for seizures in persistent encephalopathy (AHA). EEG up to 72 h informs prognosis only together with other criteria; ERC advises delaying prognostication for at least 72 h.')],
           ])}{c('aha2025', 'erc2025')}

      <h2 id="farklar">{L('Kılavuzlar arasındaki farklar (AHA 2025 · ERC 2025 · SPA)', 'Differences between guidelines (AHA 2025 · ERC 2025 · SPA)')}</h2>
      {ul([
        L('<b>İlk şok enerjisi:</b> AHA 2025 ilk şokta <b>2 J/kg</b> (sonraki 4 J/kg), ERC 2025 ise ilk şoktan itibaren <b>4 J/kg</b> (5 şok sonrası 8 J/kg’a dek) önerir.', '<b>Initial shock energy:</b> AHA 2025 recommends <b>2 J/kg</b> initially (then 4 J/kg); ERC 2025 recommends <b>4 J/kg</b> from the first shock (escalating up to 8 J/kg after 5 shocks).') + c('aha2025', 'erc2025'),
        L('<b>Şoklanabilir ritimde ilk adrenalin zamanı:</b> AHA 2025 <b>2. şoktan sonra</b>, ERC 2025 <b>3. şoktan sonra</b> adrenalin verilmesini önerir.', '<b>First adrenaline in shockable rhythm:</b> AHA 2025 advises after the <b>2nd shock</b>; ERC 2025 advises after the <b>3rd shock</b>.') + c('aha2025', 'erc2025'),
        L('<b>Adrenalin aralığı:</b> AHA 2025 <b>3–5 dakikada</b> bir, ERC 2025 <b>4 dakikada</b> bir tekrarlar.', '<b>Adrenaline interval:</b> AHA 2025 repeats every <b>3–5 min</b>; ERC 2025 every <b>4 min</b>.') + c('aha2025', 'erc2025'),
        L('<b>Hiperkalemik arrest:</b> ERC 2025, 2021 önerisini değiştirerek arrest sırasında <b>kalsiyum ve bikarbonat verilmemesini</b>, insülin + glukoz ve kısa etkili β₂-agonist kullanılmasını önerir. AHA 2025 kalsiyum, bikarbonat ve insülin + glukozun yararını <b>belirsiz</b> (sınıf 2b) bulur, inhale β₂-agonisti önermez. SPA perioperatif hiperkalemi listesi ise kalsiyum klorür 20 mg/kg veya glukonat 60–100 mg/kg içerir.', '<b>Hyperkalaemic arrest:</b> ERC 2025, changing its 2021 advice, says <b>not to give calcium or bicarbonate</b> during arrest and to use insulin + glucose and a short-acting β₂-agonist. AHA 2025 rates the benefit of calcium, bicarbonate and insulin + glucose as <b>uncertain</b> (class 2b) and does not recommend inhaled β₂-agonists. The SPA perioperative hyperkalaemia checklist includes calcium chloride 20 mg/kg or gluconate 60–100 mg/kg.') + c('erc2025', 'ahaozel', 'spa'),
      ])}

      <h2 id="kaynaklar">{L('Kaynaklar', 'References')}</h2>
      <ol class="ref-list">{refs}</ol>
      <p class="last-links"><a class="btn btn-ghost" href="../erc-2025-als/">{L('ERC 2025 Erişkin ALS', 'ERC 2025 Adult ALS')}{icon("arrow-right")}</a> <a class="btn btn-ghost" href="../last-protokolu/">{L('LAST Protokolü', 'LAST Protocol')}{icon("arrow-right")}</a> <a class="btn btn-ghost" href="../malign-hipertermi/">{L('Malign Hipertermi', 'Malignant Hyperthermia')}{icon("arrow-right")}</a> <a class="btn btn-ghost" href="../">{L('Tüm kılavuzlar', 'All guidelines')}{icon("arrow-right")}</a></p>
    </div>'''
    return head(f'{title} — Anestezim', lead, root, 'kilavuzlar/pediatrik-intraoperatif-arrest/') + nav(root, 'kilavuzlar') + f'''
<main id="icerik">
<header class="page-hero anes">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="../../">{L('Ana sayfa', 'Home')}</a>{icon("chevron-right")}<a href="../">{L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms')}</a>{icon("chevron-right")}<span aria-current="page">{E(title)}</span></nav>
    <span class="eyebrow">{L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms')}</span>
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
''' + footer(root)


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
          <div class="giris g-bz">
            <div class="pd-f"><label for="bz-yas">Yaş <i>yıl</i></label><input id="bz-yas" inputmode="decimal" autocomplete="off" value="45" placeholder="45"></div>
            <div class="pd-f"><label for="bz-kilo">Kilo <i>kg</i></label><input id="bz-kilo" inputmode="decimal" autocomplete="off" value="75" placeholder="75"></div>
            <div class="pd-f"><label for="bz-kre">Kreatinin <i>mg/dL</i></label><input id="bz-kre" inputmode="decimal" autocomplete="off" placeholder="1,0"></div>
            <div class="pd-f"><span>Cinsiyet</span><div id="bz-cins"></div></div>
          </div>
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
    ('Resource Glutamin', 20, 5, 'saşe', 'module', 'Saşe başına değer'),
    ('Nutrison Multi Fibre', 1.03, 0.04, 'cc', 'enteral', 'Lifli'),
    ('Nutrivigor', 1.5, 0.09, 'cc', 'oral', 'Yüksek proteinli'),
    ('Ensure Plus', 1.5, 0.0625, 'cc', 'oral', 'Yüksek kalorili'),
    ('Fresubin Hepa', 1.3, 0.04, 'cc', 'enteral', 'Hepatik'),
    ('Impact Glutamin', 1.13, 0.063, 'cc', 'enteral', 'İmmünonütrisyon'),
    ('Resource Diyabet', 1, 0.07, 'cc', 'oral', 'Diyabetik'),
    ('Vital', 1.5, 0.067, 'cc', 'enteral', 'Peptid bazlı'),
    ('Resource Energy', 1.5, 0.056, 'cc', 'oral', 'Yüksek kalorili'),
    ('Nutrison', 1, 0.04, 'cc', 'enteral', 'Standart'),
    ('Osmolite', 1, 0.04, 'cc', 'enteral', 'Standart izotonik'),
    ('Jevity Plus', 1.2, 0.0555, 'cc', 'enteral', 'Lifli'),
]

# Belgesi doğrulanmış ek ürünler. Tüp mamalarının değerleri mama seçimi tablosundan okunur (tek kaynak).
_MAMA = {u[0]: u for _, _, us in mama_secimi.URUNLER for u in us}
for _ad, _not in [('Nutrison Protein Plus', 'Yüksek proteinli'), ('Nutrison Protein Plus Multi Fibre', 'Yüksek proteinli, lifli'),
                  ('Nutrison Energy', 'Enerji yoğun'), ('Jevity', 'Lifli'), ('Isosource Standard Fibre', 'Lifli'), ('Isosource Protein', 'Yüksek proteinli'),
                  ('Isosource Energy', 'Enerji yoğun'), ('Ensure TwoCal', 'Enerji yoğun'), ('Fresubin 1800 Complete', 'Yüksek proteinli'),
                  ('Novasource GI Control', 'Çözünür lifli'), ('Glucerna Select', 'Diyabetik'), ('Nutrison Advanced Diason', 'Diyabetik'),
                  ('Nutrison Advanced Diason Low Energy', 'Diyabetik, düşük enerjili'), ('Diben', 'Diyabetik'), ('Novasource Diabetes', 'Diyabetik'),
                  ('Nutrison Advanced Peptisorb', 'Peptid bazlı'), ('Impact Enteral', 'İmmünonütrisyon'), ('Reconvan', 'İmmünonütrisyon'),
                  ('Nutrison Advanced Cubison', 'Yara iyileşmesi')]:
    BESLENME_URUNLERI.append((_ad, round(_MAMA[_ad][1] / 100, 4), round(_MAMA[_ad][2] / 100, 4), 'cc', 'enteral', _not))
BESLENME_URUNLERI += [
    ('Pulmocare', 1.51, 0.0625, 'cc', 'enteral', 'Pulmoner'),
    ('Fortimel Compact Protein', 2.4, 0.144, 'cc', 'oral', 'Yüksek proteinli'),
    ('Fortimel Energy Multi Fibre', 1.54, 0.06, 'cc', 'oral', 'Yüksek kalorili, lifli'),
    ('Cubitan', 1.24, 0.088, 'cc', 'oral', 'Yara iyileşmesi'),
    ('Diasip', 1.04, 0.049, 'cc', 'oral', 'Diyabetik'),
    ('Fresubin Energy Drink / Energy Fibre', 1.5, 0.056, 'cc', 'oral', 'Yüksek kalorili'),
    ('Fresubin 2 kcal Drink / 2 kcal Fibre', 2.0, 0.1, 'cc', 'oral', 'Yüksek kalorili, proteinli'),
    ('Diben Drink', 1.5, 0.075, 'cc', 'oral', 'Diyabetik'),
    ('Resource Protein', 1.25, 0.094, 'cc', 'oral', 'Yüksek proteinli'),
    ('Resource 2.0 Fibre', 2.0, 0.09, 'cc', 'oral', 'Enerji yoğun, lifli'),
    ('Ensure Plus Fibre', 1.55, 0.0625, 'cc', 'oral', 'Lifli'),
    ('Impact Oral (toz, 74 g)', 303, 18, 'saşe', 'oral', 'İmmünonütrisyon'),
    ('Fresubin YOcrème (125 g)', 187.5, 9.4, 'kap', 'oral', 'Yüksek proteinli krema'),
    ('Fresubin Protein Powder', 3.6, 0.87, 'g', 'module', 'Protein tozu, gram başına'),
    ('Protifar', 3.68, 0.872, 'g', 'module', 'Protein tozu, gram başına'),
    ('Resource whey protein', 3.62, 0.88, 'g', 'module', 'Protein tozu, gram başına'),
]
# Hesaplayıcının ürün belgeleri
BESLENME_BELGE = [(ad, url) for ad, url in mama_secimi.URUN_KAYNAK.values()] + [
    (protein_secimi.KAYNAK[k][0], protein_secimi.KAYNAK[k][1]) for k in ('fkpp', 'protifar', 'resource', 'rglut')] + [
    ('Abbott ES, Pulmocare', 'https://dam.abbott.com/es-es/nutrition/e/Nutricion%20(adulta%20e%20infantil)%20-%20Dietas%20estandar%20por%20patologia%20-%20EPOC%20Fibrisis%20quistica%20-%20PULMOCARE.pdf'),
    ('Abbott IE 2019, Ensure Plus Fibre', 'https://www.abbottnutrition.ie/downloads/Ensure-Plus-Fibre-datasheet-HCP-version-9-October-2019.pdf'),
    ('Nutricia PT 2025 (Fortimel, Cubitan, Diasip)', 'https://nutricia.pt/wp-content/uploads/2025/11/08_Vademecum-Completo-2025_Setembro.pdf'),
    ('Fresenius Kabi 2025 (Fresubin, Diben Drink)', 'https://www.fresenius-kabi.com/content/dam/fresenius-kabi/at-homecare/documents/enterale-folder/OE-300445-Trink-Sonden-Pulverprodukte-RZ_250305_web.pdf.coredownload.pdf'),
    ('Nestlé SG, Resource Protein', 'https://www.nestlehealthscience.sg/brands/resource/resource-protein-200ml'),
    ('Nestlé UK 2023, Resource 2.0 Fibre', 'https://www.nestlehealthscience.co.uk/sites/default/files/2023-10/FS_NESTLE_RESOURCE_2.0_FIBRE.pdf'),
    ('Nutricia TR, Fortimel Energy Multi Fibre', 'https://www.nutricia.com.tr/urun/detay/fortimel-energy-multi-fibre'),
    ('Nestlé CH 2025, Oral Impact', 'https://www.nestlehealthscience.ch/sites/default/files/2025-07/Oral_Impact_DE.pdf'),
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
     'Ürün değerleri üretici belgelerindendir; bir kısmı yurt dışı belgesidir ve Türkiye etiketi farklı olabilir. Güncel değer için ürün etiketine bakın. Listede olmayan ya da değeri farklı bir ürün için "Diğer ürün" satırını kullanın.', []),
]

def ybu_kalori_protein_page():
    def num(v):
        return ('%g' % v).replace('.', ',')
    def row(i, ad, kc, pr, birim, note):
        step = {'cc': 50, 'g': 5}.get(birim, 1)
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
        refs = refs or [(ad, url, 'belge') for ad, url in BESLENME_BELGE]
        kaynak += '<ul class="kp-ref">' + ''.join(f'<li>{E(c)} <a href="{u}" target="_blank" rel="noopener noreferrer">{E(l)}</a></li>' for c, u, l in refs) + '</ul>'
    body = f"""    <div id="kp" class="kp">
      <div class="kp-col">
        <section class="card" aria-labelledby="kp-u-h">
          <div class="kp-bas"><h2 id="kp-u-h">Alınan ürünler <span class="kp-say" id="kp-say"></span></h2><button type="button" class="btn btn-ghost" data-kp-sifirla>Sıfırla</button></div>
          <p class="muted small">Miktar girilen her ürün hesaba katılır. Kalori = birim başına kalori × miktar; protein = birim başına protein × miktar. − / + düğmeleri cc'de 50, gramda 5, saşe ve kapta 1 basamak değiştirir.</p>
          <div class="field kp-ara"><label for="kp-ara">Ürün ara</label><input id="kp-ara" type="search" autocomplete="off" placeholder="örn. Nutrison, diyabetik, protein"></div>
          <p class="muted small" id="kp-yok" role="status" hidden>Eşleşen ürün yok. Aşağıdaki “Diğer ürün” satırını kullanabilirsiniz.</p>
          {gruplar}{diger}
        </section>
      </div>
      <div class="kp-col kp-yan">
        <section class="card" aria-labelledby="kp-h-h">
          <h2 id="kp-h-h">Hasta ve hedef</h2>
          <div class="giris g-kp">
            <div class="pd-f"><label for="kp-kilo">Kilo <i>kg</i></label><input id="kp-kilo" inputmode="decimal" autocomplete="off" value="70"></div>
            <div class="pd-f"><label for="kp-boy">Boy <i>cm</i></label><input id="kp-boy" inputmode="decimal" autocomplete="off" value="170"></div>
            <div class="pd-f"><span id="kp-c-l">Cinsiyet</span>
              <div class="seg" role="group" aria-labelledby="kp-c-l"><button type="button" data-cins="male" aria-pressed="true">Erkek</button><button type="button" data-cins="female" aria-pressed="false">Kadın</button></div></div>
          </div>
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
    <div class="kp-alt-bar" id="kp-alt" role="group" aria-label="Günlük toplam" inert><span><small>Kalori</small><b id="kp-alt-kc">0 kcal</b></span><span><small>Protein</small><b id="kp-alt-pr">0 g</b></span><a href="#kp-o-h">Özet</a></div>
    <aside class="callout warn"><strong>Hasta verisi cihazınızdan çıkmaz.</strong> Hesap tamamen tarayıcınızda yapılır; girdiğiniz bilgiler sunucuya gönderilmez ve kaydedilmez.</aside>
    <p><a class="btn btn-ghost" href="../ybu-mama-secimi/">Hangi hastaya hangi mama? YBÜ’de Mama Seçimi{icon("arrow-right")}</a> <a class="btn btn-ghost" href="../ybu-protein-amino-asit/">Protein ve amino asit seçimi{icon("arrow-right")}</a></p>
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
# Kılavuzların İngilizce başlık ve açıklamaları (/en/kilavuzlar/). PDF belgelerin kendisi Türkçedir; sayfada belirtilir.
KILAVUZ_EN = {
    'morbid-obezite-anestezi-ilac-dozlari.pdf': ('Anaesthetic Drug Dosing and Selection in Morbid Obesity', 'TBW, IBW, LBW and AdjBW weight scalars, induction/maintenance/adjuvant drug doses, preoxygenation and ventilation principles.'),
    'yasli-hastalarda-farmakokinetik-ve-farmakodinamik.pdf': ('Pharmacokinetic and Pharmacodynamic Changes in Older Patients', 'ADME changes in geriatric patients, target-organ sensitivity and a dose-adjustment table for the main anaesthetic drugs.'),
    'santral-antikolinerjik-sendrom-tani-tedavi.pdf': ('Central Anticholinergic Syndrome (CAS): Diagnosis and Treatment', 'Aetiology of perioperative CAS, hyperactive/hypoactive clinical features, the physostigmine antidote protocol and contraindications.'),
    'noroaksiyel-anestezide-komorbiditeye-gore-sivi-hemodinami.pdf': ('Fluid and Haemodynamic Management in Neuraxial Anaesthesia by Comorbidity', '4T aetiology, uterotonic/tranexamic acid doses, choice of regional/general anaesthesia, massive transfusion and fibrinogen target.'),
    'perioperatif-hipotermi-ve-titreme-tedavisi.pdf': ('Inadvertent Perioperative Hypothermia, Complications and Treatment of Shivering', 'Pre-warming and active warming protocol, complications of hypothermia and stepwise treatment of postoperative shivering.'),
    'ybu-padis-rehberi-agri-ajitasyon-sedasyon-deliryum.pdf': ('ICU PADIS Guide: Pain, Agitation, Sedation and Delirium', 'The 5 core components of PADIS, the ABCDEF bundle, RASS target range, analgosedation and delirium management.'),
    'ybu-postoperatif-enteral-beslenme-gastrik-intolerans.pdf': ('Enteral Nutrition and Gastric Intolerance in the ICU and after Surgery', 'Early enteral nutrition, calorie/protein targets, postoperative feeding rules and a stepwise GRV/GFI treatment protocol.'),
    'mekanik-ventilasyon-basinclari-driving-pressure-peep.pdf': ('Airway Pressures (Ppeak, Pplat), Driving Pressure and PEEP Titration', 'Differential diagnosis of Ppeak and Pplat, calculating driving pressure (ΔP < 15 cmH2O) and individualised PEEP titration methods.'),
    '2024-yeni-kuresel-ards-tani-kriterleri.pdf': ('2024 New Global Definition of ARDS', 'PaO2/FiO2, SpO2/FiO2 and lung ultrasound (LUS) diagnostic criteria for intubated, non-intubated (HFNO/NIV) and resource-limited groups.'),
    'malign-hipertermi-guncel-kilavuz-ozeti.pdf': ('Malignant Hyperthermia (MH): Summary of Current Guidelines', 'Triggers, early/late clinical signs, dantrolene dosing scheme, secondary complications and MH susceptibility testing (IVCT/genetic).'),
    'zor-havayolu-ve-zor-entubasyon-kilavuzu.pdf': ('Difficult Airway and Difficult Intubation', 'Predictors of difficult intubation, the LEMON score, Plan A–D algorithm, eFONA and awake intubation/extubation strategy.'),
    'lokal-anestezik-sistemik-toksisitesi-last-yonetimi.pdf': ('Management of Local Anaesthetic Systemic Toxicity (LAST)', 'CNS/cardiovascular signs, modifications for seizures and arrest, 20% intravenous lipid emulsion dosing table and post-resuscitation monitoring.'),
    'preeklampsi-tani-tedavi-ve-anestezi-yonetimi.pdf': ('Pre-eclampsia: Diagnostic Criteria, Treatment and Anaesthetic Management', 'Criteria for severe pre-eclampsia, antihypertensive and magnesium sulphate protocol, platelet threshold and choice of neuraxial/general anaesthesia.'),
    'akciger-volumleri-kapasiteleri-ve-spirogram-grafigi.pdf': ('Lung Volumes, Capacities and the Spirogram', 'The 4 basic lung volumes, 4 lung capacities, the spirogram, normal values and obstructive/restrictive changes.'),
    'intrakraniyal-cerrahide-preoperatif-intraoperatif-yonetim.pdf': ('Preoperative and Intraoperative Management in Intracranial Surgery', 'CPP/MAP and PaCO2 targets, choice of TIVA/inhalational anaesthesia, osmotherapy (mannitol/hypertonic saline) and management of venous air embolism.'),
    'masif-transfuzyon-protokolu-mtp-ve-replasman.pdf': ('Massive Transfusion Protocol (MTP) and Replacement', 'MTP activation thresholds, 1:1:1 blood component replacement, fibrinogen/TXA targets and ABO switching rules after emergency group O.'),
    'kan-transfuzyon-reaksiyonlari-ve-acil-yonetim.pdf': ('Blood Transfusion Reactions and Emergency Management', 'Acute and delayed transfusion reactions, differentiating TRALI from TACO and the BSH first-5-steps response protocol.'),
    'kardiyak-performans-belirleyicileri-ve-hemodinamik-yonetim.pdf': ('Determinants of Cardiac Performance and Haemodynamic Guide', 'CO/CI/SV/EF formulas, preload/afterload/contractility/lusitropy targets and dynamic fluid responsiveness tests (PPV, SVV, PLR, EEOT).'),
    'postpartum-kanama-ve-obstetrik-anestezi.pdf': ('Postpartum Haemorrhage (PPH): Definition, Treatment and Anaesthetic Management', '4T aetiology, uterotonic/tranexamic acid doses, choice of regional/general anaesthesia, massive transfusion and fibrinogen target.'),
    'ybu-weaning-mekanik-ventilasyondan-ayirma.pdf': ('Weaning from Mechanical Ventilation in the ICU', 'WIND classification, SBT readiness and failure criteria, cuff leak test and post-extubation HFNO/NIV support.'),
}

def kilavuz_l(k):
    """Kılavuz kaydının o anki dildeki kopyası (başlık ve açıklama)."""
    if LANG != 'en' or k['dosya'] not in KILAVUZ_EN:
        return k
    b, a = KILAVUZ_EN[k['dosya']]
    return dict(k, baslik=b, aciklama=a)

KONU_EN = {'Anesteziyoloji': 'Anaesthesiology', 'Yoğun Bakım': 'Intensive Care', 'Diğer': 'Other'}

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
        k = kilavuz_l(k)
        meta = ' · '.join(E(str(v)) for v in (k.get('kaynak'), k.get('yil'), size(k['dosya'])) if v)
        return (f'<a class="guide" href="pdf/{E(k["dosya"])}" target="_blank" rel="noopener" data-q="{E(" ".join(str(v) for v in k.values()))}">'
                f'<span class="g-ic">{icon("file-text")}<small>PDF</small></span>'
                f'<span class="g-tx"><b>{E(k["baslik"])}</b>{f"<small>{meta}</small>" if meta else ""}{f"<span>{E(k['aciklama'])}</span>" if k.get("aciklama") else ""}</span>'
                f'{icon("arrow-up-right", "ic go")}</a>')
    if KILAVUZLAR:
        flt = f'''<div class="filter"><label class="sr-only" for="flt">{L('Kılavuzlarda ara', 'Search guidelines')}</label>{icon("search")}<input id="flt" type="search" placeholder="{L('Kılavuz adı, kaynak, yıl veya konu yazın (örn. PADIS, ARDS, SOBA)…', 'Type a title, source, year or topic (e.g. PADIS, ARDS, SOBA)…')}" autocomplete="off" spellcheck="false"><button class="clear" type="button" aria-label="{L('Aramayı temizle', 'Clear search')}">{icon("x")}</button></div>'''
        empty = f'''<div class="empty" aria-live="polite"><span class="e-ic">{icon("search")}</span><h3>{L('“<span data-q-echo></span>” için kılavuz bulunamadı', 'No guidelines found for “<span data-q-echo></span>”')}</h3><p>{L('Farklı bir anahtar kelime deneyin veya tüm kılavuzları görmek için filtreyi temizleyin.', 'Try a different keyword, or clear the filter to see all guidelines.')}</p><button class="btn btn-ghost" type="button" data-clear-filter>{L('Filtreyi temizle', 'Clear filter')}</button></div>'''
        note = L('', '<aside class="callout" role="note"><strong>Documents in Turkish.</strong> The PDF documents are in Turkish; titles and summaries are shown here in English.</aside>')
        alg = (f'<div class="g-group"><h2>{L("Algoritmalar", "Algorithms")}</h2><div class="guides">'
               f'<a class="guide" href="last-protokolu/" data-q="{L("LAST Protokolü lokal anestezik sistemik toksisitesi lipid emülsiyonu algoritma ASRA ERC", "LAST Protocol local anaesthetic systemic toxicity lipid emulsion algorithm ASRA ERC")}">'
               f'<span class="g-ic">{icon("siren")}<small>{L("Sayfa", "Page")}</small></span>'
               f'<span class="g-tx"><b>{L("LAST Protokolü", "LAST Protocol")}</b><small>ASRA 2020 · Association of Anaesthetists 2023 · ERC 2025 · AHA 2025</small>'
               f'<span>{L("Lokal anestezik sistemik toksisitesi: tanı, ilk müdahale, nöbet ve aritmi yönetimi, %20 lipid emülsiyonu dozlarının kılavuzlara göre karşılaştırması, izlem ve bildirim.", "Local anaesthetic systemic toxicity: recognition, first response, seizure and arrhythmia management, 20% lipid emulsion doses compared by guideline, monitoring and reporting.")}</span></span>'
               f'{icon("arrow-right", "ic go")}</a>'
               f'<a class="guide" href="erc-2025-als/" data-q="{L("ERC 2025 erişkin ileri yaşam desteği ALS İYD kardiyak arrest KPR resüsitasyon algoritma defibrilasyon adrenalin amiodaron taşikardi bradikardi", "ERC 2025 adult advanced life support ALS cardiac arrest CPR resuscitation algorithm defibrillation adrenaline amiodarone tachycardia bradycardia")}">'
               f'<span class="g-ic">{icon("heart-pulse")}<small>{L("Sayfa", "Page")}</small></span>'
               f'<span class="g-tx"><b>{L("ERC 2025 Erişkin İleri Yaşam Desteği", "ERC 2025 Adult Advanced Life Support")}</b><small>European Resuscitation Council · Resuscitation 2025</small>'
               f'<span>{L("ALS algoritması, arrestte ilaç dozları, geri döndürülebilir nedenler (4H–4T), defibrilasyon, havayolu, periarrest taşiaritmi ve bradikardi; tablolarla Türkçe özet.", "ALS algorithm, drug doses in cardiac arrest, reversible causes (4 Hs and 4 Ts), defibrillation, airway, peri-arrest tachyarrhythmia and bradycardia; summarised in tables.")}</span></span>'
               f'{icon("arrow-right", "ic go")}</a>'
               f'<a class="guide" href="malign-hipertermi/" data-q="{L("Malign hipertermi MH kriz algoritma dantrolen EMHG MHAUS JSA hiperkalemi soğutma", "Malignant hyperthermia MH crisis algorithm dantrolene EMHG MHAUS JSA hyperkalaemia cooling")}">'
               f'<span class="g-ic">{icon("thermometer")}<small>{L("Sayfa", "Page")}</small></span>'
               f'<span class="g-tx"><b>{L("Malign Hipertermi", "Malignant Hyperthermia")}</b><small>EMHG 2024 · MHAUS · JSA 2025</small>'
               f'<span>{L("Malign hipertermi krizinde adım adım algoritma: tanı ve ayırıcı tanı, dantrolen dozları, soğutma, hiperkalemi, asidoz ve aritmi tedavisi, yoğun bakım izlemi, nüks ve sevk.", "Step-by-step algorithm for a malignant hyperthermia crisis: recognition and differential diagnosis, dantrolene doses, cooling, hyperkalaemia, acidosis and arrhythmia treatment, ICU monitoring, recrudescence and referral.")}</span></span>'
               f'{icon("arrow-right", "ic go")}</a>'
               f'<a class="guide" href="pediatrik-intraoperatif-arrest/" data-q="{L("Pediatrik intraoperatif kardiyak arrest PALS PLS PeRLS çocuk bebek KPR adrenalin amiodaron defibrilasyon laringospazm", "Paediatric pediatric intraoperative cardiac arrest PALS PLS PeRLS child infant CPR adrenaline epinephrine amiodarone defibrillation laryngospasm")}">'
               f'<span class="g-ic">{icon("baby")}<small>{L("Sayfa", "Page")}</small></span>'
               f'<span class="g-tx"><b>{L("Pediatrik İntraoperatif Kardiyak Arrest", "Paediatric Intraoperative Cardiac Arrest")}</b><small>AHA 2025 PALS · ERC 2025 PLS · PeRLS 2025</small>'
               f'<span>{L("Ameliyathanede pediatrik arrest algoritması: yaşa göre KPR hedefleri, adrenalin/amiodaron ve defibrilasyon dozları, perioperatif nedenler ve ROSC sonrası bakım.", "Paediatric arrest algorithm in the operating room: age-specific CPR targets, adrenaline/amiodarone and defibrillation doses, perioperative causes and post-ROSC care.")}</span></span>'
               f'{icon("arrow-right", "ic go")}</a></div></div>')
        body = note + flt + alg + ''.join(f'<div class="g-group"><h2>{E(KONU_EN.get(kn, kn) if LANG == "en" else kn)}</h2><div class="guides">{"".join(card(k) for k in KILAVUZLAR if k.get("konu", "Diğer") == kn)}</div></div>' for kn in konular) + empty
    else:
        body = f'''<div class="g-empty">
        <span class="e-ic">{icon("book-open")}</span>
        <h2>{L('Bu bölümde şu an belge yok', 'There are no documents in this section yet')}</h2>
        <p>{L('Hesaplayıcılara ve klinik skorlara ana başlıklardan ulaşabilirsiniz.', 'You can reach the calculators and clinical scores from the main sections.')}</p>
        <a class="btn btn-ghost" href="../anestezi/">{L('Hesaplayıcılara göz atın', 'Browse calculators')}{icon("arrow-right")}</a>
      </div>'''
    lead = L('Anesteziyoloji ve yoğun bakım kılavuzları, PDF olarak tek yerde.', 'Anaesthesiology and intensive care guidance documents, as PDFs in one place.')
    return head(L('Kılavuzlar ve Algoritmalar — Anestezim', 'Guidelines and Algorithms — Anestezim'), lead, root, 'kilavuzlar/') + nav(root, 'kilavuzlar') + f'''
<main id="icerik">
<header class="page-hero anes">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="../">{L('Ana sayfa', 'Home')}</a>{icon("chevron-right")}<span aria-current="page">{L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms')}</span></nav>
    <span class="eyebrow">{L('Kaynaklar', 'Resources')}</span>
    <h1>{L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms')}</h1>
    <p class="lead">{E(lead)}</p>
  </div>
</header>
<section aria-label="{L('Kılavuz listesi', 'Guideline list')}">
  <div class="container kilavuzlar">
      {body}
  </div>
</section>
</main>
''' + footer(root)

# ---------------------------------------------------------------- İletişim ve Gizlilik
# Hukuki metinde yalnızca bilinen gerçekler yazılır: yeni kişi, kurum, adres veya e-posta eklemeyin.
ILETISIM_EPOSTA = 'eneshopan@outlook.com'
POLITIKA_TARIHI = '22 Aralık 2026'
KOSULLAR_TARIHI = ('28 Aralık 2026', '28 December 2026')

def info_page(slug, title, eyebrow, lead, body):
    root = '../'
    return head(f'{title} — Anestezim', lead, root, slug + '/') + nav(root, slug) + f'''
<main id="icerik">
<header class="page-hero anes">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="../">{L('Ana sayfa', 'Home')}</a>{icon("chevron-right")}<span aria-current="page">{E(title)}</span></nav>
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
    if LANG == 'en':
        body = f'''    <div class="cta-band">
      <div>
        <h2>Get in touch for questions and collaboration</h2>
        <p>You can send an email with suggestions, bug reports, content corrections and collaboration requests.</p>
      </div>
      <div class="contact">
        <div class="c-item"><small>Email</small><a href="mailto:{m}">{m}</a></div>
      </div>
    </div>
    <aside class="callout warn" role="note"><strong>No medical advice is given.</strong>This channel is not for patient assessment or treatment advice. Please do not include any information that could identify a patient (name, national ID number, record number, images, etc.) in your email. In an emergency, call your local emergency number (112 in Türkiye).</aside>
    <h2>When reporting an error or correction</h2>
    <ul>
      <li>the name or address (URL) of the calculator or page,</li>
      <li>the values you entered and the result you expected,</li>
      <li>the source you rely on, if any (guideline, article, DOI)</li>
    </ul>
    <p>helps us review it faster.</p>
    <p>You can use the same address for requests about your personal data; details are on the <a href="../gizlilik/">Privacy and Cookie Policy</a> page.</p>'''
        return info_page('iletisim', 'Contact', 'Get in touch', 'Email address for suggestions, corrections and collaboration requests.', body)
    return info_page('iletisim', 'İletişim', 'Bize ulaşın', 'Öneri, düzeltme ve iş birliği talepleri için e-posta adresi.', body)

def hakkinda_page():
    """Yazar ve içerik ilkeleri. Kişisel bilgiler Enes'in kendi verdiği bilgilerdir (28.12.2026); vermediği bilgi eklenmez."""
    m, n = ILETISIM_EPOSTA, len(calc_entries())
    if LANG == 'en':
        body = f'''    <h2>Who publishes this site?</h2>
    <p>I am Dr. Enes Hopan, a resident physician at Karadeniz Technical University (KTÜ) Faculty of Medicine in Trabzon, Türkiye. As of December 2026 I am close to completing the fifth year of my residency.</p>
    <p>I publish Anestezim.com personally. It is not an official publication of the university, a hospital or a professional society, and it does not represent the views of any institution.</p>

    <h2>What is the site for?</h2>
    <p>In the operating theatre and intensive care, doses, infusion rates and scores have to be worked out quickly, often from sources scattered across books, articles and product information. The site brings these together in one place, free of charge and without registration: {n} calculators and scores, algorithm summaries, drug preparation and dose pages, and a list of guidelines. It is written for physicians and other healthcare professionals.</p>

    <h2>How is the content prepared?</h2>
    <ul>
      <li><strong>Sources:</strong> peer-reviewed journal articles, guidelines of professional societies, and the official product information of drugs and devices.</li>
      <li><strong>References are visible:</strong> clinical pages list the publications they rely on, with a DOI or PubMed link where one exists, so that you can check the original.</li>
      <li><strong>References are checked:</strong> bibliographic details are compared with PubMed, Crossref or the publisher’s record. A figure or source that cannot be verified is left out, or the page states that it could not be verified.</li>
      <li><strong>Limitations are stated:</strong> under each calculator there is a note on when it is used, how the result is interpreted and where it can mislead.</li>
      <li><strong>Drawings:</strong> the anatomical and explanatory figures are drawn for this site; they are not copied from other publications.</li>
    </ul>
    <p>The content has not been through independent peer review. When a guideline and this site differ, the current guideline and your institution’s protocol take precedence.</p>

    <h2>Corrections and updates</h2>
    <p>If you notice an error, please write to <a href="mailto:{m}">{m}</a> with the address of the page and, if possible, the source you rely on. Confirmed errors are corrected on the page concerned.</p>

    <h2>Advertising and independence</h2>
    <p>The site may be supported by advertising delivered through Google AdSense. Advertisers have no influence on the content, and drug or device brand names are given only to identify products. Details are in the <a href="../gizlilik/">Privacy and Cookie Policy</a>.</p>

    <h2>Before you use it</h2>
    <p>The tools are for decision support; they are not an approved medical device. Please read the <a href="../kullanim-kosullari/">Terms of Use and Medical Disclaimer</a>.</p>'''
        return info_page('hakkinda', 'About', 'Dr. Enes Hopan', 'Who publishes Anestezim.com, what it is for, and how its content is prepared.', body)
    body = f'''    <h2>Siteyi kim yayımlıyor?</h2>
    <p>Ben Dr. Enes Hopan. Karadeniz Teknik Üniversitesi (KTÜ) Tıp Fakültesi’nde asistan doktorum. Aralık 2026 itibarıyla asistanlığımın 5. yılını tamamlamak üzereyim.</p>
    <p>Anestezim.com’u kişisel olarak yayımlıyorum. Site; üniversitenin, bir hastanenin ya da bir meslek derneğinin resmî yayını değildir ve hiçbir kurumun görüşünü temsil etmez.</p>

    <h2>Site ne işe yarar?</h2>
    <p>Ameliyathanede ve yoğun bakımda doz, infüzyon hızı ve skorların hızla hesaplanması gerekir; bunların dayandığı bilgiler ise çoğu zaman kitaplara, makalelere ve ürün bilgilerine dağılmış durumdadır. Site bunları ücretsiz ve üyeliksiz olarak tek yerde toplar: {n} hesaplayıcı ve skor, algoritma özetleri, ilaç hazırlama ve doz sayfaları, kılavuz listesi. İçerik hekimler ve diğer sağlık çalışanları için yazılmıştır.</p>

    <h2>İçerik nasıl hazırlanıyor?</h2>
    <ul>
      <li><strong>Kaynaklar:</strong> hakemli dergi makaleleri, meslek derneklerinin kılavuzları, ilaç ve cihazların resmî ürün bilgileri.</li>
      <li><strong>Kaynakça açıktır:</strong> klinik sayfalar dayandıkları yayınları listeler; varsa DOI ya da PubMed bağlantısı verilir, böylece özgün metni kendiniz kontrol edebilirsiniz.</li>
      <li><strong>Künyeler doğrulanır:</strong> kaynak bilgileri PubMed, Crossref ya da yayıncının kaydıyla karşılaştırılır. Doğrulanamayan sayı ve kaynak yazılmaz ya da doğrulanamadığı sayfada belirtilir.</li>
      <li><strong>Sınırlar yazılır:</strong> her hesaplayıcının altında ne zaman kullanıldığını, sonucun nasıl yorumlandığını ve nerede yanıltabileceğini anlatan bir bölüm vardır.</li>
      <li><strong>Çizimler:</strong> anatomik ve açıklayıcı şekiller bu site için çizilmiştir; başka yayınlardan kopyalanmaz.</li>
    </ul>
    <p>İçerik bağımsız bir hakem değerlendirmesinden geçmemiştir. Güncel kılavuz ile site arasında fark olduğunda güncel kılavuz ve kurumunuzun protokolü esas alınmalıdır.</p>

    <h2>Düzeltme ve güncelleme</h2>
    <p>Bir hata fark ederseniz sayfanın adresini ve mümkünse dayandığınız kaynağı <a href="mailto:{m}">{m}</a> adresine yazın. Doğrulanan hatalar ilgili sayfada düzeltilir.</p>

    <h2>Reklam ve bağımsızlık</h2>
    <p>Site, Google AdSense üzerinden gösterilen reklamlarla desteklenebilir. Reklam verenlerin içerik üzerinde etkisi yoktur; ilaç ve cihaz marka adları yalnızca ürünü tanımlamak için yazılır. Ayrıntılar <a href="../gizlilik/">Gizlilik ve Çerez Politikası</a> sayfasındadır.</p>

    <h2>Kullanmadan önce</h2>
    <p>Araçlar karar destek amaçlıdır, onaylı bir tıbbi cihaz değildir. Lütfen <a href="../kullanim-kosullari/">Kullanım Koşulları ve Tıbbi Sorumluluk Reddi</a> sayfasını okuyun.</p>'''
    return info_page('hakkinda', 'Hakkında', 'Asistan Dr. Enes Hopan', 'Anestezim.com’u kim yayımlıyor, site ne işe yarıyor ve içerik nasıl hazırlanıyor?', body)

def kosullar_page():
    m = ILETISIM_EPOSTA
    if LANG == 'en':
        body = f'''    <p class="muted">Last updated: {KOSULLAR_TARIHI[1]}</p>
    <aside class="callout warn" role="note"><strong>Not for emergencies or personal medical advice.</strong> If you are a patient, consult your doctor about your own situation. In an emergency, call your local emergency number (112 in Türkiye).</aside>

    <h2>1. Scope</h2>
    <p>These terms apply to the use of anestezim.com and all its pages. The site is published by Dr. Enes Hopan. By using the site you are deemed to have accepted these terms; if you do not agree, please do not use the site.</p>

    <h2>2. Who is it for?</h2>
    <p>The content is prepared for physicians and other healthcare professionals who can assess the information within their own training and authority. It is not intended for patients to make decisions about their own treatment.</p>

    <h2>3. Medical disclaimer</h2>
    <ul>
      <li>The content is for general information and education. It does not replace examination, diagnosis, treatment or consultation, and does not create a physician–patient relationship.</li>
      <li>The calculators and scores are decision-support tools. They are not an approved medical device.</li>
      <li>Every result depends on the values entered. Check the units, weight, dilution and concentration, and verify the dose with a second source before giving a drug.</li>
      <li>Responsibility for clinical decisions lies with the healthcare professional who treats the patient. The current guideline, the product information and your institution’s protocol take precedence over the site.</li>
    </ul>

    <h2>4. Accuracy and availability</h2>
    <p>Care is taken to base the content on verifiable sources, but medical knowledge changes and errors can occur. No guarantee is given that the content is complete, up to date or free of error, or that the site will be available without interruption. To the extent permitted by law, no liability is accepted for loss arising from use of the site.</p>

    <h2>5. Patient information</h2>
    <p>Do not enter information that identifies a patient, such as a name, national identity number or file number, into the tools or send it by email. How data are processed is explained in the <a href="../gizlilik/">Privacy and Cookie Policy</a>.</p>

    <h2>6. Copyright and use of content</h2>
    <p>The original texts, drawings and software of the site may not be republished in bulk or presented as someone else’s work without permission. Short quotations with a link to the page are welcome. Rights in guidelines, articles, product names and trademarks belong to their respective owners; if you are a rights holder and object to any content, please write to us and it will be reviewed.</p>

    <h2>7. External links and advertising</h2>
    <p>The site links to journals, professional societies and other sites whose content it does not control. Advertising may be shown through Google AdSense; an advertisement does not mean that the product or service is recommended.</p>

    <h2>8. Changes and contact</h2>
    <p>These terms may be updated; the current version is published on this page. For questions, corrections and objections: <a href="mailto:{m}">{m}</a>. The Turkish version prevails if the two differ.</p>'''
        return info_page('kullanim-kosullari', 'Terms of Use and Medical Disclaimer', 'Legal information', 'What the site and its calculators can and cannot be used for.', body)
    body = f'''    <p class="muted">Son güncelleme: {KOSULLAR_TARIHI[0]}</p>
    <aside class="callout warn" role="note"><strong>Acil durumlar ve kişisel tıbbi danışmanlık için değildir.</strong> Hastaysanız kendi durumunuz için hekiminize danışın. Acil durumlarda 112’yi arayın.</aside>

    <h2>1. Kapsam</h2>
    <p>Bu koşullar anestezim.com ve tüm sayfalarının kullanımı için geçerlidir. Site Dr. Enes Hopan tarafından yayımlanır. Siteyi kullanmakla bu koşulları kabul etmiş sayılırsınız; kabul etmiyorsanız lütfen siteyi kullanmayın.</p>

    <h2>2. Site kimler içindir?</h2>
    <p>İçerik, bilgiyi kendi eğitim ve yetkisi içinde değerlendirebilecek hekimler ve diğer sağlık çalışanları için hazırlanır. Hastaların kendi tedavileri hakkında karar vermesi için tasarlanmamıştır.</p>

    <h2>3. Tıbbi sorumluluk reddi</h2>
    <ul>
      <li>İçerik genel bilgilendirme ve eğitim amaçlıdır; muayene, tanı, tedavi ve konsültasyonun yerini tutmaz, hekim–hasta ilişkisi kurmaz.</li>
      <li>Hesaplayıcılar ve skorlar karar destek araçlarıdır; onaylı bir tıbbi cihaz değildir.</li>
      <li>Her sonuç girilen değerlere bağlıdır. Birimi, kiloyu, sulandırmayı ve konsantrasyonu kontrol edin; ilaç uygulamadan önce dozu ikinci bir kaynaktan doğrulayın.</li>
      <li>Klinik kararın sorumluluğu hastayı tedavi eden sağlık çalışanındadır. Güncel kılavuz, ürün bilgisi ve kurumunuzun protokolü siteden önce gelir.</li>
    </ul>

    <h2>4. Doğruluk ve erişim</h2>
    <p>İçeriğin doğrulanabilir kaynaklara dayanmasına özen gösterilir; ancak tıbbi bilgi değişir ve hata olabilir. İçeriğin eksiksiz, güncel ya da hatasız olduğu ve siteye kesintisiz erişileceği garanti edilmez. Yasaların izin verdiği ölçüde, sitenin kullanımından doğan zararlardan sorumluluk kabul edilmez.</p>

    <h2>5. Hasta bilgileri</h2>
    <p>Araçlara hastayı tanımlayan bilgi (ad, T.C. kimlik no, dosya no gibi) girmeyin ve bunları e-postayla göndermeyin. Verilerin nasıl işlendiği <a href="../gizlilik/">Gizlilik ve Çerez Politikası</a> sayfasında açıklanır.</p>

    <h2>6. Telif hakkı ve içeriğin kullanımı</h2>
    <p>Sitenin özgün metinleri, çizimleri ve yazılımı izinsiz olarak topluca yeniden yayımlanamaz ve başkasının eseri gibi sunulamaz. Sayfaya bağlantı vererek kısa alıntı yapabilirsiniz. Kılavuzların, makalelerin, ürün adlarının ve markaların hakları sahiplerine aittir; hak sahibiyseniz ve bir içeriğe itirazınız varsa yazın, incelenir.</p>

    <h2>7. Dış bağlantılar ve reklam</h2>
    <p>Site; dergilere, meslek derneklerine ve içeriğini denetlemediği başka sitelere bağlantı verir. Google AdSense üzerinden reklam gösterilebilir; bir reklamın görünmesi o ürün ya da hizmetin önerildiği anlamına gelmez.</p>

    <h2>8. Değişiklikler ve iletişim</h2>
    <p>Bu koşullar güncellenebilir; geçerli sürüm bu sayfada yayımlanır. Soru, düzeltme ve itirazlar için: <a href="mailto:{m}">{m}</a>.</p>'''
    return info_page('kullanim-kosullari', 'Kullanım Koşulları ve Tıbbi Sorumluluk Reddi', 'Yasal bilgilendirme', 'Siteyi ve hesaplayıcıları hangi amaçla kullanabilirsiniz, sınırları nelerdir?', body)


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
    <div class="legal-scroll" role="region" aria-label="Çerez ve depolama tablosu" tabindex="0"><table class="legal-t">
      <thead><tr><th scope="col">Kategori</th><th scope="col">Ne için</th><th scope="col">Onay</th></tr></thead>
      <tbody>
        <tr><td>Zorunlu (tarayıcı depolaması)</td><td>Açık/koyu tema ve dil seçimi, çerez tercihiniz, hesaplayıcı ayarları; çevrimdışı kullanım için sayfaların tarayıcı önbelleğinde tutulması (service worker).</td><td>Gerekmez; sitenin çalışması için zorunludur ve sunucuya gönderilmez.</td></tr>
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
    if LANG == 'en':
        return info_page('gizlilik', 'Privacy and Cookie Policy', 'KVKK / GDPR', 'Which data are processed, what cookies are used for, and your rights.', gizlilik_en(m))
    return info_page('gizlilik', 'Gizlilik ve Çerez Politikası', 'KVKK / GDPR', 'Hangi verilerin işlendiği, çerezlerin ne için kullanıldığı ve haklarınız.', body)

POLITIKA_TARIHI_EN = '22 December 2026'

def gizlilik_en(m):
    """Gizlilik metninin İngilizce çevirisi. Hukuki açıdan bağlayıcı olan Türkçe metindir (sayfada belirtilir)."""
    onay = '<strong>only if you select “Accept” in the cookie notice</strong>'
    if ADSENSE_CLIENT:
        reklam = f'<p>Advertisements are shown on the site through Google AdSense. The AdSense script and advertising cookies are loaded {onay}. If you reject, the advertising script is never loaded and no feature of the site is restricted.</p>'
    else:
        reklam = f'<p>No advertisements are currently shown on the site. If advertising through Google AdSense starts in the future, the AdSense script and advertising cookies will be loaded {onay}. If you reject, the advertising script is never loaded and no feature of the site is restricted.</p>'
    return f'''    <p class="muted">Last updated: {POLITIKA_TARIHI_EN}</p>
    <aside class="callout" role="note"><strong>Translation.</strong> This is an English translation for convenience; in case of any discrepancy, the <a href="/gizlilik/" hreflang="tr" lang="tr">Turkish version</a> prevails.</aside>
    <p>This notice has been prepared to explain to visitors of anestezim.com how personal data are processed and how cookies are used, under the Turkish Personal Data Protection Law No. 6698 (KVKK) and the European Union General Data Protection Regulation (GDPR, 2016/679).</p>

    <h2>1. Data controller and contact</h2>
    <p>anestezim.com is published by Dr. Enes Hopan. For any questions and requests about this policy and your personal data: <a href="mailto:{m}">{m}</a>.</p>

    <h2>2. Information you enter into the calculators</h2>
    <p>The calculators and scores run in your browser. Values you enter, such as weight, laboratory values or drug information, are not sent to a server. For convenience the next time you use them, some tools store your settings and the last values you entered only in your own device’s browser storage; the site owner cannot access this information. You can delete it at any time by clearing your browser’s site data. Please do not enter any information that could identify a patient (name, ID number, etc.) into the tools.</p>

    <h2>3. Cookies and information stored in the browser</h2>
    <div class="legal-scroll" role="region" aria-label="Cookie and storage table" tabindex="0"><table class="legal-t">
      <thead><tr><th scope="col">Category</th><th scope="col">Purpose</th><th scope="col">Consent</th></tr></thead>
      <tbody>
        <tr><td>Essential (browser storage)</td><td>Light/dark theme and language choice, your cookie preference, calculator settings; keeping pages in the browser cache for offline use (service worker).</td><td>Not required; essential for the site to work and not sent to a server.</td></tr>
        <tr><td>Cookieless visit measurement</td><td>Measuring aggregate page views with Cloudflare Web Analytics.</td><td>Does not use cookies or browser storage.</td></tr>
        <tr><td>Advertising cookies</td><td>Showing and measuring Google AdSense advertisements.</td><td><strong>Only with your explicit consent.</strong> Off by default.</td></tr>
      </tbody>
    </table></div>
    <p>You can change your preference at any time.</p>
    <p><button class="btn btn-ghost" type="button" data-consent-open>Open cookie preferences</button></p>

    <h2>4. Advertising</h2>
    {reklam}
    <p>How Google uses information from sites that use its services: <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener noreferrer">policies.google.com/technologies/partner-sites</a>.</p>

    <h2>5. Service providers that run the site</h2>
    <ul>
      <li><strong>Hosting (GitHub Pages, GitHub Inc.):</strong> Pages are served through GitHub Pages. GitHub may log visitors’ IP addresses for security purposes.</li>
      <li><strong>Domain and measurement (Cloudflare):</strong> The domain’s DNS service and cookieless visit measurement are provided by Cloudflare. The measurement script transmits technical information such as the page address and browser type to produce aggregate statistics; it does not use cookies.</li>
      <li><strong>Optional account (Google Firebase):</strong> If you use the optional account feature of the Anaesthesia Assistant, your email address (or your Google sign-in details) is stored in Firebase Authentication, and your settings and infusion/vasoactive calculator preferences are stored in Cloud Firestore linked to your account. The patient card and patient-specific values are not sent to the cloud. You can delete your account and cloud data from the app’s settings screen.</li>
    </ul>
    <p>The servers of these service providers may be located outside Türkiye; the technical data above may therefore be processed abroad.</p>

    <h2>6. Purposes and legal bases of processing</h2>
    <ul>
      <li>Providing the site, its security and cookieless aggregate visit measurement: the legitimate interest of the data controller (KVKK Art. 5/2-f; GDPR Art. 6/1-f).</li>
      <li>Advertising cookies: your explicit consent (KVKK Art. 5/1; GDPR Art. 6/1-a). You can withdraw your consent at any time.</li>
      <li>Optional account: the service relationship established when you open the account (KVKK Art. 5/2-c; GDPR Art. 6/1-b).</li>
      <li>Replying to requests and messages you send by email: fulfilling your request.</li>
    </ul>

    <h2>7. Your rights</h2>
    <p>Under Article 11 of the KVKK, you have the right to learn whether your personal data are processed; to request information if they have been processed; to learn the purpose of processing and whether they are used in accordance with that purpose; to know the third parties in Türkiye or abroad to whom they are transferred; to request their rectification if they are incomplete or inaccurate; to request their erasure or destruction under the conditions in Article 7 of the KVKK and the notification of these operations to third parties to whom they were transferred; to object to an outcome against you arising from analysis exclusively by automated systems; and to claim compensation if you suffer damage due to unlawful processing.</p>
    <p>If you are covered by the GDPR, you also have the rights of access, rectification, erasure, restriction of processing, data portability and objection, and the right to withdraw consent you have given.</p>
    <p>You can send your requests to <a href="mailto:{m}">{m}</a>. Requests are answered within thirty days at the latest, in accordance with Article 13 of the KVKK. Your right to lodge a complaint with the Turkish Personal Data Protection Board or the data protection authority in your country is reserved.</p>

    <h2>8. Changes</h2>
    <p>This notice is updated as the services used on the site change. The current version is always published on this page; the date at the top shows the last update.</p>'''

# ---------------------------------------------------------------- Sık Sorulan Sorular (/sss/)
# Tıbbi cevaplarda yalnızca doğrulanmış kılavuz/yayın bilgisi yazılır ve her cevabın kaynağı gösterilir; kaynağı
# bulunamayan soru eklenmez. Sayısal değerler sitedeki araçların kendi kaynaklarıyla birebir aynıdır (blok zamanlama
# motoru: assets/js/antikoagulan.js; LAST: last_page(); YBÜ beslenme: BESLENME_KAYNAK). Yeni doz/süre yazmayın.
ICONS.setdefault('circle-help', '<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>')
SSS_TARIH = ('20 Aralık 2026', '20 December 2026')
SSS_REF = {
    'lee2006': ('Lee A, Fan LT, Gin T, Karmakar MK, Ngan Kee WD. A systematic review (meta-analysis) of the accuracy of the Mallampati tests to predict the difficult airway. Anesth Analg. 2006;102(6):1867–1878.', 'https://doi.org/10.1213/01.ane.0000217211.12232.55'),
    'roth2018': ('Roth D, Pace NL, Lee A, et al. Airway physical examination tests for detection of difficult airway management in apparently normal adult patients. Cochrane Database Syst Rev. 2018;5(5):CD008874.', 'https://doi.org/10.1002/14651858.CD008874.pub2'),
    'wilson1988': ('Wilson ME, Spiegelhalter D, Robertson JA, Lesser P. Predicting difficult intubation. Br J Anaesth. 1988;61(2):211–216.', 'https://doi.org/10.1093/bja/61.2.211'),
    'elganzouri1996': ('El-Ganzouri AR, McCarthy RJ, Tuman KJ, Tanck EN, Ivankovich AD. Preoperative airway assessment: predictive value of a multivariate risk index. Anesth Analg. 1996;82(6):1197–1204.', 'https://doi.org/10.1097/00000539-199606000-00017'),
    'reed2005': ('Reed MJ, Dunn MJ, McKeown DW. Can an airway assessment score predict difficulty at intubation in the emergency department? Emerg Med J. 2005;22(2):99–102.', 'https://doi.org/10.1136/emj.2003.008771'),
    'dejong2013': ('De Jong A, Molinari N, Terzi N, et al. Early identification of patients at risk for difficult intubation in the intensive care unit: development and validation of the MACOCHA score in a multicenter cohort study. Am J Respir Crit Care Med. 2013;187(8):832–839.', 'https://doi.org/10.1164/rccm.201210-1851OC'),
    'kietaibl2022': ('Kietaibl S, Ferrandis R, Godier A, et al. Regional anaesthesia in patients on antithrombotic drugs: Joint ESAIC/ESRA guidelines. Eur J Anaesthesiol. 2022;39(2):100–132.', 'https://doi.org/10.1097/EJA.0000000000001600'),
    'neal2021': ('Neal JM, Neal EJ, Weinberg GL. American Society of Regional Anesthesia and Pain Medicine Local Anesthetic Systemic Toxicity checklist: 2020 version. Reg Anesth Pain Med. 2021;46(1):81–82.', 'https://doi.org/10.1136/rapm-2020-101986'),
    'neal2018': (REF['neal2018'][0], REF['neal2018'][1]),
    'rosenberg2004': (REF['rosenberg2004'][0], REF['rosenberg2004'][1]),
    'singer2019': ('Singer P, Blaser AR, Berger MM, et al. ESPEN guideline on clinical nutrition in the intensive care unit. Clin Nutr. 2019;38(1):48–79.', 'https://doi.org/10.1016/j.clnu.2018.08.037'),
}

def _p(*xs):
    return ''.join(f'<p>{x}</p>' for x in xs)

# (grup id, grup başlığı (tr, en), ikon, [(soru (tr, en), cevap html (tr, en), kaynaklar, (bağlantı, etiket tr, etiket en) | None)])
SSS = [
    ('havayolu', ('Havayolu değerlendirmesi', 'Airway assessment'), 'mouth', [
        (('Mallampati sınıflaması tek başına zor havayolunu öngörür mü?', 'Does the Mallampati classification alone predict a difficult airway?'),
         (_p('Hayır. 42 prospektif çalışmayı (34.513 hasta) içeren meta-analizde modifiye Mallampati testi zor laringoskopi ve zor entübasyonu öngörmede iyi doğruluk gösterdi; ancak Mallampati testleri zor maske ventilasyonunu belirlemede zayıftı. Yazarlar, tek başına kullanıldığında doğruluğunun sınırlı olduğu ve bu nedenle yararlı bir tarama testi olmadığı sonucuna vardı.<sup>1</sup>',
             '133 çalışmayı (844.206 katılımcı) içeren Cochrane derlemesinde incelenen tüm yatak başı havayolu testlerinin duyarlılığı düşük ve değişken, özgüllüğü ise belirgin olarak daha yüksekti. Zor entübasyon için modifiye Mallampati testinin özet duyarlılığı 0,51, özgüllüğü 0,87 bulundu. Derleme bu testlerin dikkatle yorumlanması gerektiğini; incelenen testler arasında en olumlu tanısal doğruluk özelliklerini üst dudak ısırma testinin gösterdiğini bildirdi.<sup>2</sup>'),
          _p('No. In a meta-analysis of 42 prospective studies (34,513 patients), the modified Mallampati test had good accuracy for predicting difficult laryngoscopy and difficult intubation, but the Mallampati tests were poor at identifying difficult mask ventilation. The authors concluded that, used alone, the tests have limited accuracy and are therefore not useful screening tests.<sup>1</sup>',
             'In a Cochrane review of 133 studies (844,206 participants), all bedside airway tests examined had relatively low and variable sensitivity, with consistently and markedly higher specificity. For difficult tracheal intubation, the modified Mallampati test had a summary sensitivity of 0.51 and specificity of 0.87. The review advises interpreting these tests with caution; among the tests examined, the upper lip bite test showed the most favourable diagnostic accuracy.<sup>2</sup>')),
         ['lee2006', 'roth2018'], ('../' + calc_path('mallampatiScore'), 'Mallampati sınıflaması', 'Mallampati classification')),
        (('Mallampati hangi skorlarla birlikte değerlendirilebilir?', 'Which scores can the Mallampati class be combined with?'),
         (_p('Birden fazla bulguyu bir araya getiren risk skorları sitede hesaplayıcı olarak bulunur:',
             '<strong>El-Ganzouri (SARI)</strong> ağız açıklığı, tiromental mesafe, Mallampati sınıfı, boyun hareketi, prognati yapabilme, vücut ağırlığı ve zor entübasyon öyküsünü birleştiren çok değişkenli bir risk indeksidir.<sup>2</sup> <strong>LEMON</strong> acil serviste zor entübasyon öngörüsü için incelenmiştir.<sup>3</sup> <strong>MACOCHA</strong> yoğun bakımda zor entübasyon riskini erken belirlemek için geliştirilmiş ve doğrulanmıştır.<sup>4</sup> <strong>Wilson risk skoru</strong> Mallampati içermez; kilo, baş-boyun ve çene hareketi, geride çene ve öne çıkık dişleri değerlendirir.<sup>5</sup>',
             'Cochrane derlemesi tek tek testlerin duyarlılığının düşük olduğunu gösterdiğinden, sonuçlar hastanın öyküsü ve diğer bulgularla birlikte yorumlanmalıdır.<sup>1</sup>'),
          _p('Risk scores that combine several findings are available as calculators on the site:',
             '<strong>El-Ganzouri (SARI)</strong> is a multivariate risk index combining mouth opening, thyromental distance, Mallampati class, neck movement, ability to prognath, body weight and history of difficult intubation.<sup>2</sup> <strong>LEMON</strong> has been studied for predicting difficult intubation in the emergency department.<sup>3</sup> <strong>MACOCHA</strong> was developed and validated to identify patients at risk of difficult intubation in the ICU.<sup>4</sup> The <strong>Wilson risk score</strong> does not include Mallampati; it assesses weight, head and neck movement, jaw movement, receding mandible and buck teeth.<sup>5</sup>',
             'Because the Cochrane review found low sensitivity for individual tests, results should be interpreted together with the patient’s history and other findings.<sup>1</sup>')),
         ['roth2018', 'elganzouri1996', 'reed2005', 'dejong2013', 'wilson1988'], ('../anestezi-skorlari/', 'Anestezi skorları', 'Anaesthesia scores')),
    ]),
    ('rejyonel', ('Rejyonel anestezi', 'Regional anaesthesia'), 'syringe', [
        (('Antikoagülan kullanan hastada nöroaksiyel blok için bekleme süresi nasıl belirlenir?', 'How is the waiting time before a neuraxial block determined in a patient on anticoagulants?'),
         (_p('ESAIC/ESRA 2022 kılavuzuna göre süre; ilacın kendisine, dozun düşük (profilaktik) ya da yüksek (terapötik) olmasına, böbrek fonksiyonuna (kreatinin klerensi) ve planlanan girişimin türüne (nöroaksiyel ya da derin blok mu, yüzeyel periferik blok mu) göre belirlenir; bazı durumlarda laboratuvar testi gerekir.<sup>1</sup>',
             'Kılavuzdaki örnekler: düşük doz DMAH için son dozdan en az 12 saat (kreatinin klerensi &lt;30 mL/dk ise 24 saat), yüksek doz DMAH için en az 24 saat; yüksek doz rivaroksaban, apiksaban ve edoksaban için en az 72 saat; P2Y12 inhibitörlerinde tikagrelor için en az 5, klopidogrel için 5–7, prasugrel için 7 gün. Düşük doz aspirin (&lt;200 mg/gün) nöroaksiyel girişim için kontrendikasyon değildir; yüzeyel periferik bloklar için ilacın kesilmesi zorunlu değildir.<sup>1</sup>',
             'Blok zamanlama aracı bu kuralları uygular, her sonuçta ilgili tablo ve öneri numarasını gösterir ve en erken tarih-saati hesaplar. Bireysel risk-yarar ve tromboz riski değerlendirmesi hekime aittir.'),
          _p('According to the ESAIC/ESRA 2022 guideline, the interval depends on the drug, on whether the dose is low (prophylactic) or high (therapeutic), on renal function (creatinine clearance) and on the type of procedure (neuraxial or deep block versus superficial peripheral block); in some situations a laboratory test is required.<sup>1</sup>',
             'Examples from the guideline: at least 12 hours after the last dose of low-dose LMWH (24 hours if creatinine clearance is &lt;30 mL/min) and at least 24 hours after high-dose LMWH; at least 72 hours after high-dose rivaroxaban, apixaban and edoxaban; for P2Y12 inhibitors at least 5 days for ticagrelor, 5–7 days for clopidogrel and 7 days for prasugrel. Low-dose aspirin (&lt;200 mg/day) is not a contraindication to neuraxial procedures, and stopping the drug is not mandatory for superficial peripheral blocks.<sup>1</sup>',
             'The block timing tool (in Turkish) applies these rules, shows the relevant table and recommendation number with each result and calculates the earliest date and time. The individual risk–benefit and thrombosis risk assessment remains with the physician.')),
         ['kietaibl2022'], ('../blok-zamanlama/', 'Blok zamanlama aracı', 'Block timing tool')),
        (('LAST (lokal anestezik sistemik toksisitesi) gelişirse ilk adımlar nelerdir?', 'What are the first steps if LAST (local anaesthetic systemic toxicity) occurs?'),
         (_p('ASRA LAST kontrol listesinin 2020 sürümüne göre: lokal anestezik enjeksiyonunu durdurun ve yardım çağırın; %20 lipid emülsiyonunu ve LAST kitini isteyin; %100 oksijenle havayolunu yönetip hipoksi ve asidozu önleyin; nöbet kontrolünde benzodiazepin tercih edin (kardiyovasküler instabilitede propofolden kaçının); kardiyak arrestte KPR başlatın, epinefrini düşük dozlarda (≤1 µg/kg) kullanın; lipid emülsiyonu bolus ve infüzyonunu başlatın ve kardiyopulmoner bypass olanağı olan en yakın merkezi bilgilendirin.<sup>1</sup>',
             'Lipid emülsiyonu dozları ve izlem süreleri LAST protokolü sayfasındadır. Bu bilgiler kurumunuzun protokolünün yerine geçmez.<sup>1,2</sup>'),
          _p('According to the 2020 version of the ASRA LAST checklist: stop injecting the local anaesthetic and call for help; ask for 20% lipid emulsion and the LAST kit; manage the airway with 100% oxygen and prevent hypoxia and acidosis; prefer benzodiazepines for seizure control (avoid propofol if there is cardiovascular instability); in cardiac arrest start CPR and use epinephrine in small doses (≤1 µg/kg); start the lipid emulsion bolus and infusion; and alert the nearest facility with cardiopulmonary bypass capability.<sup>1</sup>',
             'Lipid emulsion doses and monitoring times are on the LAST protocol page. This information does not replace your institution’s protocol.<sup>1,2</sup>')),
         ['neal2021', 'neal2018'], ('../rejyonel/last-protokolu/', 'LAST protokolü', 'LAST protocol')),
        (('Lokal anesteziklerin maksimum dozu sabit bir mg/kg değeri midir?', 'Is the maximum dose of a local anaesthetic a fixed mg/kg value?'),
         (_p('Hayır. Rosenberg ve ark., ders kitaplarında ve ürün bilgilerinde yer alan maksimum doz önerilerinin randomize kontrollü çalışmalara dayanmadığını; çoğu durumda kesin mg ya da mg/kg değerlerinin bilimsel gerekçesi olmadığını belirtir. Bunun yerine enjeksiyon yerini ve yaş, organ işlev bozukluğu ve gebelik gibi hasta faktörlerini dikkate alan, bloğa özgü güvenli doz aralıkları önerilir.<sup>1</sup>',
             'Aynı derlemeye göre böbrek, karaciğer ve kalp hastalıklarına bağlı azalmış klerens, tekrarlanan ya da sürekli uygulamada dozu azaltmanın en önemli nedenidir.<sup>1</sup> Lokal anestezik doz hesaplayıcı toplam miligram ve mg/kg değerini gösterir.'),
          _p('No. Rosenberg and colleagues note that the maximum dose recommendations in textbooks and product information are not based on randomised controlled studies, and that in most cases there is no scientific justification for exact mg or mg/kg maximum doses. Instead, they recommend block-specific safe dose ranges that take into account the injection site and patient factors such as age, organ dysfunction and pregnancy.<sup>1</sup>',
             'According to the same review, reduced clearance due to renal, hepatic and cardiac disease is the most important reason to reduce the dose for repeated or continuous administration.<sup>1</sup> The local anaesthetic dose calculator shows the total milligrams and mg/kg.')),
         ['rosenberg2004'], ('../rejyonel/lokal-anestezik-doz/', 'Lokal anestezik doz hesaplayıcı', 'Local anaesthetic dose calculator')),
    ]),
    ('yogun-bakim', ('Yoğun bakım', 'Intensive care'), 'utensils', [
        (('Yoğun bakımda kalori ve protein hedefi nasıl seçilir?', 'How are calorie and protein targets chosen in the ICU?'),
         (_p('ESPEN 2019 yoğun bakım beslenme kılavuzuna göre mekanik ventile hastalarda enerji harcaması mümkünse indirekt kalorimetri ile ölçülmelidir. Akut hastalığın erken döneminde enerji harcamasının %70’ini aşmayan hipokalorik beslenme önerilir; 3. günden sonra verilen enerji ölçülen harcamanın %80–100’üne çıkarılabilir. Enerji ihtiyacı prediktif denklemlerle tahmin ediliyorsa, ilk hafta tahmini ihtiyacın %70’inin altında hipokalorik beslenme izokalorik beslenmeye tercih edilmelidir.<sup>1</sup>',
             'Protein için kılavuz, kritik hastalık sırasında günde 1,3 g/kg protein eşdeğerinin kademeli olarak verilebileceğini belirtir.<sup>1</sup>',
             'YBÜ kalori-protein aracındaki 25 kcal/kg ve 1,3 g/kg başlangıç değerleridir; araç alınan kalori ve proteini bu hedefle karşılaştırır. Kişisel hedefi hastayı izleyen hekim veya diyetisyen belirler.'),
          _p('According to the 2019 ESPEN ICU nutrition guideline, energy expenditure in mechanically ventilated patients should be measured by indirect calorimetry where available. Hypocaloric nutrition not exceeding 70% of energy expenditure is recommended in the early phase of acute illness; after day 3, energy delivery can be increased to 80–100% of measured expenditure. If predictive equations are used to estimate energy needs, hypocaloric nutrition below 70% of estimated needs should be preferred over isocaloric nutrition during the first week.<sup>1</sup>',
             'For protein, the guideline states that 1.3 g/kg protein equivalents per day can be delivered progressively during critical illness.<sup>1</sup>',
             'The 25 kcal/kg and 1.3 g/kg in the ICU calorie-protein tool (in Turkish) are starting values; the tool compares the calories and protein received with that target. The individual target is set by the treating physician or dietitian.')),
         ['singer2019'], ('../ybu-kalori-protein/', 'YBÜ kalori-protein aracı', 'ICU calorie-protein tool')),
    ]),
    ('site', ('Site kullanımı', 'Using the site'), 'info', [
        (('Anestezim.com ücretsiz mi, üyelik gerekiyor mu?', 'Is Anestezim.com free? Do I need an account?'),
         (_p('Evet, ücretsizdir. Hesaplayıcılar, skorlar ve kılavuzlar üyelik ya da giriş gerektirmez. Site reklamla desteklenebilir; reklam çerezleri yalnızca çerez bildiriminde “Kabul et” seçilirse yüklenir. Ayrıntılar <a href="../gizlilik/">Gizlilik ve Çerez Politikası</a> sayfasındadır.'),
          _p('Yes, it is free. The calculators, scores and guidelines need no account or sign-in. The site may be supported by advertising; advertising cookies are loaded only if you choose “Accept” in the cookie notice. Details are on the <a href="../gizlilik/">Privacy and Cookie Policy</a> page.')),
         [], None),
        (('Hesaplayıcılar klinik kararın yerine geçer mi?', 'Do the calculators replace clinical judgement?'),
         (_p('Hayır. Hesaplayıcılar karar destek amaçlıdır; onaylı bir tıbbi cihaz değildir ve klinik değerlendirmenin yerini almaz. Doz ve tedavi kararları hastanın durumu, kurum protokolleri ve güncel kılavuzlar gözetilerek hekim tarafından verilir. Her hesaplayıcının kaynakçası kendi sayfasında yer alır.'),
          _p('No. The calculators are decision-support tools; they are not an approved medical device and do not replace clinical judgement. Dose and treatment decisions are made by the physician, taking into account the patient’s condition, institutional protocols and current guidelines. Each calculator lists its references on its own page.')),
         [], None),
        (('Girdiğim hasta bilgileri bir yere gönderiliyor mu?', 'Is the patient information I enter sent anywhere?'),
         (_p('Hayır. Hesaplamalar tarayıcınızda yapılır; girdiğiniz değerler sunucuya gönderilmez. Blok zamanlama aracında girilen bilgiler çerez ya da yerel depoya da kaydedilmez ve sayfa kapatılınca silinir. Hesaplama için hastayı tanımlayabilecek bilgi (ad, T.C. kimlik no, dosya no) gerekmez; lütfen girmeyin.'),
          _p('No. Calculations run in your browser; the values you enter are not sent to a server. In the block timing tool, entries are also not saved to cookies or local storage and are deleted when the page is closed. No information that could identify a patient (name, ID number, record number) is needed for any calculation; please do not enter it.')),
         [], None),
        (('Siteyi telefonumun ana ekranına nasıl eklerim?', 'How do I add the site to my phone’s home screen?'),
         (_p('iPhone ve iPad’de Safari ile anestezim.com’u açın, <strong>Paylaş</strong> düğmesine dokunup <strong>Ana Ekrana Ekle</strong>’yi seçin. Android’de Chrome menüsünden (⋮) <strong>Ana ekrana ekle</strong> ya da <strong>Uygulamayı yükle</strong>’yi seçin. Simge “Anestezim” adıyla görünür.'),
          _p('On iPhone and iPad, open anestezim.com in Safari, tap <strong>Share</strong> and choose <strong>Add to Home Screen</strong>. On Android, open the Chrome menu (⋮) and choose <strong>Add to Home screen</strong> or <strong>Install app</strong>. The icon appears as “Anestezim”.')),
         [], None),
        (('Hata ya da yanlış bilgi görürsem nasıl bildiririm?', 'How do I report an error or incorrect information?'),
         (_p(f'<a href="mailto:{ILETISIM_EPOSTA}">{ILETISIM_EPOSTA}</a> adresine yazabilirsiniz. Sayfanın adresini (URL), girdiğiniz değerleri, beklediğiniz sonucu ve varsa dayandığınız kaynağı (kılavuz, makale, DOI) eklemeniz incelemeyi hızlandırır. Hastayı tanımlayabilecek bilgi eklemeyin.'),
          _p(f'Write to <a href="mailto:{ILETISIM_EPOSTA}">{ILETISIM_EPOSTA}</a>. Including the page address (URL), the values you entered, the result you expected and, if any, the source you rely on (guideline, article, DOI) helps us review it faster. Do not include information that could identify a patient.')),
         [], ('../iletisim/', 'İletişim', 'Contact')),
        (('Sitenin İngilizce sürümü var mı?', 'Is there an English version of the site?'),
         (_p('Evet. Sağ üstteki tema düğmesinin yanındaki <strong>EN</strong> düğmesiyle İngilizce sürüme (anestezim.com/en/) geçebilirsiniz; seçiminiz hatırlanır. Blok zamanlama ve YBÜ kalori-protein araçları şimdilik yalnızca Türkçedir; PDF kılavuzlar Türkçedir.'),
          _p('Yes, you are reading it. Use the <strong>TR</strong> button next to the theme button at the top right to switch to Turkish; your choice is remembered. The block timing and ICU calorie-protein tools are currently available in Turkish only, and the PDF guidelines are in Turkish.')),
         [], None),
    ]),
]

def _plain(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<sup>[^<]*</sup>|<[^>]+>', '', h))).strip()

def sss_page():
    root = '../'
    lang = 1 if LANG == 'en' else 0
    title = L('Sık Sorulan Sorular', 'Frequently Asked Questions')
    lead = L('Havayolu, rejyonel anestezi, yoğun bakım beslenmesi ve sitenin kullanımı hakkında sık sorulan sorular; tıbbi cevaplar kaynaklarıyla.',
             'Frequently asked questions on the airway, regional anaesthesia, ICU nutrition and using the site; medical answers come with references.')
    faq, groups, toc = [], [], []
    for gid, gt, gic, items in SSS:
        toc.append(f'<a class="sss-chip" href="#{gid}">{icon(gic)}<span>{E(gt[lang])}</span></a>')
        rows = []
        for i, (q, a, refs, link) in enumerate(items):
            qid = f'{gid}-{i + 1}'
            faq.append({'@type': 'Question', 'name': q[lang], 'acceptedAnswer': {'@type': 'Answer', 'text': _plain(a[lang])}})
            ref_html = ''
            if refs:
                lis = ''.join(f'<li>{E(SSS_REF[k][0])} <a class="verify" href="{SSS_REF[k][1]}" target="_blank" rel="noopener noreferrer">{L("Doğrula", "Verify")}</a></li>' for k in refs)
                ref_html = f'<div class="sss-ref"><h3>{L("Kaynaklar", "References")}</h3><ol>{lis}</ol></div>'
            link_html = f'<p class="sss-link"><a class="btn btn-ghost" href="{link[0]}">{E(link[1 + lang])}{icon("arrow-right")}</a></p>' if link else ''
            rows.append(f'<details class="sss-q" id="{qid}"><summary><span>{E(q[lang])}</span>{icon("chevron-down", "ic sss-c")}</summary>'
                        f'<div class="sss-a">{a[lang]}{link_html}{ref_html}</div></details>')
        groups.append(f'<div class="sss-g" id="{gid}" role="region" aria-labelledby="{gid}-h"><h2 id="{gid}-h">{icon(gic)}{E(gt[lang])}</h2>{"".join(rows)}</div>')
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': L('tr-TR', 'en'),
                     'url': SITE + L('', 'en/') + 'sss/', 'mainEntity': faq}, ensure_ascii=False).replace('</', '<\\/')
    body = f'''    <nav class="sss-toc" aria-label="{L('Konular', 'Topics')}">{''.join(toc)}</nav>
    <aside class="callout" role="note"><strong>{L('Bilgilendirme amaçlıdır.', 'For information only.')}</strong> {L('Cevaplar klinik değerlendirmenin, kurum protokollerinin ve güncel kılavuzların yerine geçmez. Tıbbi cevapların kaynakları her sorunun altındadır.', 'The answers do not replace clinical judgement, institutional protocols or current guidelines. References for the medical answers are listed under each question.')}</aside>
    {''.join(groups)}
    <p class="muted small">{L('Son güncelleme', 'Last updated')}: {SSS_TARIH[lang]}. {L('Sorunuz burada yoksa', 'If your question is not here, write to us via the')} <a href="../iletisim/">{L('İletişim', 'Contact')}</a>{L(' sayfasından yazabilirsiniz.', ' page.')}</p>'''
    page = info_page('sss', title, L('SSS', 'FAQ'), lead, body)
    page = page.replace('<div class="legal prose">', '<div class="legal prose sss">', 1)
    return page.replace('</head>', f'<script type="application/ld+json">{ld}</script>\n</head>', 1)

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
                                   u=x.get('href') or calc_path(x['calc']), col=c, soft=cs, ic=icon(x['icon']),
                                   featured=x['calc'] in FEATURED)
    SAYFA = L('Sayfa', 'Page')
    pages = [dict(t=sec['title'], s=(f"{SECTIONS[sec['parent']]['title']} {L('alt başlığı', 'subsection')}" if sec.get('parent') else L('Ana başlık', 'Section')) + f" · {len(sec['ready'])} {L('araç', 'tools')}", k=sec['title'].lower() + L(' bolum baslik', ' section'), c=SAYFA, sec=SAYFA, u=sl + '/',
                  col='#0B7268' if sec['key'] == 'anes' else '#5B2FD6', soft='#DDF7F2' if sec['key'] == 'anes' else '#ECE6FF', ic=icon(sec['icon']), featured=False)
             for sl, sec in SECTIONS.items() if not sec.get('direct')]
    pages.append(dict(t=L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms'), s=L(f"PDF kılavuzlar · {len(KILAVUZLAR)} belge", f"PDF guidelines (Turkish) · {len(KILAVUZLAR)} documents") if KILAVUZLAR else L('PDF kılavuzlar', 'PDF guidelines'), k='kilavuz kilavuzlar algoritma algoritmalar guideline guidelines algorithm algorithms pdf rehber protokol protocol',
                      c=SAYFA, sec=SAYFA, u='kilavuzlar/', col='#0B7268', soft='#DDF7F2', ic=icon('book-open'), featured=False))
    pages.append(dict(t=L('Tüp, LMA ve Bleyd Boyutu', 'Tube, LMA and Blade Size'), s=L('Yaş, kilo ve boya göre tüp numarası, derinlik, LMA, i-gel ve bleyd', 'Tube size, depth, LMA, i-gel and blade by age, weight and height'),
                      k='entubasyon entübasyon tupu tüpü tup numara numarasi boyu boyutu derinlik kafli kafsiz lma laringeal maske igel i-gel laringoskop bleyd blade miller macintosh cift lumenli airway endotracheal tube size depth cuffed uncuffed laryngeal mask laryngoscope double lumen',
                      c=L('Havayolu', 'Airway'), sec=L('Anesteziyoloji', 'Anaesthesiology'), u='tup-lma-bleyd-boyutu/', col='#0B7268', soft='#DDF7F2', ic=icon('ruler'), featured=False))
    pages.append(dict(t=L('Preoperatif İlaç Kesme', 'Stopping Medicines Before Surgery'), s=L('İlacı seç: kesilecek mi, kaç gün önce, yoksa devam mı', 'Pick a drug: stop or continue, and how long before'),
                      k='preoperatif preop ameliyat oncesi öncesi ilac kesme kesilir ne zaman kac gun kan sulandirici aspirin varfarin coumadin klopidogrel metformin ozempic perioperative medication stop hold before surgery anticoagulant',
                      c=L('Preoperatif', 'Preoperative'), sec=L('Anesteziyoloji', 'Anaesthesiology'), u='preoperatif-ilac-kesme/', col='#0B7268', soft='#DDF7F2', ic=icon('pill'), featured=False))
    pages.append(dict(t=L('Sinir Bloğu İlaç Hazırlama', 'Nerve Block Drug Preparation'), s=L('Blok seç: hacim, derişim, enjektör karışımı ve adjuvan dozu', 'Pick a block: volume, concentration, syringe mix and adjuvant dose'),
                      k='sinir blogu blok ilac hazirlama enjektor hacim adjuvan deksametazon deksmedetomidin adrenalin magnezyum bupivakain ropivakain nerve block syringe volume adjuvant dexamethasone dexmedetomidine epinephrine ' + ' '.join(f"{b['ad'][0]} {b['ad'][1]}" for b in blok_ilac.BLOKLAR).lower(),
                      c=L('Rejyonel', 'Regional'), sec=L('Anesteziyoloji', 'Anaesthesiology'), u='sinir-blogu-ilac-hazirlama/', col='#0B7268', soft='#DDF7F2', ic=icon('syringe'), featured=False))
    pages.append(dict(t=L('Pediatrik İlaç Dozları', 'Paediatric Drug Doses'), s=L('Kilo, yaş ve m² ile doz hesabı · anestezi, acil, antiemetik, steroid, analjezik', 'Doses by weight, age and m² · anaesthesia, emergency, antiemetic, steroid, analgesic'),
                      k='pediatrik cocuk çocuk bebek yenidogan ilac doz dozlari mg/kg kilo paediatric pediatric child drug dose ' + ' '.join(f"{i['ad'][0]} {i['ad'][1]} {i['marka']}" for _, _, _, ils in pediatrik_doz.GRUPLAR for i in ils).lower(),
                      c=L('Pediatrik', 'Paediatric'), sec=L('Anesteziyoloji', 'Anaesthesiology'), u='pediatrik-ilac-dozlari/', col='#0B7268', soft='#DDF7F2', ic=icon('baby'), featured=False))
    pages.append(dict(t=L('Antibiyotik Renal ve CRRT Dozu', 'Antibiotic Renal and CRRT Dosing'), s=L('Kreatinin klerensi ve eGFR hesabı · böbrek işlevine, hemodiyalize ve CRRT akımına göre doz', 'Creatinine clearance and eGFR · doses by renal function, haemodialysis and CRRT flow'),
                      k='antibiyotik antibiotic doz ayarı renal böbrek bobrek gfr egfr kreatinin klerensi crcl cockcroft gault crrt cvvh cvvhd cvvhdf hemodiyaliz diyaliz dosing kidney creatinine clearance ' + ' '.join(f"{d['ad'][0]} {d['ad'][1]} {d['ara']}" for d in antibiyotik.ILAC).lower(),
                      c=L('Böbrek', 'Kidney'), sec=L('Yoğun Bakım', 'Intensive Care'), u='ybu-antibiyotik/', col='#5B2FD6', soft='#ECE6FF', ic=icon('pill'), featured=False))
    pages.append(dict(t=L('CRRT: Filtre, Mod ve Reçete', 'CRRT: Filter, Mode and Prescription'), s=L('Endikasyona göre hemofiltre ve mod · doz, sitrat, net UF ve filtrasyon fraksiyonu hesabı', 'Haemofilter and mode by indication · dose, citrate, net UF and filtration fraction'),
                      k='crrt cvvh cvvhd cvvhdf rrt hemofiltrasyon hemodiyafiltrasyon hemodiyaliz diyaliz filtre recete reçete sitrat regiocit prismaflex prismax multifiltrate oxiris st150 st100 hf1400 emic2 cytosorb ultrafiltrasyon effluent efluent filtrasyon fraksiyonu aki abh bobrek böbrek haemofiltration dialysis citrate prescription filter kidney replacement',
                      c=L('Böbrek', 'Kidney'), sec=L('Yoğun Bakım', 'Intensive Care'), u='ybu-crrt/', col='#5B2FD6', soft='#ECE6FF', ic=icon('droplets'), featured=False))
    pages.append(dict(t=L('Beyin Ölümü ve Donör Bakımı', 'Brain Death and Donor Care'), s=L('Tanı, adım adım apne testi, donörde vazopressör ve inotrop dozları', 'Diagnosis, step-by-step apnoea test, donor vasopressor and inotrope doses'),
                      k='beyin olumu ölümü apne testi organ donoru donör bakimi bagisi nakil kadavra vazopressin noradrenalin dobutamin dopamin desmopressin metilprednizolon hidrokortizon diabetes insipidus beyin sapi refleksleri koma brain death brainstem apnea apnoea test organ donor management donation vasopressor inotrope',
                      c=L('Protokol', 'Protocol'), sec=L('Yoğun Bakım', 'Intensive Care'), u='beyin-olumu/', col='#5B2FD6', soft='#ECE6FF', ic=icon('brain'), featured=False))
    pages.append(dict(t=L('PiCCO Parametreleri', 'PiCCO Parameters'), s=L('Normal değerler ve anlamları · CI, GEDI, SVV, SVRI, ELWI, PVPI', 'Normal values and meaning · CI, GEDI, SVV, SVRI, ELWI, PVPI'),
                      k='picco pulsion getinge hemodinami hemodinamik monitor monitorizasyon termodilusyon thermodilution hemodynamic monitoring normal deger ' + ' '.join(f"{p['k']} {p['ad'][0]} {p['ad'][1]}" for g in picco.GRUPLAR for p in g[4]).lower().replace('₂', '2') + ' evlw evlwi gedv gedvi svr co kalp debisi',
                      c=L('Hemodinami', 'Haemodynamics'), sec=L('Yoğun Bakım', 'Intensive Care'), u='picco-parametreleri/', col='#5B2FD6', soft='#ECE6FF', ic=icon('monitor-dot'), featured=False))
    pages.append(dict(t=L('YBÜ’de Mama Seçimi', 'ICU Enteral Formula Selection'), s=L('Ek hastalığa ve duruma göre enteral ürün · ürün tablosu', 'Enteral formula by comorbidity and status · product table'),
                      k='mama secimi enteral beslenme urun formul yogun bakim ybu diyabet bobrek abh kbh diyaliz crrt karaciger siroz ensefalopati koah ards pankreatit sepsis yanik travma obezite ishal refeeding hiperkalemi immunonutrisyon espen aspen nepro glucerna diason diben nutrison peptisorb cubison jevity osmolite isosource novasource fresubin hepa reconvan impact oxepa pulmocare abound vital ensure enteral nutrition tube feed formula selection diabetes renal hepatic icu',
                      c=L('Beslenme', 'Nutrition'), sec=L('Yoğun Bakım', 'Intensive Care'), u='ybu-mama-secimi/', col='#5B2FD6', soft='#ECE6FF', ic=icon('utensils'), featured=False))
    pages.append(dict(t=L('YBÜ’de Protein ve Amino Asit Seçimi', 'ICU Protein and Amino Acid Selection'), s=L('Protein hedefi ve amino asit solüsyonu · piyasa adlarıyla', 'Protein target and amino acid solutions · by brand name'),
                      k='protein amino asit secimi aminoasit parenteral tpn pn solusyon glutamin arjinin dzaa bcaa hepatik renal yogun bakim ybu aminoven aminoplasmal aminosteril nephrotect nefrasin nephramine hepatamine freselamin freamine dipeptiven glutaviven olimel smofkabiven nutriflex protifar fresubin protein powder resource amino acid icu parenteral nutrition',
                      c=L('Beslenme', 'Nutrition'), sec=L('Yoğun Bakım', 'Intensive Care'), u='ybu-protein-amino-asit/', col='#5B2FD6', soft='#ECE6FF', ic=icon('utensils'), featured=False))
    pages.append(dict(t=L('LAST Protokolü', 'LAST Protocol'), s=L('Kılavuzlar ve Algoritmalar · ASRA, ERC 2025, AHA 2025 karşılaştırmalı', 'Guidelines and Algorithms · ASRA, ERC 2025, AHA 2025 compared'),
                      k='last protokol protokolu lokal anestezik sistemik toksisite toksisitesi lipid emulsiyonu intralipid asra aagbi association of anaesthetists erc aha nobet aritmi kardiyak arrest ecmo local anaesthetic anesthetic systemic toxicity lipid emulsion seizure arrest algorithm algoritma',
                      c=L('Algoritma', 'Algorithm'), sec=L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms'), u='kilavuzlar/last-protokolu/', col='#D42A4E', soft='#FFE6EC', ic=icon('siren'), featured=False))
    pages.append(dict(t=L('ERC 2025 Erişkin İleri Yaşam Desteği', 'ERC 2025 Adult Advanced Life Support'), s=L('Kılavuzlar ve Algoritmalar · ALS algoritması, ilaç dozları, taşiaritmi ve bradikardi', 'Guidelines and Algorithms · ALS algorithm, drug doses, tachyarrhythmia and bradycardia'),
                      k='erc 2025 als ileri yasam destegi iyd kardiyak arrest kardiyopulmoner resusitasyon kpr cpr algoritma defibrilasyon sok vf vt nea asistoli adrenalin amiodaron lidokain 4h 4t geri dondurulebilir nedenler rosc tasikardi tasiaritmi bradikardi atropin adenozin kardiyoversiyon advanced life support cardiac arrest resuscitation algorithm defibrillation adrenaline amiodarone reversible causes tachycardia bradycardia',
                      c=L('Algoritma', 'Algorithm'), sec=L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms'), u='kilavuzlar/erc-2025-als/', col='#D42A4E', soft='#FFE6EC', ic=icon('heart-pulse'), featured=False))
    pages.append(dict(t=L('Malign Hipertermi', 'Malignant Hyperthermia'), s=L('Kılavuzlar ve Algoritmalar · EMHG 2024, MHAUS, JSA 2025 karşılaştırmalı', 'Guidelines and Algorithms · EMHG 2024, MHAUS, JSA 2025 compared'),
                      k='malign hipertermi mh kriz algoritma dantrolen dantrium ryanodex volatil suksinilkolin süksinilkolin hiperkalemi soğutma sogutma rijidite masseter emhg mhaus jsa malignant hyperthermia crisis algorithm dantrolene succinylcholine hyperkalaemia hyperkalemia cooling rigidity',
                      c=L('Algoritma', 'Algorithm'), sec=L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms'), u='kilavuzlar/malign-hipertermi/', col='#D42A4E', soft='#FFE6EC', ic=icon('thermometer'), featured=False))
    pages.append(dict(t=L('Pediatrik İntraoperatif Kardiyak Arrest', 'Paediatric Intraoperative Cardiac Arrest'), s=L('Kılavuzlar ve Algoritmalar · AHA 2025 PALS, ERC 2025 PLS, PeRLS 2025', 'Guidelines and Algorithms · AHA 2025 PALS, ERC 2025 PLS, PeRLS 2025'),
                      k='pediatrik intraoperatif kardiyak arrest cocuk çocuk bebek pals pls perls kpr cpr adrenalin epinefrin amiodaron lidokain defibrilasyon laringospazm bradikardi rosc paediatric pediatric intraoperative cardiac arrest adrenaline epinephrine amiodarone defibrillation laryngospasm bradycardia',
                      c=L('Algoritma', 'Algorithm'), sec=L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms'), u='kilavuzlar/pediatrik-intraoperatif-arrest/', col='#D42A4E', soft='#FFE6EC', ic=icon('baby'), featured=False))
    for k in map(kilavuz_l, KILAVUZLAR):
        pages.append(dict(
            t=k['baslik'],
            s=' · '.join(str(v) for v in (k.get('kaynak'), k.get('yil'), 'PDF') if v),
            k=f"kilavuz pdf {k.get('konu', '')} {k.get('aciklama', '')}",
            c=KONU_EN.get(k.get('konu'), k.get('konu')) if LANG == 'en' else k.get('konu', 'Kılavuz'),
            sec=L('Kılavuzlar ve Algoritmalar', 'Guidelines and Algorithms'),
            u=f"kilavuzlar/pdf/{k['dosya']}",
            col='#D42A4E',
            soft='#FFE6EC',
            ic=icon('file-text'),
            featured=False,
        ))
    pages.append(dict(t=L('Sık Sorulan Sorular', 'Frequently Asked Questions'), s=L('Havayolu, rejyonel anestezi, YBÜ beslenmesi ve site kullanımı', 'Airway, regional anaesthesia, ICU nutrition and using the site'),
                      k='sss sik sorulan sorular soru cevap yardim faq frequently asked questions help mallampati last antikoagulan blok kalori protein ' + ' '.join(q[0][0] + ' ' + q[0][1] for _, _, _, its in SSS for q in its).lower(),
                      c=SAYFA, sec=SAYFA, u='sss/', col='#0B7268', soft='#DDF7F2', ic=icon('circle-help'), featured=False))
    pages.append(dict(t=L('Hakkında', 'About'), s=L('Dr. Enes Hopan · içerik nasıl hazırlanıyor', 'Dr. Enes Hopan · how the content is prepared'), k='hakkinda hakkımızda yazar enes hopan ktu ktü kaynak ilkesi editoryal about author editorial policy sources', c=SAYFA, sec=SAYFA, u='hakkinda/', col='#0B7268', soft='#DDF7F2', ic=icon('user'), featured=False))
    pages.append(dict(t=L('Kullanım Koşulları ve Tıbbi Sorumluluk Reddi', 'Terms of Use and Medical Disclaimer'), s=L('Sitenin kapsamı, sınırları ve kullanım koşulları', 'Scope, limits and conditions of use'), k='kullanim kosullari sartlari sorumluluk reddi tibbi uyari yasal terms conditions disclaimer legal', c=SAYFA, sec=SAYFA, u='kullanim-kosullari/', col='#0B7268', soft='#DDF7F2', ic=icon('shield-check'), featured=False))
    pages.append(dict(t=L('İletişim', 'Contact'), s=L('Öneri, düzeltme ve iş birliği', 'Suggestions, corrections and collaboration'), k='iletisim e-posta mail ulasin contact email', c=SAYFA, sec=SAYFA, u='iletisim/', col='#0B7268', soft='#DDF7F2', ic=icon('info'), featured=False))
    pages.append(dict(t=L('Gizlilik ve Çerez Politikası', 'Privacy and Cookie Policy'), s=L('KVKK / GDPR aydınlatma metni ve çerez tercihleri', 'KVKK / GDPR privacy notice and cookie preferences'), k='gizlilik cerez kvkk gdpr aydinlatma kisisel veri privacy cookie personal data', c=SAYFA, sec=SAYFA, u='gizlilik/', col='#0B7268', soft='#DDF7F2', ic=icon('shield-check'), featured=False))
    items = list(seen.values()) + pages
    if LANG == 'en':  # İngilizcesi olmayan sayfalar Türkçe adrese (site köküne göre mutlak) gider
        for i in items:
            path = i['u'].split('#')[0]
            if '/en/' + path not in EN_PAGES:
                i['u'] = '/' + i['u']
    return dict(items=items)

# ---------------------------------------------------------------- İngilizce sürüm (/en/)
from urllib.parse import urljoin, urlsplit

def lang_btn(target_lang, href, cls='lang-btn'):
    if target_lang == 'en':
        return f'<a class="{cls}" href="{href}" hreflang="en" lang="en" data-lang-set="en" aria-label="EN – English" title="English">EN</a>'
    return f'<a class="{cls}" href="{href}" hreflang="tr" lang="tr" data-lang-set="tr" aria-label="TR – Türkçe" title="Türkçe">TR</a>'

def alt_tags(canon, lang):
    """hreflang bağlantıları ve kayıtlı dil tercihine göre karşılık sayfaya yönlendiren kısa betik."""
    tr, en = SITE + canon, SITE + 'en/' + canon
    other, pref = ('/en/' + canon, 'en') if lang == 'tr' else ('/' + canon, 'tr')
    return (f'<link rel="alternate" hreflang="tr" href="{tr}"><link rel="alternate" hreflang="en" href="{en}"><link rel="alternate" hreflang="x-default" href="{tr}">\n'
            f"<script>try{{if(localStorage.getItem('lang')==='{pref}')location.replace('{other}'+location.hash)}}catch(e){{}}</script>")

# Klinik içerikli sayfalar (hesaplayıcılar ve kılavuzlar) MedicalWebPage olarak işaretlenir; liste, iletişim, gizlilik ve SSS sayfaları WebPage kalır.
TIBBI = ('hesaplayici/', 'kilavuzlar/', 'rejyonel/lokal-anestezik-doz/', 'rejyonel/last-protokolu/', 'blok-zamanlama/', 'sinir-blogu-ilac-hazirlama/',
         'tup-lma-bleyd-boyutu/', 'preoperatif-ilac-kesme/', 'pediatrik-ilac-dozlari/', 'picco-parametreleri/', 'beyin-olumu/', 'ybu-')
# schema.org'da "MedicalScore" türü yoktur. Risk/prognoz öngören skorlar MedicalRiskScore, diğer skor ve ölçekler MedicalEntity olur.
RISK_SKORU = {'wilsonScore', 'elGanzouriScore', 'lemonScore', 'macochaScore', 'sofaScore', 'sofa2Score', 'qsofaScore', 'news2Score', 'mewsScore', 'apacheIIScore',
              'saps2Score', 'modsScore', 'preDelericScore', 'mNutricScore', 'charlsonIndex', 'mehranScore', 'apfelScore', 'stopBangScore'}

def score_about(canon, name):
    calc = next((c for c in CALC_SLUG if calc_path(c) == canon), '')
    if not re.search(r'(Score|Index|Scale|Class|Criteria|Staging)$', calc):
        return {}
    return {'about': {'@type': 'MedicalRiskScore' if calc in RISK_SKORU else 'MedicalEntity', 'name': name}}

def page_ld(txt, canon, lang):
    """Konum satırı (crumbs) olan sayfalara WebPage + BreadcrumbList ekler; tüm değerler sayfada görünen bilgilerden okunur.
    lastReviewed yazılmaz: sayfalardaki "Son güncelleme" tarihi tıbbi gözden geçirme tarihi değildir."""
    m = re.search(r'<nav class="(?:sx-)?crumbs"[^>]*>(.*?)</nav>', txt, re.S)
    if not m:
        return txt
    url = SITE + ('en/' if lang == 'en' else '') + canon
    items = [(html.unescape(n), urljoin(url, h)) for h, n in re.findall(r'<a href="([^"]+)">([^<]+)</a>', m.group(1))]
    items.append((html.unescape(re.search(r'<span aria-current="page">([^<]+)</span>', m.group(1)).group(1)), url))
    grab = lambda r: html.unescape(re.search(r, txt).group(1))
    yazar = {'@id': SITE + '#yazar', '@type': 'Person', 'name': 'Dr. Enes Hopan'}
    tibbi = {'audience': {'@type': 'MedicalAudience', 'audienceType': 'Clinician'}, 'author': yazar, **score_about(canon, items[-1][0])} if canon.startswith(TIBBI) else {}
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'MedicalWebPage' if tibbi else 'WebPage', '@id': url + '#sayfa', 'url': url, 'name': grab(r'<title>(.*?)</title>'),
         'description': grab(r'<meta name="description" content="(.*?)">'), 'inLanguage': 'en' if lang == 'en' else 'tr-TR',
         'isPartOf': {'@id': SITE + ('en/' if lang == 'en' else '') + '#site'}, 'publisher': yazar,
         'breadcrumb': {'@id': url + '#konum'}, **tibbi},
        {'@type': 'BreadcrumbList', '@id': url + '#konum', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': h} for i, (n, h) in enumerate(items)]}]}
    tag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'
    end = '</head>' if '</head>' in txt else '<div class="backdrop"'  # asistan/index.html'de açık </head> etiketi yok
    return txt.replace(end, tag + end, 1)

def fix_urls(txt, doc_dir, asistan=False):
    """/en/ sayfalarındaki göreli adresleri düzeltir: İngilizcesi olmayan sayfa ve dosyalar (assets, PDF, araçlar)
    Türkçe adreslerine gider. asistan=True: /asistan/index.html'den üretilen kopya (<base href="/asistan/">)."""
    def sub(m):
        attr, v = m.group(1), m.group(2)
        if re.match(r'(?i)(https?:|//|mailto:|data:|javascript:)', v):
            return m.group(0)
        if v.startswith('#') and not asistan:
            return m.group(0)
        u = urlsplit(urljoin('https://x' + doc_dir, v))
        path, frag = u.path, ('#' + u.fragment if u.fragment else '')
        q = ('?' + u.query) if u.query else ''
        if path.startswith('/en/'):
            if path not in EN_PAGES:
                path = path[3:]
        elif asistan and '/en' + path in EN_PAGES:
            path = '/en' + path
        return f'{attr}="{path}{q}{frag}"'
    return re.sub(r'\b(href|src)="([^"]*)"', sub, txt)

ASISTAN_EN = [  # /asistan/index.html site çerçevesi metinleri → İngilizce (hesaplayıcı metinleri en-GB.json'dan gelir)
    ('<html lang="tr" data-theme="light">', '<html lang="en" data-site-lang="en" data-theme="light">'),
    ('<title>Anestezi Asistanı: Doz Hesaplayıcıları ve Klinik Skorlar</title>', '<title>Anaesthesia Assistant: Dose Calculators and Clinical Scores</title>'),
    ('content="Ameliyathane ve yoğun bakım için doz hesaplayıcıları ve klinik skorlar: ilaç dozları, infüzyonlar, kan gazı analizi ve skorlar tek uygulamada."',
     'content="Dose calculators and clinical scores for the operating theatre and intensive care: drug doses, infusions, blood gas analysis and scores in one app."'),
    ('<link rel="canonical" href="https://anestezim.com/asistan/">', '<link rel="canonical" href="https://anestezim.com/en/asistan/">'),
    ('content="Anestezi Asistanı — Doz Hesaplayıcıları ve Klinik Skorlar"', 'content="Anaesthesia Assistant — Dose Calculators and Clinical Scores"'),
    ('>İçeriğe geç<', '>Skip to content<'), ('aria-label="Ana menü"', 'aria-label="Main menu"'),
    ('>Kılavuzlar ve Algoritmalar</a>', '>Guidelines and Algorithms</a>'), ('>SSS</a>', '>FAQ</a>'), ('>Sık Sorulan Sorular</a>', '>FAQ</a>'), ('>Hakkında</a>', '>About</a>'), ('>İletişim</a>', '>Contact</a>'),
    ('aria-label="Sitede ara"', 'aria-label="Search the site"'), ('<span class="lbl">Ara</span>', '<span class="lbl">Search</span>'), ('aria-label="Menüyü aç"', 'aria-label="Open menu"'),
    ('aria-label="Konum"', 'aria-label="Breadcrumb"'), ('>Ana sayfa</a>', '>Home</a>'),
    ('<span id="sx-crumb">Hesaplayıcılar</span>', '<span id="sx-crumb">Calculators</span>'), ('<h1 id="sx-title">Hesaplayıcılar</h1>', '<h1 id="sx-title">Calculators</h1>'),
    ('<div class="loading">Anestezi Asistanı…</div>', '<div class="loading">Anaesthesia Assistant…</div>'),
    ('<p>Eğitim ve araştırma amacıyla hazırlanmıştır; onaylı bir tıbbi cihaz değildir ve klinik değerlendirmenin yerini almaz.</p>',
     '<p>Prepared for education and research; it is not an approved medical device and does not replace clinical judgement.</p>'),
    ('<h2>Bölümler</h2>', '<h2>Sections</h2>'), ('>Anesteziyoloji</a></li><li>', '>Anaesthesiology</a></li><li>'), ('>Yoğun Bakım</a></li></ul>', '>Intensive Care</a></li></ul>'),
    ('>Gizlilik ve Çerez Politikası</a>', '>Privacy and Cookie Policy</a>'), ('>Kullanım Koşulları ve Tıbbi Sorumluluk Reddi</a>', '>Terms of Use and Medical Disclaimer</a>'), ('>Çerez tercihleri</button>', '>Cookie preferences</button>'),
    ('<span>İkonlar: Lucide (ISC lisansı)</span>', '<span>Icons: Lucide (ISC licence)</span>'),
]

def asistan_en(at):
    for a, b in ASISTAN_EN:
        if a not in at:
            raise SystemExit('asistan/index.html: çevrilecek metin bulunamadı: ' + a)
        at = at.replace(a, b)
    a0, a1 = '<!-- nav-dd:start (tools/build.py) -->', '<!-- nav-dd:end -->'
    at = at[:at.index(a0) + len(a0)] + '\n' + nav_dd('/en/') + '\n      ' + at[at.index(a1):]
    h0, h1 = '<!-- alt:start (tools/build.py) -->', '<!-- alt:end -->'
    at = at[:at.index(h0) + len(h0)] + '\n' + alt_tags('asistan/', 'en') + '\n' + at[at.index(h1):]
    at = fix_urls(at, '/asistan/', asistan=True)
    # <base>: uygulamanın göreli istekleri (i18n/, version.json) /asistan/ klasöründen yapılır
    at = at.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="/asistan/">\n<script>window.AA_LANG = "en-GB"; window.AA_SITE_ROOT = "/en/";</script>', 1)
    l0, l1 = '<!-- lang:start (tools/build.py) -->', '<!-- lang:end -->'
    at = at[:at.index(l0) + len(l0)] + lang_btn('tr', '/asistan/', 'sx-lang') + at[at.index(l1):]
    at = at.replace('data-root="../"', 'data-root="/en/"')
    at = at.replace('src="/assets/js/search.js" data-root="/en/"', 'src="/assets/js/search.js" data-root="/en/" data-index="/assets/data/araclar-en.json"')
    return at

def between(txt, a, b, new):
    return txt[:txt.index(a) + len(a)] + new + txt[txt.index(b):]

def calc_entries():
    """(katalog girdisi, bölüm) — her hesaplayıcı bir kez; iki katalogda da olan araç ilk (anestezi) bölümünde sayılır."""
    seen = {}
    for name, sec in (('ANESTHESIA_CATALOG', 'anestezi'), ('ICU_CATALOG', 'yogun-bakim')):
        for x in catalog(name):
            if x['calc'] and x['calc'] not in seen:
                seen[x['calc']] = (x, sec)
    if set(seen) != set(CALC_SLUG) or len(set(CALC_SLUG.values())) != len(CALC_SLUG):
        raise SystemExit('CALC_SLUG kataloğa uymuyor: ' + str(set(seen) ^ set(CALC_SLUG)))
    return list(seen.values())

_DRUGS = {l: json.loads((ROOT / f'asistan/i18n/{f}.json').read_text(encoding='utf-8'))['drugs'] for l, f in (('tr', 'tr'), ('en', 'en-GB'))}
_KEYS = {**dict(re.findall(r"id: '(\w+)', key: '(\w+)'", DATA)), 'crystalloidTable': 'crystalloids'}

def calc_about(calc):
    """Aracın kendi bilgi ekranındaki açıklama; infüzyonlarda ilacın kısa tanımı. Yeni tıbbi metin yazılmaz."""
    k = _KEYS.get(calc, calc)
    about = 'bg.about' if calc == 'bloodGasAnalysis' else next((p for p in (f'airway.{k}.about', f'sepsis.{k}.about', f'electro.{k}.about', f'emg.{calc}.about', f'nmb.{calc}.about') if t(p)), None)
    if about:
        return re.sub(r'\s+', ' ', t(about).replace('**', '')).strip()
    tag = t(f'vaso.{k}.tagline') or _DRUGS[LANG].get(calc, {}).get('tagline', '')
    return tag + '.' if tag else ''

# Pompa hızı <-> doz çeviren infüzyon sayfaları: (Türkçe birim, İngilizce birim)
INFUSION_UNIT = {'norepinephrineInfusion': ('mcg/kg/dk', 'mcg/kg/min'), 'epinephrineInfusion': ('mcg/kg/dk', 'mcg/kg/min'), 'dopamineInfusion': ('mcg/kg/dk', 'mcg/kg/min'),
                 'vasopressinInfusion': ('Ü/dk', 'units/min'), 'isoprenalineInfusion': ('mcg/dk', 'mcg/min'), 'dexmedetomidineInfusion': ('mcg/kg/saat', 'mcg/kg/h'),
                 'dobutamineInfusion': ('mcg/kg/dk', 'mcg/kg/min'), 'milrinoneInfusion': ('mcg/kg/dk', 'mcg/kg/min'), 'esmololInfusion': ('mcg/kg/dk', 'mcg/kg/min')}

def _prerender():
    """tools/prerender.js çıktısı. Uygulama metinleri değiştiyse (version.json) yenilenmesi gerektiğini bildirir."""
    out, ver = {}, json.loads((ROOT / 'asistan/version.json').read_text(encoding='utf-8'))['build']
    for l in ('tr', 'en'):
        f = ROOT / f'tools/prerender/{l}.json'
        d = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {'build': None, 'pages': {}}
        if d['build'] != ver:
            print(f'UYARI: tools/prerender/{l}.json eski. `node tools/prerender.js` ve ardından yeniden build.py çalıştırın.')
        out[l] = d['pages']
    return out
PRERENDER = _prerender()

CALC_REFS = json.loads((ROOT / 'tools/calc_refs.json').read_text(encoding='utf-8'))
def calc_notes(calc):
    """Araca özgü açıklama kartı: ne zaman kullanılır, sonuç nasıl yorumlanır, sınırlılıkları, kaynaklar (tools/calc_text.py)."""
    refs, tr, en = calc_text.TEXT[calc]
    txt = en if LANG == 'en' else tr
    heads = L(('Ne zaman kullanılır?', 'Sonuç nasıl yorumlanır?', 'Sınırlılıkları nelerdir?'),
              ('When is it used?', 'How is the result interpreted?', 'What are its limitations?'))
    def ref(k):
        r = CALC_REFS[k]
        a = lambda u, n: f'<a href="{u}" target="_blank" rel="noopener noreferrer">{E(n)}</a>'
        ls = ([a('https://doi.org/' + r['doi'], 'DOI')] if r.get('doi') else []) + ([a(f'https://pubmed.ncbi.nlm.nih.gov/{k}/', 'PubMed')] if k.isdigit() else [a(r['url'], L('Etiket', 'Label'))])
        return f'<li lang="en">{E(r["cite"])} {" · ".join(ls)}</li>'
    return (f'<article class="card ci-notes" aria-labelledby="ci-notes-h"><h2 class="sec-title" id="ci-notes-h">{L("Klinik kullanım ve sınırlılıklar", "Clinical use and limitations")}</h2>'
            + ''.join(f'<h3>{h}</h3><p>{E(p)}</p>' for h, p in zip(heads, txt))
            + f'<h3>{L("Kaynaklar", "References")}</h3><ol>{"".join(map(ref, refs))}</ol>'
            + f'<p class="ci-by"><a href="{L("/", "/en/")}hakkinda/">{L("İçerik nasıl hazırlanıyor?", "How is the content prepared?")}</a> · <a href="{L("/", "/en/")}iletisim/">{L("Hata bildirin", "Report an error")}</a></p></article>')

def calc_info(calc, x, pr):
    """Aracın altındaki bölüm: uygulamanın kendi bilgi kartları ve ilgili sayfalara bağlantılar."""
    entries = {e['calc']: e for e, _ in calc_entries()}
    pre, links, seen = L('/', '/en/'), [], {calc}
    def add(k):
        if k in seen or len(links) >= 6:
            return
        seen.add(k)
        if k.startswith('/'):
            page = PAGE_TITLES[LANG].get(k[1:])
            if page:  # İngilizcesi olmayan sayfaya İngilizce sürümden bağlantı verilmez
                links.append((pre + k[1:], page))
        else:
            links.append((pre + calc_path(k), t(f"catalog.{entries[k]['id']}.title")))
    for k in calc_seo.RELATED.get(calc, ()):
        add(k)
    if len(links) < 4:
        for k, e in entries.items():
            if e['cat'] == x['cat']:
                add(k)
    rel = ''.join(f'<li><a href="{u}">{E(n)}</a></li>' for u, n in links)
    return f'''<section class="calc-info" id="calc-info"><div class="page">{pr['info'] if pr else ''}{calc_notes(calc)}<nav class="card calc-rel" aria-labelledby="calc-rel-h"><h2 class="sec-title" id="calc-rel-h">{L('İlgili araçlar ve sayfalar', 'Related tools and pages')}</h2><ul>{rel}</ul></nav></div></section>'''

# Konum satırı katalogdaki bölümden farklı olan araçlar: (yol, Türkçe ad, İngilizce ad) basamakları. Bromage yoğun bakım kataloğunda
# durur ama nöroaksiyel blok sonrası motor bloğu değerlendirir (2026-12-23). Sayfadaki basamakları asistan-site.js olduğu gibi korur.
CALC_CRUMBS = {'bromageScore': [('anestezi/', 'Anesteziyoloji', 'Anaesthesiology'), ('rejyonel/', 'Rejyonel', 'Regional')]}

TEK_ARAC = {'kan-gazi/': calc_path('bloodGasAnalysis'), 'intraoperatif-sivi/': calc_path('maintenanceFluid'), 'kanama-tolerans/': calc_path('allowableBloodLoss')}

def redirect_page(lang, target):
    """Taşınan adres. GitHub Pages 301 veremez; 0 saniyelik meta yenilemeyi Google kalıcı yönlendirme sayar
    (developers.google.com/search/docs/crawling-indexing/301-redirects). Betik, adresteki # ve ? kısmını korur."""
    msg = 'This page has moved:' if lang == 'en' else 'Bu sayfa taşındı:'
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<title>Anestezim</title>
<link rel="canonical" href="{SITE.rstrip('/') + target}">
<script>location.replace('{target}'+location.search+location.hash)</script>
<meta http-equiv="refresh" content="0; url={target}">
<meta name="viewport" content="width=device-width,initial-scale=1">
</head>
<body><p>{msg} <a href="{target}">{SITE.rstrip('/') + target}</a></p></body>
</html>
'''

PAGE_TITLES = {'tr': {}, 'en': {}}  # canonical yol -> görünür başlık (h1); ana akışta doldurulur

def calc_page(at, x, sec):
    """asistan/index.html (ya da İngilizce kopyası) → tek hesaplayıcının sayfası. LANG ayarlı olmalıdır."""
    calc, canon = x['calc'], calc_path(x['calc'])
    title, sub, about = t(f"catalog.{x['id']}.title"), t(f"catalog.{x['id']}.subtitle"), calc_about(calc)
    pre = L('/', '/en/')
    url = SITE.rstrip('/') + pre + canon
    desc = f'{title}: {sub}.' + (' ' + about if about else '')
    if len(desc) > 165:
        desc = desc[:164].rsplit(' ', 1)[0].rstrip(',;:.–—') + '…'
    full = calc_seo.TITLES[calc][LANG == 'en']
    if len(full) <= 48:
        full += ' — Anestezim'
    inf = calc in INFUSION_UNIT and INFUSION_UNIT[calc]
    if inf:  # infüzyonlarda sayfanın ne yaptığı açıklamada düz cümleyle yazılır
        desc = L(f'{title}: pompa hızını (mL/saat) {inf[0]} dozuna, dozu mL/saate çevirin. Hazırlama, doz aralıkları, uyarılar ve ilaç notları.',
                 f'{title}: convert pump rate (mL/h) to {inf[1]} and dose to mL/h. Preparation, dose ranges, cautions and drug notes.')
    desc = calc_seo.DESCRIPTIONS.get(calc, (desc, desc))[LANG == 'en']
    def rep(rx, new):
        nonlocal at
        at, n = re.subn(rx, lambda m: new, at, count=1)
        if n != 1:
            raise SystemExit(f'asistan/index.html: bulunamadı: {rx}')
    if LANG == 'tr':
        rep(r'<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="/asistan/">')
    rep(r'<!-- calc:start \(tools/build\.py\) -->.*?<!-- calc:end -->', f'<!-- tools/build.py ile üretilir; elle düzenlemeyin. --><script>window.AA_ROUTE = "c-{calc}";</script>')
    rep(r'<meta name="robots" content="noindex">\n', '')  # yalnızca /asistan/ kabuğu dizine kapalıdır
    rep(r'<title>.*?</title>', f'<title>{E(full)}</title>')
    rep(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{E(desc)}">')
    rep(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">')
    rep(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{E(full)}">')
    rep(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{E(desc)}">')
    rep(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">')
    at = between(at, '<!-- alt:start (tools/build.py) -->', '<!-- alt:end -->', '\n' + alt_tags(canon, LANG) + '\n')
    at = between(at, '<!-- lang:start (tools/build.py) -->', '<!-- lang:end -->',
                 lang_btn('en', '/en/' + canon, 'sx-lang') if LANG == 'tr' else lang_btn('tr', '/' + canon, 'sx-lang'))
    steps = [(p, L(tr, en)) for p, tr, en in CALC_CRUMBS.get(calc, ())] or [(sec + '/', SECTIONS[sec]['title'])]
    ust = ''.join(f'<a href="{pre}{p}">{E(n)}</a><span aria-hidden="true">›</span>' for p, n in steps)
    rep(r'(?s)<nav class="sx-crumbs".*?</nav>', f'''<nav class="sx-crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="{pre}">{L('Ana sayfa', 'Home')}</a><span aria-hidden="true">›</span><span id="sx-crumb">{ust}<span aria-current="page">{E(title)}</span></span></nav>''')
    rep(r'<h1 id="sx-title">.*?</h1>', f'<h1 id="sx-title">{E(title)}</h1>')
    # Aracın ilk hali ve bilgi metinleri HTML'de hazır gelir (arama motorları ve yavaş bağlantı için); uygulama açılınca ilk hali kendisi yeniden çizer.
    pr = PRERENDER[LANG].get(CALC_SLUG[calc])
    if not pr:
        print('UYARI: ön içerik yok, `node tools/prerender.js` çalıştırın:', LANG, calc)
    rep(r'<div class="loading">.*?</div></div>', (pr['app'] if pr else f'<div class="loading">{E(title)}…</div>') + '</div>\n' + calc_info(calc, x, pr))
    rep(r'<footer class="sx-footer">', f'''<noscript><div class="sx-wrap"><p>{L("Hesaplayıcının çalışması için tarayıcınızda JavaScript açık olmalıdır.", "The calculator needs JavaScript to be enabled in your browser.")}</p></div></noscript>
<footer class="sx-footer">''')
    return page_ld(at, canon, LANG)

def build(lang):
    set_lang(lang)
    out = {'index.html': home_page()}
    if lang == 'tr':
        out['404.html'] = page_404()
    for slug, s in SECTIONS.items():
        if not s.get('direct'):
            out[f'{slug}/index.html'] = section_page(slug, s)
    if lang == 'tr':  # bu iki aracın arayüz metinleri JS içinde; İngilizceleri sonraki aşamada
        out['blok-zamanlama/index.html'] = blok_zamanlama_page()
        out['ybu-kalori-protein/index.html'] = ybu_kalori_protein_page()
    out['tup-lma-bleyd-boyutu/index.html'] = havayolu_boyut.page(L, icon, head, nav, footer)
    out['preoperatif-ilac-kesme/index.html'] = preop_ilac.page(L, icon, head, nav, footer)
    out['sinir-blogu-ilac-hazirlama/index.html'] = blok_ilac.page(L, icon, head, nav, footer)
    out['ybu-antibiyotik/index.html'] = antibiyotik.page(L, icon, head, nav, footer)
    out['ybu-fosfat-replasmani/index.html'] = fosfat.page(L, icon, head, nav, footer)
    out['ybu-crrt/index.html'] = crrt.page(L, icon, head, nav, footer)
    out['picco-parametreleri/index.html'] = picco.page(L, icon, head, nav, footer)
    out['pediatrik-ilac-dozlari/index.html'] = pediatrik_doz.page(L, icon, head, nav, footer)
    out['beyin-olumu/index.html'] = beyin_olumu.page(L, icon, head, nav, footer)
    out['ybu-mama-secimi/index.html'] = mama_secimi.page(L, icon, head, nav, footer)
    out['ybu-protein-amino-asit/index.html'] = protein_secimi.page(L, icon, head, nav, footer)
    out['kilavuzlar/index.html'] = kilavuz_page()
    out['iletisim/index.html'] = iletisim_page()
    out['gizlilik/index.html'] = gizlilik_page()
    out['hakkinda/index.html'] = hakkinda_page()
    out['kullanim-kosullari/index.html'] = kosullar_page()
    out['sss/index.html'] = sss_page()
    out['rejyonel/lokal-anestezik-doz/index.html'] = local_dose_page()
    out['rejyonel/last-protokolu/index.html'] = last_page()
    out['kilavuzlar/last-protokolu/index.html'] = last_kilavuz_page()
    out['kilavuzlar/erc-2025-als/index.html'] = als_kilavuz_page()
    out['kilavuzlar/malign-hipertermi/index.html'] = mh_kilavuz_page()
    out['kilavuzlar/pediatrik-intraoperatif-arrest/index.html'] = pediatrik_arrest_kilavuz_page()
    return out

ATLAS = 'etkilesim-atlasi/'  # sayfaları tools/build-etkilesim-atlasi.sh üretir (TR + EN)

class lastmod:
    """<lastmod>: sayfanın başlığı, açıklaması ya da ana metni değiştiği gün. Kayıt: tools/lastmod.json (yol -> [özet, tarih])."""
    def __init__(self):
        self.f = ROOT / 'tools/lastmod.json'
        self.old = json.loads(self.f.read_text(encoding='utf-8')) if self.f.exists() else {}
        self.new = {}
    def __call__(self, loc):
        path = loc[len(SITE):]
        txt = (ROOT / path / 'index.html').read_text(encoding='utf-8')
        head_ = ''.join(re.findall(r'<title>.*?</title>|<meta name="description"[^>]*>', txt, re.S))
        body = txt[txt.index('<main'):txt.rindex('<footer')] if '<main' in txt and '<footer' in txt else txt[max(txt.find('<body'), 0):]
        body = re.sub(r'\s+', ' ', re.sub(r'<script.*?</script>|<svg.*?</svg>|<[^>]+>', ' ', body, flags=re.S))
        h = hashlib.sha1((head_ + body).encode()).hexdigest()[:12]
        o = self.old.get(path)
        self.new[path] = o if o and o[0] == h else [h, datetime.date.today().isoformat()]
        return f'<lastmod>{self.new[path][1]}</lastmod>'
    def save(self):
        self.f.write_text('{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in sorted(self.new.items())) + '\n}\n', encoding='utf-8')

if __name__ == '__main__':
    tr_out = build('tr')
    en_out = build('en')
    EN_PAGES.update('/en/' + (p[:-10] if p != 'index.html' else '') for p in en_out)
    EN_PAGES.update(('/en/asistan/', '/en/' + ATLAS))
    for l, pages in (('tr', tr_out), ('en', en_out)):
        PAGE_TITLES[l].update({p[:-10]: html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() for p, txt in pages.items() if (m := re.search(r'<h1[^>]*>(.*?)</h1>', txt, re.S))})
    if set(calc_seo.TITLES) != set(CALC_SLUG):
        raise SystemExit('tools/calc_seo.py TITLES kataloğa uymuyor: ' + str(set(calc_seo.TITLES) ^ set(CALC_SLUG)))
    if set(calc_text.TEXT) != set(CALC_SLUG):
        raise SystemExit('tools/calc_text.py kataloğa uymuyor (yeni hesaplayıcıya açıklama ve kaynak ekleyin): ' + str(set(calc_text.TEXT) ^ set(CALC_SLUG)))
    calcs = sorted(calc_path(x['calc']) for x, _ in calc_entries())
    EN_PAGES.update('/en/' + c for c in calcs)
    en_search = search_json()
    set_lang('tr')
    out = {}
    for p, txt in tr_out.items():
        canon = '' if p in ('index.html', '404.html') else p[:-10]
        has = p != '404.html' and p in en_out
        txt = txt.replace('<!--LANGBTN-->', lang_btn('en', '/en/' + canon if has else '/en/'))
        out[p] = page_ld(txt.replace('<!--ALT-->', alt_tags(canon, 'tr') if has else ''), canon, 'tr')
    for p, txt in en_out.items():
        canon = '' if p == 'index.html' else p[:-10]
        txt = txt.replace('<!--LANGBTN-->', lang_btn('tr', '/' + canon)).replace('<!--ALT-->', alt_tags(canon, 'en'))
        out['en/' + p] = page_ld(fix_urls(txt, '/en/' + canon), canon, 'en')
    # Tek araçlık eski bölüm adresleri aracın kendi sayfasına yönlenir; site içi bağlantılar doğrudan yeni adrese gider
    for sl, target in TEK_ARAC.items():
        for p in out:
            out[p] = re.sub(rf'href="((?:\.\./)*|/|/en/){sl}"', rf'href="\g<1>{target}"', out[p])
    rules = []
    for sl, target in TEK_ARAC.items():
        for l, pre in (('tr', ''), ('en', 'en/')):
            out[f'{pre}{sl}index.html'] = redirect_page(l, '/' + pre + target)
            rules.append(f'/{pre}{sl} /{pre}{target} 301')
    # GitHub Pages bu dosyayı okumaz; site Cloudflare Pages'e taşınırsa gerçek 301 olarak devreye girer (_headers gibi)
    (ROOT / '_redirects').write_text('# tools/build.py ile üretilir. Yalnızca Cloudflare Pages okur; GitHub Pages\'te yönlendirmeyi sayfaların kendisi yapar.\n'
                                     + '\n'.join(rules) + '\n', encoding='utf-8')
    for p, txt in out.items():
        f = ROOT / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(txt, encoding='utf-8')
    if ADSENSE_CLIENT:  # AdSense yetkili satıcı kaydı (ads.txt)
        (ROOT / 'ads.txt').write_text(f"google.com, {ADSENSE_CLIENT.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n", encoding='utf-8')
    # /asistan/index.html elle yazılır; yalnızca üst menüdeki açılır başlıklar işaretler arasına yazılır.
    ap = ROOT / 'asistan/index.html'
    at = ap.read_text(encoding='utf-8')
    a0, a1 = '<!-- nav-dd:start (tools/build.py) -->', '<!-- nav-dd:end -->'
    if a0 in at and a1 in at:
        at = at[:at.index(a0) + len(a0)] + '\n' + nav_dd('../') + '\n      ' + at[at.index(a1):]
        l0, l1 = '<!-- lang:start (tools/build.py) -->', '<!-- lang:end -->'
        at = at[:at.index(l0) + len(l0)] + lang_btn('en', '/en/asistan/', 'sx-lang') + at[at.index(l1):]
        h0, h1 = '<!-- alt:start (tools/build.py) -->', '<!-- alt:end -->'
        at = at[:at.index(h0) + len(h0)] + '\n' + alt_tags('asistan/', 'tr') + '\n' + at[at.index(h1):]
        # Eski hesaplayıcı adresleri (/asistan/#c-...) aracın kendi sayfasına gider
        at = between(at, '<!-- calc:start (tools/build.py) -->', '<!-- calc:end -->',
                     "<script>(function(){var m=" + json.dumps(CALC_SLUG, separators=(',', ':')) + ",h=location.hash.slice(1),s=h.indexOf('c-')===0&&m[h.slice(2)];if(s)location.replace((window.AA_SITE_ROOT||'/')+'hesaplayici/'+s+'/')})()</script>")
        ap.write_text(at, encoding='utf-8')
        # İngilizce hesaplayıcılar: aynı uygulama, /en/asistan/ adresinde en-GB metinleriyle (kopya üretilir, elle düzenlemeyin)
        set_lang('en')
        ep = ROOT / 'en/asistan/index.html'
        ep.parent.mkdir(parents=True, exist_ok=True)
        en_at = asistan_en(at)
        ep.write_text(en_at, encoding='utf-8')
        # Hesaplayıcı sayfaları (TR + EN)
        for lang, src, pre in (('en', en_at, 'en/'), ('tr', at, '')):
            set_lang(lang)
            for x, sec in calc_entries():
                f = ROOT / pre / calc_path(x['calc']) / 'index.html'
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(calc_page(src, x, sec), encoding='utf-8')
    # Site haritası: sayfalar yazıldıktan sonra, içeriği gerçekten değişen sayfanın tarihi yenilenir
    urls = [''] + sorted([p[:-10] for p in tr_out if p not in ('index.html', '404.html') and p[:-10] not in TEK_ARAC] + [ATLAS] + calcs)
    lm = lastmod()
    def sm_url(loc, canon):
        if canon not in calcs and canon != ATLAS and canon + 'index.html' not in en_out and not (canon == '' and 'index.html' in en_out):
            return f'  <url><loc>{loc}</loc>{lm(loc)}</url>'
        alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{SITE}{pre}{canon}"/>' for h, pre in (('tr', ''), ('en', 'en/'), ('x-default', '')))
        return f'  <url><loc>{loc}</loc>{lm(loc)}{alts}</url>'
    rows = [sm_url(SITE + u, u) for u in urls] + [sm_url(SITE + 'en/' + u, u) for u in [''] + sorted([p[:-10] for p in en_out if p != 'index.html' and p[:-10] not in TEK_ARAC] + [ATLAS] + calcs)]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + \
         '\n'.join(rows) + '\n</urlset>\n'
    (ROOT / 'sitemap.xml').write_text(sm, encoding='utf-8')
    lm.save()
    d = ROOT / 'assets/data'
    d.mkdir(parents=True, exist_ok=True)
    (d / 'araclar.json').write_text(json.dumps(search_json(), ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (d / 'preop-marka.json').write_text(preop_ilac.marka_json(), encoding='utf-8')
    (d / 'araclar-en.json').write_text(json.dumps(en_search, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    for slug, s in SECTIONS.items():
        print(f"{slug}: {len(s['ready'])} hazır, {len(s['items']) - len(s['ready'])} yakında")
    print('arama dizini:', len(search_json()['items']), 'kayıt')
