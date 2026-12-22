"""Beyin ölümü ve donör bakımı (/beyin-olumu/, /en/beyin-olumu/). tools/build.py çağırır.

Kural: her eşik ve doz REF'teki, okunmuş bir kaynağa dayanır; kaynaklar ayrışıyorsa fark sayfada yazılır.
Apne testi kararı assets/js/beyin-olumu.js içindedir (test: node tools/test-beyin-olumu.js). Hasta bilgisi saklanmaz.
Yönetmeliğin ve Sağlık Bakanlığı rehberlerinin resmî metinleri otomatik okunamadı; yönetmelik maddeleri onu aktaran
kaynaklardan (ozgul, toprak, doktorclub) alındı.
"""
import html, re

E = html.escape
TARIH = ('22 Aralık 2026', '22 December 2026')

# anahtar -> (künye, DOI ya da adres, PMID)
REF = {
    'aan23': ('Greer DM, Kirschen MP, Lewis A, et al. Pediatric and Adult Brain Death/Death by Neurologic Criteria Consensus Guideline (AAN/AAP/CNS/SCCM). Neurology. 2023;101(24):1112-1132.', '10.1212/WNL.0000000000207740', '37821233'),
    'toprak': ('Toprak S. Ölüm: Giriş (ders notu; Organ Nakli Hizmetleri Yönetmeliği 2022 beyin ölümü ölçütleri). 14.01.2026.', 'https://sadiktoprak.com/wp-content/uploads/olum.pdf', ''),
    'doktorclub': ('Beyin ölümü ve organ bağışı bildirimi (2238 sayılı Kanun ve Organ Nakli Hizmetleri Yönetmeliği özeti). DoktorClub Acil Odası.', 'https://doktorclub.com/acil-odasi/mevzuat/beyin-olumu-ve-organ-bagisi-bildirimi', ''),
    'refleks': ('Akan M. Koma ve Beyin Sapı Refleksleri. Turk J Intensive Care. 2023;21(Suppl 1):9-10.', '10.4274/tybd.galenos.2023.52207', ''),
    'apne': ('Yanatma S, Özgültekin A. Apne Testi. Turk J Intensive Care. 2023;21(Suppl 1):11-13.', '10.4274/tybd.galenos.2023.32548', ''),
    'tamam': ('Zeyneloğlu P, Bozbay S. Tamamlayıcı Testler. Turk J Intensive Care. 2023;21(Suppl 1):14-17.', 'https://turkishjic.org/issue/download/2023-21-Supplement-1/38', ''),
    'ozel': ('Erkalp K. Beyin Ölümü Tanısında Özel Durumlar. Turk J Intensive Care. 2023;21(Suppl 1):18-21.', '10.4274/tybd.galenos.2023.27122', ''),
    'donor': ('Doğan G, Kayhan O, Kayır S, Demirkıran O. Donör Bakımı. Turk J Intensive Care. 2023;21(Suppl 1):22-28.', '10.4274/tybd.galenos.2023.50570', ''),
    'algo': ('Özgültekin A, Demirkıran O. Beyin Ölümü Tanısı ve Donör Bakımına Algoritmik Yaklaşım. Turk J Intensive Care. 2023;21(Suppl 1):43-46.', '10.4274/tybd.galenos.2023.65882', ''),
    'brez20': ('Westphal GA, Robinson CC, Cavalcanti AB, et al. Brazilian guidelines for the management of brain-dead potential organ donors. Ann Intensive Care. 2020;10(1):169.', '10.1186/s13613-020-00787-0', '33315161'),
    'kan20': ('Canadian Blood Services. Standing Orders for the Medical Management of Neurologically Deceased Organ Donors: Adult. 2020.', 'https://professionaleducation.blood.ca/sites/default/files/donor_managment_standing_orders_adult_20200318.pdf', ''),
    'icsi18': ('Intensive Care Society of Ireland. Management of the Potential Organ Donor: Guidelines, 2nd edition. 2018.', 'https://jficmi.anaesthesia.ie/wp-content/uploads/2023/01/ICSI-Management-of-the-Potential-Organ-Donor-Guidelines-2nd-Edition.pdf', ''),
    'nhsbt': ('NHS Blood and Transplant. Donor Optimisation Extended Care Bundle. 2012.', 'https://nhsbtdbe.blob.core.windows.net/umbraco-assets-corp/4522/donor-optimisation-extended-care-bundle.pdf', ''),
    'jhlt20': ('Copeland H, Hayanga JWA, Neyrinck A, et al. Donor heart and lung procurement: A consensus statement. J Heart Lung Transplant. 2020;39(6):501-517.', '10.1016/j.healun.2020.03.020', '32503726'),
    'jhlto26': ('Ciardi F, Magri C, Rubino A, et al. Contemporary evidence to inform management of deceased potential thoracic organ donors after brain death. JHLT Open. 2026;11:100474.', '10.1016/j.jhlto.2025.100474', '41583417'),
    'fonseca': ('Fonseca BS, Souza VS, Batista TOF, et al. Strategies for hemodynamic maintenance of potential brain-dead donor: integrative review. Einstein (Sao Paulo). 2021;19:eRW5630.', '10.31744/einstein_journal/2021RW5630', '34190847'),
    'icm19': ('Meyfroidt G, Gunst J, Martin-Loeches I, et al. Management of the brain-dead donor in the ICU: general and specific therapy to improve transplantable organ quality. Intensive Care Med. 2019;45(3):343-353.', '10.1007/s00134-019-05551-y', '30741327'),
    'atotw': ('Mishra S. Management of Brain-Dead Donor for Organ Transplant. WFSA Anaesthesia Tutorial of the Week 464.', 'https://resources.wfsahq.org/wp-content/uploads/atow-464-00.pdf', ''),
    'dhar23': ('Dhar R, Marklin GF, Klinkenberg WD, et al. Intravenous Levothyroxine for Unstable Brain-Dead Heart Donors. N Engl J Med. 2023;389(22):2029-2038.', '10.1056/NEJMoa2305969', '38048188'),
}

