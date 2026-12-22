"""Pediatrik ilaç dozları (/pediatrik-ilac-dozlari/, /en/...). tools/build.py çağırır.

Kural: her doz satırı okunmuş bir kaynağa dayanır (ürün etiketi/KÜB, kılavuz, PubMed kaydı doğrulanmış makale).
Ekrandaki "literatür dozu" ile hesap AYNI sayılardan üretilir: metin D(...) alanlarından yazılır, hesaplama ise
satırın data-* özniteliklerini okuyan assets/js/pediatrik-doz.js'tedir. Bir dozu değiştirmek için yalnız D(...) satırını düzenleyin.
"""
import html, re

E = html.escape
TARIH = ('22 Aralık 2026', '22 December 2026')
AY, YIL = 1, 12  # yaş sınırları ay cinsindendir; üst sınır hariçtir (ör. 2–12 yaş = 24..156)

DM = 'https://dailymed.nlm.nih.gov/dailymed/'
FDA = 'https://www.accessdata.fda.gov/drugsatfda_docs/label/'
EMC = 'https://www.medicines.org.uk/emc/product/'
TT = 'https://titck.gov.tr/storage/'
# anahtar -> (künye, adres, PMID)
REF = {
    # Kılavuz ve makaleler
    'spa': ('Society for Pediatric Anesthesia (SPA). Pedi Crisis: Critical Events Checklists. January 2025.', 'https://pedsanesthesia.org/wp-content/uploads/2025/01/SPAPediCrisisChecklistJan2025v2.pdf', None),
    'rcuk': ('Resuscitation Council UK. Paediatric emergency algorithms and resources. January 2026 (V5).', 'https://www.resus.org.uk/sites/default/files/2026-01/RCUK%20Paediatric%20emergency%20algorithms%20and%20resources%20Jan%2026%20V5.pdf', None),
    'aha25': ('Lasa JJ, Dhillon GS, Duff JP, et al. Part 8: Pediatric Advanced Life Support: 2025 AHA and AAP Guidelines for CPR and Emergency Cardiovascular Care. Circulation. 2025;152(16 Suppl 2):S479-S537.', '10.1161/CIR.0000000000001368', '41122885'),
    'erc25': ('Djakow J, Turner NM, Skellett S, et al. European Resuscitation Council Guidelines 2025 Paediatric Life Support. Resuscitation. 2025;215(Suppl 1):110767.', '10.1016/j.resuscitation.2025.110767', '41117571'),
    'aha20': ('Topjian AA, Raymond TT, Atkins D, et al. Part 4: Pediatric Basic and Advanced Life Support: 2020 AHA Guidelines. Circulation. 2020;142(16 Suppl 2):S469-S523.', '10.1161/CIR.0000000000000901', '33081526'),
    'asra20': ('Neal JM, Neal EJ, Weinberg GL. ASRA Local Anesthetic Systemic Toxicity checklist: 2020 version. Reg Anesth Pain Med. 2021;46(1):81-82.', '10.1136/rapm-2020-101986', '33148630'),
    'emhg': ('Glahn KPE, Girard T, Hellblom A, et al. Recognition and management of a malignant hyperthermia crisis: updated 2024 guideline from the EMHG. Br J Anaesth. 2025;134(1):221-223.', '10.1016/j.bja.2024.09.022', '39482150'),
    'espa': ('Vittinghoff M, Lönnqvist PA, Mossetti V, et al. Postoperative pain management in children: Guidance from the pain committee of the European Society for Paediatric Anaesthesiology (ESPA Pain Management Ladder Initiative). Paediatr Anaesth. 2018;28(6):493-506.', '10.1111/pan.13373', '29635764'),
    'sfai': ('Svensk Förening för Anestesi och Intensivvård (SFAI). Riktlinjer för smärtbehandling hos barn. 2023.', 'https://sfai.se/wp-content/uploads/2015/01/Riktlinjer-for-smartbehandling-hos-barn-SFAI.pdf', None),
    'ponv': ('Gan TJ, Belani KG, Bergese S, et al. Fourth Consensus Guidelines for the Management of Postoperative Nausea and Vomiting. Anesth Analg. 2020;131(2):411-448.', '10.1213/ANE.0000000000004833', '32467512'),
    'esra': ('Suresh S, Ecoffey C, Bosenberg A, et al. The ESRA/ASRA Recommendations on Local Anesthetics and Adjuvants Dosage in Pediatric Regional Anesthesia. Reg Anesth Pain Med. 2018;43(2):211-216.', '10.1097/AAP.0000000000000702', '29319604'),
    'bjae': ("Merella F, Canchi-Murali N, Mossetti V. Erratum to 'General principles of regional anaesthesia in children' (ASRA/ESRA doz tablosu / dose table). BJA Educ. 2020;20(1):32.", '10.1016/j.bjae.2019.10.001', '33465176'),
    'ket04': ('Green SM, Krauss B. Clinical practice guideline for emergency department ketamine dissociative sedation in children. Ann Emerg Med. 2004;44(5):460-471.', '10.1016/S0196064404006365', '15520705'),
    'index': ('Pereira EMM, Nascimento TSD, da Costa MG, et al. Comparison of intranasal dexmedetomidine versus oral midazolam for premedication in pediatric patients: an updated meta-analysis. Braz J Anesthesiol. 2024;74(5):844520.', '10.1016/j.bjane.2024.844520', '38801889'),
    'maz98': ('Mazurek AJ, Rae B, Hann S, et al. Rocuronium versus succinylcholine: are they equally effective during rapid-sequence induction of anesthesia? Anesth Analg. 1998;87(6):1259-1262.', '10.1097/00000539-199812000-00009', '9842809'),
    'efe23': ('Szostek AS, Saunier C, Elsensohn MH, et al. Effective dose of ephedrine for treatment of hypotension after induction of general anaesthesia in neonates and infants less than 6 months of age. Br J Anaesth. 2023;130(5):603-610.', '10.1016/j.bja.2022.12.006', '36639328'),
    'txa19': ('Goobie SM, Faraoni D. Tranexamic acid and perioperative bleeding in children: what do we still need to know? Curr Opin Anaesthesiol. 2019;32(3):343-352.', '10.1097/ACO.0000000000000728', '30893114'),
    'cse17': ('Bashiri FA, Hamad MH, Amer YS, et al. Management of convulsive status epilepticus in children: an adapted clinical practice guideline for pediatricians in Saudi Arabia. Neurosciences (Riyadh). 2017;22(2):146-155.', '10.17712/nsj.2017.2.20170093', '28416791'),
    'wood20': ('Woodcock T, Barker P, Daniel S, et al. Guidelines for the management of glucocorticoids during the peri-operative period for patients with adrenal insufficiency. Anaesthesia. 2020;75(5):654-663.', '10.1111/anae.14963', '32017012'),
    'pai16': ('Bornstein SR, Allolio B, Arlt W, et al. Diagnosis and Treatment of Primary Adrenal Insufficiency: An Endocrine Society Clinical Practice Guideline. J Clin Endocrinol Metab. 2016;101(2):364-389.', '10.1210/jc.2015-1710', '26760044'),
    'croup': ('Aregbesola A, Tam CM, Kothari A, et al. Glucocorticoids for croup in children. Cochrane Database Syst Rev. 2023;1(1):CD001955.', '10.1002/14651858.CD001955.pub5', '36626194'),
    'most': ('Mosteller RD. Simplified calculation of body-surface area. N Engl J Med. 1987;317(17):1098.', '10.1056/NEJM198710223171717', '3657876'),
    'cost': ('Costeff H. A simple empirical formula for calculating approximate surface area in children. Arch Dis Child. 1966;41(220):681-683.', '10.1136/adc.41.220.681', '5927924'),
    # Ürün etiketleri ve KÜB'ler
    'l_prop': ('Diprivan (propofol). FDA etiketi / label, DailyMed.', DM + 'drugInfo.cfm?setid=e3105799-a4b6-f3f4-e6e2-b2b29bbdb538', None),
    'l_thio': ('Thiopental Panpharma 1 g. SmPC (İsveç / Sweden).', 'https://docetp.mpa.se/LMF/Thiopental%20Panpharma%201%20g%20powder%20for%20solution%20for%20injection%20ENG%20SmPC_09001bee8326a816.pdf', None),
    'l_ket': ('Ketalar (ketamine). FDA etiketi / label, DailyMed.', DM + 'drugInfo.cfm?setid=14e8f864-8b8a-4e7e-8439-e510d3107063', None),
    'l_eto': ('Etomidate Injection. FDA etiketi / label, DailyMed.', DM + 'fda/fdaDrugXsl.cfm?setid=98002094-f065-4b5f-963f-2c34b5241316&type=display', None),
    'l_mid': ('Midazolam Injection. FDA etiketi / label, DailyMed.', DM + 'fda/fdaDrugXsl.cfm?setid=737361a0-8db1-4d3c-ba5e-44df3f49fa22&type=display', None),
    'l_midpo': ('Midazolam HCl Syrup. FDA etiketi / label (Roxane).', 'https://docs.boehringer-ingelheim.com/Prescribing%20Information/PIs/Roxane/Midazolam/MidazolamHClSyrup.pdf', None),
    'l_dex': ('Precedex (dexmedetomidine). FDA etiketi / label, DailyMed.', DM + 'drugInfo.cfm?setid=9eb336de-5fa5-4b46-b40b-a7ca5a0864bd', None),
    'l_sevo': ('Ultane (sevoflurane). FDA etiketi / label, DailyMed.', DM + 'drugInfo.cfm?setid=c9aa6489-5a36-44ed-9512-b996833d82f7', None),
    'l_fen': ('Fentanyl Citrate Injection. FDA etiketi / label, DailyMed.', DM + 'lookup.cfm?setid=58dcd3f7-e3d8-4929-a186-8f680a51ff11', None),
    'l_remi': ('Ultiva (remifentanil). FDA etiketi / label, DailyMed.', DM + 'drugInfo.cfm?setid=8b4c8696-e23e-4c51-a4d2-babab5bd945a', None),
    'l_alf': ('Alfentanil. SmPC (UK), emc.', EMC + '6427/smpc', None),
    'l_suf': ('Sufentanil Citrate Injection. FDA etiketi / label, DailyMed.', DM + 'drugInfo.cfm?setid=95e639db-1ca3-4328-b347-7ea348f6cc72', None),
    'l_morf': ('Morphine Sulfate 10 mg/mL, Martindale. SmPC (UK), emc.', EMC + '3576/smpc', None),
    'l_morfnz': ('DBL Morphine Sulfate Injection BP. Data sheet, Medsafe (NZ).', 'https://medsafe.govt.nz/profs/Datasheet/d/dblMorphinesulphbpinj.pdf', None),
    'l_pet': ('Demerol (meperidine/pethidine) Injection. FDA etiketi / label, Pfizer.', 'https://labeling.pfizer.com/ShowLabeling.aspx?id=15311', None),
    'l_tra': ('Tramtürk 100 mg/2 mL (tramadol). KÜB, TİTCK.', TT + 'Archive/2022/kubKtAttachments/TramturkOnaylKB_bcaa15c3-9862-4215-b715-d205376297c1.pdf', None),
    'f_tra': ('FDA Drug Safety Communication: codeine and tramadol in children. 20 April 2017.', 'https://www.fda.gov/Drugs/DrugSafety/ucm549679.htm', None),
    'l_roc': ('Rocuronium Bromide Injection. FDA etiketi / label, DailyMed.', DM + 'lookup.cfm?setid=a223a740-dbe8-4d06-8b8b-d9104b694e62', None),
    'l_vec': ('Vecuronium Bromide. FDA etiketi / label, DailyMed.', DM + 'lookup.cfm?setid=dff452e8-71e7-437e-bed0-3e1bd9441bc6', None),
    'l_cis': ('Cisatracurium Besylate Injection. FDA etiketi / label, DailyMed.', DM + 'fda/fdaDrugXsl.cfm?setid=c5a63679-0c94-4e9d-9ac0-8ee3023bd9a6&type=display', None),
    'l_atr': ('Atracurium Besylate Injection. FDA etiketi / label, DailyMed.', DM + 'fda/fdaDrugXsl.cfm?setid=de1c2dcd-295b-47ce-b7a1-a8be59939a54&type=display', None),
    'l_miv': ('Mivacurium. SmPC (UK), emc.', EMC + '948/smpc', None),
    'l_sux': ('Succinylcholine Chloride Injection. FDA etiketi / label, DailyMed.', DM + 'drugInfo.cfm?setid=23bb29da-55a6-4f06-b3a4-2f7b65ec5909', None),
    'l_bri': ('Bridion (sugammadex) 100 mg/mL. SmPC (UK), emc. 2025.', EMC + '6409/smpc', None),
    'l_brius': ('Bridion (sugammadex). FDA etiketi / label, DailyMed.', DM + 'drugInfo.cfm?setid=5171d883-fe8f-482c-97ab-40b00975b64a', None),
    'l_britr': ('Sugaver 200 mg/2 mL (sugammadeks). KÜB, TİTCK.', TT + 'Archive/2022/kubKtAttachments/kub29.03uygun_5cb5e40d-7d5c-42a1-965d-9a321dce5412.pdf', None),
    'l_neo': ('Neostigmine Methylsulfate Injection. FDA etiketi / label, DailyMed.', DM + 'drugInfo.cfm?setid=12575d1a-a2c2-37b2-0dcf-31e58bbc2a10', None),
    'l_flu': ('Flumazenil Injection. FDA etiketi / label, DailyMed.', DM + 'drugInfo.cfm?setid=8175c1eb-80af-48f1-813c-c8f0e736d894', None),
    'l_nal': ('Naloxone HCl Injection. FDA etiketi / label, DailyMed.', DM + 'lookup.cfm?setid=8535cc84-ad4a-4d67-8480-fb5a2e3406f8', None),
    'l_atro': ('Atropine Sulfate Injection. FDA etiketi / label, 2020.', FDA + '2020/021146Orig1s025lbl.pdf', None),
    'l_gly': ('Glycopyrrolate Injection. FDA etiketi / label, 2026.', FDA + '2026/017558Orig1s069lbl.pdf', None),
    'l_fur': ('Furosemide Injection. FDA etiketi / label, 2024.', FDA + '2024/018902s036lbl.pdf', None),
    'l_mil': ('Milrinone. SmPC (UK), emc.', EMC + '2625/smpc', None),
    'l_dob': ('Dobutamine. SmPC (UK), emc.', EMC + '6462/smpc', None),
    'l_ond': ('Ondansetron Injection. FDA etiketi / label, DailyMed.', DM + 'drugInfo.cfm?setid=5e09e262-dadf-4ae0-825e-448ea8dac174', None),
    'l_met': ('Metoclopramide 5 mg/mL, Baxter. SmPC (UK), emc.', 'https://medicines.org.uk/emc/product/11550/smpc', None),
    'l_mp': ('Methylprednisolone Sodium Succinate. FDA etiketi / label, 2016.', FDA + '2016/207549Orig1s000lbl.pdf', None),
    'l_hc': ('Solu-Cortef (hydrocortisone). FDA etiketi / label, 2024.', FDA + '2024/009866s121lbl.pdf', None),
    'l_par': ('Parasedol 10 mg/mL IV (parasetamol). KÜB, TİTCK.', TT + 'kubKtAttachments/LATRMdxBXhTD5.pdf', None),
    'l_ibu': ('Caldolor (ibuprofen) Injection. FDA etiketi / label, DailyMed.', DM + 'lookup.cfm?setid=1eaa7790-f1a1-4f51-b10a-cbbaf033f684', None),
    'l_keto': ('Ketorolac Tromethamine Injection. FDA etiketi / label, DailyMed.', DM + 'drugInfo.cfm?setid=31da4540-1589-492c-8be6-382179e8ece2&audience=consumer', None),
    'l_nov': ('Novalgin ampul (metamizol). KÜB, TİTCK.', TT + 'Archive/2022/kubKtAttachments/yaynlanacakKUBNovalginampul_b4d533ce-334b-4a41-816c-55a7e987336f.pdf', None),
    'l_arv': ('Ketesse 25 mg film tablet (deksketoprofen). KÜB, TİTCK.', TT + 'kubKtAttachments/5879706280435.pdf', None),
    'l_avil': ('Fenamed 45,5 mg/2 mL (feniramin maleat). KÜB, TİTCK.', TT + 'kubKtAttachments/9b05123f50102.pdf', None),
    'l_dph': ('Diphenhydramine HCl Injection. FDA etiketi / label, DailyMed.', DM + 'drugInfo.cfm?setid=6d1aa0e2-036d-4382-a458-fc0300dba7cb', None),
    'l_pan': ('Pantoprazole for Injection. FDA etiketi / label, DailyMed.', DM + 'drugInfo.cfm?setid=e4576dbf-0399-4860-a100-57f900095ae5', None),
    'l_eso': ('Nexium I.V. (esomeprazole). FDA etiketi / label, 2023.', FDA + '2023/021689s038lbl.pdf', None),
    'l_lid': ('Lidocaine HCl Injection. FDA etiketi / label, DailyMed.', DM + 'lookup.cfm?setid=89a4bd73-89f4-4fd7-2c9f-921e1da8f96b', None),
}


