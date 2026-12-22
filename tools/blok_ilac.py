"""Sinir bloğu ilaç hazırlama (/sinir-blogu-ilac-hazirlama/, /en/...). tools/build.py çağırır.

Kural: her hacim, derişim ve adjuvan dozu okunmuş bir kaynağa dayanır (REF). Blok ekranındaki sayı ile
enjektör hesabı AYNI B(...) satırından üretilir; hesap assets/js/blok-ilac.js içindedir (test: node tools/test-blok-ilac.js).
Vücut ve enjektör çizimleri bu site için çizilmiştir; dışarıdan alınmış görsel yoktur.
"""
import html, json, re

E = html.escape
TARIH = ('22 Aralık 2026', '22 December 2026')
NY = 'https://www.nysora.com/'
N2 = 'https://nysora.com/'


def ny(baslik, yol):
    return (f'New York School of Regional Anesthesia (NYSORA). {baslik}.', yol, None)


# anahtar -> (künye, DOI ya da adres, PMID)
REF = {
    'n_isb': ny('Ultrasound-Guided Interscalene Brachial Plexus Nerve Block', NY + 'techniques/upper-extremity/ultrasound-guided-interscalene-brachial-plexus-block/'),
    'n_scb': ny('Supraclavicular Brachial Plexus Block', N2 + 'regional-anesthesia/techniques/supraclavicular-brachial-plexus-block/'),
    'n_icb': ny('Ultrasound-Guided Infraclavicular Brachial Plexus Nerve Block', N2 + 'regional-anesthesia-for-specific-surgical-procedures/upper-extremity-regional-anesthesia-for-specific-surgical-procedures/ultrasound-guided-infraclavicular-brachial-plexus-block'),
    'n_axi': ny('Ultrasound-Guided Axillary Brachial Plexus Block', N2 + 'regional-anesthesia/techniques/upper-extremity/axillary/ultrasound-guided-axillary-brachial-plexus-block/'),
    'n_ust': ny('Ultrasound-Guided Upper Extremity Blocks', N2 + 'pain-management/ultrasound-guided-upper-extremity-blocks/'),
    'n_ssn': ny('Suprascapular Nerve Block', N2 + 'education-news/ultrasound-pain-block-tip-of-the-week-suprascapular-nerve-block/'),
    'n_bilek': ny('Wrist Block', NY + 'techniques/upper-extremity/wrist/wrist-block/'),
    'n_parmak': ny('Digital Block', NY + 'techniques/digital-block/'),
    'n_serv': ny('Ultrasound-Guided Cervical Plexus Block', N2 + 'regional-anesthesia/techniques/head-and-neck-blocks/cervical/ultrasound-guided-cervical-plexus-block/'),
    'n_yuz': ny('Nerve Blocks of the Face', NY + 'techniques/nerve-blocks-face/'),
    'n_esp': ny('Erector Spinae Plane Nerve Block', N2 + 'erector-spinae-plane-block/'),
    'n_pvb': ny('Thoracic and Lumbar Paravertebral Block', N2 + 'techniques/neuraxial-and-perineuraxial-techniques/thoracic-lumbar-paravertebral-block'),
    'n_icnb': ny('Intercostal Nerve Block', N2 + 'regional-anesthesia/techniques/intercostal-nerve-block/'),
    'n_pecs': ny('Pectoralis and Serratus Plane Nerve Blocks', N2 + 'regional-anesthesia/topics/regional-anesthesia-for-specific-surgical-procedures/thorax/pectoralis-serratus-plane-blocks/'),
    'n_govde': ny('Truncal and Cutaneous Nerve Blocks', N2 + 'regional-anesthesia/techniques/truncal-and-cutaneous-blocks/truncal-and-cutaneous-blocks/'),
    'n_tap': ny('Ultrasound-Guided Transversus Abdominis Plane and Quadratus Lumborum Nerve Blocks', NY + 'topics/abdomen/ultrasound-guided-transversus-abdominis-plane-quadratus-lumborum-blocks/'),
    'n_rsb': ny('Rectus Sheath Block in 4 Steps', N2 + 'general/rectus-sheath-block-in-4-steps/'),
    'n_ql': ny('Quadratus Lumborum (QL) 2 Block', N2 + 'education-news/nerve-block-tip-of-the-week-quadratus-lumborum-ql-2-block/'),
    'n_pel': ny('Ultrasound-Guided Blocks for Pelvic Pain', N2 + 'pain-management/ultrasound-guided-blocks-for-pelvic-pain/'),
    'n_lpb': ny('Lumbar Plexus Block', N2 + 'topics/regional-anesthesia-for-specific-surgical-procedures/lower-extremity-regional-anesthesia-for-specific-surgical-procedures/lumbar-plexus-block'),
    'n_fem': ny('Ultrasound-Guided Femoral Nerve Block', NY + 'regional-anesthesia/techniques/lower-extremity/ultrasound-guided-femoral-nerve-block/'),
    'n_fib': ny('Ultrasound-Guided Fascia Iliaca Nerve Block', N2 + 'regional-anesthesia/topics/regional-anesthesia-for-specific-surgical-procedures/lower-extremity-regional-anesthesia-for-specific-surgical-procedures/ultrasound-guided-fascia-iliaca-block/'),
    'n_acb': ny('Nerve Block Tip of the Week: Adductor Canal Block', N2 + 'education-news/ultrasound-pain-block-tip-of-the-week-intercostal-nerve-block/'),
    'n_obt': ny('Ultrasound-Guided Obturator Nerve Block', N2 + 'regional-anesthesia/techniques/lower-extremity/obturator/ultrasound-guided-obturator-nerve-block/'),
    'n_sci': ny('Ultrasound-Guided Sciatic Nerve Block', NY + 'topics/regional-anesthesia-for-specific-surgical-procedures/lower-extremity-regional-anesthesia-for-specific-surgical-procedures/foot-and-anckle/ultrasound-guided-sciatic-nerve-block-2/'),
    'n_pop': ny('Ultrasound-Guided Popliteal Sciatic Nerve Block', NY + 'topics/regional-anesthesia-for-specific-surgical-procedures/lower-extremity-regional-anesthesia-for-specific-surgical-procedures/foot-and-anckle/ultrasound-guided-popliteal-sciatic-block/'),
    'n_pop2': ny('Popliteal Sciatic Nerve Block: Landmarks and Nerve Stimulator Technique (Table 1)', N2 + 'techniques/lower-extremity/block-sciatic-nerve-popliteal-fossa'),
    'n_ipack': ny('The iPACK block in postoperative pain management for ACL Reconstruction', N2 + 'education-news/tips-for-the-ipack-block/'),
    'n_gen': ny('Genicular Nerve Blocks', NY + 'techniques/lower-extremity/nysora-com-genicular-nerve-blocks/'),
    'n_ayak': ny('Ultrasound-Guided Ankle Nerve Block', N2 + 'topics/regional-anesthesia-for-specific-surgical-procedures/lower-extremity-regional-anesthesia-for-specific-surgical-procedures/foot-and-anckle/ultrasound-guided-ankle-block'),
    'n_kut': ny('Cutaneous Nerve Blocks of the Lower Extremity', NY + 'techniques/lower-extremity/saphenous/cutaneous-nerve-blocks-lower-extremity/'),
    'n_adj': ny('Analgesic Adjuvants in the Peripheral Nervous System', NY + 'foundations-of-regional-anesthesia/pharmacology/analgesic-adjuvants-peripheral-nervous-system/'),
    'kim21': ('Kim H, Han JU, Lee W, et al. Effects of local anesthetic volume (standard versus low) on incidence of hemidiaphragmatic paralysis and analgesic quality for ultrasound-guided superior trunk block. Anesth Analg. 2021;133(5):1303-1310.', '10.1213/ANE.0000000000005654', '34185723'),
    'wang26': ('Wang K, Zhang S, Lv Z, et al. Minimum effective volume of 0.25% ropivacaine for ultrasound-guided superior trunk block. Drug Des Devel Ther. 2026;20:597074.', '10.2147/DDDT.S597074', '42094212'),
    'xuan23': ('Xuan Q, Pan R, Wang A, et al. The 90% minimum effective volume of 0.5% ropivacaine for ultrasound-guided supraclavicular brachial plexus block. Anaesthesiologie. 2023;72(Suppl 1):39-43.', '10.1007/s00101-023-01344-7', '37853113'),
    'tran11': ('Tran DQ, Dugani S, Correa JA, et al. Minimum effective volume of lidocaine for ultrasound-guided supraclavicular block. Reg Anesth Pain Med. 2011;36(5):466-469.', '10.1097/AAP.0b013e3182289f59', '21857275'),
    'wong20': ('Wong MH, Karmakar MK, Mok LYH, et al. Minimum effective volume of 0.5% ropivacaine for ultrasound-guided costoclavicular brachial plexus block. Eur J Anaesthesiol. 2020;37(9):780-786.', '10.1097/EJA.0000000000001287', '32740321'),
    'kew21': ('Kewlani A, Bhatia N, Makkar JK, et al. Median effective volume of 0.5% ropivacaine for ultrasound-guided costoclavicular block. Anesthesiology. 2021;134(4):617-625.', '10.1097/ALN.0000000000003731', '33636000'),
    'harper': ('Harper GK, Stafford MA, Hill DA. Minimum volume of local anaesthetic required to surround each of the constituent nerves of the axillary brachial plexus, using ultrasound guidance. Br J Anaesth. 2010;104(5):633-636.', '10.1093/bja/aeq050', '20233750'),
    'ferre': ('Ferré F, Pommier M, Laumonerie P, et al. Hemidiaphragmatic paralysis following ultrasound-guided anterior vs. posterior suprascapular nerve block. Anaesthesia. 2020;75(4):499-508.', '10.1111/anae.14978', '31984478'),
    'auyong': ('Auyong DB, Hanson NA, Joseph RS, et al. Comparison of anterior suprascapular, supraclavicular, and interscalene nerve block approaches for major outpatient arthroscopic shoulder surgery. Anesthesiology. 2018;129(1):47-57.', '10.1097/ALN.0000000000002208', '29634491'),
    'coch15': ('Prabhakar H, Rath S, Kalaivani M, et al. Adrenaline with lidocaine for digital nerve blocks. Cochrane Database Syst Rev. 2015;(3):CD010645.', '10.1002/14651858.CD010645.pub2', '25790261'),
    'yang20': ('Yang Y, Ou M, Zhou H, et al. Effect of scalp nerve block with ropivacaine on postoperative pain in patients undergoing craniotomy. Sci Rep. 2020;10(1):2529.', '10.1038/s41598-020-59370-z', '32054899'),
    'awake': ('Faiz MM, Reddy A, Luthra A, et al. Comparison of the efficacy of dexmedetomidine versus ketamine as an adjunct to ropivacaine for scalp nerve block during awake craniotomy surgery: a randomised controlled trial. BMC Anesthesiol. 2026;26(1).', '10.1186/s12871-026-04006-4', '42316029'),
    'bailey': ('Bailey JG, Barry G, Volk T. Local anesthetic dosing for fascial plane blocks to avoid systemic toxicity: a narrative review. Can J Anaesth. 2025;72(9):1423-1447.', '10.1007/s12630-025-03034-x', '40954415'),
    'epoch': ('Alli A, Mazer CD, Dennis F, et al. Superficial parasternal intercostal plane block with ropivacaine versus placebo for opioid exposure after cardiac surgery (EPOCH CardioLink-10). Lancet Reg Health Am. 2026;60:101508.', '10.1016/j.lana.2026.101508', '42256617'),
    'cao22': ('Cao R, Li X, Yang J, et al. The minimum effective concentration (MEC90) of ropivacaine for ultrasound-guided quadratus lumborum block for analgesia after cesarean delivery. BMC Anesthesiol. 2022;22(1):410.', '10.1186/s12871-022-01954-5', '36581811'),
    'he21': ('He J, Zhang L, Li DL, et al. Ultrasound-guided pudendal nerve block combined with propofol deep sedation versus spinal anesthesia for hemorrhoidectomy. Pain Res Manag. 2021;2021:6644262.', '10.1155/2021/6644262', '33727997'),
    'alref': ('Alrefaey AK, Amin SE, Al Amri FS. Ultrasound-guided trans-perineal pudendal nerve block for post-hemorrhoidectomy voiding complications. BMC Anesthesiol. 2025;25(1):535.', '10.1186/s12871-025-03458-4', '41174487'),
    'sauter': ('Sauter AR, Ullensvang K, Niemi G, et al. The Shamrock lumbar plexus block: a dose-finding study. Eur J Anaesthesiol. 2015;32(11):764-770.', '10.1097/EJA.0000000000000265', '26426575'),
    'yamada': ('Yamada K, Inomata S, Saito S. Minimum effective volume of ropivacaine for ultrasound-guided supra-inguinal fascia iliaca compartment block. Sci Rep. 2020;10(1):21859.', '10.1038/s41598-020-79059-7', '33318589'),
    'bhatia': ('Bhatia N. Fascia iliaca compartment block: a narrative review. Indian J Anaesth. 2026;70(1):200-204.', '10.4103/ija.ija_1068_25', '41696367'),
    'wangq': ('Wang QS, Qin SM, Zhao Y, et al. High- versus conventional-volume pericapsular nerve group (PENG) block for total hip arthroplasty: a randomized, controlled trial. PLoS One. 2026;21(4):e0343615.', '10.1371/journal.pone.0343615', '41996316'),
    'kimjy': ('Kim JY, Kim J, Kim DH, et al. Anatomical and radiological assessments of injectate spread stratified by the volume of the pericapsular nerve group block. Anesth Analg. 2023;136(3):597-604.', '10.1213/ANE.0000000000006364', '36727847'),
    'jaeger': ('Jæger P, Jenstrup MT, Lund J, et al. Optimal volume of local anaesthetic for adductor canal block: using the continual reassessment method to estimate ED95. Br J Anaesth. 2015;115(6):920-926.', '10.1093/bja/aev362', '26582853'),
    'jeong': ('Jeong JS, Shim JC, Jeong MA, et al. Minimum effective anaesthetic volume of 0.5% ropivacaine for ultrasound-guided popliteal sciatic nerve block. Anaesth Intensive Care. 2015;43(1):92-97.', '10.1177/0310057X1504300114', '25579295'),
    # Adjuvan ve karışım
    'zuff': ('Zufferey PJ, Chaux R, Lachaud PA, et al. Dose-response relationships of intravenous and perineural dexamethasone as adjuvants to peripheral nerve blocks. Br J Anaesth. 2024;132(5):1122-1132.', '10.1016/j.bja.2023.12.021', '38281844'),
    'kirk': ('Kirkham KR, Jacot-Guillarmod A, Albrecht E. Optimal dose of perineural dexamethasone to prolong analgesia after brachial plexus blockade. Anesth Analg. 2018;126(1):270-279.', '10.1213/ANE.0000000000002488', '28922230'),
    'coch17': ('Pehora C, Pearson AM, Kaushal A, et al. Dexamethasone as an adjuvant to peripheral nerve block. Cochrane Database Syst Rev. 2017;11(11):CD011770.', '10.1002/14651858.CD011770.pub2', '29121400'),
    'cai': ('Cai H, Fan X, Feng P, et al. Optimal dose of perineural dexmedetomidine to prolong analgesia after brachial plexus blockade: a systematic review and meta-analysis of 57 randomized clinical trials. BMC Anesthesiol. 2021;21(1):233.', '10.1186/s12871-021-01452-0', '34583650'),
    'voro': ('Vorobeichik L, Brull R, Abdallah FW. Evidence basis for using perineural dexmedetomidine to enhance the quality of brachial plexus nerve blocks. Br J Anaesth. 2017;118(2):167-181.', '10.1093/bja/aew411', '28100520'),
    'maag': ('Maagaard M, Andersen JH, Jaeger P, Mathiesen O. Effects of combined dexamethasone and dexmedetomidine as adjuncts to peripheral nerve blocks. Reg Anesth Pain Med. 2025;50(4):311-320.', '10.1136/rapm-2023-105098', '38253609'),
    'popp': ('Pöpping DM, Elia N, Marret E, et al. Clonidine as an adjuvant to local anesthetics for peripheral nerve and plexus blocks: a meta-analysis of randomized trials. Anesthesiology. 2009;111(2):406-415.', '10.1097/ALN.0b013e3181aae897', '19602964'),
    'schn': ('Schnabel A, Reichl SU, Zahn PK, et al. Efficacy and safety of buprenorphine in peripheral nerve blocks. Eur J Anaesthesiol. 2017;34(9):576-586.', '10.1097/EJA.0000000000000628', '28763315'),
    'zeng': ('Zeng J, Chen Q, Yu C, et al. The use of magnesium sulfate and peripheral nerve blocks: an updated meta-analysis and systematic review. Clin J Pain. 2021;37(8):629-637.', '10.1097/AJP.0000000000000944', '34128482'),
    'kirks': ('Kirksey MA, Haskins SC, Cheng J, et al. Local anesthetic peripheral nerve block adjuvants for prolongation of analgesia: a systematic qualitative review. PLoS One. 2015;10(9):e0137312.', '10.1371/journal.pone.0137312', '26355598'),
    'schu': ('Schubert AK, Seneviratne V, Stolz J, et al. The effect of adjuvants added to local anaesthetics for single-injection upper extremity peripheral regional anaesthesia: network meta-analysis. Eur J Anaesthesiol. 2023;40(9):672-690.', '10.1097/EJA.0000000000001860', '37337656'),
    'will': ('Williams BA, Hough KA, Tsui BY, et al. Neurotoxicity of adjuvants used in perineural anesthesia and analgesia in comparison with ropivacaine. Reg Anesth Pain Med. 2011;36(3):225-230.', '10.1097/AAP.0b013e3182176f70', '21519308'),
    'gast': ('Gasteiger L, Lirk P, Marhofer P, et al. Is it time to reassess local anesthetic and adjuvant mixtures? A narrative review. Anesthesiology. 2026;144(1):177-190.', '10.1097/ALN.0000000000005683', '41363872'),
    'hoer22': ('Hoerner E, Stundner O, Putz G, et al. Crystallization of ropivacaine and bupivacaine when mixed with different adjuvants: a semiquantitative light microscopy analysis. Reg Anesth Pain Med. 2022.', '10.1136/rapm-2022-103610', '35738668'),
    'hoer25': ('Hoerner E, Stundner O, Seisl A, et al. Crystallization of mixtures of local anesthetics with and without select adjuvants. Reg Anesth Pain Med. 2025;50(1):59-64.', '10.1136/rapm-2023-105229', '38443138'),
    # Ürün bilgileri
    'l_bupi': ('Marcaine %0,5 (bupivakain). KÜB, TİTCK.', 'https://titck.gov.tr/storage/kubKtAttachments/19a99ec410202.pdf', None),
    'l_levo': ('Chirocaine 5 mg/ml (levobupivacaine). SmPC (İsveç / Sweden).', 'https://docetp.mpa.se/LMF/Chirocaine%205%20mg%20sol%20f%20injection%20or%20conc%20f%20sol%20f%20inf%20ENG%20SmPC_09001bee807a25d4.pdf', None),
    'l_ropi': ('Naropin (ropivacaine). FDA etiketi / label, DailyMed.', 'https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=23d2d448-a744-4877-9f2d-7e57c198da89', None),
    'l_lido': ('Xylocaine (lidocaine ± epinephrine). FDA etiketi / label, 2024.', 'https://www.accessdata.fda.gov/drugsatfda_docs/label/2024/006488s100lbl.pdf', None),
    'l_prilo': ('Citanest %2 (prilokain). KÜB.', 'https://www.eczacibasiilac.com.tr/EIP/media/EIP_Media/PDF/Citanest_-2_enjeksiyonluk_cozelti_KUB.pdf', None),
}