# 1) Tanı: tik listesi (metin, ayrıntı)
ONKOSUL = [
    (('Komanın nedeni belli', 'Cause of coma established'), ('Yaygın ve geri dönüşsüz beyin hasarı var; görüntülemeyle uyumlu.{toprak,algo}', 'Widespread, irreversible brain injury, consistent with imaging.{toprak,algo}')),
    (('Merkezi vücut ısısı ≥36 °C', 'Core temperature ≥36 °C'), ('≤35,5 °C’ye düştüyse ısıttıktan sonra en az 24 saat bekleyin.{aan23,toprak}', 'If it was ≤35.5 °C, wait at least 24 h after rewarming.{aan23,toprak}')),
    (('Şok yok: SKB ≥100 ve OAB ≥75 mmHg', 'No shock: SBP ≥100 and MAP ≥75 mmHg'), ('Vazopressör ile sağlanabilir. Yönetmelik sayı vermez, “hipotansif şok olmamalı” der.{aan23,toprak}', 'Vasopressors may be used. The Turkish regulation gives no number, only “no hypotensive shock”.{aan23,toprak}')),
    (('İlaç etkisi ve zehirlenme yok', 'No drug effect or intoxication'), ('Sedatif ve opioidlerde en az 5 yarı ömür; organ yetmezliği, obezite ve hipotermide daha uzun bekleyin.{aan23}', 'Wait at least 5 half-lives for sedatives and opioids, longer with organ failure, obesity or hypothermia.{aan23}')),
    (('Kas gevşetici etkisi yok', 'No residual neuromuscular block'), ('Paralizinin geçtiği gösterilmeli.{aan23}', 'Confirm that paralysis has resolved.{aan23}')),
    (('Ağır metabolik, elektrolit, asit-baz ve endokrin bozukluk yok', 'No severe metabolic, electrolyte, acid-base or endocrine disorder'), ('Tabloyu tek başına açıklayabilecek bozukluk düzeltilir.{aan23,toprak}', 'Correct any disorder that could explain the findings.{aan23,toprak}')),
]
MUAYENE = [
    (('Derin koma', 'Deep coma'), ('Ağrılı uyarana (supraorbital, çene eklemi, tırnak yatağı) beyin kaynaklı motor yanıt yok.{algo,refleks}', 'No brain-mediated motor response to pain (supraorbital, temporomandibular, nail bed).{algo,refleks}')),
    (('Pupiller ışığa yanıtsız', 'Pupils unreactive to light'), ('Orta hatta, 4–9 mm.{toprak,refleks}', 'Midposition, 4–9 mm.{toprak,refleks}')),
    (('Kornea refleksi yok', 'No corneal reflex'), ('İki tarafta da.{refleks}', 'On both sides.{refleks}')),
    (('Okülosefalik refleks yok', 'No oculocephalic reflex'), ('Servikal veya kafa tabanı hasarı şüphesinde yapılmaz.{aan23}', 'Do not test if cervical spine or skull base injury is a concern.{aan23}')),
    (('Okülovestibüler (kalorik) yanıt yok', 'No oculovestibular (caloric) response'), ('Baş 30° yukarıda, 50 mL soğuk su, 60 saniye gözlem; diğer kulak en az 5 dakika sonra.{refleks,algo}', 'Head up 30°, 50 mL cold water, watch for 60 seconds; wait at least 5 min before the other ear.{refleks,algo}')),
    (('Öğürme ve öksürük refleksi yok', 'No gag or cough reflex'), ('Farengeal ve trakeal uyarı ile.{aan23,toprak}', 'With pharyngeal and tracheal stimulation.{aan23,toprak}')),
    (('Apne testi beyin ölümüyle uyumlu', 'Apnoea test consistent with brain death'), ('En son yapılır; aşağıdaki adımları izleyin.{aan23}', 'Done last; follow the steps below.{aan23}')),
]