def D(use, lo, hi, unit, refs, per='', basis='kg', mx=None, mn=None, a=None, w=None, note=None):
    """use (tr,en) · lo–hi (hi None = tek değer) · unit mg/mcg/mL/U/J/g/mEq/mU/% · per '' | dk | sa | gun
    basis kg | m2 | sabit · mx/mn hesaplanan dozun mutlak üst/alt sınırı · a (ay, ay) · w (kg dahil değil, kg dahil)"""
    assert all(r in REF for r in refs.split()), refs
    return dict(use=use, lo=lo, hi=hi, unit=unit, refs=refs.split(), per=per, basis=basis, mx=mx, mn=mn, a=a, w=w, note=note)


def I(tr, en, marka, rows, uyari=None, ara=''):
    return dict(ad=(tr, en), marka=marka, rows=rows, uyari=uyari, ara=ara)


S = 'sabit'
GRUPLAR = [
 ('hipnotik', 'moon-star', ('İndüksiyon ve sedasyon', 'Induction and sedation'), [
  I('Propofol', 'Propofol', 'Propofol, Diprivan', [
    D(('İndüksiyon IV', 'Induction IV'), 2.5, 3.5, 'mg', 'l_prop', a=(36, 204)),
    D(('İdame infüzyonu', 'Maintenance infusion'), 125, 300, 'mcg', 'l_prop', per='dk', a=(2, 204), note=('200–300 ile başlanır, ilk yarım saatten sonra genellikle 125–150 yeterlidir.', 'Start at 200–300; 125–150 is usually enough after the first half hour.')),
    D(('Laringospazmda derinleştirme IV', 'Deepening for laryngospasm IV'), 1, 3, 'mg', 'spa'),
   ], ('Pediatrik yoğun bakımda sürekli sedasyon için endike değildir. Etikette indüksiyon <3 yaşta, idame <2 ayda önerilmez.{l_prop}', 'Not indicated for paediatric ICU sedation. The label does not recommend induction under 3 years or maintenance under 2 months.{l_prop}')),
  I('Tiyopental', 'Thiopental', 'Pental Sodyum', [
    D(('İndüksiyon IV, yenidoğan', 'Induction IV, newborn'), 3, 4, 'mg', 'l_thio', a=(0, 1)),
    D(('İndüksiyon IV, süt çocuğu', 'Induction IV, infant'), 5, 8, 'mg', 'l_thio', a=(1, 12)),
    D(('İndüksiyon IV, çocuk', 'Induction IV, child'), 5, 6, 'mg', 'l_thio', a=(12, 216), note=('Gerektikçe 1 mg/kg eklenir. Kaynak yaş gruplarını sayısız verir; ay/yıl sınırları burada eklendi.', 'Then 1 mg/kg as needed. The source names age groups without numbers; the month/year limits were added here.')),
   ], ('Porfiri, akut astım, ağır şok, solunum yolu tıkanıklığı ve miyotonik distrofide kontrendikedir.{l_thio}', 'Contraindicated in porphyria, acute asthma, severe shock, airway obstruction and myotonic dystrophy.{l_thio}')),
  I('Ketamin', 'Ketamine', 'Ketalar', [
    D(('Anestezi indüksiyonu IV', 'Anaesthetic induction IV'), 1, 4.5, 'mg', 'l_ket', note=('60 saniyede verilir. FDA etiketi <16 yaşta güvenlik ve etkinliği kanıtlanmış saymaz.', 'Give over 60 s. The FDA label states safety and efficacy are not established under 16 years.')),
    D(('Anestezi indüksiyonu IM', 'Anaesthetic induction IM'), 6.5, 13, 'mg', 'l_ket'),
    D(('İşlemsel sedasyon IV', 'Procedural sedation IV'), 1.5, None, 'mg', 'ket04', a=(3, 216), note=('Gerekirse 0,5–1 mg/kg ek doz.', 'Additional 0.5–1 mg/kg if needed.')),
    D(('İşlemsel sedasyon IM', 'Procedural sedation IM'), 4, 5, 'mg', 'ket04', a=(3, 216)),
    D(('İntraoperatif analjezik ek IV', 'Intraoperative analgesic adjunct IV'), 0.5, None, 'mg', 'espa'),
    D(('Bronkospazm / tamponadda indüksiyon IV', 'Bronchospasm / induction in tamponade IV'), 1, 2, 'mg', 'spa'),
   ], ('Sedasyonda <3 ay mutlak kontrendikasyondur (havayolu komplikasyonu).{ket04}', 'Age under 3 months is an absolute contraindication for sedation (airway complications).{ket04}')),
  I('Etomidat', 'Etomidate', 'Etomidate-Lipuro, Hypnomidate', [
    D(('İndüksiyon IV', 'Induction IV'), 0.2, 0.6, 'mg', 'l_eto', a=(120, 216), note=('Olağan doz 0,3 mg/kg, 30–60 saniyede.', 'Usual dose 0.3 mg/kg over 30–60 s.')),
   ], ('Etikette 10 yaş altı için doz önerisi yoktur.{l_eto}', 'The label gives no dose recommendation under 10 years.{l_eto}')),
  I('Midazolam', 'Midazolam', 'Dormicum, Zolamid', [
    D(('Premedikasyon oral', 'Premedication oral'), 0.25, 0.5, 'mg', 'l_midpo', mx=20, a=(6, 192), note=('6 ay – <6 yaşta 1 mg/kg’a kadar gerekebilir.', 'Up to 1 mg/kg may be needed from 6 months to under 6 years.')),
    D(('Premedikasyon IM', 'Premedication IM'), 0.1, 0.15, 'mg', 'l_mid', mx=10, a=(1, 216)),
    D(('Sedasyon IV, ilk doz', 'Sedation IV, initial dose'), 0.05, 0.1, 'mg', 'l_mid', a=(6, 72), note=('2–3 dakikada; toplam en çok 0,6 mg/kg (genellikle ≤6 mg).', 'Over 2–3 min; total up to 0.6 mg/kg (usually ≤6 mg).')),
    D(('Sedasyon IV, ilk doz', 'Sedation IV, initial dose'), 0.025, 0.05, 'mg', 'l_mid', a=(72, 144), note=('Toplam en çok 0,4 mg/kg (genellikle ≤10 mg).', 'Total up to 0.4 mg/kg (usually ≤10 mg).')),
    D(('YB infüzyonu (entübe)', 'ICU infusion (intubated)'), 1, 2, 'mcg', 'l_mid', per='dk', a=(1, 216)),
    D(('YB infüzyonu, entübe yenidoğan >32 hafta', 'ICU infusion, intubated neonate >32 weeks'), 1, None, 'mcg', 'l_mid', per='dk', a=(0, 1), note=('<32 haftada 0,5 µg/kg/dk. Yenidoğanda yükleme dozu verilmez.', '0.5 µg/kg/min under 32 weeks. No loading dose in neonates.')),
   ], ('Opioidle birlikte solunum depresyonu artar; obez çocukta ideal ağırlık esas alınır.{l_mid}', 'Respiratory depression increases with opioids; use ideal weight in obese children.{l_mid}')),
  I('Deksmedetomidin', 'Dexmedetomidine', 'Precedex, Dexdor', [
    D(('Yükleme IV, 10 dakikada', 'Loading IV over 10 min'), 1.5, None, 'mcg', 'l_dex', a=(1, 24)),
    D(('Yükleme IV, 10 dakikada', 'Loading IV over 10 min'), 2, None, 'mcg', 'l_dex', a=(24, 216)),
    D(('İdame infüzyonu', 'Maintenance infusion'), 0.5, 1.5, 'mcg', 'l_dex', per='sa', a=(1, 216)),
    D(('Premedikasyon intranazal', 'Premedication intranasal'), 1, 2, 'mcg', 'index', note=('Ruhsat dışı yol. Çalışmaların çoğu 1 veya 2 µg/kg kullanmıştır.', 'Off-label route. Most trials used 1 or 2 µg/kg.')),
   ], ('FDA dozları girişimsel olmayan işlem sedasyonu içindir; pediatrik YB sedasyonunda etkinliği kanıtlanmamıştır.{l_dex}', 'The FDA doses are for sedation in non-invasive procedures; efficacy for paediatric ICU sedation is not established.{l_dex}')),
  I('Sevofluran (MAK, %100 O₂)', 'Sevoflurane (MAC, 100% O₂)', 'Sevorane, Ultane', [
    D(('Term yenidoğan, 0–1 ay', 'Term neonate, 0–1 month'), 3.3, None, '%', 'l_sevo', basis=S, a=(0, 1)),
    D(('1 – <6 ay', '1 – <6 months'), 3.0, None, '%', 'l_sevo', basis=S, a=(1, 6)),
    D(('6 ay – <3 yaş', '6 months – <3 years'), 2.8, None, '%', 'l_sevo', basis=S, a=(6, 36)),
    D(('3–12 yaş', '3–12 years'), 2.5, None, '%', 'l_sevo', basis=S, a=(36, 156)),
   ], ('Down sendromunda indüksiyonda ağır bradikardi bildirilmiştir.{l_sevo}', 'Severe bradycardia at induction has been reported in Down syndrome.{l_sevo}'), 'mac mak inhalasyon gaz volatile'),
 ]),
 ('opioid', 'syringe', ('Opioidler', 'Opioids'), [
  I('Fentanil', 'Fentanyl', 'Fentanyl, Talinat', [
    D(('İndüksiyon ve idame IV', 'Induction and maintenance IV'), 2, 3, 'mcg', 'l_fen', a=(24, 156)),
    D(('İntraoperatif bolus IV', 'Intraoperative bolus IV'), 1, 2, 'mcg', 'espa'),
    D(('Derlenmede titrasyon IV', 'PACU titration IV'), 0.5, 1, 'mcg', 'espa'),
   ], ('FDA etiketinde <2 yaş için güvenlik ve etkinlik kanıtlanmamıştır.{l_fen}', 'The FDA label states safety and efficacy are not established under 2 years.{l_fen}')),
  I('Remifentanil', 'Remifentanil', 'Ultiva', [
    D(('İdame infüzyonu', 'Maintenance infusion'), 0.05, 1.3, 'mcg', 'l_remi', per='dk', a=(12, 156), note=('Başlangıç 0,25 µg/kg/dk; ek bolus 1 µg/kg.', 'Start at 0.25 µg/kg/min; supplemental bolus 1 µg/kg.')),
    D(('İdame infüzyonu (N₂O ile)', 'Maintenance infusion (with N₂O)'), 0.4, 1, 'mcg', 'l_remi', per='dk', a=(0, 2)),
    D(('İntraoperatif infüzyon (ESPA)', 'Intraoperative infusion (ESPA)'), 0.05, 0.3, 'mcg', 'espa', per='dk'),
   ]),
  I('Alfentanil', 'Alfentanil', 'Rapifen', [
    D(('İndüksiyon / analjezi bolus IV', 'Induction / analgesia bolus IV'), 10, 20, 'mcg', 'l_alf espa'),
    D(('Ek bolus IV', 'Supplemental bolus IV'), 5, 10, 'mcg', 'l_alf'),
    D(('İdame infüzyonu', 'Maintenance infusion'), 0.5, 2, 'mcg', 'l_alf', per='dk'),
   ], ('Dozlar büyük çocuk içindir. Üretici, yanıt çok değiştiğinden küçük çocuk için doz önermenin güç olduğunu, yenidoğanda daha düşük doz gerekebileceğini belirtir.{l_alf}', 'Doses are for older children. The manufacturer states that variable response makes dosing recommendations difficult in younger children and that neonates may need less.{l_alf}')),
  I('Sufentanil', 'Sufentanil', 'Sufenta', [
    D(('İntraoperatif bolus IV', 'Intraoperative bolus IV'), 0.5, 1, 'mcg', 'espa'),
    D(('İnfüzyon', 'Infusion'), 0.5, 1, 'mcg', 'espa', per='sa'),
    D(('Kalp cerrahisi indüksiyon IV', 'Cardiac surgery induction IV'), 10, 25, 'mcg', 'l_suf', a=(0, 144), note=('%100 oksijenle. Yalnız kardiyovasküler cerrahi dozudur.', 'With 100% oxygen. Cardiovascular surgery dose only.')),
   ]),
  I('Morfin', 'Morphine', 'Morfin', [
    D(('İntraoperatif / derlenmede titrasyon IV', 'Intraoperative / PACU titration IV'), 25, 100, 'mcg', 'espa'),
    D(('Postoperatif ağrı IV, 4 saatte bir', 'Postoperative pain IV, every 4 h'), 100, 200, 'mcg', 'l_morf', a=(12, 156)),
    D(('Sürekli infüzyon', 'Continuous infusion'), 10, 50, 'mcg', 'l_morfnz', per='sa', mx=4000),
    D(('IM / SC, 4–6 saatte bir', 'IM / SC, every 4–6 h'), 0.1, 0.2, 'mg', 'l_morfnz', mx=15),
   ], ('Birleşik Krallık ürün bilgisi <1 yaşta önermez; yenidoğanda aşırı dikkat, prematürede kontrendikedir.{l_morf,l_morfnz}', 'The UK product information does not recommend it under 1 year; extreme care in neonates, contraindicated in premature infants.{l_morf,l_morfnz}')),
  I('Petidin (meperidin)', 'Pethidine (meperidine)', 'Aldolan', [
    D(('Analjezi IM / SC, 3–4 saatte bir', 'Analgesia IM / SC, every 3–4 h'), 1.1, 1.8, 'mg', 'l_pet', note=('Etikette 0,5–0,8 mg/lb; erişkin dozunu aşmayın.', 'Label: 0.5–0.8 mg/lb; do not exceed the adult dose.')),
    D(('Tek doz IV', 'Single dose IV'), 0.5, 1, 'mg', 'sfai'),
   ], ('FDA etiketi <18 yaşta güvenlik ve etkinliği kanıtlanmış saymaz; yenidoğan ve küçük süt çocuğunda solunum depresyonuna duyarlılık artar.{l_pet}', 'The FDA label states safety and efficacy are not established under 18 years; neonates and young infants are more prone to respiratory depression.{l_pet}'), 'demerol dolantin'),
  I('Tramadol', 'Tramadol', 'Contramal, Tramtürk', [
    D(('IV / IM / SC tek doz', 'IV / IM / SC single dose'), 1, 2, 'mg', 'l_tra', a=(12, 156), note=('Günlük en çok 8 mg/kg ve 400 mg.', 'Daily maximum 8 mg/kg and 400 mg.')),
    D(('IV, 4–6 saatte bir', 'IV, every 4–6 h'), 1, 1.5, 'mg', 'espa'),
   ], ('Kaynaklar çelişir: Türkiye KÜB’ü 1–12 yaş için doz verir;{l_tra} FDA ise <12 yaşta ve tonsillektomi/adenoidektomi sonrası <18 yaşta kontrendike sayar.{f_tra} ESPA ondansetronla birlikte önermez.{espa}', 'Sources conflict: the Turkish SmPC gives a dose for 1–12 years;{l_tra} the FDA contraindicates it under 12 years, and under 18 years after tonsillectomy/adenoidectomy.{f_tra} ESPA advises against combining it with ondansetron.{espa}')),
 ]),
 ('nmb', 'activity', ('Kas gevşeticiler', 'Neuromuscular blockers'), [
  I('Rokuronyum', 'Rocuronium', 'Esmeron, Myocron', [
    D(('Entübasyon IV', 'Intubation IV'), 0.45, 0.6, 'mg', 'l_roc'),
    D(('Hızlı seri indüksiyon IV', 'Rapid sequence induction IV'), 1.2, None, 'mg', 'maz98', note=('26 çocukluk randomize çalışma; FDA etiketi çocukta hızlı seri için önermez.{l_roc}', 'Randomised study in 26 children; the FDA label does not recommend it for paediatric RSI.{l_roc}')),
    D(('İdame bolus IV', 'Maintenance bolus IV'), 0.15, None, 'mg', 'l_roc'),
    D(('İnfüzyon', 'Infusion'), 7, 10, 'mcg', 'l_roc', per='dk'),
   ]),
  I('Vekuronyum', 'Vecuronium', 'Norcuron, Blok-L', [
    D(('Entübasyon IV', 'Intubation IV'), 0.08, 0.1, 'mg', 'l_vec', a=(12, 204), note=('1–10 yaşta biraz daha yüksek başlangıç dozu ve daha sık ek doz gerekebilir.', 'Ages 1–10 may need a slightly higher initial dose and more frequent supplements.')),
    D(('İdame bolus IV', 'Maintenance bolus IV'), 0.01, 0.015, 'mg', 'l_vec', a=(12, 204)),
   ], ('7 hafta – 1 yaş arası daha duyarlıdır ve derlenme yaklaşık 1,5 kat uzar; <7 haftada veri yoktur.{l_vec}', 'From 7 weeks to 1 year sensitivity is higher and recovery about 1.5 times longer; not established under 7 weeks.{l_vec}')),
  I('Sisatrakuryum', 'Cisatracurium', 'Nimbex', [
    D(('Entübasyon IV', 'Intubation IV'), 0.15, None, 'mg', 'l_cis', a=(1, 24)),
    D(('Entübasyon IV', 'Intubation IV'), 0.1, 0.15, 'mg', 'l_cis', a=(24, 156)),
    D(('İnfüzyon', 'Infusion'), 1, 2, 'mcg', 'l_cis', per='dk', a=(24, 216), note=('3 µg/kg/dk ile başlanıp azaltılır.', 'Start at 3 µg/kg/min, then reduce.')),
   ]),
  I('Atrakuryum', 'Atracurium', 'Tracrium', [
    D(('Entübasyon IV', 'Intubation IV'), 0.3, 0.4, 'mg', 'l_atr', a=(1, 24)),
    D(('Entübasyon IV', 'Intubation IV'), 0.4, 0.5, 'mg', 'l_atr', a=(24, 216)),
    D(('İdame bolus IV', 'Maintenance bolus IV'), 0.08, 0.1, 'mg', 'l_atr', a=(1, 216)),
    D(('İnfüzyon', 'Infusion'), 5, 9, 'mcg', 'l_atr', per='dk', a=(24, 216)),
   ], ('Belirgin kardiyovasküler hastalıkta veya astım/histamin salınımı riskinde 0,3–0,4 mg/kg, 1 dakikada yavaş ya da bölünerek verilir.{l_atr}', 'With significant cardiovascular disease, asthma or histamine-release risk give 0.3–0.4 mg/kg slowly or divided over 1 min.{l_atr}')),
  I('Mivakuryum', 'Mivacurium', 'Mivacron', [
    D(('Entübasyon IV', 'Intubation IV'), 0.15, None, 'mg', 'l_miv', a=(2, 7)),
    D(('Entübasyon IV', 'Intubation IV'), 0.2, None, 'mg', 'l_miv', a=(7, 156)),
    D(('İdame bolus IV', 'Maintenance bolus IV'), 0.1, None, 'mg', 'l_miv', a=(2, 156)),
    D(('İnfüzyon', 'Infusion'), 11, 14, 'mcg', 'l_miv', per='dk', a=(2, 156)),
   ]),
  I('Süksinilkolin', 'Succinylcholine', 'Lysthenon', [
    D(('Acil entübasyon IV, süt çocuğu ve küçük çocuk', 'Emergency intubation IV, infant and small child'), 2, None, 'mg', 'l_sux'),
    D(('Acil entübasyon IV, büyük çocuk ve ergen', 'Emergency intubation IV, older child and adolescent'), 1, None, 'mg', 'l_sux'),
    D(('IM (damar yolu yoksa)', 'IM (no venous access)'), 3, 4, 'mg', 'l_sux', mx=150),
    D(('Laringospazm IV', 'Laryngospasm IV'), 0.1, 2, 'mg', 'spa'),
   ], ('Kutulu uyarı: tanı konmamış miyopatide hiperkalemik arrest. Çocukta yalnız acil entübasyon veya damar yolu yokken IM kullanım içindir.{l_sux}', 'Boxed warning: hyperkalaemic arrest in undiagnosed myopathy. In children reserve it for emergency intubation or IM use without venous access.{l_sux}'), 'suksametonyum süksametonyum suxamethonium'),
 ]),
 ('antidot', 'rotate-ccw', ('Geri döndürme ve antidotlar', 'Reversal and antidotes'), [
  I('Sugammadeks', 'Sugammadex', 'Bridion', [
    D(('Orta blok (T2 döndüğünde) IV', 'Moderate block (T2 reappeared) IV'), 2, None, 'mg', 'l_bri l_brius', a=(0, 216)),
    D(('Derin blok (1–2 PTC) IV', 'Deep block (1–2 PTC) IV'), 4, None, 'mg', 'l_bri l_brius', a=(0, 216)),
    D(('Entübe edilemeyen hastada acil IV', 'Emergency, cannot intubate IV'), 16, None, 'mg', 'spa', note=('SPA zor havayolu listesindendir; çocukta hızlı geri döndürme çalışılmamıştır.{l_brius}', 'From the SPA difficult airway checklist; immediate reversal has not been studied in children.{l_brius}')),
   ], ('Okunan Türkiye KÜB’ü (Sugaver) yalnız 2–17 yaşta 2 mg/kg verir ve <2 yaşta önermez;{l_britr} güncel Bridion belgeleri doğumdan itibaren kapsar.{l_bri,l_brius}', 'The Turkish SmPC read here (Sugaver) gives only 2 mg/kg at 2–17 years and does not recommend use under 2 years;{l_britr} current Bridion documents cover from birth.{l_bri,l_brius}')),
  I('Neostigmin', 'Neostigmine', 'Neostigmin', [
    D(('Blok geri döndürme IV', 'Reversal IV'), 0.03, 0.07, 'mg', 'l_neo', mx=5, note=('Kısa etkili ajanda ve T2 varken <0,04 mg/kg. Antikolinerjikle birlikte verin.', 'Under 0.04 mg/kg for shorter-acting agents or when T2 is present. Give with an anticholinergic.')),
    D(('Birlikte atropin IV', 'With atropine IV'), 15, None, 'mcg', 'l_neo'),
    D(('veya birlikte glikopirolat IV', 'or with glycopyrrolate IV'), 10, None, 'mcg', 'l_neo'),
   ]),
  I('Flumazenil', 'Flumazenil', 'Anexate', [
    D(('Benzodiazepin sedasyonunu geri döndürme IV', 'Reversal of benzodiazepine sedation IV'), 0.01, None, 'mg', 'l_flu', mx=0.2, a=(12, 216), note=('15 saniyede; 60 saniye arayla en çok 4 kez tekrarlanır.', 'Over 15 s; repeat at 60 s intervals up to 4 more times.')),
    D(('Toplam en yüksek doz', 'Maximum total dose'), 0.05, None, 'mg', 'l_flu', mx=1, a=(12, 216)),
   ]),
  I('Nalokson', 'Naloxone', 'Nalokson', [
    D(('Opioid aşırı dozu / yenidoğan IV', 'Opioid overdose / neonate IV'), 0.01, None, 'mg', 'l_nal', note=('Yanıt yoksa çocukta sonraki doz 0,1 mg/kg.', 'If no response in a child, the next dose may be 0.1 mg/kg.')),
    D(('Postoperatif solunum depresyonunda titrasyon IV', 'Titration for postoperative respiratory depression IV'), 1, 5, 'mcg', 'sfai', note=('Solunum düzelene kadar tekrarlanır.', 'Repeat until breathing recovers.')),
   ]),
  I('Dantrolen', 'Dantrolene', 'Dantrium, Ryanodex', [
    D(('Malign hipertermi IV', 'Malignant hyperthermia IV'), 2, 2.5, 'mg', 'emhg spa', note=('EMHG 10 dk’da bir 2–2,5; SPA 5 dk’da bir 2,5 mg/kg (10 mg/kg’a dek).', 'EMHG: 2–2.5 every 10 min; SPA: 2.5 mg/kg every 5 min (up to 10 mg/kg).')),
   ], None, 'mh malign hipertermi'),
  I('%20 lipid emülsiyonu', '20% lipid emulsion', 'Intralipid, SMOFlipid', [
    D(('LAST bolus IV', 'LAST bolus IV'), 1.5, None, 'mL', 'spa asra20', w=(0, 70)),
    D(('LAST infüzyon', 'LAST infusion'), 0.25, None, 'mL', 'spa asra20', per='dk', w=(0, 70), note=('Basınç düşük kalırsa 0,5’e çıkılır; ilk 30 dk’da toplam en çok 10 mL/kg (SPA).', 'Increase to 0.5 if pressure stays low; maximum 10 mL/kg in the first 30 min (SPA).')),
   ], None, 'last lokal anestezik toksisite'),
 ]),
 ('acil', 'siren', ('Acil ve resüsitasyon', 'Emergency and resuscitation'), [
  I('Adrenalin', 'Adrenaline (epinephrine)', 'Adrenalin', [
    D(('Kardiyak arrest IV / IO', 'Cardiac arrest IV / IO'), 10, None, 'mcg', 'aha25 erc25', mx=1000, note=('1:10.000 çözeltiden 0,1 mL/kg. AHA 3–5 dk, ERC 4 dk’da bir.', '0.1 mL/kg of 1:10,000. Every 3–5 min (AHA) or 4 min (ERC).')),
    D(('Arrest, trakeal tüpten', 'Arrest, via tracheal tube'), 100, None, 'mcg', 'aha20', note=('Yalnız IV/IO yol yoksa.', 'Only without IV/IO access.')),
    D(('Anafilaksi IM', 'Anaphylaxis IM'), 10, None, 'mcg', 'spa rcuk', mx=500, note=('5 dk sonra tekrarlanabilir.', 'May be repeated after 5 min.')),
    D(('Anafilaksi IM, yaşa göre sabit', 'Anaphylaxis IM, fixed by age'), 100, 150, 'mcg', 'rcuk', basis=S, a=(0, 6)),
    D(('Anafilaksi IM, yaşa göre sabit', 'Anaphylaxis IM, fixed by age'), 150, None, 'mcg', 'rcuk', basis=S, a=(6, 72)),
    D(('Anafilaksi IM, yaşa göre sabit', 'Anaphylaxis IM, fixed by age'), 300, None, 'mcg', 'rcuk', basis=S, a=(72, 144)),
    D(('Anafilaksi IM, yaşa göre sabit', 'Anaphylaxis IM, fixed by age'), 500, None, 'mcg', 'rcuk', basis=S, a=(144, 216)),
    D(('Anafilaksi / hipotansiyon IV bolus', 'Anaphylaxis / hypotension IV bolus'), 1, 10, 'mcg', 'spa', note=('LAST’ta ≤1 µg/kg.{asra20}', 'In LAST ≤1 µg/kg.{asra20}')),
    D(('İnfüzyon', 'Infusion'), 0.02, 1, 'mcg', 'spa', per='dk'),
   ]),
  I('Atropin', 'Atropine', 'Atropin', [
    D(('Vagal bradikardi IV / IO', 'Vagal bradycardia IV / IO'), 0.02, None, 'mg', 'aha25 erc25', mn=0.1, mx=0.5, note=('Bir kez tekrarlanabilir. Damar yolu yoksa 0,04 mg/kg IM (SPA).{spa}', 'May repeat once. 0.04 mg/kg IM without IV access (SPA).{spa}')),
    D(('Antisialog / antivagal IV', 'Antisialagogue / antivagal IV'), 0.01, 0.03, 'mg', 'l_atro'),
   ]),
  I('Glikopirolat', 'Glycopyrrolate', 'Robinul', [
    D(('Premedikasyon IM', 'Premedication IM'), 4, None, 'mcg', 'l_gly', note=('1 ay – 2 yaşta 9 µg/kg’a kadar gerekebilir.', 'Up to 9 µg/kg may be needed from 1 month to 2 years.')),
    D(('İntraoperatif IV', 'Intraoperative IV'), 4, None, 'mcg', 'l_gly', mx=100),
   ]),
  I('Defibrilasyon ve kardiyoversiyon', 'Defibrillation and cardioversion', '', [
    D(('Defibrilasyon, 1. şok (AHA)', 'Defibrillation, 1st shock (AHA)'), 2, None, 'J', 'aha25', note=('2. şok 4 J/kg, sonra ≥4 J/kg (en çok 10 J/kg veya erişkin dozu).', '2nd shock 4 J/kg, then ≥4 J/kg (max 10 J/kg or adult dose).')),
    D(('Defibrilasyon (ERC / RCUK)', 'Defibrillation (ERC / RCUK)'), 4, None, 'J', 'erc25 rcuk', mx=360),
    D(('Senkronize kardiyoversiyon, ilk', 'Synchronised cardioversion, first'), 1, None, 'J', 'rcuk', note=('Her denemede ikiye katlanır, en çok 4 J/kg.', 'Double at each attempt, up to 4 J/kg.')),
   ], None, 'sok şok defib shock'),
  I('Amiodaron', 'Amiodarone', 'Cordarone', [
    D(('Şoka dirençli VF / nVT IV / IO', 'Shock-refractory VF / pVT IV / IO'), 5, None, 'mg', 'aha25 erc25', mx=300, note=('Sonraki dozlar en çok 150 mg.', 'Later doses max 150 mg.')),
    D(('Nabızlı taşikardi, 20–60 dakikada IV', 'Tachycardia with a pulse, over 20–60 min IV'), 5, None, 'mg', 'spa'),
   ]),
  I('Lidokain (antiaritmik)', 'Lidocaine (antiarrhythmic)', 'Aritmal', [
    D(('VF / nVT IV / IO', 'VF / pVT IV / IO'), 1, None, 'mg', 'aha25 spa', mx=100),
   ], ('Lokal anestezik toksisitesine bağlı arrestte kullanmayın.{asra20}', 'Do not use in arrest due to local anaesthetic toxicity.{asra20}')),
  I('Adenozin', 'Adenosine', 'Adenosin', [
    D(('SVT, 1. doz hızlı IV', 'SVT, 1st dose rapid IV'), 0.1, None, 'mg', 'spa', mx=6),
    D(('SVT, 2. doz hızlı IV', 'SVT, 2nd dose rapid IV'), 0.2, None, 'mg', 'spa', mx=12, note=('RCUK: >1 ayda 0,1–0,2 mg/kg, sürerse 0,3 mg/kg.{rcuk}', 'RCUK: 0.1–0.2 mg/kg over 1 month of age, then 0.3 mg/kg if SVT persists.{rcuk}')),
   ]),
  I('Kalsiyum', 'Calcium', 'Kalsiyum glukonat %10, kalsiyum klorür %10', [
    D(('Glukonat, hiperkalemi IV', 'Gluconate, hyperkalaemia IV'), 60, 100, 'mg', 'spa', mx=3000, note=('%10 çözeltide 0,6–1 mL/kg. RCUK: 0,5 mL/kg, en çok 30 mL.{rcuk}', '0.6–1 mL/kg of 10%. RCUK: 0.5 mL/kg, max 30 mL.{rcuk}')),
    D(('Klorür, hiperkalemi IV (tercihen santral)', 'Chloride, hyperkalaemia IV (preferably central)'), 20, None, 'mg', 'spa'),
   ], ('ERC 2025 çocukta kardiyak arrest sırasında kalsiyum önermez.{erc25}', 'ERC 2025 advises against calcium during paediatric cardiac arrest.{erc25}')),
  I('Sodyum bikarbonat', 'Sodium bicarbonate', '%8,4 (1 mEq/mL)', [
    D(('Hiperkalemi / Na-kanal toksisitesi IV', 'Hyperkalaemia / Na-channel toxicity IV'), 1, 2, 'mEq', 'spa'),
   ], ('Arrestte rutin değildir.{aha25}', 'Not routine in cardiac arrest.{aha25}')),
  I('Magnezyum sülfat', 'Magnesium sulfate', 'Magnezyum sülfat %15', [
    D(('Torsades IV', 'Torsades IV'), 25, 50, 'mg', 'spa rcuk', mx=2000),
    D(('Dirençli bronkospazm, 20 dakikada IV', 'Refractory bronchospasm, over 20 min IV'), 50, 75, 'mg', 'spa', mx=2000),
   ]),
  I('Glukoz', 'Glucose', 'Dekstroz %10', [
    D(('Hipoglisemi, %10 dekstroz IV', 'Hypoglycaemia, 10% dextrose IV'), 2, None, 'mL', 'rcuk', note=('Yenidoğan canlandırmasında 2,5 mL/kg. 5–10 dk sonra kan şekerini ölçün.', '2.5 mL/kg at birth. Recheck glucose after 5–10 min.')),
   ], None, 'dekstroz dextrose'),
  I('İnsülin (hiperkalemi)', 'Insulin (hyperkalaemia)', 'Kristalize insülin', [
    D(('Regüler insülin IV', 'Regular insulin IV'), 0.1, None, 'U', 'spa erc25', mx=10),
    D(('Birlikte glukoz IV', 'With glucose IV'), 0.5, 1, 'g', 'spa'),
   ]),
  I('Kristaloid bolus', 'Crystalloid bolus', 'Dengeli kristaloid, %0,9 NaCl', [
    D(('Sıvı bolusu IV / IO', 'Fluid bolus IV / IO'), 10, None, 'mL', 'rcuk', note=('Her bolustan sonra yeniden değerlendirin. SPA anafilakside 10–30 mL/kg verir.{spa}', 'Reassess after each bolus. SPA gives 10–30 mL/kg in anaphylaxis.{spa}')),
   ], None, 'sıvı sivi fluid'),
  I('Traneksamik asit', 'Tranexamic acid', 'Transamin', [
    D(('Yükleme IV', 'Loading IV'), 10, 30, 'mg', 'txa19 spa'),
    D(('İnfüzyon', 'Infusion'), 5, 10, 'mg', 'txa19 spa', per='sa'),
   ]),
  I('Salbutamol', 'Salbutamol (albuterol)', 'Ventolin', [
    D(('Nebül', 'Nebulised'), 2.5, 5, 'mg', 'spa rcuk', basis=S, note=('20 dakikada bir tekrarlanabilir.', 'May be repeated every 20 min.')),
   ], None, 'bronkospazm astım'),
  I('Mannitol', 'Mannitol', 'Mannitol %20', [
    D(('KİBAS, 20 dakikada IV', 'Raised ICP, over 20 min IV'), 0.25, 1, 'g', 'spa'),
   ]),
  I('%3 NaCl', '3% saline', 'Hipertonik salin', [
    D(('KİBAS, 20 dakikada IV', 'Raised ICP, over 20 min IV'), 1, 5, 'mL', 'spa'),
    D(('KİBAS infüzyon', 'Raised ICP infusion'), 0.1, 2, 'mL', 'spa', per='sa'),
   ]),
  I('Furosemid', 'Furosemide', 'Lasix, Desal', [
    D(('Başlangıç IV / IM', 'Initial IV / IM'), 1, None, 'mg', 'l_fur', note=('Yanıt yoksa ≥2 saat sonra 1 mg/kg artırılır; >6 mg/kg önerilmez. Prematürede en çok 1 mg/kg/gün.', 'If needed increase by 1 mg/kg after ≥2 h; doses >6 mg/kg are not recommended. Preterm: max 1 mg/kg/day.')),
   ]),
 ]),
 ('vazo', 'heart-pulse', ('Vazoaktif ilaçlar', 'Vasoactive drugs'), [
  I('Noradrenalin', 'Noradrenaline (norepinephrine)', 'Steradin, Norepinefrin', [D(('İnfüzyon', 'Infusion'), 0.05, 2, 'mcg', 'spa', per='dk')]),
  I('Dopamin', 'Dopamine', 'Dopamin', [D(('İnfüzyon', 'Infusion'), 2, 20, 'mcg', 'spa', per='dk')]),
  I('Dobutamin', 'Dobutamine', 'Dobutamin', [D(('İnfüzyon', 'Infusion'), 2, 20, 'mcg', 'l_dob', per='dk', note=('5 µg/kg/dk ile başlanır; ≥7,5’te taşikardi artar.', 'Start at 5 µg/kg/min; tachycardia increases from 7.5.'))]),
  I('Milrinon', 'Milrinone', 'Primacor', [
    D(('Yükleme, 30–60 dakikada IV', 'Loading over 30–60 min IV'), 50, 75, 'mcg', 'l_mil'),
    D(('İnfüzyon', 'Infusion'), 0.25, 0.75, 'mcg', 'l_mil', per='dk')],
    ('Böbrek yetmezliği olan çocukta veri olmadığından önerilmez.{l_mil}', 'Not recommended in children with renal impairment (no data).{l_mil}')),
  I('Efedrin', 'Ephedrine', 'Efedrin', [
    D(('İndüksiyon sonrası hipotansiyon IV', 'Post-induction hypotension IV'), 1.2, None, 'mg', 'efe23', a=(0, 6), note=('119 bebeklik doz bulma çalışması; başarı %65,5.', 'Dose-finding trial in 119 infants; success rate 65.5%.')),
    D(('Bolus IV (SPA)', 'Bolus IV (SPA)'), 0.1, None, 'mg', 'spa', mx=10, note=('SPA bu dozu uyarılmış potansiyel kaybında kan basıncını yükseltmek için verir.', 'SPA gives this dose to raise blood pressure when evoked potentials are lost.'))]),
  I('Fenilefrin', 'Phenylephrine', 'Fenilefrin', [
    D(('Bolus IV', 'Bolus IV'), 1, 20, 'mcg', 'spa'),
    D(('İnfüzyon', 'Infusion'), 0.1, 2, 'mcg', 'spa', per='dk')]),
  I('Vazopressin', 'Vasopressin', 'Empressin', [D(('Dirençli anafilaksi IV bolus', 'Refractory anaphylaxis IV bolus'), 10, None, 'mU', 'spa')]),
  I('Esmolol', 'Esmolol', 'Brevibloc', [
    D(('Yükleme, 5 dakikada IV', 'Loading over 5 min IV'), 100, 500, 'mcg', 'spa'),
    D(('İnfüzyon', 'Infusion'), 25, 300, 'mcg', 'spa', per='dk')]),
  I('Labetalol', 'Labetalol', 'Trandate', [D(('Akut hipertansiyon IV, 10 dk’da bir', 'Acute hypertension IV, every 10 min'), 0.2, 1, 'mg', 'spa')]),
  I('Hidralazin', 'Hydralazine', '', [D(('Akut hipertansiyon IV', 'Acute hypertension IV'), 0.1, 0.2, 'mg', 'spa')]),
  I('Nikardipin', 'Nicardipine', '', [D(('İnfüzyon', 'Infusion'), 0.5, 5, 'mcg', 'spa', per='dk')]),
  I('Nitrogliserin', 'Nitroglycerin', 'Perlinganit', [D(('İnfüzyon', 'Infusion'), 0.5, 5, 'mcg', 'spa', per='dk')]),
  I('Sodyum nitroprussid', 'Sodium nitroprusside', 'Nipruss', [D(('İnfüzyon', 'Infusion'), 0.5, 10, 'mcg', 'spa', per='dk')]),
 ]),
 ('nobet', 'brain', ('Nöbet tedavisi', 'Seizure treatment'), [
  I('Midazolam (nöbet)', 'Midazolam (seizure)', 'Dormicum', [
    D(('IV / IO', 'IV / IO'), 0.15, None, 'mg', 'rcuk', mx=10),
    D(('IM', 'IM'), 0.2, None, 'mg', 'rcuk cse17', mx=10),
    D(('Bukkal', 'Buccal'), 0.3, None, 'mg', 'rcuk', mx=10)]),
  I('Diazepam', 'Diazepam', 'Diazem', [
    D(('IV / IO, 2–5 dakikada', 'IV / IO over 2–5 min'), 0.15, 0.2, 'mg', 'cse17', mx=10),
    D(('Rektal', 'Rectal'), 0.5, None, 'mg', 'rcuk cse17', mx=20)]),
  I('Lorazepam', 'Lorazepam', 'Ativan', [D(('IV / IO', 'IV / IO'), 0.1, None, 'mg', 'rcuk', mx=4, note=('10 dakika sonra tekrarlanabilir.', 'Can be repeated after 10 min.'))]),
  I('Levetirasetam', 'Levetiracetam', 'Keppra', [D(('Status epileptikus IV', 'Status epilepticus IV'), 40, 60, 'mg', 'rcuk', mx=4500)]),
  I('Fenitoin', 'Phenytoin', 'Epanutin, Epdantoin', [D(('20 dakikada IV', 'IV over 20 min'), 20, None, 'mg', 'rcuk', mx=1500)], ('EKG izlemiyle verin.{rcuk}', 'Give with ECG monitoring.{rcuk}')),
  I('Fenobarbital', 'Phenobarbital', 'Luminal', [D(('Yavaş IV, en çok 1 mg/kg/dk', 'Slow IV, at most 1 mg/kg/min'), 20, None, 'mg', 'rcuk cse17', mx=1000)]),
  I('Valproat', 'Valproate', 'Depakin', [D(('IV', 'IV'), 40, None, 'mg', 'rcuk', mx=3000)]),
 ]),
 ('antiemetik', 'shield-check', ('Antiemetikler', 'Antiemetics'), [
  I('Ondansetron', 'Ondansetron', 'Zofran, Zofer', [D(('Bulantı-kusma profilaksisi IV', 'PONV prophylaxis IV'), 0.05, 0.1, 'mg', 'ponv l_ond', mx=4, a=(1, 216))]),
  I('Deksametazon (antiemetik)', 'Dexamethasone (antiemetic)', 'Dekort, Onadron', [D(('Bulantı-kusma profilaksisi IV', 'PONV prophylaxis IV'), 0.15, None, 'mg', 'ponv', mx=5)]),
  I('Granisetron', 'Granisetron', 'Kytril', [D(('Bulantı-kusma profilaksisi IV', 'PONV prophylaxis IV'), 40, None, 'mcg', 'ponv', mx=600)]),
  I('Tropisetron', 'Tropisetron', 'Navoban', [D(('Bulantı-kusma profilaksisi IV', 'PONV prophylaxis IV'), 0.1, None, 'mg', 'ponv', mx=2)]),
  I('Palonosetron', 'Palonosetron', 'Aloxi', [D(('Bulantı-kusma profilaksisi IV', 'PONV prophylaxis IV'), 0.5, 1.5, 'mcg', 'ponv')]),
  I('Metoklopramid', 'Metoclopramide', 'Metpamid', [D(('IV, günde en çok 3 kez', 'IV, up to 3 times daily'), 0.1, 0.15, 'mg', 'l_met', mx=10, a=(12, 216), note=('Günlük en çok 0,5 mg/kg.', 'Daily maximum 0.5 mg/kg.'))],
    ('<1 yaşta kontrendikedir (ekstrapiramidal yan etki).{l_met}', 'Contraindicated under 1 year (extrapyramidal effects).{l_met}')),
  I('Droperidol', 'Droperidol', 'Droperidol', [D(('Bulantı-kusma profilaksisi IV', 'PONV prophylaxis IV'), 10, 15, 'mcg', 'ponv', mx=1250)], ('FDA kutulu uyarısı vardır (QT uzaması).{ponv}', 'Carries an FDA boxed warning (QT prolongation).{ponv}')),
  I('Dimenhidrinat', 'Dimenhydrinate', 'Dramamine', [D(('Bulantı-kusma profilaksisi', 'PONV prophylaxis'), 0.5, None, 'mg', 'ponv', mx=25)]),
  I('Aprepitant', 'Aprepitant', 'Emend', [D(('Bulantı-kusma profilaksisi', 'PONV prophylaxis'), 3, None, 'mg', 'ponv', mx=125)]),
 ]),
 ('steroid', 'layers', ('Steroidler', 'Corticosteroids'), [
  I('Deksametazon', 'Dexamethasone', 'Dekort, Onadron', [
    D(('Krup', 'Croup'), 0.15, 0.6, 'mg', 'croup', note=('0,15 mg/kg, standart 0,6 mg/kg kadar etkili olabilir.', '0.15 mg/kg may be as effective as the standard 0.6 mg/kg.')),
    D(('Bronkospazm IV', 'Bronchospasm IV'), 0.15, 0.25, 'mg', 'spa', mx=16)]),
  I('Metilprednizolon', 'Methylprednisolone', 'Prednol-L', [
    D(('Bronkospazm IV, entübe değil', 'Bronchospasm IV, not intubated'), 1, None, 'mg', 'spa', mx=60),
    D(('Bronkospazm IV, entübe', 'Bronchospasm IV, intubated'), 2, None, 'mg', 'spa', mx=60),
    D(('Anafilaksi IV', 'Anaphylaxis IV'), 2, None, 'mg', 'spa', mx=100),
    D(('Genel başlangıç, m² ile (3–4 doza bölünür)', 'General initial dose by m² (in 3–4 doses)'), 3.2, 48, 'mg', 'l_mp', per='gun', basis='m2', note=('Kiloyla karşılığı 0,11–1,6 mg/kg/gün.', 'Equals 0.11–1.6 mg/kg/day.'))],
    ('Benzil alkol içeren çözücü yenidoğanda kullanılmaz.{l_mp}', 'Benzyl alcohol diluent must not be used in neonates.{l_mp}')),
  I('Hidrokortizon', 'Hydrocortisone', 'Solu-Cortef, Hidrokortizon', [
    D(('Adrenal kriz bolus IV, m² ile', 'Adrenal crisis bolus IV, by m²'), 50, 100, 'mg', 'pai16', basis='m2', mx=100, note=('Üst sınır kılavuzdaki erişkin dozudur. Ardından 50–100 mg/m²/gün.', 'The cap is the adult dose in the guideline. Then 50–100 mg/m²/day.')),
    D(('Majör cerrahi stres dozu IV, m² ile', 'Major surgery stress dose IV, by m²'), 50, None, 'mg', 'pai16', basis='m2', mx=100),
    D(('Sonraki 24 saat, 6 saatte bire bölünür', 'Following 24 h, divided every 6 h'), 50, 100, 'mg', 'pai16', per='gun', basis='m2'),
    D(('Adrenal yetmezlikte indüksiyonda IV', 'At induction in adrenal insufficiency IV'), 2, None, 'mg', 'wood20'),
    D(('Akut astım IV, 4 saatte bir', 'Acute asthma IV, every 4 h'), 4, None, 'mg', 'rcuk'),
    D(('Genel başlangıç, m² ile (3–4 doza bölünür)', 'General initial dose by m² (in 3–4 doses)'), 20, 240, 'mg', 'l_hc', per='gun', basis='m2', note=('Kiloyla karşılığı 0,56–8 mg/kg/gün.', 'Equals 0.56–8 mg/kg/day.'))]),
  I('Prednizolon', 'Prednisolone', 'Deltacortril', [
    D(('Akut astım oral', 'Acute asthma oral'), 20, None, 'mg', 'rcuk', basis=S, a=(24, 72)),
    D(('Akut astım oral', 'Acute asthma oral'), 30, 40, 'mg', 'rcuk', basis=S, a=(72, 216))]),
 ]),
 ('nsaii', 'thermometer', ('Parasetamol ve NSAİİ', 'Paracetamol and NSAIDs'), [
  I('Parasetamol', 'Paracetamol (acetaminophen)', 'Parol, Perfalgan, Paracerol', [
    D(('IV, 15 dakikada (≤10 kg)', 'IV over 15 min (≤10 kg)'), 7.5, None, 'mg', 'l_par espa', w=(0, 10), note=('En az 4 saat ara, günde en çok 4 doz ve 30 mg/kg.', 'At least 4 h apart, max 4 doses and 30 mg/kg per day.')),
    D(('IV, 15 dakikada (>10–50 kg)', 'IV over 15 min (>10–50 kg)'), 15, None, 'mg', 'l_par espa', w=(10, 50), note=('Günde en çok 60 mg/kg; ≤33 kg’da 2 g, 33–50 kg’da 3 g.', 'Daily max 60 mg/kg; 2 g up to 33 kg, 3 g at 33–50 kg.')),
    D(('Oral, 6 saatte bir', 'Oral, every 6 h'), 10, 15, 'mg', 'espa'),
    D(('Rektal tek yükleme (<10 kg)', 'Rectal single loading (<10 kg)'), 15, None, 'mg', 'espa', w=(0, 9.99)),
    D(('Rektal tek yükleme (≥10 kg)', 'Rectal single loading (≥10 kg)'), 20, 40, 'mg', 'espa', w=(9.99, 50))],
    ('10 mg/mL çözeltide mg ile mL’yi karıştırmayın (10 kat doz hatası). <32 hafta prematürede önerilmez.{l_par}', 'Do not confuse mg and mL with the 10 mg/mL solution (tenfold error). Not recommended in preterm infants under 32 weeks.{l_par}')),
  I('İbuprofen', 'Ibuprofen', 'Dolven, Brufen, Intrafen', [
    D(('Oral / rektal, 8 saatte bir', 'Oral / rectal, every 8 h'), 10, None, 'mg', 'espa'),
    D(('IV tek doz, ≥10 dakikada', 'IV single dose over ≥10 min'), 10, None, 'mg', 'l_ibu', mx=100, a=(3, 6)),
    D(('IV, 4–6 saatte bir, ≥10 dakikada', 'IV every 4–6 h over ≥10 min'), 10, None, 'mg', 'l_ibu', mx=400, a=(6, 144), note=('Günlük en çok 40 mg/kg veya 2400 mg.', 'Daily maximum 40 mg/kg or 2400 mg.'))]),
  I('Ketorolak', 'Ketorolac', 'Toradol', [
    D(('IV tek doz', 'IV single dose'), 0.5, None, 'mg', 'l_keto', mx=15, a=(24, 204)),
    D(('IM tek doz', 'IM single dose'), 1, None, 'mg', 'l_keto', mx=30, a=(24, 204)),
    D(('IV, 6 saatte bir, ≤48 saat', 'IV every 6 h, ≤48 h'), 0.15, 0.2, 'mg', 'espa', mx=10)],
    ('Tonsillektomide kanama riskini gözetin.{l_keto}', 'Consider bleeding risk after tonsillectomy.{l_keto}')),
  I('Diklofenak', 'Diclofenac', 'Voltaren, Dikloron', [D(('Oral / rektal, 8 saatte bir', 'Oral / rectal, every 8 h'), 1, None, 'mg', 'espa')]),
  I('Naproksen', 'Naproxen', 'Naprosyn, Apranax', [D(('Rektal, 12 saatte bir', 'Rectal, every 12 h'), 5, 7.5, 'mg', 'espa')]),
  I('Metamizol', 'Metamizole (dipyrone)', 'Novalgin', [
    D(('IV / IM tek doz', 'IV / IM single dose'), 8, 16, 'mg', 'l_nov', a=(3, 180), note=('IV en çok 1 mL/dk. Günde en çok 4 doz.', 'IV at most 1 mL/min. Up to 4 doses daily.')),
    D(('IV, 8 saatte bir', 'IV every 8 h'), 10, 15, 'mg', 'espa')],
    ('<3 ayda, hipotansiyonda, G6PD eksikliğinde ve kemik iliği baskılanmasında kontrendikedir.{l_nov}', 'Contraindicated under 3 months, in hypotension, G6PD deficiency and bone marrow impairment.{l_nov}'), 'dipiron'),
  I('Deksketoprofen', 'Dexketoprofen', 'Arveles, Ketesse', [], ('Pediatrik doz yok: çocuk ve ergende çalışılmamıştır, KÜB 18 yaş altında kullanılmamasını belirtir.{l_arv}', 'No paediatric dose: not studied in children or adolescents; the Turkish SmPC states it must not be used under 18 years.{l_arv}')),
 ]),
 ('alerji', 'pill', ('Antihistaminik ve mide koruyucu', 'Antihistamines and acid suppression'), [
  I('Feniramin', 'Pheniramine', 'Avil, Fenamed (22,75 mg/mL)', [
    D(('IM, günde 1–2 kez', 'IM, once or twice daily'), 0.4, 1, 'mL', 'l_avil', basis=S, a=(12, 48), note=('Yaklaşık 9–23 mg.', 'About 9–23 mg.')),
    D(('IM, günde 1–2 kez', 'IM, once or twice daily'), 0.8, 2, 'mL', 'l_avil', basis=S, a=(48, 216), note=('Yaklaşık 18–45,5 mg.', 'About 18–45.5 mg.'))],
    ('Doz kiloya göre değil yaşa göredir. <1 yaşta ve astım dahil alt solunum yolu hastalığında kontrendikedir.{l_avil}', 'Dosed by age, not weight. Contraindicated under 1 year and in lower respiratory disease including asthma.{l_avil}')),
  I('Difenhidramin', 'Diphenhydramine', 'Benadryl', [
    D(('Anafilaksi IV', 'Anaphylaxis IV'), 1, None, 'mg', 'spa', mx=50, a=(1, 216)),
    D(('Günlük toplam, m² ile (4 doza bölünür)', 'Daily total by m² (in 4 doses)'), 150, None, 'mg', 'l_dph', per='gun', basis='m2', mx=300, a=(1, 216), note=('Kiloyla karşılığı 5 mg/kg/gün.', 'Equals 5 mg/kg/day.'))],
    ('Yenidoğan ve prematürede kontrendikedir.{l_dph}', 'Contraindicated in neonates and premature infants.{l_dph}')),
  I('Famotidin', 'Famotidine', 'Famodin, Famoser', [D(('Anafilaksi IV', 'Anaphylaxis IV'), 0.25, None, 'mg', 'spa', mx=20)]),
  I('Pantoprazol', 'Pantoprazole', 'Panto, Pantpas, Controloc', [
    D(('IV günde bir (<12,5 kg)', 'IV once daily (<12.5 kg)'), 0.8, None, 'mg', 'l_pan', a=(3, 12), w=(0, 12.49)),
    D(('IV günde bir (≥12,5 kg)', 'IV once daily (≥12.5 kg)'), 10, None, 'mg', 'l_pan', basis=S, a=(3, 12), w=(12.49, 200)),
    D(('IV günde bir (≤15 kg)', 'IV once daily (≤15 kg)'), 10, None, 'mg', 'l_pan', basis=S, a=(12, 216), w=(0, 15)),
    D(('IV günde bir (>15–40 kg)', 'IV once daily (>15–40 kg)'), 20, None, 'mg', 'l_pan', basis=S, a=(12, 216), w=(15, 40)),
    D(('IV günde bir (>40 kg)', 'IV once daily (>40 kg)'), 40, None, 'mg', 'l_pan', basis=S, a=(12, 216), w=(40, 200))],
    ('Dozlar eroziv özofajitli GÖRH içindir, 15 dakikalık infüzyon, en çok 7 gün; <3 ayda veri yoktur.{l_pan}', 'Doses are for GERD with erosive oesophagitis, as a 15 min infusion for up to 7 days; not established under 3 months.{l_pan}'), 'pantoprozol protonix'),
  I('Esomeprazol', 'Esomeprazole', 'Nexium', [
    D(('IV günde bir', 'IV once daily'), 0.5, None, 'mg', 'l_eso', a=(1, 12)),
    D(('IV günde bir (<55 kg)', 'IV once daily (<55 kg)'), 10, None, 'mg', 'l_eso', basis=S, a=(12, 216), w=(0, 54.99)),
    D(('IV günde bir (≥55 kg)', 'IV once daily (≥55 kg)'), 20, None, 'mg', 'l_eso', basis=S, a=(12, 216), w=(54.99, 200))],
    ('Dozlar eroziv özofajitli GÖRH içindir; 10–30 dakikada, en çok 10 gün.{l_eso}', 'Doses are for GERD with erosive oesophagitis; over 10–30 min for up to 10 days.{l_eso}')),
 ]),
 ('lokal', 'target', ('Lokal anestezikler', 'Local anaesthetics'), [
  I('Bupivakain / levobupivakain', 'Bupivacaine / levobupivacaine', 'Marcaine, Chirocaine', [
    D(('Üst sınır: infiltrasyon, periferik blok (%0,25)', 'Maximum: infiltration, peripheral block (0.25%)'), 2.5, None, 'mg', 'espa'),
    D(('Üst / alt ekstremite bloğu', 'Upper / lower limb block'), 0.5, 1.5, 'mg', 'esra bjae'),
    D(('Kaudal (%0,25)', 'Caudal (0.25%)'), 1, None, 'mL', 'espa', note=('ESPA hacmidir (2,5 mg/kg). ASRA/ESRA tablosu levobupivakain için 0,5–1,2 mg/kg verir.{bjae}', 'ESPA volume (2.5 mg/kg). The ASRA/ESRA table gives 0.5–1.2 mg/kg for levobupivacaine.{bjae}')),
    D(('Spinal, %0,5 bupivakain (<5 kg)', 'Spinal, 0.5% bupivacaine (<5 kg)'), 1, None, 'mg', 'bjae esra', w=(0, 4.99)),
    D(('Spinal, %0,5 bupivakain (5–15 kg)', 'Spinal, 0.5% bupivacaine (5–15 kg)'), 0.4, None, 'mg', 'bjae', w=(4.99, 15)),
    D(('Spinal, %0,5 bupivakain (>15 kg)', 'Spinal, 0.5% bupivacaine (>15 kg)'), 0.3, None, 'mg', 'bjae', w=(15, 200))]),
  I('Ropivakain', 'Ropivacaine', 'Naropin', [
    D(('Üst sınır: infiltrasyon, periferik blok (%0,2)', 'Maximum: infiltration, peripheral block (0.2%)'), 3, None, 'mg', 'espa'),
    D(('Üst / alt ekstremite bloğu', 'Upper / lower limb block'), 0.5, 1.5, 'mg', 'esra bjae'),
    D(('Kaudal (%0,2)', 'Caudal (0.2%)'), 1, None, 'mL', 'espa', note=('ESPA hacmidir (2 mg/kg). ASRA/ESRA tablosu 0,5–1,2 mg/kg verir.{bjae}', 'ESPA volume (2 mg/kg). The ASRA/ESRA table gives 0.5–1.2 mg/kg.{bjae}'))]),
  I('Lidokain (lokal anestezi)', 'Lidocaine (local anaesthesia)', 'Jetokain, Aritmal', [
    D(('Üst sınır, adrenalinsiz', 'Maximum, plain'), 4.5, None, 'mg', 'l_lid', mx=300),
    D(('Üst sınır, adrenalinli', 'Maximum, with adrenaline'), 7, None, 'mg', 'l_lid')]),
 ]),
]