# Lokal anestezikler: st = piyasadaki derişimler (mg/mL), kg = mg/kg sınırı, mx = mutlak sınır (mg); kge/mxe = adrenalinli
LA = {
    'bupi': dict(ad=('Bupivakain', 'Bupivacaine'), st=[5], kg=2, mx=150),
    'levo': dict(ad=('Levobupivakain', 'Levobupivacaine'), st=[5, 7.5, 2.5], kg=2, mx=150),
    'ropi': dict(ad=('Ropivakain', 'Ropivacaine'), st=[7.5, 10, 5, 2], kg=2.9, mx=225),
    'lido': dict(ad=('Lidokain', 'Lidocaine'), st=[20, 10], kg=4.5, mx=300, kge=7, mxe=500),
    'prilo': dict(ad=('Prilokain', 'Prilocaine'), st=[20], kg=None, mx=400),
}
# Seçilebilen derişimler (%), sınıfa göre
DER = {
    'sinir': dict(bupi=[.25, .375, .5], levo=[.25, .375, .5], ropi=[.2, .25, .375, .5, .75], lido=[1, 1.5, 2], prilo=[1, 2]),
    'fasya': dict(bupi=[.125, .25], levo=[.125, .25], ropi=[.2, .25, .375, .5]),
    'kucuk': dict(lido=[1, 2], bupi=[.25, .5], ropi=[.5]),
}
GUC = dict(tam=dict(bupi=.5, levo=.5, ropi=.5, lido=1.5, prilo=2), az=dict(bupi=.25, levo=.25, ropi=.25, lido=1, prilo=1))