# 2) Apne testi: başlamadan önceki tikler
APNE_ON = [
    (('Muayene bitti, beyin sapı reflekslerinin hiçbiri yok', 'Examination complete, all brainstem reflexes absent'), ''),
    (('Isı ≥36 °C, SKB ≥100 ve OAB ≥75 mmHg, volüm açığı yok', 'Temperature ≥36 °C, SBP ≥100 and MAP ≥75 mmHg, no hypovolaemia'), ''),
    (('Sedatif, opioid ve kas gevşetici etkisi yok', 'No sedative, opioid or muscle relaxant effect'), ''),
    (('Kronik CO₂ yüksekliği ve yüksek servikal kord hasarı yok', 'No chronic hypercapnia and no high cervical cord injury'), ('Varsa bu motoru kullanmayın, destekleyici teste geçin.{apne} AAN, bazal PaCO₂ biliniyorsa testi o değere göre kabul eder.{aan23}', 'If present, do not use this tool; go to ancillary testing.{apne} AAN accepts the test against a known chronic baseline PaCO₂.{aan23}')),
]
APNE_HAZ = [
    (('Arter kateteri var; KH, tansiyon ve SpO₂ sürekli izleniyor', 'Arterial line in place; HR, BP and SpO₂ monitored continuously'), ''),
    (('En az 10 dakika %100 oksijen verildi', '100% oxygen given for at least 10 minutes'), ('Hedef PaO₂ >200 mmHg.{aan23}', 'Target PaO₂ >200 mmHg.{aan23}')),
    (('PEEP 5 cmH₂O iken SpO₂ >%95', 'SpO₂ >95% on PEEP 5 cmH₂O'), ('Ventilatörden ayırmadan önce PEEP’i 5’e indirin.{apne}', 'Lower PEEP to 5 before disconnecting.{apne}')),
    (('Ventilatör ayarlandı, bazal kan gazı alındı', 'Ventilator adjusted, baseline blood gas taken'), ('PaCO₂ 35–45 mmHg, pH 7,35–7,45.{aan23}', 'PaCO₂ 35–45 mmHg, pH 7.35–7.45.{aan23}')),
]
APNE_AYIR = [
    (('Hastayı ventilatörden ayırın', 'Disconnect the ventilator'), ('Ventilatörün kendi kendini tetiklemesi yalancı solunum gösterebilir.{apne}', 'Ventilator auto-triggering can mimic breathing.{apne}')),
    (('Oksijeni sürdürün: karinanın hemen üstüne 4–6 L/dk', 'Keep oxygen flowing: 4–6 L/min just above the carina'), ('Kateter çapı tüp iç çapının %70’inden küçük olmalı. Seçenek: CPAP ile %100 oksijen.{aan23}', 'Catheter under 70% of the tube diameter. Alternative: 100% oxygen by CPAP.{aan23}')),
    (('Göğüs ve karnı açın, solunum hareketini kesintisiz izleyin', 'Expose chest and abdomen and watch continuously for breathing'), ''),
]

