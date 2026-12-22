"""PiCCO parametreleri (/picco-parametreleri/, /en/...). tools/build.py çağırır.

Kural: normal aralıklar üreticinin (Getinge/Pulsion) yayımladığı tablodandır; eşik ve sınırlamalar REF'teki makalelerden.
Bir parametreyi değiştirmek için yalnız P(...) satırını düzenleyin; sayı, çubuk ve özet tablo aynı değerden üretilir.
Metinler kısa tutulur (Enes: "çok detaylı, boğucu olmasın; renkli, büyük").
"""
import html, re

E = html.escape
TARIH = ('22 Aralık 2026', '22 December 2026')

# anahtar -> (künye, DOI veya adres, PMID)
REF = {
    'info': ('Getinge / Pulsion Medical Systems. PiCCO infoflip: haemodynamic parameters and normal ranges.', 'https://www.getinge.com/dam/hospital/documents/english/picco-infoflip-en-non_us.pdf', None),
    'tree': ('Getinge / Pulsion Medical Systems. PiCCO decision tree. 2024.', 'https://www.getinge.com/dam/hospital/documents/english/picco-decision-tree-en-non_us.pdf', None),
    'tptd': ('Monnet X, Teboul JL. Transpulmonary thermodilution: advantages and limits. Crit Care. 2017;21(1):147.', '10.1186/s13054-017-1739-5', '28625165'),
    'eich': ('Eichhorn V, Goepfert MS, Eulenburg C, Malbrain ML, Reuter DA. Comparison of values in critically ill patients for global end-diastolic volume and extravascular lung water measured by transcardiopulmonary thermodilution: a meta-analysis of the literature. Med Intensiva. 2012;36(7):467-474.', '10.1016/j.medin.2011.11.014', '22285070'),
    'marik': ('Marik PE, Cavallazzi R, Vasu T, Hirani A. Dynamic changes in arterial waveform derived variables and fluid responsiveness in mechanically ventilated patients: a systematic review of the literature. Crit Care Med. 2009;37(9):2642-2647.', '10.1097/CCM.0b013e3181a590da', '19602972'),
    'hert': ('De Hert SG, Robert D, Cromheecke S, Michard F, Nijs J, Rodrigus IE. Evaluation of left ventricular function in anesthetized patients using femoral artery dP/dt(max). J Cardiothorac Vasc Anesth. 2006;20(3):325-330.', '10.1053/j.jvca.2005.11.006', '16750731'),
    'finc': ('Fincke R, Hochman JS, Lowe AM, et al. Cardiac power is the strongest hemodynamic correlate of mortality in cardiogenic shock: a report from the SHOCK trial registry. J Am Coll Cardiol. 2004;44(2):340-348.', '10.1016/j.jacc.2004.03.060', '15261929'),
    'tag13': ('Tagami T, Sawabe M, Kushimoto S, et al. Quantitative diagnosis of diffuse alveolar damage using extravascular lung water. Crit Care Med. 2013;41(9):2144-2150.', '10.1097/CCM.0b013e31828a4643', '23760152'),
    'joz': ('Jozwiak M, Teboul JL, Monnet X. Extravascular lung water in critical care: recent advances and clinical applications. Ann Intensive Care. 2015;5(1):38.', '10.1186/s13613-015-0081-9', '26546321'),
    'kush': ('Kushimoto S, Taira Y, Kitazawa Y, et al. The clinical usefulness of extravascular lung water and pulmonary vascular permeability index to diagnose and characterize pulmonary edema: a prospective multicenter study. Crit Care. 2012;16(6):R232.', '10.1186/cc11898', '23232188'),
}

SUREKLI, TERMO, IKISI, LAB, MODUL = 's', 't', 'i', 'l', 'm'
KAYNAK = {SUREKLI: ('Sürekli', 'Continuous'), TERMO: ('Soğuk bolusla', 'Cold bolus'), IKISI: ('Bolus + sürekli', 'Bolus + continuous'), LAB: ('Kan gazı / sensör', 'Blood gas / sensor'), MODUL: ('Ek modül', 'Add-on module')}