# Adjuvanlar: d = toplam doz (hasta başına), u = birim, a = ampul derişimi (aynı birim/mL); pml = mL başına doz
ADJ = [
    dict(k='dexa', ana=1, ad=('Deksametazon', 'Dexamethasone'), d=4, u='mg', a=4, amp=('8 mg/2 mL ampul', '8 mg/2 mL ampoule'),
         doz=('4 mg', '4 mg'), ne=('Analjeziyi yaklaşık 6–8 saat uzatır; 4 mg üzeri ek yarar sağlamaz.', 'Prolongs analgesia by about 6–8 h; more than 4 mg adds no benefit.'),
         dik=('Perinöral kullanım endikasyon dışıdır. Perinöral yerine 8 mg IV verilirse benzer süre elde edilir.', 'Perineural use is off-label. Giving 8 mg IV instead yields a similar duration.'), r=['kirk', 'zuff', 'coch17']),
    dict(k='dexmed', ana=1, ad=('Deksmedetomidin', 'Dexmedetomidine'), d=50, u='µg', a=100, amp=('200 µg/2 mL flakon', '200 µg/2 mL vial'),
         doz=('30–50 µg', '30–50 µg'), ne=('Uzun etkili ajanlarla analjeziyi yaklaşık 5 saat uzatır.', 'Prolongs analgesia by about 5 h with long-acting agents.'),
         dik=('Bradikardi, hipotansiyon ve sedasyon için izleyin. Perinöral kullanım endikasyon dışıdır.', 'Monitor for bradycardia, hypotension and sedation. Perineural use is off-label.'), r=['cai', 'voro']),
    dict(k='adr', ana=1, ad=('Adrenalin', 'Epinephrine'), pml=5, d=0, u='µg', a=1000, amp=('1 mg/mL ampul', '1 mg/mL ampoule'),
         doz=('5 µg/mL (1:200.000)', '5 µg/mL (1:200,000)'), ne=('Asıl yararı damar içi enjeksiyonu fark ettirmesidir; süreyi en çok 1 saat kadar uzatır.', 'Mainly a marker of intravascular injection; prolongs the block by no more than about 1 h.'),
         dik=('Diyabetik nöropatide ve uç arter bölgelerinde kullanmayın.', 'Avoid in diabetic neuropathy and in end-artery territories.'), r=['kirks', 'n_pvb']),
    dict(k='mg', ana=0, ad=('Magnezyum sülfat', 'Magnesium sulfate'), d=150, u='mg', a=150, amp=('%15 ampul (150 mg/mL)', '15% ampoule (150 mg/mL)'),
         doz=('100–200 mg', '100–200 mg'), ne=('Duyusal bloğu yaklaşık 2 saat uzatır.', 'Prolongs sensory block by about 2 h.'),
         dik=('Etkisi sınırlı ve değişkendir; rutin kullanım için kanıt zayıftır.', 'Effect is modest and variable; evidence for routine use is weak.'), r=['zeng', 'kirks']),
    dict(k='klon', ana=0, ad=('Klonidin', 'Clonidine'), d=100, kgd=1.5, u='µg', a=150, amp=('150 µg/mL ampul', '150 µg/mL ampoule'),
         doz=('100–150 µg (en çok 1,5 µg/kg)', '100–150 µg (up to 1.5 µg/kg)'), ne=('Analjeziyi yaklaşık 2 saat uzatır.', 'Prolongs analgesia by about 2 h.'),
         dik=('Hipotansiyon, bayılma, bradikardi ve sedasyon riskini artırır.', 'Increases the risk of hypotension, fainting, bradycardia and sedation.'), r=['popp', 'n_adj']),
    dict(k='bupre', ana=0, ad=('Buprenorfin', 'Buprenorphine'), d=.3, u='mg', a=.3, amp=('0,3 mg/mL ampul', '0.3 mg/mL ampoule'),
         doz=('0,3 mg', '0.3 mg'), ne=('Analjeziyi yaklaşık 8 saat uzatır.', 'Prolongs analgesia by about 8 h.'),
         dik=('Bulantı ve kusma riski yaklaşık 5 kat artar.', 'About a fivefold increase in nausea and vomiting.'), r=['schn', 'n_adj']),
    dict(k='tram', ana=0, ad=('Tramadol', 'Tramadol'), d=100, u='mg', a=50, amp=('100 mg/2 mL ampul', '100 mg/2 mL ampoule'),
         doz=('100–200 mg', '100–200 mg'), ne=('Süreyi uzatabilir; çalışma sonuçları çelişkilidir.', 'May prolong the block; trial results conflict.'),
         dik=('Perinöral kullanım endikasyon dışıdır.', 'Perineural use is off-label.'), r=['kirks', 'n_adj', 'schu']),
]
HEPSI = 'dexa dexmed adr mg klon bupre tram'
ADRSIZ = 'dexa dexmed mg klon bupre tram'
TARAF = ('taraf', 'side')