# 3) Donör bakımı: sıra, ilaç, hangi durumda, doz satırları [(ad, doz)], not, hesaplayıcı
ILAC = [
    ('0', ('Önce volüm', 'Volume first'), ('Hipovolemi varsa', 'If hypovolaemic'),
     [(('Isıtılmış dengeli kristaloid', 'Warmed balanced crystalloid'), ('<b>20–30 mL/kg</b>, 30 dakikada{donor,brez20}', '<b>20–30 mL/kg</b> over 30 min{donor,brez20}'), 'k:20:30:mL')],
     ('Hidroksietil nişasta önerilmez.{donor} Düzelince sıvı yüklemeyin, nötr denge hedefleyin.{brez20}', 'Hydroxyethyl starch is not recommended.{donor} Once stable, avoid overload and aim for neutral balance.{brez20}'), ''),
    ('1', ('Vazopressin', 'Vasopressin'), ('İlk tercih vazopressör', 'First-choice vasopressor'),
     [(('Yükleme', 'Bolus'), ('<b>1 Ü</b> IV{brez20,icsi18}', '<b>1 U</b> IV{brez20,icsi18}'), ''),
      (('İnfüzyon', 'Infusion'), ('<b>0,5–2,4 Ü/saat</b> (0,01–0,04 Ü/dk){brez20,icsi18}', '<b>0.5–2.4 U/h</b> (0.01–0.04 U/min){brez20,icsi18}'), '')],
     ('Kiloya göre verilmez. 2,4 Ü/saatin üzerine çıkmayın.{jhlt20} Poliüriyi de azaltır, katekolamin gereksinimini düşürür.{jhlto26}', 'Not weight-based. Do not exceed 2.4 U/h.{jhlt20} It also reduces polyuria and catecholamine needs.{jhlto26}'), 'vazopressin-infuzyonu'),
    ('2', ('Noradrenalin', 'Noradrenaline'), ('OAB hâlâ <65 mmHg ise ekleyin', 'Add if MAP is still <65 mmHg'),
     [(('Çalışmalarda kullanılan', 'Used in donor studies'), ('<b>0,04–0,19 µg/kg/dk</b>{fonseca}', '<b>0.04–0.19 µg/kg/min</b>{fonseca}'), 'd:0.04:0.19:mg/h'),
      (('Üst sınır', 'Upper limit'), ('<b>0,5 µg/kg/dk</b>{donor}', '<b>0.5 µg/kg/min</b>{donor}'), 'd:0.5::mg/h')],
     ('En düşük etkili dozda tutun; 0,2 µg/kg/dk üzeri kalp hasarıyla ilişkilendirilmiştir.{jhlt20} Kanada protokolü 1 µg/kg/dk’ya izin verir.{kan20}', 'Keep to the lowest effective dose; above 0.2 µg/kg/min has been linked to cardiac injury.{jhlt20} The Canadian protocol allows up to 1 µg/kg/min.{kan20}'), 'noradrenalin-infuzyonu'),
    ('3', ('Dobutamin', 'Dobutamine'), ('Ekoda LVEF <%45 veya düşük debi: ilk inotrop', 'LVEF <45% on echo or low output: first inotrope'),
     [(('Çalışmalarda kullanılan', 'Used in donor studies'), ('<b>4,4–6,3 µg/kg/dk</b>{fonseca}', '<b>4.4–6.3 µg/kg/min</b>{fonseca}'), 'd:4.4:6.3:mg/h'),
      (('Üst sınır', 'Upper limit'), ('<b><10 µg/kg/dk</b>{icsi18}', '<b><10 µg/kg/min</b>{icsi18}'), 'd:10::mg/h')],
     ('Kalp işlevi bozuk değilse başlamayın.{atotw} Ekoyu tedavi altında yineleyin.', 'Do not start without evidence of ventricular dysfunction.{atotw} Repeat echo on treatment.'), 'dobutamin-infuzyonu'),
    ('4', ('Dopamin veya adrenalin', 'Dopamine or adrenaline'), ('Yedek: düşük debiyle birlikte bradikardi', 'Reserve: bradycardia with low output'),
     [(('Dopamin', 'Dopamine'), ('en çok <b>10 µg/kg/dk</b>{donor}', 'max <b>10 µg/kg/min</b>{donor}'), 'd:10::mg/h'),
      (('Adrenalin (çalışmalarda)', 'Adrenaline (in studies)'), ('<b>0,10–0,22 µg/kg/dk</b>{fonseca}', '<b>0.10–0.22 µg/kg/min</b>{fonseca}'), 'd:0.1:0.22:mg/h')],
     ('Bradikardide ikisi de seçenektir.{brez20} Dopamin noradrenalinden üstün değildir ve aritmi yapabilir;{jhlto26} Birleşik Krallık paketi ise dopamini ilk inotrop sayar.{nhsbt}', 'Either is an option in bradycardia.{brez20} Dopamine is not superior to noradrenaline and may cause arrhythmia;{jhlto26} the UK bundle, however, prefers it as inotrope.{nhsbt}'), 'dopamin-infuzyonu'),
]
HORMON = [
    (('Diabetes insipidus', 'Diabetes insipidus'), ('İdrar >2,5–3 mL/kg/saat ve Na >145 mmol/L{icm19,donor}', 'Urine >2.5–3 mL/kg/h and Na >145 mmol/L{icm19,donor}'),
     ('Tansiyon düşükse <b>vazopressin</b> infüzyonu (yukarıdaki doz).<br>Tansiyon iyiyse <b>desmopressin 1–4 µg IV</b>, ardından 6 saatte bir 1–2 µg.{kan20,icm19}', 'If hypotensive: <b>vasopressin</b> infusion (dose above).<br>If pressure is adequate: <b>desmopressin 1–4 µg IV</b>, then 1–2 µg every 6 h.{kan20,icm19}')),
    (('Kortikosteroid', 'Corticosteroid'), ('Beyin ölümü kesinleştikten sonra{jhlt20}', 'After brain death is confirmed{jhlt20}'),
     ('<b>Hidrokortizon 300 mg IV</b>, ardından 8 saatte bir 100 mg{donor,jhlto26}<br>veya <b>metilprednizolon 15 mg/kg IV</b>, günde bir{icm19,donor} (sabit doz veren kaynaklarda 1 g/gün{icsi18,atotw}).<br>Düşük doz hidrokortizon daha az hiperglisemi yapar;{jhlt20} Brezilya ve Kanada yüksek dozu rutin önermez.{brez20,kan20}', '<b>Hydrocortisone 300 mg IV</b>, then 100 mg every 8 h{donor,jhlto26}<br>or <b>methylprednisolone 15 mg/kg IV</b> once daily{icm19,donor} (fixed-dose sources: 1 g/day{icsi18,atotw}).<br>Low-dose hydrocortisone causes less hyperglycaemia;{jhlt20} Brazil and Canada do not recommend routine high doses.{brez20,kan20}')),
    (('İnsülin', 'Insulin'), ('Glukoz >180 mg/dL{icm19}', 'Glucose >180 mg/dL{icm19}'),
     ('IV infüzyon <b>0,05–0,1 Ü/kg/saat</b>, glukoza göre ayarlanır{atotw}', 'IV infusion <b>0.05–0.1 U/kg/h</b>, titrated to glucose{atotw}')),
    (('Tiroid hormonu', 'Thyroid hormone'), ('Rutin verilmez{brez20,kan20}', 'Not routine{brez20,kan20}'),
     ('838 donörlük randomize çalışmada levotiroksin kalp nakli oranını artırmadı.{dhar23} Merkez isterse: T4 20 µg IV, ardından 10 µg/saat;{icm19,donor} Türkiye’de IV formu yoktur.{donor}', 'In a randomised trial of 838 donors levothyroxine did not increase heart transplantation.{dhar23} If the centre requests it: T4 20 µg IV, then 10 µg/h;{icm19,donor} no IV form in Türkiye.{donor}')),
    (('Hipertansif dönem', 'Hypertensive phase'), ('Herniasyon sırasındaki katekolamin fırtınası', 'Catecholamine storm at herniation'),
     ('Kısa etkili ilaç: <b>esmolol</b>; gerekirse nitroprussid, urapidil veya nikardipin.{donor} Ardından hızla hipotansiyon gelişebilir.', 'Short-acting drug: <b>esmolol</b>; if needed nitroprusside, urapidil or nicardipine.{donor} Hypotension may follow quickly.')),
]
HEDEF = [
    (('OAB', 'MAP'), ('≥65 mmHg (60–80)', '≥65 mmHg (60–80)'), 'brez20 nhsbt'),
    (('Kalp hızı', 'Heart rate'), ('60–120/dk', '60–120/min'), 'kan20'),
    (('İdrar', 'Urine output'), ('0,5–3 mL/kg/saat', '0.5–3 mL/kg/h'), 'donor icsi18'),
    (('Sodyum', 'Sodium'), ('135–155 mmol/L', '135–155 mmol/L'), 'kan20 algo'),
    (('Potasyum', 'Potassium'), ('4–5 mmol/L', '4–5 mmol/L'), 'donor algo'),
    (('Glukoz', 'Glucose'), ('140–180 mg/dL', '140–180 mg/dL'), 'brez20'),
    (('Hemoglobin', 'Haemoglobin'), ('≥7 g/dL', '≥7 g/dL'), 'kan20 brez20'),
    (('Isı', 'Temperature'), ('36–37,5 °C', '36–37.5 °C'), 'donor nhsbt'),
    (('pH', 'pH'), ('7,35–7,45', '7.35–7.45'), 'kan20 algo'),
    (('PaCO₂', 'PaCO₂'), ('35–45 mmHg', '35–45 mmHg'), 'kan20 algo'),
    (('Oksijen', 'Oxygenation'), ('SpO₂ ≥%95, PaO₂ ≥80 mmHg', 'SpO₂ ≥95%, PaO₂ ≥80 mmHg'), 'kan20'),
    (('Ventilasyon', 'Ventilation'), ('6–8 mL/kg (ideal kilo), PEEP 8–10, plato <30 cmH₂O', '6–8 mL/kg PBW, PEEP 8–10, plateau <30 cmH₂O'), 'icm19 brez20'),
]