def P(k, ad, lo, hi, unit, olc, tip, ne, az, cok, onek='', dusuk_iyi=False):
    """dusuk_iyi: düşük değer sorun değildir, etiket "Normalse" olur. k: kısaltma, lo/hi: normal aralık (None: yok), olc: çubuk ölçeği (alt, üst), az/cok: düşük/yüksek ne demek"""
    return dict(k=k, ad=ad, lo=lo, hi=hi, unit=unit, olc=olc, tip=tip, ne=ne, az=az, cok=cok, onek=onek, dusuk_iyi=dusuk_iyi)


# (kimlik, ikon, başlık, yanıtladığı soru, parametreler)
GRUPLAR = [
 ('akim', 'heart-pulse', ('Kan akımı', 'Blood flow'), ('Kalp yeterli kan pompalıyor mu?', 'Is the heart pumping enough blood?'), [
  P('CI', ('Kardiyak indeks', 'Cardiac index'), 3, 5, 'L/dk/m²', (1, 7), IKISI,
    ('Kalbin bir dakikada pompaladığı kan, vücut yüzeyine göre.', 'Blood pumped by the heart per minute, for body surface area.'),
    ('Volüm eksikliği, pompa yetmezliği veya yüksek damar direnci.', 'Volume deficit, pump failure or high vascular resistance.'),
    ('Hiperdinamik dolaşım, ör. sepsis.', 'Hyperdynamic circulation, e.g. sepsis.')),
  P('SVI', ('Atım hacmi indeksi', 'Stroke volume index'), 40, 60, 'mL/m²', (10, 90), SUREKLI,
    ('Kalbin tek atımda attığı kan.', 'Blood ejected in a single beat.'),
    ('Kalp az doluyor veya zayıf kasılıyor.', 'The heart is underfilled or contracting weakly.'),
    ('Dolum iyi, kasılma güçlü veya damar direnci düşük.', 'Good filling, strong contraction or low vascular resistance.')),
  P('HR', ('Kalp hızı', 'Heart rate'), 60, 100, ('atım/dk', 'beats/min'), (20, 140), SUREKLI,
    ('Dakikadaki atım sayısı. Atım hacmiyle çarpımı kalp debisini verir.', 'Beats per minute. Multiplied by stroke volume it gives cardiac output.'),
    ('Bradikardi: atım hacmi artmazsa debi düşer.', 'Bradycardia: output falls unless stroke volume rises.'),
    ('Taşikardi: volüm eksikliği, ağrı, ateş, aritmi arayın.', 'Tachycardia: look for volume deficit, pain, fever, arrhythmia.')),
 ]),
 ('onyuk', 'droplets', ('Ön yük', 'Preload'), ('Kalp yeterince dolu mu?', 'Is the heart full enough?'), [
  P('GEDI', ('Global diyastol sonu hacim indeksi', 'Global end-diastolic volume index'), 680, 800, 'mL/m²', (440, 1040), TERMO,
    ('Diyastol sonunda dört kalp boşluğundaki toplam kan.', 'Total blood in all four heart chambers at end-diastole.'),
    ('Kalp az dolu, volüm eksikliği olabilir.', 'Low filling, possible volume deficit.'),
    ('Kalp fazla dolu veya boşlukları geniş. Septik hastalarda ortalama 788’dir.{eich}', 'Overfilled or dilated heart. The mean in septic patients is 788.{eich}')),
  P('ITBI', ('İntratorasik kan hacmi indeksi', 'Intrathoracic blood volume index'), 850, 1000, 'mL/m²', (550, 1300), TERMO,
    ('Kalp ve akciğer damarlarındaki toplam kan. GEDI’nin yaklaşık 1,25 katıdır.{tptd}', 'Total blood in the heart and lung vessels. About 1.25 times GEDI.{tptd}'),
    ('GEDI gibi: dolum az.', 'As for GEDI: low filling.'),
    ('GEDI gibi: dolum fazla.', 'As for GEDI: high filling.')),
 ]),
 ('sivi', 'activity', ('Sıvı yanıtı', 'Fluid responsiveness'), ('Sıvı verirsem debi artar mı?', 'Will output rise if I give fluid?'), [
  P('SVV', ('Atım hacmi değişkenliği', 'Stroke volume variation'), 0, 10, '%', (0, 25), SUREKLI,
    ('Atım hacminin solunumla ne kadar oynadığı.', 'How much stroke volume swings with breathing.'),
    ('Sıvı verince debi artışı beklenmez.', 'Output is not expected to rise with fluid.'),
    ('Sıvı verilince debi artabilir. Çalışmalarda ortalama eşik %11,6.{marik}', 'Output may rise with fluid. Mean threshold in studies 11.6%.{marik}'), onek='<', dusuk_iyi=True),
  P('PPV', ('Nabız basıncı değişkenliği', 'Pulse pressure variation'), 0, 10, '%', (0, 25), SUREKLI,
    ('Nabız basıncının solunumla ne kadar oynadığı.', 'How much pulse pressure swings with breathing.'),
    ('Sıvı verince debi artışı beklenmez.', 'Output is not expected to rise with fluid.'),
    ('Sıvı verilince debi artabilir. Çalışmalarda ortalama eşik %12,5.{marik}', 'Output may rise with fluid. Mean threshold in studies 12.5%.{marik}'), onek='<', dusuk_iyi=True),
 ]),
 ('ardyuk', 'gauge', ('Ard yük', 'Afterload'), ('Damarlar gevşek mi, kasılmış mı?', 'Are the vessels relaxed or constricted?'), [
  P('SVRI', ('Sistemik vasküler direnç indeksi', 'Systemic vascular resistance index'), 1700, 2400, 'dyn·s·cm⁻⁵·m²', (600, 3500), SUREKLI,
    ('Kalbin karşısında kan pompaladığı damar direnci.', 'The vascular resistance the heart pumps against.'),
    ('Vazodilatasyon, ör. septik veya anafilaktik şok.', 'Vasodilation, e.g. septic or anaphylactic shock.'),
    ('Vazokonstriksiyon: düşük debi, hipotermi, vazopresör.', 'Vasoconstriction: low output, hypothermia, vasopressors.')),
  P('MAP', ('Ortalama arter basıncı', 'Mean arterial pressure'), 70, 105, 'mmHg', (30, 145), SUREKLI,
    ('Organları besleyen ortalama basınç.', 'The mean pressure that perfuses the organs.'),
    ('Organ perfüzyonu tehlikede. Neden debi mi, direnç mi: CI ve SVRI’ye bakın.', 'Organ perfusion at risk. Output or resistance? Check CI and SVRI.'),
    ('Kalbin iş yükü artar.', 'Cardiac workload rises.')),
 ]),
 ('kasilma', 'zap', ('Kasılma gücü', 'Contractility'), ('Pompa güçlü mü?', 'Is the pump strong?'), [
  P('GEF', ('Global ejeksiyon fraksiyonu', 'Global ejection fraction'), 25, 35, '%', (5, 55), TERMO,
    ('Kalpteki kanın bir atımda atılan yüzdesi. Ekodaki EF değildir, normali daha düşüktür.', 'Percentage of blood in the heart ejected per beat. Not the echo EF, its normal is lower.'),
    ('Kasılma zayıf olabilir. Sağ ventrikül genişlemesi de düşürür.{tptd} Eko ile doğrulayın.', 'Contraction may be weak. Right ventricular dilation also lowers it.{tptd} Confirm with echo.'),
    ('Güçlü kasılma veya az dolu kalp.', 'Strong contraction or an underfilled heart.')),
  P('CFI', ('Kardiyak fonksiyon indeksi', 'Cardiac function index'), 4.5, 6.5, ('1/dk', '1/min'), (1.5, 9.5), TERMO,
    ('Debinin kalpteki kan hacmine oranı (CO / GEDV).{tptd}', 'Cardiac output relative to blood volume in the heart (CO / GEDV).{tptd}'),
    ('Kalp dolu ama iyi pompalamıyor olabilir.', 'The heart may be full but pumping poorly.'),
    ('Kalp, dolumuna göre iyi pompalıyor.', 'The heart pumps well for its filling.')),
  P('CPI', ('Kardiyak güç indeksi', 'Cardiac power index'), 0.5, 0.7, 'W/m²', (0.1, 1.1), SUREKLI,
    ('Kalbin ürettiği güç: akım ile basıncın birleşimi.', 'Power generated by the heart: flow and pressure combined.'),
    ('Kardiyojenik şokta düşük değer daha yüksek mortaliteyle ilişkilidir.{finc}', 'In cardiogenic shock a low value is associated with higher mortality.{finc}'),
    ('Yüksek akım, yüksek basınç veya ikisi birden.', 'High flow, high pressure or both.')),
  P('dPmx', ('Arter basıncının en yüksek artış hızı', 'Maximum rate of arterial pressure rise'), None, None, 'mmHg/s', None, SUREKLI,
    ('Basınç eğrisinin yükselme hızı. Sol ventrikül kasılmasının dolaylı göstergesi.', 'How fast the pressure curve rises. An indirect marker of left ventricular contraction.'),
    ('Kasılma zayıflıyor olabilir.', 'Contraction may be weakening.'),
    ('Dobutamin gibi inotropla yükselmesi beklenir.{hert}', 'Expected to rise with an inotrope such as dobutamine.{hert}')),
 ]),
 ('akciger', 'lungs', ('Akciğer ödemi', 'Pulmonary oedema'), ('Akciğerde su var mı, neden?', 'Is there water in the lungs, and why?'), [
  P('ELWI', ('Ekstravasküler akciğer suyu indeksi', 'Extravascular lung water index'), 3, 7, 'mL/kg', (0, 16), TERMO,
    ('Akciğer dokusu ve alveollerdeki su. Plevral sıvı dahil değildir. Tahmini vücut ağırlığına göre hesaplanır.{joz}', 'Water in lung tissue and alveoli. Excludes pleural fluid. Indexed to predicted body weight.{joz}'),
    ('Akciğer ödemi beklenmez.', 'Pulmonary oedema is unlikely.'),
    ('10’un üzeri akciğer ödemini düşündürür.{tag13,kush} Sıvı verirken dikkat.', 'Above 10 suggests pulmonary oedema.{tag13,kush} Take care with fluids.'), dusuk_iyi=True),
  P('PVPI', ('Pulmoner vasküler permeabilite indeksi', 'Pulmonary vascular permeability index'), 1, 3, '', (0, 5), TERMO,
    ('Akciğer damarlarının ne kadar sızdırdığı. Ödemin nedenini ayırır.', 'How leaky the lung vessels are. Separates the causes of oedema.'),
    ('ELWI yüksekse: kardiyojenik (hidrostatik) ödem.{kush}', 'If ELWI is high: cardiogenic (hydrostatic) oedema.{kush}'),
    ('ELWI de yüksekse: geçirgenlik ödemi, ör. ARDS.{tptd,kush}', 'If ELWI is also high: permeability oedema, e.g. ARDS.{tptd,kush}'), dusuk_iyi=True),
 ]),
 ('oksijen', 'wind', ('Oksijen dengesi', 'Oxygen balance'), ('Dokulara yeterli oksijen gidiyor mu?', 'Is enough oxygen reaching the tissues?'), [
  P('ScvO₂', ('Santral venöz oksijen satürasyonu', 'Central venous oxygen saturation'), 70, 80, '%', (45, 100), LAB,
    ('Dokular kullandıktan sonra venöz kanda kalan oksijen.', 'Oxygen left in venous blood after the tissues have used it.'),
    ('Sunum az veya tüketim fazla: debi, Hb ve SaO₂’ye bakın.', 'Low delivery or high consumption: check output, Hb and SaO₂.'),
    ('Dokular oksijeni kullanamıyor olabilir, ör. sepsis.', 'The tissues may be failing to use oxygen, e.g. sepsis.')),
  P('SaO₂', ('Arteriyel oksijen satürasyonu', 'Arterial oxygen saturation'), 96, 100, '%', (84, 100), LAB,
    ('Arter kanındaki hemoglobinin oksijenle doluluğu.', 'How full arterial haemoglobin is with oxygen.'),
    ('Hipoksemi: akciğer, ventilasyon veya şant sorunu.', 'Hypoxaemia: lung, ventilation or shunt problem.'),
    ('%100’de fazla oksijen veriliyor olabilir, PaO₂’ye bakın.', 'At 100% too much oxygen may be given, check PaO₂.')),
  P('DO₂I', ('Oksijen sunum indeksi', 'Oxygen delivery index'), 400, 650, ('mL/dk/m²', 'mL/min/m²'), (100, 950), LAB,
    ('Dokulara dakikada taşınan oksijen. CI, Hb ve SaO₂ belirler.', 'Oxygen carried to the tissues per minute. Set by CI, Hb and SaO₂.'),
    ('Debi, hemoglobin veya satürasyon düşük.', 'Low output, haemoglobin or saturation.'),
    ('Genellikle yüksek debiye bağlıdır.', 'Usually due to high output.')),
  P('VO₂I', ('Oksijen tüketim indeksi', 'Oxygen consumption index'), 125, 175, ('mL/dk/m²', 'mL/min/m²'), (50, 250), LAB,
    ('Dokuların dakikada kullandığı oksijen.', 'Oxygen used by the tissues per minute.'),
    ('Sedasyon, hipotermi veya dokunun oksijeni kullanamaması.', 'Sedation, hypothermia or tissues failing to use oxygen.'),
    ('Ateş, titreme, ajitasyon, ağrı.', 'Fever, shivering, agitation, pain.')),
 ]),
 ('karaciger', 'flask-conical', ('Karaciğer işlevi', 'Liver function'), ('Karaciğer boyayı temizliyor mu?', 'Is the liver clearing the dye?'), [
  P('PDR', ('İndosiyanin yeşili kaybolma hızı', 'Indocyanine green disappearance rate'), 18, 25, ('%/dk', '%/min'), (0, 35), MODUL,
    ('Damardan verilen boyanın (ICG) kandan temizlenme hızı.', 'How fast an injected dye (ICG) is cleared from the blood.'),
    ('Karaciğer işlevi veya kan akımı azalmış.', 'Reduced liver function or liver blood flow.'),
    ('Temizlenme hızlı.', 'Fast clearance.')),
  P('R15', ('15. dakikada kalan ICG', 'ICG retained at 15 minutes'), 0, 10, '%', (0, 25), MODUL,
    ('15 dakika sonra kanda kalan boya oranı.', 'Share of dye left in the blood after 15 minutes.'),
    ('Temizlenme iyi, normal.', 'Good clearance, normal.'),
    ('Karaciğer boyayı yavaş temizliyor.', 'The liver is clearing the dye slowly.'), dusuk_iyi=True),
 ]),
]