def B(id, ad, yer, v, vd, der, sinif, guc, refs, nerede, noti=None, adj=HEPSI, birim=TARAF, n=2, nd=1, hac=None, c=None, adjn=None):
    """v = (en az, en çok) mL; vd = başlangıç mL; birim başına. n = seçilebilen en çok birim, nd = başlangıç birimi.
    nerede = (x, y, görünüm) vücut çiziminde nokta; c = derişim değişiklikleri."""
    return dict(id=id, ad=ad, yer=yer, v=v, vd=vd, der=der, sinif=sinif, guc=guc, refs=refs, nerede=nerede, noti=noti, adj=adj.split(), birim=birim, n=n, nd=nd, hac=hac, c=c or {}, adjn=adjn)


ON, ARKA = 0, 1
P_CER = ('Cerrahi anestezi %0,5 · analjezi %0,25–0,375', 'Surgery 0.5% · analgesia 0.25–0.375%')
P_FAS = ('Ropivakain %0,25–0,5 · bupivakain %0,25', 'Ropivacaine 0.25–0.5% · bupivacaine 0.25%')
P_UZUN = ('Ropivakain %0,2–0,5 · bupivakain %0,25–0,5', 'Ropivacaine 0.2–0.5% · bupivacaine 0.25–0.5%')
R5 = ('Ropivakain %0,5', 'Ropivacaine 0.5%')
KUCUK_ADJ = ('Bu küçük hacimli blokta adjuvan için yeterli kanıt bulunamadı; düz lokal anestezik hazırlayın.', 'No adequate evidence for adjuvants in this low-volume block; prepare plain local anaesthetic.')
ADR_YOK = ('Bu bölgede adrenalin eklenmez.', 'Do not add epinephrine in this area.')
BOLGE = [
    ('ust', ('Omuz ve kol', 'Shoulder and arm'), [
        B('interskalen', ('İnterskalen', 'Interscalene'), ('Omuz, proksimal kol', 'Shoulder, proximal arm'), (7, 15), 10, R5, 'sinir', 'tam', ['n_isb', 'auyong'], (38, 44, ON),
          ('Hacim azaldıkça frenik sinir tutulumu azalır; solunum rezervi düşük hastada 5 mL yeterli olabilir.{n_isb,n_ust}', 'Phrenic block falls with volume; 5 mL may suffice when respiratory reserve is low.{n_isb,n_ust}'), n=1),
        B('superior-trunkus', ('Superior trunkus', 'Superior trunk'), ('Omuz, diyafram koruyucu', 'Shoulder, diaphragm-sparing'), (5, 15), 10, ('Ropivakain %0,25–0,5', 'Ropivacaine 0.25–0.5%'), 'sinir', 'tam', ['kim21', 'wang26'], (36, 47, ON),
          ('Diyafram felci 15 mL ile %66, 5 mL ile %14; ağrı skorları benzerdir.{kim21}', 'Hemidiaphragmatic paralysis 66% with 15 mL vs 14% with 5 mL, with similar pain scores.{kim21}'), n=1),
        B('supraklavikuler', ('Supraklaviküler', 'Supraclavicular'), ('Kol, dirsek, el', 'Arm, elbow, hand'), (20, 30), 25, R5, 'sinir', 'tam', ['xuan23', 'tran11', 'n_scb'], (33, 50, ON),
          ('Adrenalinli lidokain %1,5 ile hastaların %90’ında yeten hacim 32 mL bulunmuştur.{tran11}', 'With 1.5% lidocaine plus epinephrine the volume effective in 90% was 32 mL.{tran11}'), n=1),
        B('infraklavikuler', ('İnfraklaviküler', 'Infraclavicular'), ('Dirsek, ön kol, el', 'Elbow, forearm, hand'), (20, 30), 25, P_CER, 'sinir', 'tam', ['n_icb'], (31, 56, ON), n=1),
        B('kostoklavikuler', ('Kostoklaviküler', 'Costoclavicular'), ('Ön kol, el', 'Forearm, hand'), (19, 21), 20, R5, 'sinir', 'tam', ['wong20', 'kew21'], (34, 54, ON),
          ('Aralık iki doz bulma çalışmasından gelir: ED95 18,9 mL, MEV90 20,9 mL.{kew21,wong20}', 'Range from two dose-finding studies: ED95 18.9 mL, MEV90 20.9 mL.{kew21,wong20}'), n=1),
        B('aksiller', ('Aksiller', 'Axillary'), ('Ön kol, el', 'Forearm, hand'), (15, 20), 20, P_CER, 'sinir', 'tam', ['n_axi'], (27, 66, ON),
          ('Dört sinirin her birini çevrelemek için 2–4 mL yeterlidir; muskulokutanöz siniri ayrıca bloke edin.{harper,n_axi}', '2–4 mL is enough to surround each of the four nerves; block the musculocutaneous nerve separately.{harper,n_axi}')),
        B('supraskapular', ('Supraskapular', 'Suprascapular'), ('Omuz', 'Shoulder'), (5, 10), 10, ('Ropivakain %0,375–0,5', 'Ropivacaine 0.375–0.5%'), 'sinir', 'az', ['n_ssn', 'ferre'], (66, 54, ARKA),
          ('Diyafram felci arka yaklaşımda %2, ön yaklaşımda %40’tır.{ferre} Genellikle aksiller sinir bloğuyla birlikte yapılır.', 'Hemidiaphragmatic paralysis is 2% with the posterior and 40% with the anterior approach.{ferre} Usually combined with an axillary nerve block.'), c=dict(ropi=.375), n=1),
        B('on-kol-bilek', ('Median, ulnar, radial', 'Median, ulnar, radial'), ('Ön kol ve bilek düzeyi', 'Forearm and wrist level'), (3, 5), 5, P_CER, 'sinir', 'tam', ['n_ust', 'n_bilek'], (17, 104, ON),
          ('Hacim her sinir içindir.', 'Volume is per nerve.'), adj='dexa dexmed', birim=('sinir', 'nerve'), n=3, adjn=('Bilek ve parmak bloklarında adrenalin eklenmez.{n_bilek}', 'Do not add epinephrine to wrist and finger blocks.{n_bilek}')),
        B('parmak', ('Parmak (dijital)', 'Digital'), ('Tek parmak', 'Single finger'), (4, 6), 4, ('Lidokain %1–2 ya da bupivakain %0,5', 'Lidocaine 1–2% or bupivacaine 0.5%'), 'kucuk', 'az', ['n_parmak'], (13, 119, ON),
          ('Parmağın her yanına 2 mL verin, bir yana 3 mL’yi aşmayın.{n_parmak} Adrenalin önerisi için kanıt yetersizdir.{coch15}', 'Give 2 mL on each side of the finger, no more than 3 mL per side.{n_parmak} Evidence on epinephrine is insufficient.{coch15}'), adj='', birim=('parmak', 'finger'), n=3, adjn=KUCUK_ADJ),
    ]),
    ('govde', ('Göğüs ve karın', 'Chest and abdomen'), [
        B('esp', ('Erektör spina (ESP)', 'Erector spinae (ESP)'), ('Toraks, meme, vertebra', 'Thorax, breast, spine'), (20, 30), 20, P_FAS, 'fasya', 'az', ['n_esp', 'bailey'], (57, 74, ARKA),
          ('İki taraflı yapılacaksa derişimi düşürün, toplam mg’ı kontrol edin.{bailey}', 'For bilateral blocks lower the concentration and check the total mg.{bailey}')),
        B('paravertebral', ('Torakal paravertebral', 'Thoracic paravertebral'), ('Toraks, meme', 'Thorax, breast'), (20, 25), 20, R5, 'sinir', 'tam', ['n_pvb'], (55, 66, ARKA),
          ('Tek enjeksiyon içindir. Çok düzeyli teknikte düzey başına 3–5 mL verilir. 25 mL üzeri iki taraflı yayılım riskini artırır.{n_pvb}', 'For a single injection. Multi-level technique: 3–5 mL per level. More than 25 mL raises the risk of bilateral spread.{n_pvb}')),
        B('interkostal', ('İnterkostal', 'Intercostal'), ('Kot kırığı, toraks', 'Rib fracture, thorax'), (3, 5), 4, ('Bupivakain %0,25–0,5 · ropivakain %0,5', 'Bupivacaine 0.25–0.5% · ropivacaine 0.5%'), 'sinir', 'az', ['n_icnb'], (68, 76, ARKA),
          ('Hacim her düzey içindir. Sistemik emilim yüksektir; toplam mg’ı kontrol edin.', 'Volume is per level. Systemic absorption is high; check the total mg.'), birim=('düzey', 'level'), n=6, nd=3, c=dict(ropi=.5)),
        B('pecs', ('PECS I + II', 'PECS I + II'), ('Meme, ön göğüs duvarı', 'Breast, anterior chest wall'), (20, 30), 30, P_FAS, 'fasya', 'az', ['n_pecs', 'bailey'], (36, 62, ON),
          ('Kişiye göre: PECS I için 0,2 mL/kg, PECS II için ek 0,2 mL/kg.{n_pecs} 30 mL hazırlandıysa 10 mL + 20 mL olarak bölün.', 'By weight: 0.2 mL/kg for PECS I plus 0.2 mL/kg for PECS II.{n_pecs} If 30 mL is prepared, split it 10 mL + 20 mL.')),
        B('serratus', ('Serratus anterior', 'Serratus anterior'), ('Lateral göğüs duvarı', 'Lateral chest wall'), (20, 30), 30, P_FAS, 'fasya', 'az', ['n_pecs', 'bailey'], (32, 74, ON),
          ('Kişiye göre: 0,4 mL/kg.{n_pecs}', 'By weight: 0.4 mL/kg.{n_pecs}')),
        B('parasternal', ('Yüzeyel parasternal', 'Superficial parasternal'), ('Sternotomi', 'Sternotomy'), (20, 20), 20, ('Ropivakain %0,2', 'Ropivacaine 0.2%'), 'fasya', 'az', ['epoch'], (46, 66, ON),
          ('Hacim taraf başınadır; sternotomide iki taraflı yapılır.{epoch}', 'Volume is per side; done bilaterally for sternotomy.{epoch}'), nd=2, c=dict(ropi=.2)),
        B('tap', ('TAP', 'TAP'), ('Karın ön duvarı', 'Anterior abdominal wall'), (15, 30), 20, ('Ropivakain %0,25', 'Ropivacaine 0.25%'), 'fasya', 'az', ['n_govde', 'n_tap'], (35, 90, ON),
          ('Taraf başına 20 mL genellikle yeterlidir.{n_govde}', '20 mL per side is usually sufficient.{n_govde}'), nd=2),
        B('rektus', ('Rektus kılıfı', 'Rectus sheath'), ('Orta hat kesisi', 'Midline incision'), (10, 15), 10, ('Ropivakain %0,375–0,5', 'Ropivacaine 0.375–0.5%'), 'fasya', 'az', ['n_govde', 'n_rsb'], (46, 86, ON), nd=2, c=dict(ropi=.375)),
        B('ql', ('Quadratus lumborum', 'Quadratus lumborum'), ('Karın, sezaryen, kalça', 'Abdomen, caesarean, hip'), (15, 25), 20, ('Ropivakain %0,25–0,375', 'Ropivacaine 0.25–0.375%'), 'fasya', 'az', ['n_ql', 'cao22'], (64, 94, ARKA),
          ('Sezaryen sonrası posterior QL’de taraf başına 25 mL ropivakain için etkin derişim %0,335 bulunmuştur.{cao22}', 'After caesarean, 25 mL per side of 0.335% ropivacaine was the effective concentration for posterior QL.{cao22}')),
        B('ilioinguinal', ('İlioinguinal / iliohipogastrik', 'Ilioinguinal / iliohypogastric'), ('Kasık fıtığı', 'Inguinal hernia'), (6, 10), 10, P_UZUN, 'sinir', 'az', ['n_govde', 'n_pel', 'n_kut'], (39, 102, ON)),
        B('pudendal', ('Pudendal', 'Pudendal'), ('Perine, hemoroid', 'Perineum, haemorrhoids'), (5, 15), 10, ('Ropivakain %0,4 · bupivakain %0,25', 'Ropivacaine 0.4% · bupivacaine 0.25%'), 'sinir', 'az', ['alref', 'he21', 'l_lido'], (54, 114, ARKA),
          ('Çalışmalarda taraf başına 5 mL bupivakain %0,25 ile 15 mL ropivakain %0,4 arasında kullanılmıştır.{alref,he21}', 'Trials used from 5 mL of 0.25% bupivacaine to 15 mL of 0.4% ropivacaine per side.{alref,he21}'), nd=2, c=dict(ropi=.375)),
    ]),
    ('alt', ('Kalça ve bacak', 'Hip and leg'), [
        B('lomber-pleksus', ('Lomber pleksus', 'Lumbar plexus'), ('Kalça, uyluk', 'Hip, thigh'), (25, 35), 30, R5, 'sinir', 'tam', ['n_lpb', 'sauter'], (59, 98, ARKA),
          ('Ropivakain %0,5 ile ED95 36 mL’dir.{sauter} Derin bloktur; dozu bölerek verin.', 'ED95 with 0.5% ropivacaine is 36 mL.{sauter} Deep block; give in divided doses.'), n=1),
        B('femoral', ('Femoral', 'Femoral'), ('Uyluk ön yüzü, diz', 'Anterior thigh, knee'), (10, 15), 15, P_UZUN, 'sinir', 'az', ['n_fem', 'n_kut'], (40, 114, ON),
          ('Kuadriseps güçsüzlüğü yapar; düşme önlemi alın.', 'Causes quadriceps weakness; take fall precautions.')),
        B('fasya-iliaka', ('Fasya iliaka', 'Fascia iliaca'), ('Kalça kırığı, uyluk', 'Hip fracture, thigh'), (20, 40), 30, ('Ropivakain %0,2–0,25', 'Ropivacaine 0.2–0.25%'), 'fasya', 'az', ['n_fib', 'yamada', 'bhatia'], (37, 108, ON),
          ('Suprainguinal yaklaşımda ropivakain %0,25 için ED95 27 mL’dir.{yamada}', 'ED95 for the suprainguinal approach with 0.25% ropivacaine is 27 mL.{yamada}')),
        B('peng', ('PENG', 'PENG'), ('Kalça kırığı ve protezi', 'Hip fracture and arthroplasty'), (20, 20), 20, ('Ropivakain %0,375', 'Ropivacaine 0.375%'), 'fasya', 'az', ['wangq', 'kimjy'], (35, 112, ON),
          ('Hacmi artırmak analjeziyi iyileştirmez, femoral sinire yayılımı artırır.{wangq,kimjy}', 'More volume does not improve analgesia and increases spread to the femoral nerve.{wangq,kimjy}'), c=dict(ropi=.375)),
        B('adduktor-kanal', ('Addüktör kanal', 'Adductor canal'), ('Diz, medial bacak', 'Knee, medial leg'), (10, 20), 15, ('Bupivakain %0,25 · ropivakain %0,5', 'Bupivacaine 0.25% · ropivacaine 0.5%'), 'sinir', 'az', ['n_acb', 'jaeger'], (43, 142, ON),
          ('Kanalı doldurmak için ED95 20 mL’dir.{jaeger}', 'ED95 to fill the canal is 20 mL.{jaeger}'), c=dict(ropi=.5)),
        B('lfkn', ('Lateral femoral kutanöz', 'Lateral femoral cutaneous'), ('Uyluk yan yüzü', 'Lateral thigh'), (5, 10), 5, ('Ropivakain ya da bupivakain %0,5', 'Ropivacaine or bupivacaine 0.5%'), 'sinir', 'tam', ['n_govde', 'n_kut'], (32, 110, ON), adj='', adjn=KUCUK_ADJ),
        B('obturator', ('Obturator', 'Obturator'), ('Diz, addüktör spazmı (TUR-M)', 'Knee, adductor spasm (TURBT)'), (10, 20), 10, P_UZUN, 'sinir', 'tam', ['n_obt', 'n_kut'], (44, 118, ON),
          ('Toplam hacmi ön ve arka dala eşit bölün.{n_obt}', 'Split the volume equally between the anterior and posterior branches.{n_obt}')),
        B('siyatik', ('Siyatik (gluteal / subgluteal)', 'Sciatic (gluteal / subgluteal)'), ('Diz altı, ayak', 'Below knee, foot'), (15, 20), 20, P_CER, 'sinir', 'tam', ['n_sci'], (60, 122, ARKA),
          ('Ön yaklaşımda 10–15 mL yeterlidir.{n_sci}', '10–15 mL is adequate for the anterior approach.{n_sci}')),
        B('popliteal', ('Popliteal siyatik', 'Popliteal sciatic'), ('Ayak, ayak bileği', 'Foot, ankle'), (15, 20), 20, R5, 'sinir', 'tam', ['n_pop', 'jeong'], (58, 154, ARKA),
          ('Ropivakain %0,5 ile ED95 16 mL’dir.{jeong} Medial ayak bileği için safen sinir bloğu ekleyin.', 'ED95 with 0.5% ropivacaine is 16 mL.{jeong} Add a saphenous block for the medial ankle.')),
        B('ipack', ('iPACK', 'iPACK'), ('Diz arka yüzü', 'Posterior knee'), (15, 20), 15, P_UZUN, 'fasya', 'az', ['n_ipack', 'n_kut'], (42, 154, ARKA),
          ('Addüktör kanal bloğuyla birlikte yapılıyorsa iki bloğun mg’ını toplayın.', 'If combined with an adductor canal block, add up the mg of both.')),
        B('genikuler', ('Geniküler sinirler', 'Genicular nerves'), ('Diz', 'Knee'), (4, 5), 4, ('Bupivakain ya da ropivakain %0,25–0,5', 'Bupivacaine or ropivacaine 0.25–0.5%'), 'sinir', 'az', ['n_gen'], (41, 158, ON),
          ('Hacim her sinir içindir.', 'Volume is per nerve.'), birim=('sinir', 'nerve'), n=4, nd=3),
        B('ayak-bilegi', ('Ayak bileği', 'Ankle'), ('Ön ayak, parmaklar', 'Forefoot, toes'), (3, 5), 4, P_UZUN, 'sinir', 'tam', ['n_ayak', 'n_kut'], (41, 200, ON),
          ('Hacim her sinir içindir; tam blok için beş sinir gerekir.', 'Volume is per nerve; a complete block needs five nerves.'), adj='dexa dexmed', birim=('sinir', 'nerve'), n=5, nd=5, adjn=('Ayak bileği çevresinde adrenalinden kaçının.{n_kut}', 'Avoid epinephrine around the ankle.{n_kut}')),
    ]),
    ('bas', ('Baş ve boyun', 'Head and neck'), [
        B('servikal-pleksus', ('Servikal pleksus', 'Cervical plexus'), ('Karotis, tiroid, klavikula', 'Carotid, thyroid, clavicle'), (5, 15), 10, ('Ropivakain %0,25–0,5 · bupivakain %0,25', 'Ropivacaine 0.25–0.5% · bupivacaine 0.25%'), 'sinir', 'az', ['n_serv'], (42, 38, ON)),
        B('skalp', ('Skalp', 'Scalp'), ('Kraniyotomi', 'Craniotomy'), (20, 30), 20, ('Ropivakain %0,5', 'Ropivacaine 0.5%'), 'sinir', 'tam', ['awake', 'yang20', 'n_yuz'], (45, 6, ON),
          ('Hacim iki taraf için toplamdır, sinirlere bölünür. Saçlı deride emilim hızlıdır; adrenalin 1:200.000 kullanılabilir.{n_yuz}', 'Total for both sides, divided among the nerves. Absorption from the scalp is fast; 1:200,000 epinephrine can be used.{n_yuz}'), n=1, birim=('hasta', 'patient')),
        B('buyuk-oksipital', ('Büyük oksipital', 'Greater occipital'), ('Oksipital ağrı', 'Occipital pain'), (1, 3), 2, ('Lidokain %1–2 ya da bupivakain %0,25–0,5', 'Lidocaine 1–2% or bupivacaine 0.25–0.5%'), 'kucuk', 'az', ['n_yuz'], (54, 20, ARKA), adj='', adjn=KUCUK_ADJ),
    ]),
]
BLOKLAR = [b for _, _, bs in BOLGE for b in bs]