def page(L, icon, head, nav, footer):
    en = L('', 'x') == 'x'
    pick = lambda p: p if isinstance(p, str) else p[1 if en else 0]
    used = []

    def no(k):
        REF[k]  # tanımsız kaynak derlemeyi durdurur
        if k not in used:
            used.append(k)
        return used.index(k) + 1

    def sup(keys):
        return '<sup class="cite">' + ','.join(f'<a href="#k{no(k)}">{no(k)}</a>' for k in keys) + '</sup>'

    def cite(s):
        s = re.sub(r'<(?!/?b>|br>)', '&lt;', s)
        return re.sub(r'\{([a-z0-9_,]+)\}', lambda m: sup(m.group(1).split(',')), s)

    def tikler(ls, grup):
        return f'<ul class="bo-tik" data-grup="{grup}">' + ''.join(
            f'<li><input type="checkbox" id="{grup}{i}"><label for="{grup}{i}">{cite(pick(a))}</label>' + (f'<p>{cite(pick(n))}</p>' if n else '') + '</li>'
            for i, (a, n) in enumerate(ls)) + '</ul>'

    def ilac(sira, ad, ne, satir, notu, calc):
        rows = ''.join(f'<li><span>{E(pick(a))}</span><div>{cite(pick(d))}' + (f'<output data-h="{h}"></output>' if h else '') + '</div></li>' for a, d, h in satir)
        link = f'<a class="bo-hes" href="../hesaplayici/{calc}/">{L("Pompa hızını hesapla", "Calculate pump rate")}{icon("arrow-right")}</a>' if calc else ''
        return (f'<li class="bo-ilac"><span class="bo-no" aria-hidden="true">{sira}</span><div><h3>{E(pick(ad))}</h3><p class="bo-ne">{E(pick(ne))}</p><ul class="bo-doz">{rows}</ul>'
                f'<p class="bo-not">{cite(pick(notu))}</p>{link}</div></li>')

    def adim(n, baslik, ic, kimlik=''):
        return f'<li class="bo-adim"{f" id={kimlik}" if kimlik else ""}><h3><span class="bo-no" aria-hidden="true">{n}</span>{baslik}</h3>{ic}</li>'

    def sayi(i, ad, birim, ph):
        return f'<div><label for="{i}">{ad}{f" <i>{birim}</i>" if birim else ""}</label><input id="{i}" type="text" inputmode="decimal" maxlength="6" autocomplete="off" placeholder="{L("ör. ", "e.g. ")}{ph}"></div>'

    def ac(baslik, ic):
        return f'<details class="bo-ac"><summary>{baslik}{icon("chevron-down")}</summary><div>{ic}</div></details>'

    title = L('Beyin Ölümü ve Donör Bakımı', 'Brain Death and Donor Care')
    lead = L('Erişkinde beyin ölümü tanısı için gerekenler, tik atarak ilerleyen apne testi ve organ korumaya yönelik tedavinin dozları.',
             'What adult brain death diagnosis requires, a tick-through apnoea test, and doses for organ-protective donor care.')

    sure = [(('2 aydan küçük', 'Under 2 months'), ('48 saat', '48 h')), (('2 ay – 1 yaş', '2 months – 1 year'), ('24 saat', '24 h')),
            (('1 yaş üstü ve erişkin', 'Over 1 year and adults'), ('12 saat', '12 h')), (('Anoksik beyin hasarı', 'Anoxic brain injury'), ('24 saat', '24 h'))]
    tani = f'''<section class="card prose bo-b" aria-labelledby="tani">
      <h2 id="tani">{icon('clipboard-check')}{L('1. Tanı için gerekenler', '1. What the diagnosis requires')}</h2>
      <h3>{L('Ön koşullar', 'Prerequisites')} <span class="bo-say" data-say="on"></span></h3>
      {tikler(ONKOSUL, 'on')}
      <h3>{L('Muayene', 'Examination')} <span class="bo-say" data-say="mu"></span></h3>
      {tikler(MUAYENE, 'mu')}
      <h3>{L('Kim, ne zaman?', 'Who and when?')}</h3>
      <p>{cite(L('Türkiye’de iki hekim oy birliğiyle karar verir: biri nöroloji veya beyin cerrahisi, diğeri anesteziyoloji ve reanimasyon veya yoğun bakım uzmanı. Nakil ekibindeki hekimler bu kurulda yer alamaz.{doktorclub,toprak}', 'In Türkiye two physicians must agree: one neurologist or neurosurgeon and one anaesthesiologist or intensivist. Members of the transplant team cannot take part.{doktorclub,toprak}'))}</p>
      <p>{cite(L('İkinci nörolojik muayeneye kadar beklenecek süre:{toprak,apne}', 'Interval before the second neurological examination in Türkiye:{toprak,apne}'))}</p>
      <dl class="bo-sure">{''.join(f'<div><dt>{pick(a)}</dt><dd>{pick(b)}</dd></div>' for a, b in sure)}</dl>
      <p class="bo-kucuk">{cite(L('Beyin dolaşımını gösteren test beyin ölümüyle uyumluysa ikinci muayene beklenmez.{toprak} İki aydan küçükte iki destekleyici test gerekir.{toprak} Kardiyak arrest sonrası değerlendirmeye en erken 24 saatte başlayın.{aan23,apne}', 'If a cerebral blood flow test is consistent with brain death, the second examination is not awaited.{toprak} Two ancillary tests are needed under 2 months.{toprak} After cardiac arrest, wait at least 24 h before evaluation.{aan23,apne}'))}</p>
      {ac(L('Destekleyici test ne zaman gerekir?', 'When is an ancillary test needed?'), f"<ul><li>{cite(L('Muayene veya apne testi tamamlanamıyor ya da yorumlanamıyorsa.{aan23,tamam}', 'When the examination or apnoea test cannot be completed or interpreted.{aan23,tamam}'))}</li><li>{cite(L('İki kaynakta da kabul edilen: dört damar serebral anjiyografi, beyin perfüzyon sintigrafisi, transkraniyal Doppler.{aan23,tamam}', 'Accepted by both sources: four-vessel cerebral angiography, perfusion scintigraphy, transcranial Doppler.{aan23,tamam}'))}</li><li>{cite(L('BT anjiyografi, EEG ve uyarılmış potansiyeller Türkiye’de kullanılır,{tamam} ancak AAN 2023 bunları önermez.{aan23} Yöntemi hekimler kurulu seçer.{toprak}', 'CT angiography, EEG and evoked potentials are used in Türkiye,{tamam} but AAN 2023 advises against them.{aan23} The physicians’ board chooses the method.{toprak}'))}</li></ul>")}
      {ac(L('Hangi bulgular tanıyı dışlamaz?', 'Which findings do not exclude brain death?'), f"<p>{cite(L('Derin tendon ve yüzeyel refleksler, Babinski, diğer spinal refleksler ve Lazarus hareketi; terleme, kızarma, ateş, taşikardi; ilaçsız normal tansiyon; diabetes insipidus olmaması.{refleks,toprak}', 'Deep tendon and superficial reflexes, Babinski sign, other spinal reflexes and Lazarus sign; sweating, flushing, fever, tachycardia; normal blood pressure without drugs; absence of diabetes insipidus.{refleks,toprak}'))}</p>")}
    </section>'''

    olay = [('yok', L('Solunum yok, hasta stabil', 'No breathing, patient stable')),
            ('solunum', L('Solunum hareketi görüldü', 'Breathing movement seen')),
            ('instabil', L('SKB <100, OAB <75, SpO₂ <%85 veya bozan aritmi', 'SBP <100, MAP <75, SpO₂ <85% or unstable arrhythmia'))]
    apne = f'''<section class="card prose bo-b" aria-labelledby="apne-testi" id="bo-apne">
      <div class="bo-bas"><h2 id="apne-testi">{icon('wind')}{L('2. Apne testi', '2. Apnoea test')}</h2><button type="button" class="bo-sil" id="bo-sil">{icon('rotate-ccw')}{L('Sıfırla', 'Reset')}</button></div>
      <p>{L('Yaptıkça işaretleyin; sonuç en altta çıkar. Bilgiler kaydedilmez, sayfayı yenilerseniz silinir.', 'Tick as you go; the result appears at the bottom. Nothing is stored; reloading clears it.')}</p>
      <ol class="bo-adimlar">
      {adim(1, L('Başlamadan önce', 'Before you start'), tikler(APNE_ON, 'ao'))}
      {adim(2, L('Hazırlık', 'Preparation'), tikler(APNE_HAZ, 'ah') + f'<fieldset class="bo-gaz"><legend>{L("Bazal kan gazı", "Baseline blood gas")}</legend>{sayi("bo-ph0", "pH", "", L("7,40", "7.40"))}{sayi("bo-co0", "PaCO₂", "mmHg", "40")}</fieldset><p class="bo-uy" id="bo-uy0" role="status" hidden></p>')}
      {adim(3, L('Ventilatörden ayırma', 'Disconnection'), tikler(APNE_AYIR, 'aa') + f'<div class="bo-saat"><output id="bo-sure" aria-label="{L("Geçen süre", "Elapsed time")}">00:00</output><button type="button" class="btn btn-icu" id="bo-basla">{icon("timer")}<span>{L("Süreyi başlat", "Start timer")}</span></button><p id="bo-saatnot" role="status">{L("Kan gazı 8–10. dakikada alınır.", "Take the blood gas at 8–10 minutes.")}</p></div>')}
      {adim(4, L('Test sırasında ne oldu?', 'What happened during the test?'), '<div class="bo-olay" role="radiogroup" aria-label="' + L('Test sırasındaki durum', 'Event during the test') + '">' + ''.join(f'<label><input type="radio" name="bo-olay" value="{v}"><span>{t}</span></label>' for v, t in olay) + '</div><p class="bo-kucuk">' + cite(L('Solunum görülürse test hemen kesilir. Hasta bozulursa ventilatöre bağlamadan önce kan gazı alın.{aan23}', 'Stop at once if any breath is seen. If the patient deteriorates, take a blood gas before reconnecting.{aan23}')) + '</p>')}
      {adim(5, L('8–10. dakika kan gazı', 'Blood gas at 8–10 minutes'), f'<fieldset class="bo-gaz"><legend class="sr-only">{L("Test sonu kan gazı", "End-of-test blood gas")}</legend>{sayi("bo-ph1", "pH", "", L("7,20", "7.20"))}{sayi("bo-co1", "PaCO₂", "mmHg", "65")}</fieldset><p class="bo-uy" id="bo-uy1" role="status" hidden></p>')}
      </ol>
      <div class="bo-sonuc" id="bo-sonuc" role="status" data-d="bekle"><b></b><p></p><ul></ul></div>
      <p class="bo-kucuk">{cite(L('Motor en sıkı ölçütü kullanır: solunum yok, pH <7,30, PaCO₂ ≥60 mmHg ve bazalden ≥20 mmHg yüksek.{aan23} Türkiye ölçütü PaCO₂ ≥60 mmHg veya bazalden ≥20 mmHg artıştır; pH aranmaz.{toprak,apne}', 'The tool applies the stricter criterion: no breathing, pH <7.30, PaCO₂ ≥60 mmHg and ≥20 mmHg above baseline.{aan23} The Turkish criterion is PaCO₂ ≥60 mmHg or a ≥20 mmHg rise, without a pH requirement.{toprak,apne}'))} {cite(L('ECMO’daki hastada yöntem farklıdır (gaz akışı azaltılır); bu motoru kullanmayın.{ozel,aan23}', 'On ECMO the method differs (sweep gas is reduced); do not use this tool.{ozel,aan23}'))}</p>
    </section>'''

    donor = f'''<section class="card prose bo-b" aria-labelledby="donor-bakimi">
      <h2 id="donor-bakimi">{icon('heart-pulse')}{L('3. Donör bakımı', '3. Donor care')}</h2>
      <p>{cite(L('Beyin ölümü kesinleşince organ nakil koordinatörüne bildirin; aile onayı yoksa ve kişi bağışçı değilse organ koruma tedavisi sonlandırılır.{doktorclub}', 'Once brain death is confirmed, notify the transplant coordinator; in Türkiye, organ-protective treatment ends if there is no consent and the person is not a registered donor.{doktorclub}'))}</p>
      <div class="bo-kg"><label for="bo-kg">{L('Kilo', 'Weight')} <i>kg</i></label><input id="bo-kg" type="text" inputmode="decimal" maxlength="5" autocomplete="off" placeholder="{L('ör. 70', 'e.g. 70')}"><span>{L('Yazarsanız kiloya bağlı dozlar hesaplanır.', 'Enter to calculate weight-based doses.')}</span></div>
      <p class="bo-uy" id="bo-uykg" role="status" hidden></p>
      <h3>{L('Tansiyon düşükse sırayla', 'Low blood pressure: in this order')}</h3>
      <ol class="bo-ilaclar">{''.join(ilac(*x) for x in ILAC)}</ol>
      <h3>{L('Hormonlar ve diğer ilaçlar', 'Hormones and other drugs')}</h3>
      <div class="bo-hor">{''.join(f'<div><h4>{E(pick(a))}</h4><p class="bo-ne">{cite(pick(n))}</p><p>{cite(pick(d))}</p></div>' for a, n, d in HORMON)}</div>
      <h3>{L('Hedefler', 'Targets')}</h3>
      <dl class="bo-hedef">{''.join(f'<div><dt>{E(pick(a))}</dt><dd>{E(pick(d))}{sup(r.split())}</dd></div>' for a, d, r in HEDEF)}</dl>
      <p class="bo-kucuk">{cite(L('Isıda kaynaklar ayrışır: Kanada protokolü, böbrek alınacaksa 34–35 °C hedefler;{kan20} kalp-akciğer uzlaşısı 36 °C altından kaçınır.{jhlt20}', 'Sources differ on temperature: the Canadian protocol targets 34–35 °C when kidneys will be donated;{kan20} the heart-lung consensus avoids <36 °C.{jhlt20}'))}</p>
    </section>'''

    refs = ''
    for i, k in enumerate(used):
        t, u, pm = REF[k]
        doi = u.startswith('10.')
        refs += (f'<li id="k{i + 1}"><span class="n">{i + 1}</span><span>{E(t)}<br><a class="verify" href="{E("https://doi.org/" + u if doi else u)}" target="_blank" rel="noopener noreferrer">{E("DOI: " + u) if doi else L("Belgeyi aç", "Open document")}</a>'
                 + (f' · <a class="verify" href="https://pubmed.ncbi.nlm.nih.gov/{pm}/" target="_blank" rel="noopener noreferrer">PMID: {pm}</a>' if pm else '') + '</span></li>')
    rehber = 'https://shgmorgandb.saglik.gov.tr/TR-114936/rehberler.html'
    root = '../'
    body = f'''    <div id="bo" class="last bo">
      <nav class="sss-toc last-toc" aria-label="{L('Bölümler', 'Sections')}"><a class="sss-chip" href="#tani">{icon('clipboard-check')}<span>{L('Tanı', 'Diagnosis')}</span></a><a class="sss-chip" href="#apne-testi">{icon('wind')}<span>{L('Apne testi', 'Apnoea test')}</span></a><a class="sss-chip" href="#donor-bakimi">{icon('heart-pulse')}<span>{L('Donör bakımı', 'Donor care')}</span></a></nav>
      {tani}
      {apne}
      {donor}
      <aside class="callout warn"><strong>{L('Tanı kararı hekimler kurulunundur.', 'The diagnosis is made by the authorised physicians.')}</strong> {L(f'Bu sayfa erişkin hasta için karar desteğidir, tutanak yerine geçmez. Yönetmelik maddeleri onu aktaran kaynaklardan alındı; karar öncesi güncel yönetmeliği ve <a href="{rehber}" target="_blank" rel="noopener noreferrer">Sağlık Bakanlığı rehberlerini</a> esas alın.', f'This page is decision support for adult patients and does not replace the official record. Regulation details come from secondary sources; follow the current regulation and the <a href="{rehber}" target="_blank" rel="noopener noreferrer">Turkish Ministry of Health guides</a>, or your national rules.')}</aside>
      <section class="card prose" aria-labelledby="kaynaklar">
        <h2 id="kaynaklar">{L('Kaynaklar', 'References')}</h2>
        <details class="pd-kay" id="bo-kay"><summary>{L(f'{len(used)} kaynağı göster', f'Show {len(used)} references')}{icon('chevron-down')}</summary><ol class="ref-list">{refs}</ol></details>
        <p class="muted small">{L('Son güncelleme', 'Last updated')}: {pick(TARIH)}.</p>
      </section>
    </div>'''
    return head(f'{title} — Anestezim', lead, root, 'beyin-olumu/') + nav(root, 'yogun-bakim') + f"""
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
  <div class="container tool-page">
{body}
  </div>
</section>
</main>
""" + footer(root).replace('</body>', '<script src="../assets/js/beyin-olumu.js" defer></script></body>')