def page(L, icon, head, nav, footer):
    en = L('tr', 'en') == 'en'
    pick = lambda v: v if isinstance(v, str) else L(*v)
    used = []

    def cite(txt):
        """{anahtar,anahtar} -> numaralı kaynak bağlantısı"""
        def f(m):
            o = ''
            for k in m[1].split(','):
                if k not in used:
                    used.append(k)
                n = used.index(k) + 1
                o += f'<a href="#k{n}" aria-label="{L("Kaynak", "Reference")} {n}">{n}</a>'
            return f'<sup>{o}</sup>'
        return re.sub(r'\{([a-z0-9,]+)\}', f, E(txt))

    def num(v):
        s = f'{v:g}'
        return s if en else s.replace('.', ',')

    def birim(p):
        u = pick(p['unit'])
        return u.replace('/dk', '/min') if en else u

    def aralik(p):
        if p['lo'] is None:
            return L('Trend', 'Trend')
        s = num(p['hi']) if p['onek'] else f'{num(p["lo"])}–{num(p["hi"])}'
        return p['onek'] + (s if p['unit'] != '%' else s + '%' if en else '%' + s)

    def cubuk(p):
        if p['lo'] is None:
            return f'<p class="pc-trend">{L("Sabit normal aralığı yoktur. Aynı hastada artıyor mu, azalıyor mu ona bakılır.", "No fixed normal range. Watch whether it rises or falls in the same patient.")}{cite("{info}")}</p>'
        a, b = p['olc']
        l, r = (p['lo'] - a) / (b - a) * 100, (p['hi'] - a) / (b - a) * 100
        alt = f'<i style="left:{l:.1f}%">{num(p["lo"])}</i>' if l > 0 else ''
        ust = f'<i style="left:{r:.1f}%">{num(p["hi"])}</i>' if r < 100 else ''
        return (f'<div class="pc-bar" aria-hidden="true"><span class="pc-tr"><b style="left:{l:.1f}%;width:{r - l:.1f}%"></b></span>{alt}{ust}</div>')

    def kart(p):
        u = '' if p['unit'] == '%' or not p['unit'] else f'<small>{E(birim(p))}</small>'
        trend = p['lo'] is None
        return (f'<article class="pc-k"><div class="pc-top"><div class="pc-ad"><h3>{E(p["k"])}</h3><span class="pc-tip">{E(pick(KAYNAK[p["tip"]]))}</span></div>'
                f'<p class="pc-uz">{E(pick(p["ad"]))}</p>'
                f'<p class="pc-deg"><span class="sr-only">{L("Normal değer:", "Normal value:")} </span><b>{E(aralik(p))}</b>{u}</p></div>'
                f'<div class="pc-alt">{cubuk(p)}<p class="pc-ne">{cite(pick(p["ne"]))}</p>'
                f'<dl><div class="pc-az"><dt>{L("✓ Normalse", "✓ Normal") if p["dusuk_iyi"] else "↓ " + (L("Azalıyorsa", "Falling") if trend else L("Düşükse", "Low"))}</dt><dd>{cite(pick(p["az"]))}</dd></div>'
                f'<div class="pc-cok"><dt>↑ {L("Artıyorsa", "Rising") if trend else L("Yüksekse", "High")}</dt><dd>{cite(pick(p["cok"]))}</dd></div></dl></div></article>')

    root = '../'
    title = L('PiCCO Parametreleri', 'PiCCO Parameters')
    lead = L('PiCCO monitöründeki her değerin normal aralığı ve ne anlattığı, tek bakışta.', 'The normal range and meaning of every value on the PiCCO monitor, at a glance.')
    norm = cite(L('Normal aralıklar üreticinin tablosundandır.{info,tree}', 'Normal ranges are from the manufacturer’s table.{info,tree}'))
    toc = ''.join(f'<a class="pc-s pc-{g}" href="#{g}">{icon(ik)}<span><b>{E(pick(ad))}</b><em>{E(pick(soru))}</em></span></a>' for g, ik, ad, soru, _ in GRUPLAR)
    bolum = ''
    for g, ik, ad, soru, ps in GRUPLAR:
        ek = ''
        if g == 'sivi':
            ek = f'<p class="pc-uyari">{icon("triangle-alert")}<span>{cite(L("Yalnız tam kontrollü ventilasyonda, tidal hacim en az 8 mL/kg iken ve sinüs ritminde güvenilirdir.{info} Hasta kendi soluyorsa veya aritmi varsa kullanmayın.{tptd}", "Reliable only with fully controlled ventilation, tidal volume of at least 8 mL/kg and sinus rhythm.{info} Do not use with spontaneous breathing or arrhythmia.{tptd}"))}</span></p>'
        bolum += (f'<section class="pc-g pc-{g}" aria-labelledby="{g}"><header><span class="pc-ik">{icon(ik)}</span><div><h2 id="{g}">{E(pick(ad))}</h2><p>{E(pick(soru))}</p></div></header>{ek}'
                  f'<div class="pc-liste n{len(ps)}">{"".join(kart(p) for p in ps)}</div></section>')
    ipucu = ''.join(f'<li>{cite(L(a, b))}</li>' for a, b in [
        ('Soğuk bolusu 3 kez verip ortalamasını alın. %12’den küçük değişim ölçüm oynaması olabilir.{tptd}', 'Average 3 cold boluses. A change below 12% may be measurement noise.{tptd}'),
        ('Son kalibrasyondan 1 saat veya daha fazla geçtiyse, sürekli debiye güvenmeden önce yeniden kalibre edin.{tptd}', 'If 1 hour or more has passed since calibration, recalibrate before relying on continuous output.{tptd}'),
        ('Soğuk bolus femoral venden verilirse GEDI yüksek çıkar.{tptd}', 'GEDI reads high when the cold bolus is given through a femoral vein.{tptd}'),
        ('GEDI ön yükü gösterir, sıvı yanıtını iyi öngörmez.{tptd,marik}', 'GEDI shows preload but predicts fluid responsiveness poorly.{tptd,marik}'),
        ('ELWI pulmoner embolide düşük, büyük plevral efüzyonda yüksek ölçülebilir.{tptd}', 'ELWI may read low in pulmonary embolism and high with large pleural effusions.{tptd}'),
        ('ECMO sırasında termodilüsyon ölçümleri kullanılmaz.{tptd}', 'Thermodilution measurements cannot be used during ECMO.{tptd}')])
    refs = ''
    for i, k in enumerate(used):
        t, u, pm = REF[k]
        doi = u.startswith('10.')
        refs += (f'<li id="k{i + 1}"><span class="n">{i + 1}</span><span>{E(t)}<br><a class="verify" href="{E("https://doi.org/" + u if doi else u)}" target="_blank" rel="noopener noreferrer">{E("DOI: " + u) if doi else L("Belgeyi aç", "Open document")}</a>'
                 + (f' · <a class="verify" href="https://pubmed.ncbi.nlm.nih.gov/{pm}/" target="_blank" rel="noopener noreferrer">PMID: {pm}</a>' if pm else '') + '</span></li>')
    return head(f'{title} — Anestezim', lead, root, 'picco-parametreleri/') + nav(root, 'yogun-bakim') + f"""
<main id="icerik">
<header class="page-hero icu pd-hero">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="../">{L('Ana sayfa', 'Home')}</a>{icon("chevron-right")}<a href="../yogun-bakim/">{L('Yoğun Bakım', 'Intensive Care')}</a>{icon("chevron-right")}<span aria-current="page">{E(title)}</span></nav>
    <h1>{E(title)}</h1>
    <p class="lead">{E(lead)}</p>
  </div>
</header>
<section style="--c:var(--icu-ink)">
  <div class="container tool-page wide">
    <div class="pc">
      <nav class="pc-toc" aria-label="{L('Parametre grupları', 'Parameter groups')}">{toc}</nav>
      {bolum}
      <section class="card prose" aria-labelledby="ipucu">
        <h2 id="ipucu">{L('Değer ne zaman yanıltır?', 'When can a value mislead?')}</h2>
        <ul>{ipucu}</ul>
      </section>
      <aside class="callout warn"><strong>{L('Tek değerle karar vermeyin.', 'Do not decide on a single value.')}</strong> {norm} {cite(L('Bunlar erişkin içindir ve tedavi hedefi değildir; kritik hastada sıklıkla aşılır.{eich} Hastanın kliniği, laktat ve eko ile birlikte değerlendirin.', 'They are for adults and are not treatment targets; critically ill patients often exceed them.{eich} Interpret together with the clinical picture, lactate and echo.'))}</aside>
      <section class="card prose" aria-labelledby="kaynaklar">
        <h2 id="kaynaklar">{L('Kaynaklar', 'References')}</h2>
        <details class="pc-kay"><summary>{L(f'{len(used)} kaynağı göster', f'Show {len(used)} references')}{icon('chevron-down')}</summary><ol class="ref-list">{refs}</ol></details>
        <p class="muted small">{L('Düşük ve yüksek değer yorumlarından kaynak numarası taşımayanlar genel dolaşım fizyolojisine dayanır.', 'Low and high value notes without a reference number rest on general circulatory physiology.')} {L('Son güncelleme', 'Last updated')}: {pick(TARIH)}.</p>
      </section>
    </div>
  </div>
</section>
</main>
""" + footer(root).replace('</body>', """<script>(function(){var d=document.querySelector('.pc-kay');function o(){if(/^#k\\d+$/.test(location.hash)&&d){d.open=true;var e=document.getElementById(location.hash.slice(1));e&&e.scrollIntoView({block:'center'})}}addEventListener('hashchange',o);document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('.pc sup a');if(a)d.open=true});o()})()</script></body>""")
