"""Tüp, LMA ve bleyd boyutu (/tup-lma-bleyd-boyutu/, /en/...). tools/build.py çağırır.

Bütün sınırlar burada (VERI) durur: tablolar da hesap da (assets/js/havayolu-boyut.js) aynı sayıları kullanır.
Yeni satır eklemeden önce kaynağı okuyun; kaynağı olmayan boy yazılmaz. Sınama: node tools/test-havayolu-boyut.js
"""
import json
import re
from html import escape as E

TARIH = ('23 Aralık 2026', '23 December 2026')

# anahtar: (künye, DOI ya da adres, PMID)
REF = {
 'microcuff': ('Schmidt-Deubig I, Kemper M, Wendel-Garcia PD, et al. Exchange rates of second generation Microcuff pediatric endotracheal tubes in children weighing more than 3 kg: a retrospective audit. Anaesthesiologie. 2024;73(12):829–836.', '10.1007/s00101-024-01486-2', '39609304'),
 'duracher': ('Duracher C, Schmautz E, Martinon C, et al. Evaluation of cuffed tracheal tube size predicted using the Khine formula in children. Paediatr Anaesth. 2008;18(2):113–118.', '10.1111/j.1460-9592.2007.02382.x', '18184241'),
 'khine': ('Khine HH, Corddry DH, Kettrick RG, et al. Comparison of cuffed and uncuffed endotracheal tubes in young children during general anesthesia. Anesthesiology. 1997;86(3):627–631.', '10.1097/00000542-199703000-00015', '9066329'),
 'esaic': ('Disma N, Asai T, Cools E, et al. Airway management in neonates and infants: European Society of Anaesthesiology and Intensive Care and British Journal of Anaesthesia joint guidelines. Eur J Anaesthesiol. 2024;41(1):3–23.', '10.1097/EJA.0000000000001928', '38018248'),
 'weiss': ('Weiss M, Dullenkopf A, Fischer JE, et al. Prospective randomized controlled multi-centre trial of cuffed or uncuffed endotracheal tubes in small children. Br J Anaesth. 2009;103(6):867–873.', '10.1093/bja/aep290', '19887533'),
 'msdyd': ('MSD Manual Professional. Endotracheal intubation in neonates (table; adapted from Kempley et al. 2008 and the Textbook of Neonatal Resuscitation, 8th ed.).', 'https://www.msdmanuals.com/professional/multimedia/table/endotracheal-intubation-in-neonates', ''),
 'kempley': ('Kempley ST, Moreiras JW, Petrone FL. Endotracheal tube length for neonatal intubation. Resuscitation. 2008;77(3):369–373.', '10.1016/j.resuscitation.2008.02.002', '18372092'),
 'safer': ('Safer Care Victoria. Intubation of neonates (clinical guidance).', 'https://www.safercare.vic.gov.au/clinical-guidance/neonatal/intubation', ''),
 'msdped': ('MSD Manual Professional. Guide to pediatric resuscitation: mechanical measures (table).', 'https://www.msdmanuals.com/professional/multimedia/table/guide-to-pediatric-resuscitationmechanical-measures', ''),
 'openan': ('OpenAnesthesia. Pediatric direct laryngoscopy and tracheal intubation.', 'https://www.openanesthesia.org/keywords/pediatric-direct-laryngoscopy-and-tracheal-intubation/', ''),
 'lau': ('Lau N, Playfor SD, Rashid A, Dhanarass M. New formulae for predicting tracheal tube length. Paediatr Anaesth. 2006;16(12):1238–1243.', '10.1111/j.1460-9592.2006.01982.x', '17121553'),
 'ebenebe': ('Ebenebe CU, Schriever K, Apostolidou S, et al. Recommendations for endotracheal tube insertion depths in children. Emerg Med J. 2023;40(8):583–587.', '10.1136/emermed-2022-212494', '37336629'),
 'kemper': ('Kemper M, Dullenkopf A, Schmidt AR, et al. Nasotracheal intubation depth in paediatric patients. Br J Anaesth. 2014;113(5):840–846.', '10.1093/bja/aeu229', '25085459'),
 'shott': ('Shott SR. Down syndrome: analysis of airway size and a guide for appropriate intubation. Laryngoscope. 2000;110(4):585–592.', '10.1097/00005537-200004000-00010', '10764002'),
 'karmali': ('Karmali S, Rose P. Tracheal tube size in adults undergoing elective surgery – a narrative review. Anaesthesia. 2020;75(11):1529–1539.', '10.1111/anae.15041', '32415788'),
 'bauer': ('Bauer S, Herløv LS, Andersen JH, Geisler A. Endotracheal tube sizes during surgical procedures in adult patients: a systematic review with meta-analyses and trial sequential analyses. Acta Anaesthesiol Scand. 2025;69(6):e70065.', '10.1111/aas.70065', '40500972'),
 'shinn': ('Shinn JR, Kimura KS, Campbell BR, et al. Incidence and outcomes of acute laryngeal injury after prolonged mechanical ventilation. Crit Care Med. 2019;47(12):1699–1706.', '10.1097/CCM.0000000000004015', '31634236'),
 'esianor': ('Esianor BI, Campbell BR, Casey JD, et al. Endotracheal tube size in critically ill patients. JAMA Otolaryngol Head Neck Surg. 2022;148(9):849–853.', '10.1001/jamaoto.2022.1939', '35900743'),
 'evron': ('Evron S, Weisenberg M, Harow E, et al. Proper insertion depth of endotracheal tubes in adults by topographic landmarks measurements. J Clin Anesth. 2007;19(1):15–19.', '10.1016/j.jclinane.2006.06.005', '17321921'),
 'varshney': ('Varshney M, Sharma K, Kumar R, Varshney PG. Appropriate depth of placement of oral endotracheal tube and its possible determinants in Indian adult patients. Indian J Anaesth. 2011;55(5):488–493.', '10.4103/0019-5049.89880', '22174466'),
 'seegobin': ('Seegobin RD, van Hasselt GL. Endotracheal cuff pressure and tracheal mucosal blood flow: endoscopic study of effects of four large volume cuffs. Br Med J (Clin Res Ed). 1984;288:965–968.', '10.1136/bmj.288.6422.965', '6423162'),
 'aarc': ('Blakeman TC, Scott JB, Yoder MA, et al. AARC clinical practice guidelines: artificial airway suctioning. Respir Care. 2022;67(2):258–271.', '10.4187/respcare.09548', '35078900'),
 'lma': ('Teleflex. LMA airway product catalogue: sizes, patient weight, maximum cuff volumes (Classic, Unique, ProSeal, Supreme). 2013.', 'https://www.henryschein.com/assets/Medical/7421138.pdf', ''),
 'igel': ('Intersurgical. i-gel supraglottic airway: size, weight guidance, maximum nasogastric and tracheal tube sizes.', 'https://www.intersurgicalinc.com/content/files/76145/20409764', ''),
 'kihara': ('Kihara S, Brimacombe JR, Yaguchi Y, et al. A comparison of sex- and weight-based ProSeal laryngeal mask size selection criteria: a randomized study of healthy anesthetized, paralyzed adult patients. Anesthesiology. 2004;101(2):340–343.', '10.1097/00000542-200408000-00014', '15277916'),
 'smida': ('Smida T, Crowe RP, Merrill PW, Scheidler JF. A simpler method for choosing adult i-gel size: an evaluation of real-world prehospital data. Air Med J. 2024;43(3):259–261.', '10.1016/j.amj.2024.03.011', '38821710'),
 'guerrier': ('Guerrier G, Agostini C, Antona M, et al. Choosing appropriate size of I-Gel for initial success insertion: a prospective comparative study. Anaesth Crit Care Pain Med. 2019;38(4):353–356.', '10.1016/j.accpm.2018.08.003', '30336273'),
 'das': ('Difficult Airway Society. Supraglottic airway teaching sheet (size guide by ideal body weight).', 'https://database.das.uk.com/files/2020/page/03%20SGA%20final.pdf', ''),
 'zahoor': ('Zahoor A, Ahmad N, Sereche G, Riad W. A novel method for laryngeal mask airway size selection in paediatric patients. Eur J Anaesthesiol. 2012;29(8):386–390.', '10.1097/EJA.0b013e32835562f4', '22692042'),
 'nrp': ('Canadian Paediatric Society. NRP quick supplies and equipment checklist. 2026.', 'https://cps.ca/uploads/nrp/NRP_9Ed_Supplies_Equipment_Checklist_2026_07_EN.pdf', ''),
 'saracoglu': ('Saracoglu A, Lerman J, Kafali H, et al. Glottic views using a Miller size 0 blade are superior to those from a Macintosh size 0 blade in neonates: a randomized trial. Anaesthesiol Intensive Ther. 2021;53(3):246–251.', '10.5114/ait.2021.108561', '35164484'),
 'varghese': ('Varghese E, Kundu R. Does the Miller blade truly provide a better laryngoscopic view and intubating conditions than the Macintosh blade in small children? Paediatr Anaesth. 2014;24(8):825–829.', '10.1111/pan.12394', '24690084'),
 'godet': ('Godet T, De Jong A, Garin C, et al. Impact of Macintosh blade size on endotracheal intubation success in intensive care units: a retrospective multicenter observational MacSize-ICU study. Intensive Care Med. 2022;48(9):1176–1184.', '10.1007/s00134-022-06832-9', '35974189'),
 'landefeld': ('Landefeld KR, Koike S, Ran R, et al. Effect of laryngoscope blade size on first pass success of tracheal intubation in critically ill adults. Crit Care Explor. 2023;5(3):e0855.', '10.1097/CCE.0000000000000855', '36895888'),
 'shah': ('Shah SB, Hariharan U, Chawla R. Choosing the correct-sized adult double-lumen tube: quest for the holy grail. Ann Card Anaesth. 2023;26(2):124–132.', '10.4103/aca.aca_140_22', '37706375'),
 'ideris': ('Ideris SS, Che Hassan MR, Abdul Rahman MR, Ooi JS. Selection of an appropriate left-sided double-lumen tube size for one-lung ventilation among Asians. Ann Card Anaesth. 2017;20(1):28–32.', '10.4103/0971-9784.197824', '28074791'),
 'brodsky': ('Brodsky JB, Benumof JL, Ehrenwerth J, Ozaki GT. Depth of placement of left double-lumen endobronchial tubes. Anesth Analg. 1991;73(5):570–572.', '10.1213/00000539-199111000-00010', '1952136'),
 'duran': ('Duran M, Zengin SÜ, Ergün MO. Ultrasound-guided double-lumen tube size selection improves intubation success and postoperative airway outcomes in thoracic surgery: a randomized controlled study. Front Med. 2026;13:1865696.', '10.3389/fmed.2026.1865696', '42388467'),
 'kimopa': ('Kim HJ, Kim SH, Min NH, Park WK. Determination of the appropriate sizes of oropharyngeal airways in adults: correlation with external facial measurements. Eur J Anaesthesiol. 2016;33(12):936–942.', '10.1097/EJA.0000000000000439', '26908003'),
 'tseng': ('Tseng WC, Lin WL, Cherng CH. Estimation of nares-to-epiglottis distance for selecting an appropriate nasopharyngeal airway. Medicine (Baltimore). 2019;98(10):e14832.', '10.1097/MD.0000000000014832', '30855511'),
}