BIRIM = {'mcg': 'µg', 'U': ('Ü', 'U'), 'mU': ('mÜ', 'mU')}
PER = {'dk': ('dk', 'min'), 'sa': ('sa', 'h'), 'gun': ('gün', 'day')}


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

    def num(v):
        s = f'{v:g}'
        return s if en else s.replace('.', ',')

    birim = lambda u: pick(BIRIM.get(u, u))

    def miktar(v, u):
        """mutlak sınır metni: büyük µg/mg değerleri mg/g olarak yazılır"""
        if u == 'mcg' and v >= 1000:
            v, u = v / 1000, 'mg'
        if u == 'mg' and v >= 1000:
            v, u = v / 1000, 'g'
        return f'{num(v)} {birim(u)}'

    def yas(a):
        def f(m):
            return f'{m} {L("ay", "mo")}' if m < 24 and m != 12 else f'{m // 12} {L("yaş", "y")}'
        lo, hi = a
        if lo == 0:
            return f'<{f(hi)}'
        if hi >= 192:
            return f'≥{f(lo)}'
        return f'{f(lo)} – <{f(hi)}'

    def lit(d):
        v = num(d['lo']) + (f'–{num(d["hi"])}' if d['hi'] is not None else '')
        if d['unit'] == '%':
            return f'<b>{v}%</b>' if en else f'<b>%{v}</b>'
        s = f'<b>{v}</b> {birim(d["unit"])}' + {'kg': '/kg', 'm2': '/m²', S: ''}[d['basis']] + (f'/{pick(PER[d["per"]])}' if d['per'] else '')
        sn = []
        if d['mn'] is not None:
            sn.append(L('en az ', 'min ') + miktar(d['mn'], d['unit']))
        if d['mx'] is not None:
            sn.append(L('en çok ', 'max ') + miktar(d['mx'], d['unit']) + (f'/{pick(PER[d["per"]])}' if d['per'] else ''))
        return s + (f' <i>({", ".join(sn)})</i>' if sn else '')

    def satir(d):
        at = dict(b=d['basis'], u=d['unit'], lo=d['lo'], hi=d['hi'], per=d['per'] or None, mn=d['mn'], mx=d['mx'],
                  a0=d['a'] and d['a'][0], a1=d['a'] and d['a'][1], w0=d['w'] and d['w'][0], w1=d['w'] and d['w'][1])
        attrs = ''.join(f' data-{k}="{v:g}"' if isinstance(v, (int, float)) else f' data-{k}="{v}"' for k, v in at.items() if v is not None)
        cip = f'<span class="pd-yas">{E(yas(d["a"]))}</span>' if d['a'] else ''
        return (f'<li class="pd-r"{attrs}><div class="pd-u">{E(pick(d["use"]))} {cip}</div>'
                f'<div class="pd-l">{lit(d)}{sup(d["refs"])}</div>'
                f'<div class="pd-s"><span class="sr-only">{L("Bu hasta için: ", "For this patient: ")}</span><output>—</output></div>'
                + (f'<p class="pd-n">{cite(pick(d["note"]))}</p>' if d['note'] else '') + '</li>')

    def kart(d):
        q = E(' '.join([d['ad'][0], d['ad'][1], d['marka'], d['ara']]))
        marka = ', '.join(m for m in d['marka'].split(', ') if m not in d['ad'])  # adla aynı olan tekrarlanmaz
        return (f'<details class="pd-i" data-q="{q}"><summary><h3>{E(pick(d["ad"]))}</h3>' + (f'<span>{E(marka)}</span>' if marka else '') + icon('chevron-down') + '</summary><div class="pd-ic">'
                + (f'<ul>{"".join(satir(r) for r in d["rows"])}</ul>' if d['rows'] else '')
                + (f'<p class="pd-w">{icon("triangle-alert")}<span>{cite(pick(d["uyari"]))}</span></p>' if d['uyari'] else '') + '</div></details>')

    root = '../'
    title = L('Pediatrik İlaç Dozları', 'Paediatric Drug Doses')
    lead = L('Anestezi, acil, antiemetik, steroid ve analjezik ilaçların çocuk dozları: kilo, yaş ve boyu girin, her ilacın dozu kiloya ya da vücut yüzey alanına göre hesaplansın.',
             'Paediatric doses of anaesthetic, emergency, antiemetic, steroid and analgesic drugs: enter weight, age and height, and each dose is calculated by weight or body surface area.')
    bolum = ''.join(
        f'<section class="pd-g" aria-labelledby="{g}"><h2 id="{g}">{icon(ik)}{E(pick(ad))}</h2><div class="pd-liste">{"".join(kart(x) for x in ils)}</div></section>' for g, ik, ad, ils in GRUPLAR)
    toc = ''.join(f'<a class="sss-chip" href="#{g}">{icon(ik)}<span>{E(pick(ad))}</span></a>' for g, ik, ad, _ in GRUPLAR)
    m2not = cite(L('Vücut yüzey alanı boy girilince Mosteller formülüyle,{most} boy yoksa yalnız kilodan Costeff formülüyle{cost} hesaplanır.', 'Body surface area uses the Mosteller formula when height is entered{most} and the weight-only Costeff formula otherwise.{cost}'))
    refs = ''
    for i, k in enumerate(used):
        t, u, pm = REF[k]
        doi = u.startswith('10.')
        refs += (f'<li id="k{i + 1}"><span class="n">{i + 1}</span><span>{E(t)}<br><a class="verify" href="{E("https://doi.org/" + u if doi else u)}" target="_blank" rel="noopener noreferrer">{E("DOI: " + u) if doi else L("Belgeyi aç", "Open document")}</a>'
                 + (f' · <a class="verify" href="https://pubmed.ncbi.nlm.nih.gov/{pm}/" target="_blank" rel="noopener noreferrer">PMID: {pm}</a>' if pm else '') + '</span></li>')
    body = f"""    <div id="pd" class="last pd">
      <form class="pd-bar" id="pd-form" aria-label="{L('Hasta bilgileri', 'Patient details')}" autocomplete="off">
        <div class="pd-f"><label for="pd-kg">{L('Kilo', 'Weight')} <i>kg</i></label><input id="pd-kg" type="text" inputmode="decimal" maxlength="6" placeholder="{L('ör. 12', 'e.g. 12')}"></div>
        <div class="pd-f pd-fy"><label for="pd-yas">{L('Yaş', 'Age')}</label><span><input id="pd-yas" type="text" inputmode="decimal" maxlength="5" placeholder="{L('ör. 2', 'e.g. 2')}"><select id="pd-yb" aria-label="{L('Yaş birimi', 'Age unit')}"><option value="12">{L('yıl', 'yr')}</option><option value="1">{L('ay', 'mo')}</option><option value="0.032854">{L('gün', 'days')}</option></select></span></div>
        <div class="pd-f"><label for="pd-boy">{L('Boy', 'Height')} <i>cm</i></label><input id="pd-boy" type="text" inputmode="decimal" maxlength="5" placeholder="{L('ör. 88', 'e.g. 88')}"></div>
        <div class="pd-f pd-m2"><span><span class="pd-uz">{L('Yüzey alanı', 'Surface area')} </span>m²</span><output id="pd-m2" for="pd-kg pd-boy">—</output></div>
        <p class="pd-uy" id="pd-uy" role="status" hidden></p>
      </form>
      <div class="pd-ara">{icon('search')}<label class="sr-only" for="pd-q">{L('İlaç ara', 'Search drugs')}</label><input id="pd-q" type="search" placeholder="{L('İlaç veya piyasa adı ara: Contramal, Avil, Precedex…', 'Search a drug or brand: Contramal, Avil, Precedex…')}" autocomplete="off" spellcheck="false"></div>
      <nav class="sss-toc last-toc" aria-label="{L('İlaç grupları', 'Drug groups')}">{toc}</nav>
      <aside class="callout warn"><strong>{L('Vermeden önce ikinci kişiyle doğrulayın.', 'Double-check with a second person before giving.')}</strong> {L('Bu sayfa sağlık çalışanları için karar desteğidir. Dozlar sağlıklı çocuk içindir; prematürelik, organ yetmezliği, obezite ve birlikte verilen ilaçlar dozu değiştirir. Eldeki ampulün derişimini ve kurum protokolünü esas alın.', 'This page is decision support for healthcare professionals. Doses assume a healthy child; prematurity, organ failure, obesity and co-administered drugs change them. Rely on the concentration of the ampoule in hand and your local protocol.')}</aside>
      {bolum}
      <p class="empty-t" id="pd-bos" role="status" hidden>{L('Bu adla ilaç bulunamadı.', 'No drug found with that name.')}</p>
      <section class="card prose" aria-labelledby="yontem">
        <h2 id="yontem">{L('Hesap nasıl yapılır?', 'How is it calculated?')}</h2>
        <ul>
          <li>{L('Literatür dozu girilen kilo veya yüzey alanıyla çarpılır; sonuç kaynaktaki en yüksek dozu aşmaz.', 'The published dose is multiplied by weight or surface area; the result never exceeds the maximum in the source.')}</li>
          <li>{m2not}</li>
          <li>{L('Yaş etiketi olan satırlar yalnız yaş girilince ve hasta o yaştaysa hesaplanır; uymayan satırlar soluklaşır.', 'Rows with an age label are calculated only once age is entered and the patient is in that range; rows that do not apply are dimmed.')}</li>
          <li>{L('“En çok” yazmayan satırda kaynak mutlak üst sınır vermemiştir; büyük çocukta erişkin dozunu aşmayın.', 'Rows without “max” have no absolute limit in the source; do not exceed the adult dose in larger children.')}</li>
          <li>{L('Piyasa adları tanımayı kolaylaştırmak içindir; ürünün Türkiye’de şu an bulunduğunu göstermez.', 'Brand names are for recognition only and do not indicate current availability.')}</li>
        </ul>
        <p>{L('İlgili sayfalar:', 'Related pages:')} <a href="{root}kilavuzlar/pediatrik-intraoperatif-arrest/">{L('Pediatrik intraoperatif arrest', 'Paediatric intraoperative arrest')}</a> · <a href="{root}rejyonel/last-protokolu/">{L('LAST protokolü', 'LAST protocol')}</a> · <a href="{root}kilavuzlar/malign-hipertermi/">{L('Malign hipertermi', 'Malignant hyperthermia')}</a></p>
      </section>
      <section class="card prose" aria-labelledby="kaynaklar">
        <h2 id="kaynaklar">{L('Kaynaklar', 'References')}</h2>
        <details class="pd-kay" id="pd-kay"><summary>{L(f'{len(used)} kaynağı göster', f'Show {len(used)} references')}{icon('chevron-down')}</summary><ol class="ref-list">{refs}</ol></details>
        <p class="muted small">{L('Son güncelleme', 'Last updated')}: {pick(TARIH)}. {L('FDA ve Birleşik Krallık belgeleri Türkiye’deki KÜB’den farklı olabilir.', 'FDA and UK documents may differ from the Turkish SmPC.')}</p>
      </section>
    </div>"""
    return head(f'{title} — Anestezim', lead, root, 'pediatrik-ilac-dozlari/') + nav(root, 'anestezi') + f"""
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
""" + footer(root).replace('</body>', '<script src="../assets/js/pediatrik-doz.js" defer></script></body>')