# Kendi çizimimiz: sade ön/arka vücut silueti (100 x 212)
GOVDE = ('<circle cx="50" cy="17" r="12.5"/><path d="M44 27h12v9c0 3 4 5 10 6 8 1.3 11 6 12 13l7 42c.6 4-4.6 5.3-5.7 1.4L70 66l-1 34 1 24-5 38 1 36c0 4 3 5 3 8 0 2-13 2-13-1l-1-41-4-36h-2l-4 36-1 41c0 3-13 3-13 1 0-3 3-4 3-8l1-36-5-38 1-24-1-34-9.3 32.4C19.6 102.3 14.4 101 15 97l7-42c1-7 4-11.7 12-13 6-1 10-3 10-6z"/>')


def vucut(b, L):
    x, y, arka = b['nerede']
    omur = '<path class="bi-omur" d="M50 38v62"/>' if arka else ''
    return (f'<figure class="bi-vucut"><svg viewBox="0 0 100 212" aria-hidden="true">{GOVDE}{omur}<circle class="bi-hale" cx="{x}" cy="{y}" r="9"/><circle class="bi-nokta" cx="{x}" cy="{y}" r="4"/></svg>'
            f'<figcaption>{L("arkadan", "from behind") if arka else L("önden", "from the front")}</figcaption></figure>')