VERI = {
 # yenidoğan: [bu ağırlığın altında (kg), tüp ID, dudakta derinlik (cm), tablodaki ağırlık, gebelik haftası]
 'yd': [[0.7, 2.5, 5.5, '0.5–0.6', '23–24'], [0.9, 2.5, 6, '0.7–0.8', '25–26'], [1.1, 2.5, 6.5, '0.9–1.0', '27–29'], [1.5, 3, 7, '1.1–1.4', '30–32'],
        [1.9, 3, 7.5, '1.5–1.8', '33–34'], [2.5, 3.5, 8, '1.9–2.4', '35–37'], [3.2, 3.5, 8.5, '2.5–3.1', '38–40'], [4.21, 3.5, 9, '3.2–4.2', '41–43']],
 # kaflı tüp: [bu yaşın altında (ay), ID] (Microcuff üretici çizelgesi, ≥3 kg)
 'kafli': [[8, 3], [24, 3.5], [48, 4], [72, 4.5], [96, 5], [120, 5.5], [144, 6], [168, 6.5], [192, 7]],
 # orotrakeal derinlik, boya göre: [en çok boy (cm), derinlik (cm)] (kaynak tabloda "192–133" yazan satır 129–133 olarak okundu)
 'boy': [[48, 9.5], [54, 10], [60, 10.5], [66, 11], [72, 11.5], [78, 12], [83, 12.5], [89, 13], [94, 13.5], [99, 14], [104, 14.5], [109, 15], [114, 15.5], [119, 16], [123, 16.5],
         [128, 17], [133, 17.5], [137, 18], [142, 18.5], [146, 19], [151, 19.5], [155, 20], [160, 20.5], [164, 21], [168, 21.5], [173, 22], [177, 22.5], [181, 23], [185, 23.5]],
 # LMA: [no, kg alt, kg üst, Classic/Unique/ProSeal en çok hava (mL), Supreme en çok hava (mL)]
 'lma': [['1', 0, 5, 4, 5], ['1½', 5, 10, 7, 8], ['2', 10, 20, 10, 12], ['2½', 20, 30, 14, 20], ['3', 30, 50, 20, 30], ['4', 50, 70, 30, 45], ['5', 70, 100, 40, 45], ['6', 100, 999, 50, None]],
 # i-gel: [no, kg alt, kg üst, en çok gastrik tüp (Fr), en çok trakeal tüp (mm)]
 'igel': [['1', 2, 5, None, None], ['1,5', 5, 12, 10, None], ['2', 10, 25, 12, None], ['2,5', 25, 35, 12, None], ['3', 30, 60, 12, 6], ['4', 50, 90, 12, 7], ['5', 90, 999, 14, 8]],
 # bleyd: [bu yaşın altında (ay), no]
 'bleyd': [[36, 1], [120, 2], [192, 3]],
 # çift lümenli tüp: cinsiyet -> [boy sınırı (cm), kısa, uzun] (Fr)
 'clt': {'k': [160, 35, 37], 'e': [170, 39, 41]},
}

