"""Antibiyotik renal / CRRT doz verisi. Sayfa: tools/antibiyotik.py, motor: assets/js/ybu-antibiyotik.js.

Kural: her doz, 22 Aralık 2026'da ham metni okunmuş bir belgeden aktarılmıştır; kaynakta olmayan hücre yazılmaz.
CrCl bantları [alt, üst] (alt dahil, üst hariç; CrCl tam sayıya yuvarlanır). "×1" = tek yükleme dozu.
Metinlerde (tr, en) ikilisi yalnız sözcük farklıysa kullanılır.
"""

# ---------------------------------------------------------------- kaynaklar: anahtar -> (kısa ad, künye, adres, PMID)
DM = 'https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid='
UNMC = 'https://www.unmc.edu/intmed/_documents/id/asp/'
REF = {
    'vumc': ('VUMC', 'Vanderbilt University Medical Center. Adult Antimicrobial Dosing Guidance. Last updated 12 Dec 2025.', 'https://medsites.vumc.org/sites/default/files/2026-01/VUMC%20Antimicrobial%20Dosing%20Recommendations%2012.18.25%20.pdf', None),
    'nmr': ('Nebraska', 'Nebraska Medicine. Renal Dosage Adjustment Guidelines for Antimicrobials (MP01 Attachment A). P&T approval April 2026.', UNMC + 'dose-nm-anti-infective-renal-dosing-guidelines.pdf', None),
    'nmc': ('Nebraska CVVHD', 'Nebraska Medicine. Renal Dose Adjustment Guidelines for Antimicrobials: CRRT and PIRRT Dosing Recommendations. January 2023.', UNMC + 'final_crrt_pirrt_abxrecommendations_2023.pdf', None),
    'nw': ('Northwestern', 'Northwestern Medicine Antimicrobial. Continuous Renal Replacement Therapy Dosing Guidance. Updated January 2025.', 'https://adsp.nm.org/uploads/1/4/3/0/143064172/crrt_abx_dose_adjustments.pdf', None),
    'f_fdc': ('FDA', 'FETROJA (cefiderocol). US Prescribing Information (openFDA/DailyMed).', DM + '75c0c785-38e0-4049-a6fb-b77581f5b35c', None),
    'f_bpr': ('FDA', 'ZEVTERA (ceftobiprole medocaril). US Prescribing Information.', DM + '2bd685df-7dc6-78a6-e063-6294a90a580b', None),
    'f_zer': ('FDA', 'ZERBAXA (ceftolozane and tazobactam). US Prescribing Information.', DM + '70ac1d90-eff3-4f0b-9f46-5846c571b32f', None),
    'f_rec': ('FDA', 'RECARBRIO (imipenem, cilastatin, relebactam). US Prescribing Information.', DM + 'be32f468-738b-40df-a425-591e12f65159', None),
    'f_exb': ('FDA', 'EXBLIFEP (cefepime and enmetazobactam). US Prescribing Information.', DM + '2da031b1-07ff-48f3-88d2-7e86ba93048a', None),
    'f_emb': ('FDA', 'EMBLAVEO (aztreonam and avibactam). US Prescribing Information.', DM + 'be1a6c99-d4b3-46d7-9e99-6e5f9fab556a', None),
    'f_xac': ('FDA', 'XACDURO (sulbactam and durlobactam). US Prescribing Information.', DM + 'c0167aec-a89d-4e96-afe5-2ccf3e89fe72', None),
    'f_tlv': ('FDA', 'VIBATIV (telavancin). US Prescribing Information.', DM + '5359b759-db7c-4672-9e8a-59c93869bd91', None),
    'f_plz': ('FDA', 'ZEMDRI (plazomicin). US Prescribing Information.', DM + '0b82ffed-27f4-4f5c-8135-670c148f0e12', None),
    'f_del': ('FDA', 'BAXDELA (delafloxacin). US Prescribing Information.', DM + 'fb77637a-88d9-4aea-958f-e270030ce30d', None),
    'f_ctx': ('FDA', 'CLAFORAN (cefotaxime). US Prescribing Information.', DM + '434fb630-c8d6-4583-b3ee-8e4ba6552c3d', None),
    'f_era': ('FDA', 'XERAVA (eravacycline). US Prescribing Information.', DM + 'a4b188d4-f467-470c-ad7b-25ffbdd8862a', None),
    'f_ori': ('FDA', 'ORBACTIV (oritavancin). US Prescribing Information.', DM + 'ff09a726-9f9b-4e30-b509-396781293220', None),
    'ema_tei': ('EMA', 'European Medicines Agency. Targocid (teicoplanin), Article 30 referral, Annex III: Summary of Product Characteristics.', 'https://www.ema.europa.eu/documents/referral/targocid-article-30-referral-annex-iii_cs-0.pdf', None),
    'sul': ('SmPC', 'SULPERAZON (sulbactam/cefoperazone), Pfizer. Prescribing information (Hong Kong), January 2020.', 'https://labeling.pfizer.com/ShowLabeling.aspx?id=14308', None),
    'cg': ('', 'Cockcroft DW, Gault MH. Prediction of creatinine clearance from serum creatinine. Nephron. 1976;16(1):31-41.', '10.1159/000180580', '1244564'),
    'ckd': ('', 'Inker LA, Eneanya ND, Coresh J, et al. New creatinine- and cystatin C-based equations to estimate GFR without race. N Engl J Med. 2021;385(19):1737-1749.', '10.1056/NEJMoa2102953', '34554658'),
    'li20': ('', 'Li L, Li X, Xia Y, et al. Recommendation of antimicrobial dosing optimization during continuous renal replacement therapy. Front Pharmacol. 2020;11:786.', '10.3389/fphar.2020.00786', '32547394'),
    'gat21': ('', 'Gatti M, Pea F. Antimicrobial dose reduction in continuous renal replacement therapy: myth or real need? A practical approach for guiding dose optimization of novel antibiotics. Clin Pharmacokinet. 2021;60:1271-1289.', '10.1007/s40262-021-01040-y', '34125420'),
}

SINIF = [
    ('pen', ('Penisilinler', 'Penicillins')),
    ('sef', ('Sefalosporinler', 'Cephalosporins')),
    ('kar', ('Karbapenemler ve monobaktamlar', 'Carbapenems and monobactams')),
    ('gly', ('Glikopeptid, lipopeptid, oksazolidinon', 'Glycopeptides, lipopeptides, oxazolidinones')),
    ('ami', ('Aminoglikozidler ve polimiksinler', 'Aminoglycosides and polymyxins')),
    ('flo', ('Florokinolonlar', 'Fluoroquinolones')),
    ('tet', ('Tetrasiklinler, makrolidler, linkozamidler', 'Tetracyclines, macrolides, lincosamides')),
    ('dig', ('Diğer antibakteriyeller', 'Other antibacterials')),
    ('tb', ('Antitüberküloz ilaçlar', 'Antituberculous drugs')),
]

ADY = ('Ayar gerekmez', 'No adjustment')
YOK = ('Kullanılmaz', 'Do not use')
PK = ('Düzeye göre (TDM) doz', 'Dose by levels (TDM)')


def B4(a, b, c, d):
    """VUMC bantları: >50, 30–49, 10–29, <10 mL/dk"""
    return [(50, None, a), (30, 50, b), (10, 30, c), (0, 10, d)]


def CR(src, rows, basis='crcl', hd=None):
    return dict(src=src, rows=rows, basis=basis, hd=hd)


def V(*rows):
    """rows: (endikasyon, >50, 30–49, 10–29, <10/HD)"""
    return CR('vumc', [(r[0], B4(r[1], r[2], r[3], r[4])) for r in rows], hd=[(r[0], r[4]) for r in rows])


def GEN(src, *rows):      # CRRT: tek doz (akım belirtilmemiş)
    return dict(src=src, tip='genel', rows=list(rows))


def AKIS(*rows):          # Northwestern: (endikasyon, anefrik, 1, 2, 3, 4+ L/sa)
    return dict(src='nw', tip='akis', rows=[(r[0], list(r[1:])) for r in rows])


def HD(*rows):            # Nebraska CVVHD: (endikasyon, yükleme, anefrik, Qd 1, 2, 3–4 L/sa)
    return dict(src='nmc', tip='qd', rows=[(r[0], r[1], list(r[2:])) for r in rows])


NOADJ = GEN('nmc', ('', ADY))
NOADJW = GEN('nw', ('', ADY))