def page(L, icon, head, nav, footer):
    en = L('', 'x') == 'x'
    pick = lambda p: p if isinstance(p, str) else p[1 if en else 0]
    used = []

    def no(k):
        if k not in used:
            used.append(k)
        return used.index(k) + 1

    def sup(keys):
        return '<sup class="cite">' + ','.join(f'<a href="#k{no(k)}">{no(k)}</a>' for k in keys) + '</sup>'

    def cite(s):
        return re.sub(r'\{([a-z0-9_,]+)\}', lambda m: sup(m.group(1).split(',')), E(s, quote=False))

    def hacim(b):
        lo, hi = b['v']
        return f'{lo} mL' if lo == hi else f'{lo}–{hi} mL'

    def blok(b):
        return (f'<details class="bi-b" id="{b["id"]}" data-b="{b["id"]}"><summary><span class="bi-ad"><b>{E(pick(b["ad"]))}</b><small>{E(pick(b["yer"]))}</small></span><span class="bi-hc">{hacim(b)}</span>{icon("chevron-down")}</summary>'
                '<div class="bi-ic"><div class="bi-hesap"></div>'
                + (f'<p class="bi-not bi-adjn">{cite(pick(b["adjn"]))}</p>' if b['adjn'] else '')
                + f'<details class="bi-hakkinda"><summary>{L("Bu blok hakkında ve kaynaklar", "About this block and references")}</summary><div class="bi-ozet">{vucut(b, L)}<dl><div><dt>{L("Hacim", "Volume")} <i>/ {E(pick(b["birim"]))}</i></dt><dd class="bi-buyuk">{hacim(b)}{sup(b["refs"])}</dd></div>'
                f'<div class="bi-sizin" hidden><dt>{L("Seçtiğiniz derişim", "Your concentration")}</dt><dd></dd></div>'
                f'<div><dt>{L("Kaynaklarda kullanılan", "Used in the sources")}</dt><dd>{E(pick(b["der"]))}</dd></div></dl>'
                + (f'<p class="bi-not">{cite(pick(b["noti"]))}</p>' if b['noti'] else '') + '</div></details></div></details>')

    bolum = ''.join(f'<section class="bi-g" id="bolge-{g}" aria-labelledby="h-{g}"><h2 id="h-{g}">{E(pick(ad))}</h2><div class="bi-liste">{"".join(blok(b) for b in bs)}</div></section>' for g, ad, bs in BOLGE)
    sekme = ''.join(f'<a class="bi-s" href="#bolge-{g}" data-g="{g}">{E(pick(ad))}<em>{len(bs)}</em></a>' for g, ad, bs in BOLGE)

    adj_kart = ''.join(
        f'<li><div><b>{E(pick(a["ad"]))}</b><strong>{E(pick(a["doz"]))}</strong></div><p>{E(pick(a["ne"]))} {E(pick(a["dik"]))}{sup(a["r"])}</p></li>' for a in ADJ)
    sinirlar = [
        (('Bupivakain', 'Bupivacaine'), ('2 mg/kg, en çok 150 mg', '2 mg/kg, max 150 mg'), 'l_bupi'),
        (('Levobupivakain', 'Levobupivacaine'), ('En çok 150 mg', 'Max 150 mg'), 'l_levo'),
        (('Ropivakain', 'Ropivacaine'), ('2,9 mg/kg, en çok 225 mg', '2.9 mg/kg, max 225 mg'), 'bhatia,cao22'),
        (('Lidokain', 'Lidocaine'), ('4,5 mg/kg, en çok 300 mg · adrenalinli 7 mg/kg, en çok 500 mg', '4.5 mg/kg, max 300 mg · with epinephrine 7 mg/kg, max 500 mg'), 'l_lido'),
        (('Prilokain', 'Prilocaine'), ('Brakiyal pleksus ve siyatikte 300–400 mg', '300–400 mg for brachial plexus and sciatic'), 'l_prilo'),
    ]
    sinir = ''.join(f'<tr><th scope="row">{E(pick(a))}</th><td>{E(pick(d))}{sup(r.split(","))}</td></tr>' for a, d, r in sinirlar)
    sure = ''.join(f'<tr><th scope="row">{E(pick(a))}</th><td>{b} {L("dk", "min")}</td><td>{c} {L("sa", "h")}</td></tr>' for a, b, c in [
        (('Lidokain %2 + adrenalin', 'Lidocaine 2% + epinephrine'), '10–20', '3–8'), (('Ropivakain %0,5', 'Ropivacaine 0.5%'), '15–30', '5–12'),
        (('Ropivakain %0,75', 'Ropivacaine 0.75%'), '10–15', '6–24'), (('Bupivakain / levobupivakain %0,5', 'Bupivacaine / levobupivacaine 0.5%'), '15–30', '6–30')])

    def ac(baslik, ic, govde, id=''):
        return f'<details class="bi-rehber"{f" id={chr(34)}{id}{chr(34)}" if id else ""}><summary>{icon(ic)}<span>{baslik}</span>{icon("chevron-down")}</summary><div>{govde}</div></details>'

    kural = ''.join(f'<li>{cite(pick(k))}</li>' for k in [
        ('Karışımı enjeksiyondan hemen önce hazırlayın, bekletmeyin. Lokal anestezik ve adjuvan karışımlarında kristalleşme görülebilir.{hoer22,gast}', 'Mix immediately before injection and do not store. Crystals can form in local anaesthetic and adjuvant mixtures.{hoer22,gast}'),
        ('Bupivakain ve ropivakaine sodyum bikarbonat eklemeyin; çökelme yapar.{hoer22}', 'Do not add sodium bicarbonate to bupivacaine or ropivacaine; it precipitates.{hoer22}'),
        ('İki lokal anesteziği karıştırmaktan kaçının: kristalleşme artar, yarar belirsizdir. Karıştırılırsa toksisiteyi toplam kabul edin.{hoer25,gast}', 'Avoid mixing two local anaesthetics: crystallisation increases and the benefit is unclear. If mixed, treat toxicity as additive.{hoer25,gast}'),
        ('Tek adjuvan seçin. Deksametazona deksmedetomidin eklemek süreyi anlamlı uzatmaz.{maag}', 'Choose one adjuvant. Adding dexmedetomidine to dexamethasone does not meaningfully prolong the block.{maag}'),
        ('Midazolam eklemeyin: laboratuvar çalışmasında ropivakainin sinir hücresi toksisitesini artırmıştır.{will}', 'Do not add midazolam: in a laboratory study it increased ropivacaine neurotoxicity.{will}'),
        ('Koruyucu içermeyen, tek kullanımlık ampul kullanın.{n_adj}', 'Use preservative-free, single-dose ampoules.{n_adj}'),
        ('Enjektörü ilaç adı, derişim, adjuvan ve saat ile etiketleyin. Aspire ederek, bölerek enjekte edin; lipid emülsiyonu hazır olsun.', 'Label the syringe with drug, concentration, adjuvant and time. Aspirate, inject in increments and keep lipid emulsion at hand.')])

    root = '../'
    rehber = (ac(L('Adjuvan rehberi: ne, kaç mg?', 'Adjuvant guide: what and how much?'), 'flask-conical', f'<ul class="bi-adjl">{adj_kart}</ul><p class="muted small">{L("Dozlar hasta başına toplamdır; iki taraflı blokta ikiye bölünür. Perinöral adjuvan kullanımı genel olarak endikasyon dışıdır. Klonidin ve buprenorfin ampulünün bulunabilirliğini eczanenizden öğrenin.", "Doses are totals per patient; halve them per side for bilateral blocks. Perineural adjuvants are generally off-label. Check local availability of clonidine and buprenorphine ampoules.")}</p>', 'adjuvan')
              + ac(L('Karıştırma kuralları', 'Mixing rules'), 'shield-check', f'<ul class="bi-kural">{kural}</ul>')
              + ac(L('En yüksek doz ve etki süresi', 'Maximum dose and duration'), 'clock', f'<table class="bi-t"><tbody>{sinir}</tbody></table><table class="bi-t"><thead><tr><th>{L("İlaç", "Drug")}</th><th>{L("Başlangıç", "Onset")}</th><th>{L("Analjezi", "Analgesia")}</th></tr></thead><tbody>{sure}</tbody></table><p class="muted small">{L("Süreler popliteal blok içindir; blok yerine göre değişir.", "Durations are for popliteal block and vary by site.")}{sup(["n_pop2"])} {L("Levobupivakain için kaynakta kg sınırı yoktur; hesapta temkinli davranıp bupivakainin 2 mg/kg sınırını uyguladık. Doz sınırları yaş, organ işlevi ve blok yerine göre değişir.", "The levobupivacaine source gives no per-kg limit; as a precaution the calculator applies the bupivacaine limit of 2 mg/kg. Limits vary with age, organ function and block site.")}{sup(["l_ropi"])}</p>'))
    refs = ''
    for i, k in enumerate(used):
        t, u, pm = REF[k]
        doi = u.startswith('10.')
        refs += (f'<li id="k{i + 1}"><span class="n">{i + 1}</span><span>{E(t)}<br><a class="verify" href="{E("https://doi.org/" + u if doi else u)}" target="_blank" rel="noopener noreferrer">{E("DOI: " + u) if doi else L("Belgeyi aç", "Open document")}</a>'
                 + (f' · <a class="verify" href="https://pubmed.ncbi.nlm.nih.gov/{pm}/" target="_blank" rel="noopener noreferrer">PMID: {pm}</a>' if pm else '') + '</span></li>')
    veri = dict(
        la={k: dict(ad=pick(v['ad']), **{x: v[x] for x in v if x != 'ad'}) for k, v in LA.items()}, der=DER, guc=GUC,
        adj={a['k']: dict(ad=pick(a['ad']), ana=a['ana'], d=a['d'], kgd=a.get('kgd'), pml=a.get('pml'), u=a['u'], a=a['a'], amp=pick(a['amp']), doz=pick(a['doz']), ne=pick(a['ne']), dik=pick(a['dik'])) for a in ADJ},
        b={b['id']: dict(ad=pick(b['ad']), v=b['v'], vd=b['vd'], s=b['sinif'], g=b['guc'], c=b['c'], adj=b['adj'], birim=pick(b['birim']), n=b['n'], nd=b['nd']) for b in BLOKLAR})
    js = json.dumps(veri, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

    title = L('Sinir Bloğu İlaç Hazırlama', 'Nerve Block Drug Preparation')
    lead = L('Bloğu seçin, hastanın kilosunu yazın, lokal anesteziği seçin: doz ve eklenebilecek adjuvanlar çıkar.', 'Choose a block, enter the weight and pick the local anaesthetic to get the dose and the adjuvants you can add.')
    return head(f'{title} — Anestezim', lead, root, 'sinir-blogu-ilac-hazirlama/') + nav(root, 'anestezi') + f"""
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
    <div id="bi" class="last bi">
      <nav class="bi-sekme" aria-label="{L('Vücut bölgesi', 'Body region')}">{sekme}</nav>
      {bolum}
      <div class="bi-rehberler">{rehber}
        {ac(L(f'Kaynaklar ({len(used)})', f'References ({len(used)})'), 'book-open', f'<ol class="ref-list">{refs}</ol><p class="muted small">{L("Son güncelleme", "Last updated")}: {pick(TARIH)}.</p>', 'bi-kay')}
      </div>
      <p class="muted small bi-son">{L('Erişkin hastalar için, sağlık çalışanlarına yönelik karar desteğidir. Vermeden önce ampul derişimini ve dozu ikinci kişiyle doğrulayın; kurum protokolünüz önceliklidir.', 'Decision support for healthcare professionals, adult patients only. Verify the ampoule concentration and dose with a second person; your local protocol takes precedence.')} <a href="{root}rejyonel/last-protokolu/">{L('LAST protokolü', 'LAST protocol')}</a> · <a href="{root}rejyonel/lokal-anestezik-doz/">{L('Lokal anestezik doz hesabı', 'Local anaesthetic dose calculator')}</a></p>
    </div>
    <script type="application/json" id="bi-veri">{js}</script>
  </div>
</section>
</main>
""" + footer(root).replace('</body>', '<script src="../assets/js/blok-ilac.js" defer></script></body>')