# Kart başlıkları için elde çizilmiş simgeler
CIZIM = {
 'tup': '<path d="M9 5h9v6H9z"/><path d="M13.500 11c0 14 3 22 14 27l11 5"/><path d="M24 36.500c1-5 9-3 11 4M27 39.500c0 4 5 6 9 4"/><path d="M15 19c-6 0-7 3-7 7v6"/><rect x="5.500" y="32" width="5" height="8" rx="1.500"/>',
 'lma': '<path d="M9 5h9v6H9z"/><path d="M13.500 11c0 9 2 14 8 18"/><path d="M21 28c5-7 17-4 21 4 3 6 1 11-4 11-8 0-21-6-17-15z"/><path d="M26 31c4-4 10-1 12 3 1 3 0 5-3 5-5 0-11-4-9-8z"/>',
 'bleyd': '<rect x="33" y="15" width="9" height="28" rx="3"/><path d="M42 15H32C20 15 11 11 6 5"/><path d="M42 10H31C21 10 13 8 6 5"/><path d="M36 22h3M36 27h3M36 32h3"/>',
}


def page(L, icon, head, nav, footer):
    en = L('', 'x') == 'x'
    pick = lambda p: p[1 if en else 0]
    sira = {k: i + 1 for i, k in enumerate(REF)}
    kullanilan = set()

    def sup(ks):
        kullanilan.update(ks)
        return '<sup class="cite">' + ','.join(f'<a href="#k{sira[k]}">{sira[k]}</a>' for k in ks) + '</sup>'

    def m(tr, e):  # metin + {kaynak,kaynak}
        return re.sub(r'\{([a-z0-9,]+)\}', lambda x: sup(x.group(1).split(',')), L(tr, e))

    def n(v, basamak=None):
        s = f'{v:.{basamak}f}' if basamak is not None else f'{v:g}'
        return s if en else s.replace('.', ',')

    def tablo(bas, satirlar, ad):
        return (f'<div class="tb-tk" tabindex="0" role="region" aria-label="{E(ad)}"><table class="tb-t"><thead><tr>' + ''.join(f'<th scope="col">{b}</th>' for b in bas) + '</tr></thead><tbody>'
                + ''.join('<tr>' + f'<th scope="row">{r[0]}</th>' + ''.join(f'<td>{c}</td>' for c in r[1:]) + '</tr>' for r in satirlar) + '</tbody></table></div>')

    def bolum(i, ik, ad, ic):
        return f'<details class="pd-i tb-b" id="{i}"><summary>{icon(ik)}<h2>{ad}</h2>{icon("chevron-down")}</summary><div class="pd-ic">{ic}</div></details>'

    def liste(*xs):
        return '<ul>' + ''.join(f'<li>{x}</li>' for x in xs) + '</ul>'

    mm = lambda v: n(v, 1)

    # çocuk tablosu: kaflı çizelge + kafsız formül + derinlik + bleyd (aynı VERI)
    cocuk, alt = [], None
    for ust, idm in VERI['kafli']:
        ad = L('<8 ay (≥3 kg)', '<8 mo (≥3 kg)') if alt is None else L('8–23 ay', '8–23 mo') if ust == 24 else L(f'{alt // 12}–{ust // 12 - 1} yaş', f'{alt // 12}–{ust // 12 - 1} y')
        if alt is None or ust == 24:
            kafsiz = mm(3.5) if alt is None else L('<1 yaş 3,5; 1 yaş 4,0', '<1 y 3.5; 1 y 4.0')
            der = L('<1 yaş: kg/2 + 8', '<1 y: kg/2 + 8') if alt is None else L('<1 yaş: kg/2 + 8; 1 yaş: 12,5–13,5', '<1 y: kg/2 + 8; 1 y: 12.5–13.5')
        else:
            kafsiz = mm(int((alt / 48 + 4) * 2) / 2) if alt < 96 else '—'
            der = f'{n(alt / 24 + 12)}–{n(alt / 24 + 13)}'
        b = [no for u, no in VERI['bleyd'] if (alt or 0) < u][:1] + [no for u, no in VERI['bleyd'] if ust - 1 < u][:1]
        cocuk.append((ad, f'<b>{mm(idm)}</b>', kafsiz, der, '–'.join(dict.fromkeys(map(str, b)))))
        alt = ust
    t_cocuk = tablo((L('Yaş', 'Age'), m('Kaflı ID (mm){microcuff}', 'Cuffed ID (mm){microcuff}'), m('Kafsız ID (mm){msdped,khine}', 'Uncuffed ID (mm){msdped,khine}'),
                     m('Ağızdan derinlik (cm){lau,ebenebe}', 'Oral depth (cm){lau,ebenebe}'), m('Bleyd{msdped}', 'Blade{msdped}')), cocuk, L('Çocukta tüp ve bleyd boyu', 'Paediatric tube and blade sizes'))
    t_yd = tablo((L('Ağırlık (kg)', 'Weight (kg)'), L('Gebelik haftası', 'Gestation (wk)'), 'ID (mm)', L('Dudakta (cm)', 'At lips (cm)')),
                 [(r[3] if en else r[3].replace('.', ','), r[4], f'<b>{mm(r[1])}</b>', mm(r[2])) for r in VERI['yd']], L('Yenidoğanda tüp', 'Neonatal tubes'))
    kg = lambda a, b: f'>{a}' if b == 999 else f'≤{b}' if a == 0 else f'{a}–{b}'
    t_lma = tablo(('No', L('Kilo (kg)', 'Weight (kg)'), L('Classic, Unique, ProSeal: en çok hava', 'Classic, Unique, ProSeal: max air'), L('Supreme: en çok hava', 'Supreme: max air')),
                  [(f'<b>{r[0]}</b>', kg(r[1], r[2]), f'{r[3]} mL' + (L(' (ProSeal yok)', ' (no ProSeal)') if r[0] == '6' else ''), f'{r[4]} mL' if r[4] else '—') for r in VERI['lma']], 'LMA')
    no = lambda s: s.replace(',', '.') if en else s
    t_igel = tablo(('No', L('Kilo (kg)', 'Weight (kg)'), L('En çok gastrik tüp', 'Max gastric tube'), L('İçinden en çok tüp', 'Max tube through it')),
                   [(f'<b>{no(r[0])}</b>', f'≥{r[1]}' if r[2] == 999 else f'{r[1]}–{r[2]}', f'{r[3]} Fr' if r[3] else '—', f'{mm(r[4])} mm' if r[4] else '—') for r in VERI['igel']], 'i-gel')
    k, e = VERI['clt']['k'], VERI['clt']['e']
    t_clt = tablo((L('Cinsiyet', 'Sex'), L('Boy', 'Height'), L('Tüp', 'Tube')),
                  [(L('Kadın', 'Female'), f'≤{k[0]} cm', f'<b>{k[1]} Fr</b>'), (L('Kadın', 'Female'), f'>{k[0]} cm', f'<b>{k[2]} Fr</b>'),
                   (L('Erkek', 'Male'), f'≤{e[0]} cm', f'<b>{e[1]} Fr</b>'), (L('Erkek', 'Male'), f'>{e[0]} cm', f'<b>{e[2]} Fr</b>')], L('Çift lümenli tüp', 'Double-lumen tube'))

    bolumler = ''.join((
        bolum('cocuk', 'baby', L('Çocuk: tüp ve bleyd tablosu', 'Children: tube and blade table'), t_cocuk + liste(
            m('Kaflı tüp çizelgesi Microcuff üreticisinindir. 14.188 çocukta çizelgeye uyulduğunda ağızdan tüp değişimi %0,13 oldu.{microcuff} Başka marka tüpün dış çapı farklıdır; kutusundaki çizelgeye bakın.', 'The cuffed chart is the Microcuff manufacturer’s. In 14,188 children, oral tube exchange was 0.13% when the chart was followed.{microcuff} Other brands have different outer diameters; check the chart on the pack.'),
            m('Formüller: kaflı yaş/4 + 3,5 (1 yaş üstü){duracher}, kafsız yaş/4 + 4{khine}. Çıkan sayıyı aşağıya, en yakın 0,5’e yuvarlıyoruz.', 'Formulas: cuffed age/4 + 3.5 (over 1 year){duracher}, uncuffed age/4 + 4{khine}. We round down to the nearest 0.5.'),
            m('Khine’nin yaş/4 + 3 formülü bir çalışmada %99 uygun bulundu{khine}, başka bir çalışmada tüpü 0,5 mm küçük seçti{duracher}.', 'Khine’s age/4 + 3 was appropriate in 99% in one study{khine} and undersized by 0.5 mm in another{duracher}.'),
            m('Kaflı tüp küçük çocukta stridoru artırmadı (%4,4’e karşı %4,7); tüp değişimi %2,1’e karşı %30,8 oldu.{weiss}', 'Cuffed tubes did not increase stridor in small children (4.4% vs 4.7%); tube exchange was 2.1% vs 30.8%.{weiss}'),
            m('Down sendromunda soluk borusu dardır: çalışma, yaşına göre en az iki boy küçük tüple başlamayı önerir.{shott}', 'The trachea is narrower in Down syndrome: the study advises starting at least two sizes smaller than for age.{shott}'))),
        bolum('yenidogan', 'milk', L('Yenidoğan: ağırlığa göre tüp', 'Neonate: tube by weight'), f'<p>{m("Ağırlık ve gebelik haftasına göre kafsız tüp boyu ve derinliği.{msdyd,kempley}", "Uncuffed tube size and depth by weight and gestation.{msdyd,kempley}")}</p>' + t_yd + liste(
            m('Kaflı tüp 3 kg’ın üzerinde güvenle kullanılabilir.{esaic}', 'Cuffed tubes can be used safely above 3 kg.{esaic}'),
            m('Burundan derinlik aynı tabloda dudak derinliğinden 1 cm fazladır.{safer} “Kilo + 6” kuralı ağızdan derinliği fazla hesaplar, özellikle 750 g altında.{safer}', 'Nasal depth is 1 cm more than lip depth in the same table.{safer} The “weight + 6” rule overestimates oral depth, especially below 750 g.{safer}'))),
        bolum('eriskin', 'user', L('Erişkin: tüp boyu ve derinliği', 'Adults: tube size and depth'), liste(
            m('Geleneksel seçim kadında 7,0–7,5, erkekte 8,0–8,5 mm’dir. Derleme, güvenli yönetime izin veren en küçük tüpü önerir; 6,0 mm tüpten sık kullanılan kılavuz, aspirasyon kateteri ve ince bronkoskop geçer.{karmali}', 'Traditional choice is 7.0–7.5 in women and 8.0–8.5 mm in men. The review favours the smallest tube that permits safe management; a 6.0 mm tube accepts common introducers, suction devices and slim bronchoscopes.{karmali}'),
            m('Küçük tüp 24. saatte boğaz ağrısını azalttı (RR 0,61). Karşılaştırmalar çoğunlukla kadında 6’ya 7, erkekte 7’ye 8 mm idi; çalışmaların yanlılık riski yüksektir.{bauer}', 'Smaller tubes reduced sore throat at 24 h (RR 0.61). Comparisons were mostly 6 vs 7 mm in women and 7 vs 8 mm in men; the trials had a high risk of bias.{bauer}'),
            m('Yoğun sekresyonu ya da hava akımı kısıtlılığı olan hastada küçük tüp güvenli olmayabilir.{karmali}', 'Small tubes may be unsafe with heavy secretions or airflow limitation.{karmali}'),
            m('Yoğun bakım: 7,0’dan büyük tüp akut larinks hasarıyla ilişkili bulundu.{shinn} Boya göre küçük tüpte sağkalım farkı görülmedi, ama entübasyon süresi ortalama 32,5 saat uzundu.{esianor} İkisi de gözlemseldir.', 'ICU: tubes larger than 7.0 were associated with acute laryngeal injury.{shinn} Small-for-height tubes showed no survival difference but intubation lasted 32.5 h longer on average.{esianor} Both are observational.'),
            m('21/23 cm kuralında tüplerin %58,5’i karinaya 3 cm’den yakın kaldı.{evron} Boya göre formül: boy/7 − 2,5.{varshney}', 'With the 21/23 cm rule, 58.5% of tubes ended less than 3 cm from the carina.{evron} Height formula: height/7 − 2.5.{varshney}'))),
        bolum('lma', 'wind', L('LMA ve i-gel tablosu', 'LMA and i-gel table'), f'<h3>LMA{sup(["lma"])}</h3>' + t_lma + f'<h3>i-gel{sup(["igel"])}</h3>' + t_igel + liste(
            m('Yazan hacim üst sınırdır, hedef değildir. Kaf basıncını ölçün, 60 cmH₂O’yu geçmeyin.{lma}', 'The volume is a maximum, not a target. Measure cuff pressure and stay at or below 60 cmH₂O.{lma}'),
            m('Erişkinde cinsiyete göre seçim (kadın 4, erkek 5) ProSeal’de ağırlığa göre seçimle eşit etkiliydi ve daha az kaçak verdi.{kihara} i-gel’de ilk yerleştirmede yetersiz ventilasyon %3’e karşı %7 oldu{guerrier}; hastane öncesi büyük veride fark çıkmadı{smida}.', 'In adults, sex-based choice (women 4, men 5) was as effective as weight for ProSeal, with less leak.{kihara} With i-gel, inadequate initial ventilation was 3% vs 7%{guerrier}; a large prehospital dataset found no difference{smida}.'),
            m('DAS eğitim belgesi erişkinde ideal ağırlığı esas alır; obez hastada gerçek kilo bir boy büyük gösterebilir.{das}', 'The DAS teaching sheet uses ideal body weight in adults; actual weight may point to a larger size in obesity.{das}'),
            m('Kilo bilinmiyorsa: çocuğun kulak kepçesi büyüklüğündeki maske ilk denemede %93 uygun bulundu.{zahoor}', 'If weight is unknown: a mask matching the child’s external ear was suitable at first attempt in 93%.{zahoor}'),
            m('i-gel içinden trakeal tüp yalnız 3, 4 ve 5 numarada, fiberoptik eşliğinde geçirilir.{igel}', 'Intubation through i-gel is only for sizes 3, 4 and 5, under fibreoptic guidance.{igel}'))),
        bolum('bleyd', 'ruler', L('Laringoskop bleydi', 'Laryngoscope blade'), tablo((L('Yaş', 'Age'), 'No'), [
                (L('Yenidoğan', 'Neonate'), L('<b>0</b> düz (Miller)', '<b>0</b> straight (Miller)')), (L('1 ay – 2 yaş', '1 mo – 2 y'), '<b>1</b>'), (L('3–9 yaş', '3–9 y'), '<b>2</b>'), (L('10–15 yaş', '10–15 y'), '<b>3</b>'),
                (L('Erişkin', 'Adult'), L('Macintosh <b>3</b>, yedekte 4', 'Macintosh <b>3</b>, with 4 as backup'))], L('Bleyd boyu', 'Blade size')) + liste(
            m('Çocuk satırları yaş tablosundandır.{msdped} Yenidoğanda 00, 0 ve 1 numara birlikte hazır bulundurulur.{nrp}', 'Paediatric rows come from an age table.{msdped} For neonates keep sizes 00, 0 and 1 ready.{nrp}'),
            m('Yenidoğan ve bebekte ilk seçenek, yaşa uygun standart bleydli (Miller ya da Macintosh) videolaringoskoptur.{esaic}', 'In neonates and infants, first choice is a videolaryngoscope with an age-adapted standard blade (Miller or Macintosh).{esaic}'),
            m('Düz mü, eğri mi? Yenidoğanda Miller 0, Macintosh 0’dan iyi görüntü verdi.{saracoglu} 1–24 ayda ikisi benzerdi; görüntü kötüyse öbür bleyde geçmek işe yarayabilir.{varghese}', 'Straight or curved? In neonates Miller 0 gave a better view than Macintosh 0.{saracoglu} At 1–24 months they were similar; if the view is poor, changing blade may help.{varghese}'),
            m('Erişkinde 3 numara, iki yoğun bakım çalışmasında 4 numaradan yüksek ilk deneme başarısı verdi: %79,5’e karşı %73,3{godet} ve %81,2’ye karşı %71,1{landefeld}. İkisi de geriye dönüktür; ameliyathane için doğrudan kanıt değildir.', 'In adults, size 3 had higher first-pass success than size 4 in two critical care studies: 79.5% vs 73.3%{godet} and 81.2% vs 71.1%{landefeld}. Both are retrospective and not direct evidence for the operating room.'))),
        bolum('clt', 'lungs', L('Çift lümenli tüp', 'Double-lumen tube'), f'<p>{m("Sol çift lümenli tüp için boy ve cinsiyete göre sık kullanılan seçim.{shah,ideris}", "Commonly used choice for left double-lumen tubes by height and sex.{shah,ideris}")}</p>' + t_clt + liste(
            m('Derinlik 170 cm boyda ortalama 29 cm; her 10 cm boy için 1 cm artar ya da azalır.{brodsky} Yerini bronkoskopla doğrulayın.', 'Average depth is 29 cm at 170 cm height, plus or minus 1 cm per 10 cm.{brodsky} Confirm position with a bronchoscope.'),
            m('Bu tablo her hastaya uymaz: Asyalı hastalarda 170 cm üstü erkeklerin yalnız %41,8’inde önerilen boy kullanılmıştı.{ideris}', 'This table does not fit everyone: among Asian patients, only 41.8% of men over 170 cm received the suggested size.{ideris}'),
            m('Trakea çapını ultrasonla ölçerek seçmek, 70 hastalık çalışmada ilk deneme başarısını %62,9’dan %97,1’e çıkardı.{duran}', 'Choosing by ultrasound tracheal diameter raised first-attempt success from 62.9% to 97.1% in a 70-patient trial.{duran}'))),
        bolum('airway', 'scan-face', L('Oral ve nazal airway ölçümü', 'Measuring oral and nasal airways'), liste(
            m('Oral airway: üst orta kesici dişten çene köşesine kadar ölçün. Ağız köşesinden ölçünce hastaların %40’ında dil airway’i tümüyle kapatmıştı.{kimopa}', 'Oral airway: measure from the upper central incisors to the angle of the mandible. Measuring from the corner of the mouth left the tongue completely obstructing the airway in 40%.{kimopa}'),
            m('Nazal airway: en uygun uzunluğa en yakın dış ölçü, filtrum ile kulak tragusu arasıdır.{tseng}', 'Nasal airway: the philtrum-to-tragus distance is the external measure closest to the optimal length.{tseng}'),
            L('İki çalışma da erişkindedir.', 'Both studies are in adults.'))),
        bolum('kontrol', 'clipboard-check', L('Kaf basıncı ve tüpün yeri', 'Cuff pressure and tube position'), liste(
            m('Kaf basıncı 30 cmH₂O’yu geçmesin.{seegobin} Bebekte kaçağı durduran en düşük basınç yeterlidir.{esaic}', 'Do not exceed a cuff pressure of 30 cmH₂O.{seegobin} In infants use the lowest pressure that stops the leak.{esaic}'),
            m('Kafsız tüpte 20–25 cmH₂O basınçta kaçak duyulmuyorsa yarım boy küçük tüpe geçin.{openan}', 'With an uncuffed tube, if there is no leak at 20–25 cmH₂O, change to a tube half a size smaller.{openan}'),
            m('Derinlik formülleri ilk tespit içindir. Boy ve yaş, kilodan daha doğru sonuç verir.{ebenebe} Burundan entübasyonda tüpün derinlik çizgisini kordların arasına koymak formüllerden üstündür.{kemper}', 'Depth formulas are for initial fixation. Height and age are more accurate than weight.{ebenebe} For nasal intubation, placing the depth mark between the cords is better than formulas.{kemper}'),
            m('Aspirasyon kateteri tüp lümeninin yenidoğanda %70’inden, çocuk ve erişkinde %50’sinden azını kaplamalıdır.{aarc}', 'A suction catheter should occlude less than 70% of the lumen in neonates and less than 50% in children and adults.{aarc}'))),
    ))

    root = '../'
    title = L('Tüp, LMA ve Bleyd Boyutu', 'Tube, LMA and Blade Size')
    lead = L('Yaş, kilo ve boyu girin; entübasyon tüpü numarası ve derinliği, LMA ve i-gel boyu, laringoskop bleydi birlikte görünsün. Yenidoğandan erişkine.',
             'Enter age, weight and height to see tube size and depth, LMA and i-gel size and laryngoscope blade together. From neonates to adults.')

    def kart(i, ad, ek=''):
        return (f'<section class="tb-k" id="tb-{i}" aria-labelledby="tb-{i}-h"><h2 id="tb-{i}-h"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{CIZIM[i]}</svg>{ad}</h2>'
                f'<div class="tb-s" aria-live="polite">{ek}</div></section>')

    kartlar = kart('tup', L('Entübasyon tüpü', 'Tracheal tube')) + kart('lma', 'LMA / i-gel') + kart('bleyd', L('Laringoskop bleydi', 'Laryngoscope blade'))
    # hesap sonuçlarında gösterilen kaynaklar da listede kalır
    veri = json.dumps(dict(VERI, ref=sira), ensure_ascii=False, separators=(',', ':'))
    eksik = [x for x in REF if x not in kullanilan]
    if eksik:
        raise SystemExit(f'havayolu_boyut: metinde kullanılmayan kaynak: {eksik}')
    refs = ''
    for i, (t, u, pm) in enumerate(REF.values()):
        doi = u.startswith('10.')
        refs += (f'<li id="k{i + 1}"><span class="n">{i + 1}</span><span>{E(t)}<br><a class="verify" href="{E("https://doi.org/" + u if doi else u)}" target="_blank" rel="noopener noreferrer">{E("DOI: " + u) if doi else L("Belgeyi aç", "Open document")}</a>'
                 + (f' · <a class="verify" href="https://pubmed.ncbi.nlm.nih.gov/{pm}/" target="_blank" rel="noopener noreferrer">PMID: {pm}</a>' if pm else '') + '</span></li>')
    body = f"""    <div id="tb" class="last pd tb">
      <form class="pd-bar tb-bar" id="tb-form" aria-label="{L('Hasta bilgileri', 'Patient details')}" autocomplete="off">
        <div class="pd-f pd-fy"><label for="tb-yas">{L('Yaş', 'Age')}</label><span><input id="tb-yas" type="text" inputmode="decimal" maxlength="5" placeholder="{L('ör. 4', 'e.g. 4')}"><select id="tb-yb" aria-label="{L('Yaş birimi', 'Age unit')}"><option value="12">{L('yıl', 'yr')}</option><option value="1">{L('ay', 'mo')}</option><option value="0">{L('gün', 'days')}</option></select></span></div>
        <div class="pd-f"><label for="tb-kg">{L('Kilo', 'Weight')} <i>kg</i></label><input id="tb-kg" type="text" inputmode="decimal" maxlength="5" placeholder="{L('ör. 16', 'e.g. 16')}"></div>
        <div class="pd-f"><label for="tb-boy">{L('Boy', 'Height')} <i>cm</i></label><input id="tb-boy" type="text" inputmode="decimal" maxlength="5" placeholder="{L('ör. 102', 'e.g. 102')}"></div>
        <div class="pd-f"><label for="tb-cin">{L('Cinsiyet', 'Sex')}</label><select id="tb-cin"><option value="">—</option><option value="k">{L('Kadın', 'Female')}</option><option value="e">{L('Erkek', 'Male')}</option></select></div>
        <p class="pd-uy" id="tb-uy" role="status" hidden></p>
      </form>
      <div class="tb-kl">{kartlar}</div>
      <section class="tb-k tb-clt" id="tb-clt" aria-labelledby="tb-clt-h" hidden><h2 id="tb-clt-h">{L('Çift lümenli tüp (sol)', 'Double-lumen tube (left)')}</h2><div class="tb-s" aria-live="polite"></div></section>
      <aside class="callout warn"><strong>{L('Yarım boy küçüğünü ve büyüğünü de hazır bulundurun.', 'Keep half a size smaller and larger ready.')}</strong>{sup(['openan'])} {L('Sonuç başlangıç seçimidir. Tüpün yerini kapnografi ve dinlemeyle doğrulayın; ürünün kendi boy çizelgesi ve kurum protokolü önceliklidir.', 'The result is a starting choice. Confirm tube position with capnography and auscultation; the product’s own size chart and local protocol take precedence.')}</aside>
      <div class="tb-bl">{bolumler}</div>
      <section class="card prose" aria-labelledby="kaynaklar">
        <h2 id="kaynaklar">{L('Kaynaklar', 'References')}</h2>
        <details class="pd-kay" id="tb-kay"><summary>{L(f'{len(REF)} kaynağı göster', f'Show {len(REF)} references')}{icon('chevron-down')}</summary><ol class="ref-list">{refs}</ol></details>
        <p class="muted small">{L('Son güncelleme', 'Last updated')}: {pick(TARIH)}. {L('Hasta bilgisi kaydedilmez ve gönderilmez.', 'Patient data are not stored or sent.')}</p>
      </section>
    </div>
    <script type="application/json" id="tb-veri">{veri}</script>"""
    return head(f'{title} — Anestezim', lead, root, 'tup-lma-bleyd-boyutu/') + nav(root, 'anestezi') + f"""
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
""" + footer(root).replace('</body>', '<script src="../assets/js/havayolu-boyut.js" defer></script></body>')