def D(id, ad, sinif, ara='', crcl=(), crrt=(), yuk=None, not_=None):
    # kg/ağırlık dozlarında obezde düzeltilmiş ağırlık kullanılan ilaçlar
    adj = id in ('amikacin', 'gentamicin', 'tobramycin', 'daptomycin', 'tmp-smx', 'plazomicin')
    return dict(adj=adj, id=id, ad=ad, sinif=sinif, ara=ara, crcl=list(crcl), crrt=list(crrt), yuk=yuk, not_=not_)


STD = ('Standart', 'Standard')
AGIR = ('Ağır enfeksiyon', 'Severe infection')
HAFIF = ('Hafif–orta', 'Mild–moderate')
SIST = ('Sistemik enfeksiyon', 'Systemic infection')
SIS = ('Sistit', 'Cystitis')

ILAC = [
    # ===================================================== penisilinler
    D('penicillin-g', ('Penisilin G (kristalize)', 'Penicillin G'), 'pen', 'kristapen penisilin',
      [V(('', ('18–24 MÜ/gün (4 saatte bir veya sürekli)', '18–24 MU/day (q4h or continuous)'), ('18 MÜ/gün, q4h', '18 MU/day, q4h'), ('12 MÜ/gün, q4h', '12 MU/day, q4h'), ('6–12 MÜ/gün, q4–6h', '6–12 MU/day, q4–6h')))],
      [AKIS(('', ('2 MÜ q8h', '2 MU q8h'), ('4 MÜ yükleme, sonra 2 MÜ q4h', '4 MU load then 2 MU q4h'), ('4 MÜ q6h', '4 MU q6h'), ('4 MÜ q4h', '4 MU q4h'), ('4 MÜ q4h', '4 MU q4h'))),
       GEN('vumc', ('', ('18–24 MÜ/gün, q4h', '18–24 MU/day, q4h')))]),
    D('ampicillin', ('Ampisilin (İV)', 'Ampicillin (IV)'), 'pen', 'ampisina silin',
      [V((HAFIF, '2 g q6h', '2 g q8h', '2 g q12h', '2 g q12h'),
         (AGIR, '2 g q4h', '2 g q6h', '2 g q8h', '2 g q8–12h'))],
      [AKIS((STD, '2 g q24h', '2 g q8h', '2 g q8h', '2 g q8h (TDM)', '2 g q6h (TDM)'),
            (('Endokardit / menenjit', 'Endocarditis / meningitis'), '2 g q12h', '2 g q8h', '2 g q8h', '2 g q6h (TDM)', '2 g q4h (TDM)')),
       HD((SIS, None, '1 g q24h', '1 g q12h', '1 g q8h', '1 g q6h'), (SIST, None, '2 g q24h', '2 g q12h', '2 g q8h', '2 g q6h')),
       GEN('vumc', (HAFIF, '2 g q8h'), (AGIR, '2 g q6h'))]),
    D('ampicillin-sulbactam', ('Ampisilin–sulbaktam', 'Ampicillin–sulbactam'), 'pen', 'duocid ampisid sulcid sulbaksit',
      [V((('Acinetobacter dışı', 'Non-Acinetobacter'), '3 g q6h', '3 g q6h', '3 g q12h', '3 g q24h'),
         (('Acinetobacter, hafif', 'Acinetobacter, mild'), '3 g q4h', '3 g q6h', '3 g q8h', '3 g q12h'),
         (('Acinetobacter, orta–ağır', 'Acinetobacter, moderate–severe'), ('9 g q8h (4 saatte)', '9 g q8h over 4 h'), ('9 g q8h (4 saatte)', '9 g q8h over 4 h'), ('9 g q12h (4 saatte)', '9 g q12h over 4 h'), ('9 g q24h (4 saatte)', '9 g q24h over 4 h')))],
      [AKIS((STD, '3 g q24h', '3 g q8h', '3 g q8h', '3 g q6h', '3 g q6h'),
            (('Karbapenem dirençli A. baumannii (4 saatte)', 'Carbapenem-resistant A. baumannii (over 4 h)'), '3 g q12h', '3 g q8h', '3 g q8h', '3 g q6h', '3 g q6h')),
       HD((SIS, '3 g', '1.5 g q24h', '1.5 g q8h', '1.5 g q8h', '1.5 g q6h'), (SIST, '3 g', '3 g q24h', '3 g q8h', '3 g q8h', '3 g q6h')),
       GEN('vumc', (('Acinetobacter dışı', 'Non-Acinetobacter'), '3 g q8h'), (('Acinetobacter, hafif', 'Acinetobacter, mild'), '3 g q6h'), (('Acinetobacter, orta–ağır', 'Acinetobacter, moderate–severe'), ('9 g q12h (4 saatte)', '9 g q12h over 4 h')))]),
    D('piperacillin-tazobactam', ('Piperasilin–tazobaktam', 'Piperacillin–tazobactam'), 'pen', 'tazocin tazoject pip tazo',
      [CR('vumc', [(('İdame (4 saatlik infüzyon)', 'Maintenance (4-h infusion)'), [(20, None, '4.5 g q8h'), (0, 20, '4.5 g q12h')])], hd=[('', '4.5 g q12h')])],
      [AKIS((('Yükleme sonrası 4 saatlik infüzyon', 'Load, then 4-h infusion'), '4.5 g q12h', '4.5 g q12h', '4.5 g q8h', '4.5 g q8h', '4.5 g q8h')),
       HD((('Uzatılmış infüzyon', 'Extended infusion'), None, ('4.5 g q12h', '4.5 g q12h'), '4.5 g q8h', '4.5 g q8h', '4.5 g q8h')),
       GEN('vumc', ('', ('4.5 g q8h (4 saatte)', '4.5 g q8h over 4 h')))],
      yuk=('4.5 g, 30 dakikada', '4.5 g over 30 min')),
    D('oxacillin-nafcillin', ('Oksasilin / nafsilin', 'Oxacillin / nafcillin'), 'pen', 'oksasilin nafsilin',
      [CR('nmr', [(('Oksasilin, kan dolaşımı', 'Oxacillin, bloodstream'), [(0, None, '2 g q4h')])]),
       CR('vumc', [(('Nafsilin', 'Nafcillin'), [(0, None, ('2 g q4h veya 12 g/24 sa sürekli', '2 g q4h or 12 g/24 h continuous'))])])], [NOADJW]),
    D('amoxicillin', ('Amoksisilin (oral)', 'Amoxicillin (oral)'), 'pen', 'largopen alfoxil',
      [V((HAFIF, '500 mg q8h', '500 mg q8h', '500 mg q12h', '500 mg q24h'),
         (AGIR, '1 g q8h', '1 g q8h', '1 g q12h', '500 mg q12h'),
         (('Enfektif endokardit', 'Infective endocarditis'), '1 g q6h', '1 g q6h', '1 g q8h', '1 g q12h'))],
      [GEN('vumc', (HAFIF, '500 mg q8h'), (AGIR, '1 g q8h'), (('Endokardit', 'Endocarditis'), '1 g q6h'))]),
    D('amoxicillin-clavulanate', ('Amoksisilin–klavulanat (oral)', 'Amoxicillin–clavulanate (oral)'), 'pen', 'augmentin amoklavin klamoks',
      [V((HAFIF, '875/125 mg q12h', '875/125 mg q12h', '500/125 mg q12h', '500/125 mg q24h'),
         (AGIR, '875/125 mg q8h', '875/125 mg q8h', '875/125 mg q12h', '875/125 mg q24h'))],
      [GEN('vumc', (HAFIF, '875/125 mg q12h'), (AGIR, '875/125 mg q8h'))]),

    # ===================================================== sefalosporinler
    D('cefazolin', ('Sefazolin', 'Cefazolin'), 'sef', 'sefazol cefamezin maksiporin',
      [V((SIS, '1 g q8h', '1 g q8h', '1 g q12h', '500 mg q24h'),
         (('Orta–ağır sistemik', 'Moderate–severe systemic'), '2 g q8h', '2 g q8h', '2 g q12h', '1 g q24h'),
         (('SSS enfeksiyonu', 'CNS infection'), '3 g q8h', '3 g q8h', '2 g q8h', '2 g q24h'))],
      [AKIS((STD, ('1 g q24h veya HD sonrası 2, 2, 3 g haftada 3', '1 g q24h or 2, 2, 3 g 3×/week post-HD'), '1 g q8h', '2 g q12h', '2 g q8h', '2 g q8h')),
       HD((SIS, '2 g', '1 g q24h', '1 g q8h', '1 g q8h', '1 g q8h'), (SIST, '2 g', '1 g q24h', '2 g q12h', '2 g q12h', '2 g q8h')),
       GEN('vumc', (SIS, '1 g q8h'), (('Orta–ağır', 'Moderate–severe'), '2 g q8h'), (('SSS', 'CNS'), '3 g q8h'))],
      not_=('VUMC: artmış renal klirenste 2 g q6h düşünülebilir.', 'VUMC: consider 2 g q6h with augmented renal clearance.')),
    D('cefuroxime', ('Sefuroksim', 'Cefuroxime'), 'sef', 'zinnat aksef cefaks',
      [V((('Oral (aksetil)', 'Oral (axetil)'), '250–500 mg q12h', '250–500 mg q12h', '250 mg q12h', '250 mg q24h')),
       CR('nmr', [(('İV (olağan 1.5 g q8h)', 'IV (usual 1.5 g q8h)'), [(21, None, '1.5 g q8h'), (10, 21, '1.5 g q12h'), (0, 10, '1.5 g q24h')])], hd=[('', ('1.5 g q24h; diyaliz günü HD sonrası', '1.5 g q24h; after HD on dialysis days'))])],
      [GEN('vumc', (('Oral', 'Oral'), '250–500 mg q12–24h'))]),
    D('cefoxitin', ('Sefoksitin', 'Cefoxitin'), 'sef', 'mefoksin',
      [CR('nmr', [(('Olağan 2 g q6h', 'Usual 2 g q6h'), [(51, None, '2 g q6h'), (30, 51, '2 g q8h'), (10, 30, '2 g q12h'), (0, 10, '1 g q24h')])], hd=[('', ('1 g q24h; diyaliz günü HD sonrası', '1 g q24h; after HD on dialysis days'))])],
      [AKIS((('M. abscessus dozu', 'M. abscessus dosing'), '1 g q24h', '2 g q12h', '2 g q12h', '2 g q8h', '2 g q8h')),
       HD(('', None, '1–2 g q24h', '1 g q12h', '2 g q12h', '2 g q8h'))]),
    D('cefotaxime', ('Sefotaksim', 'Cefotaxime'), 'sef', 'claforan sefotak',
      [CR('f_ctx', [(('Olağan 1–2 g q8h; en çok 2 g q4h', 'Usual 1–2 g q8h; max 2 g q4h'), [(20, None, ('Ayar gerekmez', 'No adjustment')), (0, 20, ('Doz yarıya indirilir (mL/dk/1.73 m²)', 'Halve the dose (mL/min/1.73 m²)'))])])]),
    D('ceftriaxone', ('Seftriakson', 'Ceftriaxone'), 'sef', 'rocephin novosef unacefin',
      [CR('vumc', [(SIS, [(0, None, '1 g q24h')]), (SIST, [(0, None, '2 g q24h')]), (('SSS / E. faecalis endokarditi', 'CNS / E. faecalis endocarditis'), [(0, None, '2 g q12h')])])],
      [NOADJ, GEN('nw', (('Hipoalbüminemide', 'Hypoalbuminaemia'), ('2 g q12h düşünülebilir', 'consider 2 g q12h')))]),
    D('ceftazidime', ('Seftazidim', 'Ceftazidime'), 'sef', 'fortum iesetum',
      [V(('', '2 g q8h', '2 g q12h', '2 g q24h', '1 g q24h'))],
      [AKIS((STD, ('1 g q24h veya HD sonrası 2 g haftada 3', '1 g q24h or 2 g 3×/week post-HD'), '1 g q12h', '2 g q12h', '2 g q8h', '2 g q8h')),
       HD(('', '2 g', '1 g q24h', ('1 g q8h veya 2 g q12h', '1 g q8h or 2 g q12h'), ('1 g q8h veya 2 g q12h', '1 g q8h or 2 g q12h'), '2 g q8h')),
       GEN('vumc', ('', '2 g q12h'))]),
    D('cefepime', ('Sefepim', 'Cefepime'), 'sef', 'maxipime sefpim',
      [V((('Yükleme sonrası 4 saatlik infüzyon', 'After load, 4-h infusion'), '2 g q8h', '1 g q8h', '1 g q12h', '1 g q24h'))],
      [AKIS((AGIR, ('1 g q24h veya HD sonrası 2 g haftada 3', '1 g q24h or 2 g 3×/week post-HD'), '1 g q12h', '1 g q8h (TDM)', '2 g q8h (TDM)', '2 g q8h (TDM)'),
            (('Hafif; <55 kg veya ≥80 yaş', 'Less severe; <55 kg or ≥80 y'), ('1 g q24h veya HD sonrası 2 g haftada 3', '1 g q24h or 2 g 3×/week post-HD'), '1 g q12h', '1 g q8h (TDM)', '1 g q8h (TDM)', '2 g q8h (TDM)')),
       HD((STD, '2 g', '1 g q24h', '1 g q8h', '1 g q6h', ('1 g q6h veya 2 g q8h', '1 g q6h or 2 g q8h')), (('Nötropenik ateş', 'Neutropenic fever'), '2 g', '1 g q24h', '2 g q12h', '2 g q12h', '2 g q8h')),
       GEN('vumc', ('', ('2 g q12h (SSS veya yüksek MİK: 2 g q8h düşünün)', '2 g q12h (consider 2 g q8h for CNS or high MIC)')))],
      yuk=('2 g, 30 dakikada', '2 g over 30 min'),
      not_=('Nörotoksisite (ensefalopati, miyoklonus, nöbet) için izleyin.', 'Monitor for neurotoxicity (encephalopathy, myoclonus, seizures).')),
    D('cefepime-enmetazobactam', ('Sefepim–enmetazobaktam', 'Cefepime–enmetazobactam'), 'sef', 'exblifep',
      [CR('f_exb', [('', [(130, None, ('2.5 g q8h (4 saatte)', '2.5 g q8h over 4 h')), (60, 130, '2.5 g q8h'), (30, 60, '1.25 g q8h'), (15, 30, '1.25 g q12h'), (0, 15, ('1. gün 1.25 g, sonra 0.625 g q24h', '1.25 g on day 1, then 0.625 g q24h'))])], basis='egfr', hd=[('', ('1. gün 1.25 g yükleme, sonra 0.625 g q24h; HD günü diyaliz sonrası', '1.25 g load on day 1, then 0.625 g q24h; after HD on dialysis days'))])]),
    D('cefoperazone-sulbactam', ('Sefoperazon–sulbaktam', 'Cefoperazone–sulbactam'), 'sef', 'sulperazon',
      [CR('sul', [(('Sulbaktam üst sınırı (olağan: q12h; en çok 8 g/gün toplam)', 'Sulbactam ceiling (usual: q12h; max 8 g/day total)'), [(30, None, ('Sulbaktam en çok 4 g/gün', 'Sulbactam max 4 g/day')), (15, 30, ('Sulbaktam en çok 1 g q12h', 'Sulbactam max 1 g q12h')), (0, 15, ('Sulbaktam en çok 500 mg q12h', 'Sulbactam max 500 mg q12h'))])])],
      not_=('Ağır enfeksiyonda ek sefoperazon ayrıca verilebilir. Diyalizde dozu seanstan sonra verin. CRRT için okunmuş doz kaynağı yok.', 'Extra cefoperazone may be given separately in severe infection. Dose after dialysis. No CRRT dosing source was read.')),
    D('ceftaroline', ('Seftarolin', 'Ceftaroline'), 'sef', 'zinforo teflaro',
      [V((HAFIF, '600 mg q12h', '400 mg q12h', '300 mg q12h', '200 mg q12h'),
         (('Ağır (bakteriyemi)', 'Severe (bacteraemia)'), '600 mg q8h', '400 mg q8h', '300 mg q8h', '200 mg q8h'))],
      [AKIS((('Ağır enfeksiyon, bakteriyemi, osteomiyelit', 'Severe infection, bacteraemia, osteomyelitis'), '200 mg q8h', '400 mg q12h', '300 mg q8h', '400 mg q8h', '400 mg q8h')),
       HD((STD, None, '200 mg q12h', '400 mg q12h', '400 mg q12h', '400 mg q12h'), (('Endokardit / S. aureus bakteriyemisi', 'Endocarditis / SAB'), None, '200 mg q12h', '400 mg q8h', '400 mg q8h', '400 mg q8h')),
       GEN('vumc', (HAFIF, '400 mg q12h'), (AGIR, '400 mg q8h'))],
      not_=('Lökopeni için tam kan sayımını izleyin.', 'Monitor blood counts for leukopenia.')),
    D('ceftobiprole', ('Seftobiprol', 'Ceftobiprole'), 'sef', 'zevtera mabelio',
      [CR('f_bpr', [(('Cilt ve toplum kökenli pnömoni', 'ABSSSI and CABP'), [(151, None, '667 mg q6h'), (50, 151, '667 mg q8h'), (30, 50, '667 mg q12h'), (15, 30, '333 mg q12h'), (0, 15, '333 mg q24h')]),
                    (('S. aureus bakteriyemisi (1–8. gün → 9. günden sonra)', 'S. aureus bacteraemia (days 1–8 → day 9 on)'), [(151, None, '667 mg q6h'), (50, 151, '667 mg q6h → q8h'), (30, 50, '667 mg q8h → q12h'), (15, 30, '333 mg q8h → q12h'), (0, 15, '333 mg q24h')])], hd=[('', ('333 mg q24h, HD sonrası', '333 mg q24h, after HD'))])]),
    D('ceftazidime-avibactam', ('Seftazidim–avibaktam', 'Ceftazidime–avibactam'), 'sef', 'zavicefta avycaz caz avi',
      [V(('', '2.5 g q8h', '1.25 g q8h', '0.94 g q12h', '0.94 g q24h'))],
      [AKIS((STD, '0.94 g q24h', '1.25 g q12h', '2.5 g q12h', '2.5 g q8h', '2.5 g q8h')),
       HD((STD, None, '0.94 g q48h', '1.25 g q8h', '1.25 g q8h', '1.25 g q8h'), (('MİK >4 veya derin yerleşimli', 'MIC >4 or deep-seated'), None, '0.94 g q48h', '2.5 g q8h', '2.5 g q8h', '2.5 g q8h')),
       GEN('vumc', ('', '1.25–2.5 g q8h'))]),
    D('ceftolozane-tazobactam', ('Seftolozan–tazobaktam', 'Ceftolozane–tazobactam'), 'sef', 'zerbaxa',
      [V((('HAP/VİP dozu', 'HAP/VAP dosing'), '3 g q8h', '1.5 g q8h', '750 mg q8h', ('2.25 g ×1, sonra 450 mg q8h', '2.25 g ×1 then 450 mg q8h'))),
       CR('f_zer', [(('Komplike İYE / intraabdominal', 'cUTI / cIAI'), [(51, None, '1.5 g q8h'), (30, 51, '750 mg q8h'), (15, 30, '375 mg q8h'), (0, 15, ('Etikette doz yok (HD: 750 mg ×1, sonra 150 mg q8h)', 'Not established (HD: 750 mg ×1 then 150 mg q8h)'))])])],
      [AKIS((STD, '750 mg q8h', '1.5 g q8h', '1.5 g q8h', '3 g q8h', '3 g q8h')),
       HD((('İYE / intraabdominal', 'Urinary / intra-abdominal'), '1.5 g', '150 mg q8h', '750 mg q8h', '750 mg q8h', '750 mg q8h'), (('Dirençli Pseudomonas, HAP/VİP', 'MDR Pseudomonas, HAP/VAP'), '1.5 g', '450 mg q8h', '1.5 g q8h', '1.5 g q8h', '1.5 g q8h')),
       GEN('vumc', ('', '1.5 g q8h'))]),
    D('cefiderocol', ('Sefiderokol', 'Cefiderocol'), 'sef', 'fetroja fetcroja',
      [CR('f_fdc', [(('3 saatlik infüzyon', '3-h infusion'), [(120, None, '2 g q6h'), (60, 120, '2 g q8h'), (30, 60, '1.5 g q8h'), (15, 30, '1 g q8h'), (0, 15, '750 mg q12h')])], hd=[('', ('750 mg q12h, HD’den hemen sonra', '750 mg q12h, immediately after HD'))])],
      [dict(src='f_fdc', tip='efl', rows=[(2.05, '1.5 g q12h'), (3.05, '2 g q12h'), (4.05, '1.5 g q8h'), (None, '2 g q8h')]),
       AKIS((STD, '750 mg q12h', '1.5 g q12h', '2 g q12h', '1.5 g q8h', '2 g q8h')),
       HD((('3 saatlik infüzyon', '3-h infusion'), None, '750 mg q12h', '1.5 g q12h', '2 g q12h', ('1.5 g q8h (>4 L/sa: 2 g q8h)', '1.5 g q8h (>4 L/h: 2 g q8h)')))]),
    D('cephalexin', ('Sefaleksin (oral)', 'Cefalexin (oral)'), 'sef', 'sef maksipor',
      [V((HAFIF, '500 mg q6h', '500 mg q6h', '500 mg q8–12h', '500 mg q12–24h'),
         (AGIR, '1 g q6h', '1 g q8h', '1 g q12h', '1 g q24h'))],
      [GEN('vumc', (HAFIF, '500 mg q6h'), (AGIR, '1 g q6h'))]),
    D('cefadroxil', ('Sefadroksil (oral)', 'Cefadroxil (oral)'), 'sef', 'duricef cefradur',
      [V(('', '1 g q12h', '1 g q12h', '500 mg q12h', '500 mg q24h'))], [GEN('vumc', ('', '1 g q12h'))]),
    D('cefdinir', ('Sefdinir (oral)', 'Cefdinir (oral)'), 'sef', 'omnicef',
      [V(('', '300 mg q12h', '300 mg q12h', '300 mg q24h', ('HD sonrası 300 mg haftada 3', '300 mg 3×/week post-HD')))], [GEN('vumc', ('', '300 mg q12h'))]),
    D('cefpodoxime', ('Sefpodoksim (oral)', 'Cefpodoxime (oral)'), 'sef', 'cefpo',
      [CR('nmr', [(('Sistemik', 'Systemic'), [(30, None, '400 mg q12h'), (0, 30, '400 mg q24h')]), (('Piyelonefrit', 'Pyelonephritis'), [(30, None, '200 mg q12h'), (0, 30, '200 mg q24h')]), (SIS, [(30, None, '100 mg q12h'), (0, 30, '100 mg q24h')])], hd=[('', ('Olağan doz q24h; diyaliz günü HD sonrası', 'Usual dose q24h; after HD on dialysis days'))])]),

    # ===================================================== karbapenem, monobaktam
    D('meropenem', ('Meropenem', 'Meropenem'), 'kar', 'meronem meropen',
      [V((SIST, ('1 g q8h (3 saatte)', '1 g q8h over 3 h'), '1 g q12h', '500 mg q12h', '500 mg q24h'),
         (('SSS, Pseudomonas, artmış klirens', 'CNS, Pseudomonas, augmented clearance'), ('2 g q8h (3 saatte)', '2 g q8h over 3 h'), '1 g q8h', '1 g q12h', '1 g q24h'))],
      [AKIS((('Sistemik (yükleme sonrası 3 saatlik infüzyon)', 'Systemic (load, then 3-h infusion)'), '1 g q24h', '500 mg q8h', '1 g q8h', '1 g q8h', ('1 g q8h (SSS, Pseudomonas: 2 g q8h)', '1 g q8h (CNS, Pseudomonas: 2 g q8h)'))),
       HD((STD, '1 g', '500 mg q24h', '500 mg q6h', '500 mg q6h', '500 mg q6h'), (('Menenjit, kistik fibroz, MİK 4', 'Meningitis, CF, MIC 4'), '2 g', '1 g q24h', '2 g q12h', '2 g q8h', '2 g q8h')),
       GEN('vumc', (SIST, '1 g q8–12h'), (('SSS, Pseudomonas', 'CNS, Pseudomonas'), '2 g q12h'))],
      yuk=('1–2 g, 30 dakikada', '1–2 g over 30 min'),
      not_=('Valproat düzeyini belirgin düşürür; birlikte kullanımdan kaçının.', 'Markedly lowers valproate levels; avoid the combination.')),
    D('meropenem-vaborbactam', ('Meropenem–vaborbaktam', 'Meropenem–vaborbactam'), 'kar', 'vabomere vaborem',
      [CR('vumc', [('', [(50, None, '4 g q8h'), (30, 50, '2 g q8h'), (15, 30, '2 g q12h'), (0, 15, '1 g q12h')])], basis='egfr', hd=[('', '1 g q12h')])],
      [AKIS((('Toplam doz', 'Combined dose'), '1 g q12h', '1 g q8h', '2 g q8h', '2 g q8h', '4 g q8h')),
       HD(('', None, '1 g q12h', '2 g q8h', '2 g q8h', '2 g q8h')), GEN('vumc', ('', '2 g q12h'))]),
    D('imipenem', ('İmipenem–silastatin', 'Imipenem–cilastatin'), 'kar', 'tienam primaxin',
      [V((AGIR, ('500 mg q6h veya 1 g q8h', '500 mg q6h or 1 g q8h'), '500 mg q8h', '500 mg q12h', '250 mg q12h'),
         (('Tüberküloz dışı mikobakteri', 'Nontuberculous mycobacteria'), '1 g q12h', '500 mg q12h', '500 mg q12h', '250 mg q12h'))],
      [AKIS((('İmipenem bileşeni', 'Imipenem component'), '500 mg q12h', '500 mg q12h', '500 mg q8h', '500 mg q6h', '1 g q8h')),
       HD((('Ampirik, MİK <2', 'Empirical, MIC <2'), ('1 g (veya yok)', '1 g (or none)'), ('Önerilmez', 'Not recommended'), '500 mg q12h', '500 mg q8h', '500 mg q6h')),
       GEN('vumc', ('', '500 mg q8h'))],
      not_=('Nöbet riski; SSS hastalığında dikkat. FDA etiketi CrCl <15 için diyaliz yoksa verilmemesini söyler.', 'Seizure risk. The FDA label says not to give with CrCl <15 unless dialysis is planned.')),
    D('imipenem-relebactam', ('İmipenem–relebaktam', 'Imipenem–relebactam'), 'kar', 'recarbrio',
      [CR('f_rec', [('', [(90, None, '1.25 g q6h'), (60, 90, '1 g q6h'), (30, 60, '750 mg q6h'), (15, 30, '500 mg q6h'), (0, 15, ('Diyaliz yoksa verilmez; HD ile 500 mg q6h', 'Not without dialysis; 500 mg q6h on HD'))])], hd=[('', ('0.5 g (imipenem 200 mg + relebaktam 100 mg) q6h; HD sonrası', '0.5 g (imipenem 200 mg + relebactam 100 mg) q6h; after HD'))])],
      [AKIS(('', '500 mg q6h', '500 mg q6h', '750 mg q6h', '1 g q6h', '1.25 g q6h')),
       HD((('MİK <2', 'MIC <2'), None, ('Önerilmez', 'Not recommended'), '500 mg q6h', '500 mg q6h', '500 mg q6h'))]),
    D('ertapenem', ('Ertapenem', 'Ertapenem'), 'kar', 'invanz',
      [V(('', '1 g q24h', '1 g q24h', '500 mg q24h', '500 mg q24h'))],
      [HD(('', None, '500 mg q24h', '1 g q24h', '1 g q24h', '1 g q24h')), GEN('vumc', ('', '1 g q24h'))]),
    D('aztreonam', ('Aztreonam', 'Aztreonam'), 'kar', 'azactam',
      [V((HAFIF, '1–2 g q8h', '1–2 g q8h', '1–2 g q12h', '1–2 g q24h'),
         (AGIR, '2 g q6–8h', '2 g q6–8h', '2 g q12h', '2 g q24h'))],
      [AKIS((STD, '2 g q24h', '1 g q8h', '2 g q12h', '2 g q8h', '2 g q8h')),
       HD((SIS, '2 g', '1 g q24h', ('1 g q8h veya 2 g q12h', '1 g q8h or 2 g q12h'), ('1 g q8h veya 2 g q12h', '1 g q8h or 2 g q12h'), '2 g q8h'), (SIST, '2 g', '2 g q24h', '2 g q8h', '2 g q8h', '2 g q6h')),
       GEN('vumc', (HAFIF, '2 g q12h'), (AGIR, '2 g q6–8h'))]),
    D('aztreonam-avibactam', ('Aztreonam–avibaktam', 'Aztreonam–avibactam'), 'kar', 'emblaveo atm avi',
      [CR('f_emb', [(('Yükleme → idame (3 saatlik infüzyon)', 'Load → maintenance (3-h infusion)'), [(51, None, '2.67 g ×1 → 2 g q6h'), (31, 51, '2.67 g ×1 → 1 g q6h'), (16, 31, '1.8 g ×1 → 0.9 g q8h'), (0, 16, '1.33 g ×1 → 0.9 g q12h')])], hd=[('', ('Yükleme 1.33 g, sonra 0.9 g q12h; HD günü diyaliz sonrası', 'Load 1.33 g, then 0.9 g q12h; after HD on dialysis days'))])],
      [GEN('vumc', ('', '2.67 g ×1 → 1 g q6h'))]),

    # ===================================================== gram pozitif
    D('vancomycin', ('Vankomisin (İV)', 'Vancomycin (IV)'), 'gly', 'vancomycin edicin vankomisin',
      [CR('nmr', [(('Olağan; kritik hastada 25 mg/kg yükleme düşünülür', 'Usual; consider 25 mg/kg load if critically ill'), [
          (50, None, ('15–20 mg/kg q12h; hedef AUC 400–600, düzeye göre ayar', '15–20 mg/kg q12h; target AUC 400–600, adjust by levels')),
          (15, 50, ('İdame dozu ve aralığı AUC 400–600 hedefiyle bireyselleştirilir; düzey izleyin', 'Individualise maintenance dose and interval to AUC 400–600; monitor levels')),
          (0, 15, ('Doz zamanı serum düzeyi ölçülerek belirlenir', 'Time doses by measured serum levels'))])],
          hd=[('', ('Diyaliz protokolüne ve serum düzeyine göre', 'By dialysis protocol and serum levels'))])],
      [GEN('nw', (('Yükleme 20–25 mg/kg', 'Load 20–25 mg/kg'), ('10–15 mg/kg q24h, düzeye göre', '10–15 mg/kg q24h, adjust by levels'))),
       HD((('CVVHD', 'CVVHD'), '20–25 mg/kg', ('Yükleme, sonra düzeye göre', 'Load, then by levels'), ('7.5–10 mg/kg q12h veya 15–20 mg/kg q24h', '7.5–10 mg/kg q12h or 15–20 mg/kg q24h'), ('7.5–10 mg/kg q12h veya 15–20 mg/kg q24h', '7.5–10 mg/kg q12h or 15–20 mg/kg q24h'), ('7.5–10 mg/kg q12h veya 15–20 mg/kg q24h', '7.5–10 mg/kg q12h or 15–20 mg/kg q24h')))],
      yuk=('20–25 mg/kg', '20–25 mg/kg'), not_=('Düzey izlemi zorunlu (AUC 400–600 mg·sa/L).', 'Level monitoring is mandatory (AUC 400–600 mg·h/L).')),
    D('teicoplanin', ('Teikoplanin', 'Teicoplanin'), 'gly', 'targocid teikoplanin',
      [CR('ema_tei', [(('Cilt, pnömoni, İYE (yükleme 6 mg/kg q12h ×3)', 'cSSTI, pneumonia, cUTI (load 6 mg/kg q12h ×3)'), [(81, None, '6 mg/kg q24h'), (30, 81, ('4. günden sonra: 6 mg/kg q48h (veya yarı doz q24h)', 'From day 4: 6 mg/kg q48h (or half dose q24h)')), (0, 30, ('4. günden sonra: 6 mg/kg q72h (veya 1/3 doz q24h)', 'From day 4: 6 mg/kg q72h (or one third q24h)'))]),
                      (('Kemik-eklem, endokardit (yükleme 12 mg/kg q12h ×3–5)', 'Bone/joint, endocarditis (load 12 mg/kg q12h ×3–5)'), [(81, None, '12 mg/kg q24h'), (30, 81, ('4. günden sonra: 12 mg/kg q48h', 'From day 4: 12 mg/kg q48h')), (0, 30, ('4. günden sonra: 12 mg/kg q72h', 'From day 4: 12 mg/kg q72h'))])], hd=[('', ('CrCl <30 gibi; diyalizle uzaklaşmaz', 'As CrCl <30; not removed by dialysis'))])],
      not_=('İlk 3 günde doz azaltılmaz; hedef çukur düzey endikasyona göre >15–30 mg/L. CRRT için okunmuş doz kaynağı yok.', 'No reduction before day 4; trough target >15–30 mg/L by indication. No CRRT dosing source was read.')),
    D('daptomycin', ('Daptomisin', 'Daptomycin'), 'gly', 'cubicin daptomisin',
      [V((('İYE, cilt-yumuşak doku', 'UTI, SSTI'), '6 mg/kg q24h', '6 mg/kg q24h', '6 mg/kg q48h', '6 mg/kg q48h'),
         (('Osteomiyelit', 'Osteomyelitis'), '8 mg/kg q24h', '8 mg/kg q24h', '8 mg/kg q48h', '8 mg/kg q48h'),
         (('Bakteriyemi, endokardit', 'Bacteraemia, endocarditis'), '10 mg/kg q24h', '10 mg/kg q24h', '10 mg/kg q48h', '10 mg/kg q48h'),
         (('VRE', 'VRE'), '10–12 mg/kg q24h', '10–12 mg/kg q24h', '10–12 mg/kg q48h', '10–12 mg/kg q48h'))],
      [AKIS((('Ağır stafilokok (düzeltilmiş ağırlık)', 'Severe staphylococcal (adjusted weight)'), ('HD sonrası 8 mg/kg haftada 3', '8 mg/kg 3×/week post-HD'), '6–8 mg/kg q24h', '8 mg/kg q24h', '8 mg/kg q24h', '8 mg/kg q24h'),
            (('Enterokok', 'Enterococcus'), ('HD sonrası 10 mg/kg haftada 3', '10 mg/kg 3×/week post-HD'), '8–10 mg/kg q24h', '10 mg/kg q24h', '10 mg/kg q24h', '10 mg/kg q24h')),
       HD(('', None, '6 mg/kg q48h', '6–8 mg/kg q24h', '6–8 mg/kg q24h', '6–8 mg/kg q24h')),
       GEN('vumc', (('İYE, cilt', 'UTI, SSTI'), '6 mg/kg q24h'), (('Osteomiyelit', 'Osteomyelitis'), '8 mg/kg q24h'), (('Bakteriyemi, endokardit', 'Bacteraemia, endocarditis'), '10 mg/kg q24h'), (('VRE', 'VRE'), '10–12 mg/kg q24h'))],
      not_=('CK izleyin. Akciğer enfeksiyonunda kullanılmaz.', 'Monitor CK. Not for pneumonia.')),
    D('linezolid', ('Linezolid', 'Linezolid'), 'gly', 'zyvoxid linezone',
      [CR('vumc', [('', [(0, None, '600 mg q12h')])])],
      [NOADJ, GEN('nw', (('MİK ≥2, kritik hasta veya SSS (yüksek akım)', 'MIC ≥2, critical illness or CNS (high flow)'), ('600 mg q8h düşünülebilir', 'consider 600 mg q8h')))]),
    D('tedizolid', ('Tedizolid', 'Tedizolid'), 'gly', 'sivextro', [CR('vumc', [('', [(0, None, '200 mg q24h')])])]),
    D('telavancin', ('Telavansin', 'Telavancin'), 'gly', 'vibativ',
      [CR('f_tlv', [('', [(51, None, '10 mg/kg q24h'), (30, 51, '7.5 mg/kg q24h'), (10, 30, '10 mg/kg q48h'), (0, 10, ('Veri yetersiz', 'Insufficient data'))])])]),
    D('dalbavancin', ('Dalbavansin', 'Dalbavancin'), 'gly', 'xydalba dalvance',
      [CR('nmr', [(('Tek doz (cilt) veya 1. ve 8. gün', 'Single dose (skin) or days 1 and 8'), [(30, None, '1.5 g'), (0, 30, ('Düzenli HD yoksa 1.125 g; düzenli HD’de 1.5 g', 'Without regular HD 1.125 g; on regular HD 1.5 g'))])], hd=[('', ('Düzenli HD’de ayar gerekmez: 1.5 g', 'No adjustment on regular HD: 1.5 g'))])],
      [GEN('vumc', ('', YOK))]),
    D('oritavancin', ('Oritavansin', 'Oritavancin'), 'gly', 'orbactiv tenkasi',
      [CR('f_ori', [('', [(30, None, ('1.2 g tek doz', '1.2 g single dose')), (0, 30, ('Ağır yetmezlikte çalışılmamış', 'Not studied in severe impairment'))])])]),

    # ===================================================== aminoglikozid, polimiksin
    D('amikacin', ('Amikasin', 'Amikacin'), 'ami', 'amikozit amikasin',
      [CR('nmr', [(('Uzatılmış aralık (düzeltilmiş ağırlık)', 'Extended interval (adjusted weight)'), [
          (91, None, ('15 mg/kg q24h (nozokomiyal pnömoni 20 mg/kg); aralık düzeye göre', '15 mg/kg q24h (nosocomial pneumonia 20 mg/kg); interval by levels')),
          (51, 91, ('12–15 mg/kg q24h (%20–25 azaltma düşünün); düzeye göre', '12–15 mg/kg q24h (consider 20–25% reduction); by levels')),
          (30, 51, ('7.5 mg/kg q24h veya 15 mg/kg q48h; düzeye göre', '7.5 mg/kg q24h or 15 mg/kg q48h; by levels')),
          (10, 30, ('5 mg/kg q24h veya 10 mg/kg q48h; düzeye göre', '5 mg/kg q24h or 10 mg/kg q48h; by levels')),
          (0, 10, ('7.5 mg/kg q48h; düzeye göre', '7.5 mg/kg q48h; by levels'))])],
          hd=[('', ('10 mg/kg tek doz, sonra her diyalizden sonra 5 mg/kg', '10 mg/kg once, then 5 mg/kg after each dialysis'))])],
      [HD(('', '15–25 mg/kg', ('Yükleme, sonra düzeye göre', 'Load, then by levels'), ('Yükleme, sonra düzeye göre', 'Load, then by levels'), ('Düzeye göre; >1 L/sa’te q24h tekrar gerekebilir', 'By levels; may need q24h redosing above 1 L/h'), ('Düzeye göre; >1 L/sa’te q24h tekrar gerekebilir', 'By levels; may need q24h redosing above 1 L/h'))),
       GEN('nw', ('', PK))], yuk=('15–25 mg/kg (CRRT)', '15–25 mg/kg (CRRT)'),
      not_=('Renal bant yerine serum düzeyiyle yönetin.', 'Manage by serum levels rather than renal bands.')),
    D('gentamicin', ('Gentamisin', 'Gentamicin'), 'ami', 'genta gentamisin',
      [CR('nmr', [(('Uzatılmış aralık (düzeltilmiş ağırlık)', 'Extended interval (adjusted weight)'), [
          (60, None, ('7 mg/kg q24h (İYE 5 mg/kg); aralık düzeye göre', '7 mg/kg q24h (UTI 5 mg/kg); interval by levels')),
          (0, 60, ('İlk doz 7 mg/kg (İYE 5 mg/kg); sonraki dozun zamanı serum düzeyine göre', 'First dose 7 mg/kg (UTI 5 mg/kg); time the next dose by serum level'))])],
          hd=[('', ('Serum düzeyine göre', 'By serum levels'))])],
      [HD((('Gram negatif', 'Gram-negative'), '5–7 mg/kg', ('Yükleme, sonra düzeye göre', 'Load, then by levels'), ('Yükleme, sonra düzeye göre', 'Load, then by levels'), ('Düzeye göre', 'By levels'), ('Düzeye göre', 'By levels')),
          (('Gram pozitif sinerji', 'Gram-positive synergy'), '1 mg/kg', ('Yükleme, sonra düzeye göre', 'Load, then by levels'), ('Yükleme, sonra düzeye göre', 'Load, then by levels'), ('Düzeye göre', 'By levels'), ('Düzeye göre', 'By levels'))),
       GEN('nw', ('', PK))]),
    D('tobramycin', ('Tobramisin', 'Tobramycin'), 'ami', 'nebcin',
      [CR('nmr', [(('Uzatılmış aralık (düzeltilmiş ağırlık)', 'Extended interval (adjusted weight)'), [
          (60, None, ('7 mg/kg q24h (İYE 5 mg/kg); aralık düzeye göre', '7 mg/kg q24h (UTI 5 mg/kg); interval by levels')),
          (0, 60, ('İlk doz 7 mg/kg (İYE 5 mg/kg); sonraki dozun zamanı serum düzeyine göre', 'First dose 7 mg/kg (UTI 5 mg/kg); time the next dose by serum level'))])],
          hd=[('', ('Serum düzeyine göre', 'By serum levels'))])],
      [HD(('', '5–7 mg/kg', ('Yükleme, sonra düzeye göre', 'Load, then by levels'), ('Yükleme, sonra düzeye göre', 'Load, then by levels'), ('Düzeye göre', 'By levels'), ('Düzeye göre', 'By levels'))), GEN('nw', ('', PK))]),
    D('plazomicin', ('Plazomisin', 'Plazomicin'), 'ami', 'zemdri',
      [CR('f_plz', [(('Başlangıç rejimi; sonrası TDM', 'Initial regimen; then TDM'), [(90, None, '15 mg/kg q24h'), (60, 90, '15 mg/kg q24h'), (30, 60, '10 mg/kg q24h'), (15, 30, '10 mg/kg q48h'), (0, 15, ('Öneri yok', 'No recommendation'))])])],
      not_=('Etikette CRRT ve HD için doz önerisi yoktur.', 'The label gives no dose for CRRT or HD.')),
    D('colistin', ('Kolistin (kolistimetat; CBA)', 'Colistin (colistimethate; CBA)'), 'ami', 'colimycin kolistimetat colomycin',
      [CR('nmr', [(('Yükleme 300 mg CBA; idame günlük doz q12h’ye bölünür', 'Load 300 mg CBA; daily maintenance split q12h'), [(90, None, '180 mg q12h'), (80, 90, '170 mg q12h'), (70, 80, '150 mg q12h'), (60, 70, ('275 mg/gün', '275 mg/day')), (50, 60, ('245 mg/gün', '245 mg/day')), (40, 50, ('220 mg/gün', '220 mg/day')), (30, 40, ('195 mg/gün', '195 mg/day')), (20, 30, ('175 mg/gün', '175 mg/day')), (10, 20, ('160 mg/gün', '160 mg/day')), (5, 10, ('145 mg/gün', '145 mg/day')), (0, 5, ('130 mg/gün', '130 mg/day'))])], hd=[('', ('130 mg/gün; 4 saatlik HD günü +50 mg (3 saat: +40 mg)', '130 mg/day; +50 mg on 4-h HD days (+40 mg for 3 h)'))])],
      [HD((('CVVHD', 'CVVHD'), '300 mg', ('300 mg ×1, sonra HD günü 180, diğer gün 130 mg', '300 mg ×1, then 180 mg HD days, 130 mg other days'), '100 mg q8h', '100 mg q8h', '100 mg q8h')),
       GEN('nmr', ('', '220 mg q12h')),
       GEN('nw', ('', ('Enfeksiyon uzmanına danışın; sistemik tedavide polimiksin B yeğlenir', 'Consult ID; prefer polymyxin B for systemic infection')))],
      yuk=('300 mg kolistin baz aktivitesi (CBA)', '300 mg colistin base activity (CBA)'),
      not_=('Dozlar mg kolistin baz aktivitesidir (CBA), milyon ünite değildir. Ampul etiketini kontrol edin.', 'Doses are mg colistin base activity (CBA), not million units. Check the vial label.')),
    D('polymyxin-b', ('Polimiksin B', 'Polymyxin B'), 'ami', 'polimiksin',
      [CR('nmr', [(('Yükleme 25.000 Ü/kg (20.000–30.000)', 'Load 25,000 U/kg (20,000–30,000)'), [(0, None, ('12.500 Ü/kg q12h; yaşamı tehdit eden: 15.000 Ü/kg q12h', '12,500 U/kg q12h; life-threatening: 15,000 U/kg q12h'))])])],
      [GEN('nw', ('', ADY))], not_=('İYE’de kullanılmaz. Ağırlık: obezde düzeltilmiş.', 'Not for UTI. Use adjusted weight in obesity.')),

    # ===================================================== florokinolon
    D('ciprofloxacin', ('Siprofloksasin', 'Ciprofloxacin'), 'flo', 'cipro siprosan ciproktan',
      [V((('İV, Pseudomonas dışı', 'IV, non-Pseudomonas'), '400 mg q12h', '400 mg q12h', '400 mg q24h', '400 mg q24h'),
         (('İV, Pseudomonas', 'IV, Pseudomonas'), '400 mg q8h', '400 mg q8h', '400 mg q12h', '400 mg q24h'),
         (('Oral, Pseudomonas dışı', 'Oral, non-Pseudomonas'), '500 mg q12h', '500 mg q12h', '500 mg q24h', '500 mg q24h'),
         (('Oral, Pseudomonas', 'Oral, Pseudomonas'), '750 mg q12h', '750 mg q12h', '750 mg q24h', '500 mg q24h'))],
      [AKIS((('Ağır, Pseudomonas', 'Severe, Pseudomonas'), '400 mg q24h', '400 mg q24h', '400 mg q12h', '400 mg q8h', '400 mg q8h'),
            (('Hafif, İYE, profilaksi', 'Less severe, UTI, prophylaxis'), '400 mg q24h', '400 mg q24h', '400 mg q12h', '400 mg q12h', '400 mg q12h')),
       GEN('vumc', (('İV, Pseudomonas', 'IV, Pseudomonas'), '400 mg q8h'), (('İV, diğer', 'IV, other'), '400 mg q12h'))]),
    D('levofloxacin', ('Levofloksasin', 'Levofloxacin'), 'flo', 'tavanic cravit levoday',
      [V((SIST, '750 mg q24h', '750 mg q48h', ('750 mg ×1, sonra 500 mg q48h', '750 mg ×1 then 500 mg q48h'), ('750 mg ×1, sonra 500 mg q48h', '750 mg ×1 then 500 mg q48h')),
         (('Profilaksi', 'Prophylaxis'), '500 mg q24h', ('500 mg ×1, sonra 250 mg q24h', '500 mg ×1 then 250 mg q24h'), ('500 mg ×1, sonra 250 mg q48h', '500 mg ×1 then 250 mg q48h'), ('500 mg ×1, sonra 250 mg q48h', '500 mg ×1 then 250 mg q48h')))],
      [AKIS((STD, ('750 mg ×1, sonra 500 mg q48h', '750 mg ×1 then 500 mg q48h'), ('750 mg ×1, sonra 250 mg q24h', '750 mg ×1 then 250 mg q24h'), ('750 mg ×1, sonra 500 mg q24h', '750 mg ×1 then 500 mg q24h'), '750 mg q24h', '750 mg q24h')),
       HD((SIS, '750 mg', '250 mg q48h', '250–500 mg q24h', '250–500 mg q24h', '250–500 mg q24h'), (('Sistemik, piyelonefrit', 'Systemic, pyelonephritis'), '750 mg', '500 mg q48h', '500–750 mg q24h', '500–750 mg q24h', '500–750 mg q24h')),
       GEN('vumc', (SIST, ('750 mg ×1, sonra 500 mg q24h', '750 mg ×1 then 500 mg q24h')))]),
    D('moxifloxacin', ('Moksifloksasin', 'Moxifloxacin'), 'flo', 'avelox moxai', [CR('vumc', [('', [(0, None, '400 mg q24h')])])]),
    D('delafloxacin', ('Delafloksasin', 'Delafloxacin'), 'flo', 'baxdela quofenix',
      [CR('f_del', [('İV', [(30, None, '300 mg q12h'), (15, 30, '200 mg q12h'), (0, 15, YOK)]), ('Oral', [(15, None, '450 mg q12h'), (0, 15, YOK)])], basis='egfr')]),

    # ===================================================== tetrasiklin, makrolid, linkozamid
    D('doxycycline', ('Doksisiklin', 'Doxycycline'), 'tet', 'tetradox monodoks', [CR('vumc', [('', [(0, None, '100 mg q12h')])])], [NOADJ]),
    D('minocycline', ('Minosiklin', 'Minocycline'), 'tet', 'minocin',
      [CR('vumc', [(SIST, [(0, None, '100 mg q12h')]), ('Acinetobacter, S. maltophilia', [(0, None, '200 mg q12h')])])], [NOADJW]),
    D('tigecycline', ('Tigesiklin', 'Tigecycline'), 'tet', 'tygacil',
      [CR('vumc', [(SIST, [(0, None, ('100 mg ×1, sonra 50 mg q12h', '100 mg ×1 then 50 mg q12h'))]), (('KDE, Acinetobacter, S. maltophilia', 'CRE, Acinetobacter, S. maltophilia'), [(0, None, ('200 mg ×1, sonra 100 mg q12h', '200 mg ×1 then 100 mg q12h'))])])], [NOADJ]),
    D('eravacycline', ('Eravasiklin', 'Eravacycline'), 'tet', 'xerava', [CR('f_era', [('', [(0, None, '1 mg/kg q12h')])])], [NOADJW]),
    D('omadacycline', ('Omadasiklin', 'Omadacycline'), 'tet', 'nuzyra',
      [CR('nmr', [('İV', [(0, None, ('1. gün 200 mg (veya 100 mg ×2), sonra 100 mg q24h', 'Day 1 200 mg (or 100 mg ×2), then 100 mg q24h'))])])], [NOADJW]),
    D('azithromycin', ('Azitromisin', 'Azithromycin'), 'tet', 'zitromax azro',
      [CR('nmr', [('', [(0, None, '250–500 mg q24h')])])], [NOADJ], not_=('CrCl <10’da EAA %35 artar; dikkat.', 'AUC rises 35% with CrCl <10; use caution.')),
    D('clarithromycin', ('Klaritromisin', 'Clarithromycin'), 'tet', 'klacid macrol',
      [V(('Oral', '500 mg q12h', '500 mg q12h', '500 mg q24h', '500 mg q24h'))], [GEN('vumc', ('', '500 mg q24h'))]),
    D('clindamycin', ('Klindamisin', 'Clindamycin'), 'tet', 'klindan cleocin',
      [CR('vumc', [('İV', [(0, None, '600–900 mg q8h')]), ('Oral', [(0, None, '300–450 mg q6–8h')])])], [NOADJ]),

    # ===================================================== diğer
    D('metronidazole', ('Metronidazol', 'Metronidazole'), 'dig', 'flagyl nidazol',
      [CR('vumc', [(SIST, [(0, None, '500 mg q12h')]), (('Fulminan C. difficile (İV)', 'Fulminant C. difficile (IV)'), [(0, None, '500 mg q8h')]), (('Beyin apsesi', 'Brain abscess'), [(0, None, '500 mg q6–8h')])])],
      [NOADJ, AKIS((STD, '500 mg q12h', '500 mg q12h', '500 mg q8h', '500 mg q8h', '500 mg q8h'))]),
    D('tmp-smx', ('Trimetoprim–sülfametoksazol', 'Trimethoprim–sulfamethoxazole'), 'dig', 'bactrim ko-trimoksazol kotrimoksazol',
      [CR('vumc', [(SIS, B4('1 DS q12h', '1 DS q12h', '1 SS q12h', '1 SS q24h')),
                   (('Cilt-yumuşak doku (TMP)', 'Skin/soft tissue (TMP)'), B4(('5–8 mg/kg/gün, q6–12h', '5–8 mg/kg/day, q6–12h'), ('5–8 mg/kg/gün, q6–12h', '5–8 mg/kg/day, q6–12h'), ('Doz %50 azaltılır', 'Reduce 50%'), ('Doz %75 azaltılır', 'Reduce 75%'))),
                   (('Sistemik (TMP)', 'Systemic (TMP)'), B4(('8–12 mg/kg/gün, q6–12h', '8–12 mg/kg/day, q6–12h'), ('8–12 mg/kg/gün, q6–12h', '8–12 mg/kg/day, q6–12h'), ('Doz %50 azaltılır', 'Reduce 50%'), ('Doz %75 azaltılır', 'Reduce 75%'))),
                   (('Menenjit, Nocardia, PJP (TMP)', 'Meningitis, Nocardia, PJP (TMP)'), B4(('12–15 mg/kg/gün, q6–12h', '12–15 mg/kg/day, q6–12h'), ('12–15 mg/kg/gün, q6–12h', '12–15 mg/kg/day, q6–12h'), ('Doz %50 azaltılır', 'Reduce 50%'), ('Doz %75 azaltılır', 'Reduce 75%')))])],
      [AKIS((('Ağır sistemik (TMP; düzeltilmiş ağırlık)', 'Severe systemic (TMP; adjusted weight)'), ('2.5 mg/kg q24h (en çok 320 mg)', '2.5 mg/kg q24h (max 320 mg)'), '5 mg/kg q24h', '7.5 mg/kg q24h', '5 mg/kg q12h', '5 mg/kg q12h'),
            (('PJP (TMP)', 'PJP (TMP)'), ('5 mg/kg q24h (en çok 320 mg)', '5 mg/kg q24h (max 320 mg)'), '7.5 mg/kg q24h', '5 mg/kg q12h', '5 mg/kg q12h', ('5 mg/kg q8h (en çok 320 mg/doz)', '5 mg/kg q8h (max 320 mg/dose)'))),
       HD((('Sistemik gram negatif (TMP)', 'Systemic GNR (TMP)'), None, ('Önerilmez', 'Not recommended'), ('10 mg/kg/gün, q12h', '10 mg/kg/day, q12h'), ('10 mg/kg/gün, q12h', '10 mg/kg/day, q12h'), ('10 mg/kg/gün, q12h', '10 mg/kg/day, q12h')),
          ('Stenotrophomonas', None, ('Önerilmez', 'Not recommended'), ('10–15 mg/kg/gün, q8–12h', '10–15 mg/kg/day, q8–12h'), ('10–15 mg/kg/gün, q8–12h', '10–15 mg/kg/day, q8–12h'), ('10–15 mg/kg/gün, q8–12h', '10–15 mg/kg/day, q8–12h')),
          ('PJP', None, ('5–7.5 mg/kg/gün', '5–7.5 mg/kg/day'), ('15 mg/kg/gün, q8h', '15 mg/kg/day, q8h'), ('15 mg/kg/gün, q8h', '15 mg/kg/day, q8h'), ('15 mg/kg/gün, q8h', '15 mg/kg/day, q8h'))),
       GEN('vumc', (SIS, '1 DS q12h'), (('Sistemik (TMP)', 'Systemic (TMP)'), ('8–12 mg/kg/gün, q6–12h', '8–12 mg/kg/day, q6–12h')))],
      not_=('Dozlar trimetoprim (TMP) bileşenidir. Hiperkalemiyi izleyin.', 'Doses are the trimethoprim component. Monitor potassium.')),
    D('sulbactam-durlobactam', ('Sulbaktam–durlobaktam', 'Sulbactam–durlobactam'), 'dig', 'xacduro',
      [CR('f_xac', [(('1 g + 1 g', '1 g + 1 g'), [(130, None, 'q4h'), (45, 130, 'q6h'), (30, 45, 'q8h'), (15, 30, 'q12h'), (0, 15, ('İlk 3 doz q12h, sonra q24h', 'First 3 doses q12h, then q24h'))])], hd=[('', ('1 g/1 g: ilk 3 doz q12h, sonra q24h; HD sonrası', '1 g/1 g: q12h for the first 3 doses, then q24h; after HD'))])],
      [AKIS((('Toplam doz (2 g)', 'Combined dose (2 g)'), ('2 g q12h ×3, sonra 2 g q24h', '2 g q12h ×3, then 2 g q24h'), '2 g q12h', '2 g q8h', '2 g q6–8h', '2 g q6h')),
       GEN('vumc', ('', ('1 g + 1 g q6–8h (sınırlı veri)', '1 g + 1 g q6–8h (limited data)')))]),
    D('fosfomycin', ('Fosfomisin (oral)', 'Fosfomycin (oral)'), 'dig', 'monurol',
      [CR('nmr', [(('Komplike olmayan sistit', 'Uncomplicated cystitis'), [(0, None, ('3 g tek doz', '3 g single dose'))]), (('Komplike sistit (3 doz)', 'Complicated cystitis (3 doses)'), [(50, None, '3 g q48h'), (0, 50, '3 g q72h')])])], [NOADJW]),
    D('nitrofurantoin', ('Nitrofurantoin', 'Nitrofurantoin'), 'dig', 'piyeloseptyl',
      [CR('vumc', [(('Uzun etkili, sistit', 'Long-acting, cystitis'), [(30, None, '100 mg q12h'), (0, 30, YOK)])], hd=[('', YOK)])]),

    # ===================================================== tüberküloz
    D('isoniazid', ('İzoniazid', 'Isoniazid'), 'tb', 'isovit inh', [CR('nmr', [('', [(0, None, '5 mg/kg q24h (≈300 mg)')])], hd=[('', ('Günlük doz; diyaliz günü HD sonrası', 'Daily dose; after HD on dialysis days'))])]),
    D('rifampin', ('Rifampisin', 'Rifampicin'), 'tb', 'rif rifadin rifocin rifampin',
      [CR('nmr', [(('Mikobakteri', 'Mycobacterial'), [(0, None, '10 mg/kg (600 mg) q24h')]), (('Protez kapak endokarditi', 'Prosthetic valve endocarditis'), [(0, None, '300 mg q8h')])])], [NOADJ]),
    D('ethambutol', ('Etambutol', 'Ethambutol'), 'tb', 'myambutol',
      [CR('nmr', [('', [(30, None, '15–20 mg/kg q24h'), (0, 30, ('15–25 mg/kg haftada 3', '15–25 mg/kg 3×/week'))])], hd=[('', ('15–25 mg/kg haftada 3; yalnız HD sonrası', '15–25 mg/kg 3×/week; only after HD'))])],
      [GEN('nw', (('Uzmana danışın', 'Consider ID consult'), '15–20 mg/kg q24h'))]),
    D('pyrazinamide', ('Pirazinamid', 'Pyrazinamide'), 'tb', 'pza',
      [CR('nmr', [('', [(30, None, '20–25 mg/kg q24h'), (0, 30, ('25–35 mg/kg haftada 3', '25–35 mg/kg 3×/week'))])], hd=[('', ('25–35 mg/kg haftada 3', '25–35 mg/kg 3×/week'))])]),
]
