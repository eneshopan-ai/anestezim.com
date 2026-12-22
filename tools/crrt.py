"""CRRT: filtre, mod ve reçete sayfası (/ybu-crrt/).

Her klinik ifade okunmuş bir kaynağa ({anahtar}) bağlıdır. Hesap ve karar kuralları assets/js/ybu-crrt.js'tedir
(test: node tools/test-crrt.js); iletiler ve ürün değerleri buradan #ms-veri ile aktarılır.
Doğrulanamadığı için yazılmayanlar: septeX, HF1000 ve M set değerleri; heparin, kalsiyum ve argatroban dozları.
KDIGO ABH/ABY güncellemesi 2026-12'de hâlâ görüşe açık taslaktı; öneri kaynağı olarak kullanılmadı.
"""
import html
import json
import re

E = html.escape
TARIH = ('22 Aralık 2026', '22 December 2026')

# anahtar: (künye, DOI ya da adres, PMID)
REF = {k: (t, d, p) for k, t, d, p in [
    ('kdigo12', 'KDIGO Acute Kidney Injury Work Group. KDIGO Clinical Practice Guideline for Acute Kidney Injury. Kidney Int Suppl. 2012;2(1):1-138.', 'https://kdigo.org/wp-content/uploads/2016/10/KDIGO-2012-AKI-Guideline-English.pdf', ''),
    ('srlf25', 'Jourdain M, Chatti IG, Housni B, et al. Renal replacement therapy in an intensive care unit: guidelines from the SRLF-GFRUP consensus conference. Ann Intensive Care. 2025;15(1):100.', '10.1186/s13613-025-01517-0', '40668437'),
    ('rich', 'Zarbock A, Küllmar M, Kindgen-Milles D, et al. Effect of Regional Citrate Anticoagulation vs Systemic Heparin Anticoagulation During Continuous Kidney Replacement Therapy on Dialysis Filter Life Span and Mortality Among Critically Ill Patients With Acute Kidney Injury: A Randomized Clinical Trial. JAMA. 2020;324(16):1629-1639.', '10.1001/jama.2020.18618', '33095849'),
    ('atn', 'VA/NIH Acute Renal Failure Trial Network, Palevsky PM, Zhang JH, et al. Intensity of renal support in critically ill patients with acute kidney injury. N Engl J Med. 2008;359(1):7-20.', '10.1056/NEJMoa0802639', '18492867'),
    ('renal', 'RENAL Replacement Therapy Study Investigators, Bellomo R, Cass A, et al. Intensity of continuous renal-replacement therapy in critically ill patients. N Engl J Med. 2009;361(17):1627-38.', '10.1056/NEJMoa0902413', '19846848'),
    ('starrt', 'STARRT-AKI Investigators, Canadian Critical Care Trials Group, Australian and New Zealand Intensive Care Society Clinical Trials Group, et al. Timing of Initiation of Renal-Replacement Therapy in Acute Kidney Injury. N Engl J Med. 2020;383(3):240-251.', '10.1056/NEJMoa2000741', '32668114'),
    ('akiki2', 'Gaudry S, Hajage D, Martin-Lefevre L, et al. Comparison of two delayed strategies for renal replacement therapy initiation for severe acute kidney injury (AKIKI 2): a multicentre, open-label, randomised, controlled trial. Lancet. 2021;397(10281):1293-1300.', '10.1016/S0140-6736(21)00350-0', '33812488'),
    ('ivoire', 'Joannes-Boyau O, Honoré PM, Perez P, et al. High-volume versus standard-volume haemofiltration for septic shock patients with acute kidney injury (IVOIRE study): a multicentre randomized controlled trial. Intensive Care Med. 2013;39(9):1535-46.', '10.1007/s00134-013-2967-z', '23740278'),
    ('tigris', 'Neyra JA, Legrand M, Tidswell MA, et al. Polymyxin B haemoadsorption in endotoxic septic shock (Tigris): a multicentre, open-label, Bayesian, randomised, controlled, phase 3 trial. Lancet Respir Med. 2026;14(5):443-452.', '10.1016/S2213-2600(26)00047-0', '41887242'),
    ('euph', 'Dellinger RP, Bagshaw SM, Antonelli M, et al. Effect of Targeted Polymyxin B Hemoperfusion on 28-Day Mortality in Patients With Septic Shock and Elevated Endotoxin Level: The EUPHRATES Randomized Clinical Trial. JAMA. 2018;320(14):1455-1463.', '10.1001/jama.2018.14618', '30304428'),
    ('relieve', 'Murugan R, Talisa V, Chang CH, et al. Alternative net ultrafiltration rate strategies in acute kidney injury: a feasibility randomized clinical trial. Crit Care. 2026;30(1).', '10.1186/s13054-026-06040-7', '42021350'),
    ('nufrenal', 'Murugan R, Kerti SJ, Chang CH, et al. Association of Net Ultrafiltration Rate With Mortality Among Critically Ill Adults With Acute Kidney Injury Receiving Continuous Venovenous Hemodiafiltration: A Secondary Analysis of the Randomized Evaluation of Normal vs Augmented Level (RENAL) of Renal Replacement Therapy Trial. JAMA Netw Open. 2019;2(6):e195418.', '10.1001/jamanetworkopen.2019.5418', '31173127'),
    ('modsr', 'Masud F, Arshad AR, Sabir S. Diffusive Versus Convective Continuous Renal Replacement Therapy for Acute Kidney Injury: A Systematic Review and Meta-Analysis. Ther Apher Dial. 2026;30(3):298-308.', '10.1002/1744-9987.70128', '41715948'),
    ('xu22', 'Xu Q, Jiang B, Li J, et al. Comparison of filter life span and solute removal during continuous renal replacement therapy: convection versus diffusion - A randomized controlled trial. Ther Apher Dial. 2022;26(5):1030-1039.', '10.1111/1744-9987.13787', '34967496'),
    ('mann23', 'Mann L, Ten Eyck P, Wu C, et al. CVVHD results in longer filter life than pre-filter CVVH: Results of a quasi-randomized clinical trial. PLoS One. 2023;18(1):e0278550.', '10.1371/journal.pone.0278550', '36630406'),
    ('wald23', 'Wald R, Gaudry S, da Costa BR, et al. Initiation of continuous renal replacement therapy versus intermittent hemodialysis in critically ill patients with severe acute kidney injury: a secondary analysis of STARRT-AKI trial. Intensive Care Med. 2023;49(11):1305-1316.', '10.1007/s00134-023-07211-8', '37815560'),
    ('gaudry22', 'Gaudry S, Grolleau F, Barbar S, et al. Continuous renal replacement therapy versus intermittent hemodialysis as first modality for renal replacement therapy in severe acute kidney injury: a secondary analysis of AKIKI and IDEAL-ICU studies. Crit Care. 2022;26(1):93.', '10.1186/s13054-022-03955-9', '35379300'),
    ('endox', 'Wendel-Garcia PD, Eberle B, Kleinert EM, et al. Effects of enhanced adsorption haemofiltration versus haemoadsorption in severe, refractory septic shock with high levels of endotoxemia: the ENDoX bicentric, randomized, controlled trial. Ann Intensive Care. 2023;13(1):127.', '10.1186/s13613-023-01224-8', '38095800'),
    ('cyto25', 'Orban C, Bratu A, Agapie M, et al. To Hemoadsorb or Not to Hemoadsorb-Do We Have the Answer Yet? An Updated Meta-Analysis on the Use of CytoSorb in Sepsis and Septic Shock. Biomedicines. 2025;13(1):180.', '10.3390/biomedicines13010180', '39857764'),
    ('rabdo25', 'Weidhase L, Borrmann A, Willenberg A, et al. Kidney REPLACEment therapies in patients with acute kidney injury and RHABDOmyolysis (ReplaceRhabdo): a pilot trial. BMC Nephrol. 2025;26(1):23.', '10.1186/s12882-025-03945-3', '39810111'),
    ('weidhase19', 'Weidhase L, Haussig E, Haussig S, et al. Middle molecule clearance with high cut-off dialyzer versus high-flux dialyzer using continuous veno-venous hemodialysis with regional citrate anticoagulation: A prospective randomized controlled trial. PLoS One. 2019;14(4):e0215823.', '10.1371/journal.pone.0215823', '31026303'),
    ('fisher22', 'Fisher C, Baldwin I, Fealy N, et al. Ammonia Clearance with Different Continuous Renal Replacement Therapy Techniques in Patients with Liver Failure. Blood Purif. 2022;51(10):840-846.', '10.1159/000521312', '35042216'),
    ('crrtalf', 'Dong V, Robinson AM, Dionne JC, et al. Continuous renal replacement therapy and survival in acute liver failure: A systematic review and meta-analysis. J Crit Care. 2024;81:154513.', '10.1016/j.jcrc.2023.154513', '38194760'),
    ('tujios22', 'Tujios S, Stravitz RT, Lee WM. Management of Acute Liver Failure: Update 2022. Semin Liver Dis. 2022;42(3):362-378.', '10.1055/s-0042-1755274', '36001996'),
    ('li15', 'Decker BS, Goldfarb DS, Dargan PI, et al. Extracorporeal Treatment for Lithium Poisoning: Systematic Review and Recommendations from the EXTRIP Workgroup. Clin J Am Soc Nephrol. 2015;10(5):875-87.', '10.2215/CJN.10021014', '25583292'),
    ('met15', 'Calello DP, Liu KD, Wiegand TJ, et al. Extracorporeal Treatment for Metformin Poisoning: Systematic Review and Recommendations From the Extracorporeal Treatments in Poisoning Workgroup. Crit Care Med. 2015;43(8):1716-30.', '10.1097/CCM.0000000000001002', '25860205'),
    ('eg23', 'Ghannoum M, Gosselin S, Hoffman RS, et al. Extracorporeal treatment for ethylene glycol poisoning: systematic review and recommendations from the EXTRIP workgroup. Crit Care. 2023;27(1):56.', '10.1186/s13054-022-04227-2', '36765419'),
    ('delphi26', 'Jacobs R, Schneider A, Hoste E, et al. Metabolic complications of citrate anticoagulation in continuous renal replacement therapy (crrt): a delphi consensus on indications, monitoring and management. Crit Care. 2026;30(1).', '10.1186/s13054-026-06066-x', '42129846'),
    ('mueller25', 'Müller MM, Weber A, Bartussek J, et al. Incidence, severity, and predictors of citrate accumulation during continuous kidney replacement therapy in the critically ill. Crit Care. 2025;29(1):468.', '10.1186/s13054-025-05691-2', '41184940'),
    ('chen23', 'Chen S, Yee J, Chiaramonte R. Safely correct hyponatremia with continuous renal replacement therapy: A flexible, all-purpose method based on the mixing paradigm. Physiol Rep. 2023;11(1):e15496.', '10.14814/phy2.15496', '36602098'),
    ('tandukar20', 'Tandukar S, Kim C, Kalra K, et al. Severe Hyponatremia and Continuous Renal Replacement Therapy: Safety and Effectiveness of Low-Sodium Dialysate. Kidney Med. 2020;2(4):437-449.', '10.1016/j.xkme.2020.05.007', '32775984'),
    ('phos26', 'Jin L, Zhou Z, Xu Q, et al. Phosphate-containing versus phosphate-free replacement solution in critically ill patients requiring continuous renal replacement therapy: a randomized controlled trial. Ren Fail. 2026;48(1):2741989.', '10.1080/0886022X.2026.2741989', '43094053'),
    ('parma23', 'Di Mario F, Sabatino A, Regolisti G, et al. Simplified regional citrate anticoagulation protocol for CVVH, CVVHDF and SLED focused on the prevention of KRT-related hypophosphatemia while optimizing acid-base balance. Nephrol Dial Transplant. 2023;38(10):2298-2309.', '10.1093/ndt/gfad068', '37037771'),
    ('cjasn23', 'Teixeira JP, Neyra JA, Tolwani A. Continuous KRT: A Contemporary Review. Clin J Am Soc Nephrol. 2023;18(2):256-269.', '10.2215/CJN.04350422', '35981873'),
    ('tandon20', 'Karkar A, Ronco C. Prescription of CRRT: a pathway to optimize therapy. Ann Intensive Care. 2020;10(1):32.', '10.1186/s13613-020-0648-y', '32144519'),
    ('parienti10', 'Parienti JJ, Mégarbane B, Fischer MO, et al. Catheter dysfunction and dialysis performance according to vascular access among 736 critically ill adults requiring renal replacement therapy: a randomized controlled study. Crit Care Med. 2010;38(4):1118-25.', '10.1097/CCM.0b013e3181d454b3', '20154599'),
    ('ssc26', 'Prescott HC, Antonelli M, Alhazzani W, et al. Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2026. Intensive Care Med. 2026;52(5):863-936.', '10.1007/s00134-026-08361-1', '41870560'),
    ('an69ace', 'Kammerl MC, Schaefer RM, Schweda F, et al. Extracorporal therapy with AN69 membranes in combination with ACE inhibition causing severe anaphylactoid reactions: still a current problem? Clin Nephrol. 2000;53(6):486-8.', '', '10879671'),
    ('smarrt25', 'Roberts JA, Ulldemolins M, Liu X, et al. Meropenem and piperacillin/tazobactam optimised dosing regimens for critically ill patients receiving renal replacement therapy. Intensive Care Med. 2025;51(9):1628-1640.', '10.1007/s00134-025-08067-w', '40801954'),
    ('obez23', 'Peters BJ, Barreto EF, Mara KC, et al. Continuous Renal Replacement Therapy and Mortality in Critically Ill Obese Adults. Crit Care Explor. 2023;5(11):e0998.', '10.1097/CCE.0000000000000998', '38304705'),
    ('liberate', 'Liu KD, Siew ED, Tuot DS, et al. A Conservative Dialysis Strategy and Kidney Function Recovery in Dialysis-Requiring Acute Kidney Injury: The Liberation From Acute Dialysis (LIBERATE-D) Randomized Clinical Trial. JAMA. 2026;335(4):326-335.', '10.1001/jama.2025.21530', '41201895'),
    ('srlf15', 'Vinsonneau C, Allain-Launay E, Blayau C, et al. Renal replacement therapy in adult and pediatric intensive care: Recommendations by an expert panel from the French Intensive Care Society (SRLF) with the French Society of Anesthesia Intensive Care (SFAR) French Group for Pediatric Intensive Care Emergencies (GFRUP) the French Dialysis Society (SFD). Ann Intensive Care. 2015;5(1):58.', '10.1186/s13613-015-0093-5', '26714808'),
    ('d_st', 'Prismaflex ST60, ST100, ST150 setleri: kullanma talimatı / instructions for use (FDA)', 'https://fda.gov/media/138252/download', ''),
    ('d_set', 'Vantive. CRRT filter sets (Prismaflex / PrisMax)', 'https://pro.vantive.com/crrt-filtersets', ''),
    ('d_oxi', 'Prismaflex oXiris: bilgi belgesi / fact sheet (FDA)', 'https://fda.gov/media/137266/download', ''),
    ('d_hf14', 'Baxter. Prismaflex HF1400: ürün föyü / product sheet (UGAP)', 'https://www.ugap.fr/images/media-wp/2025/03/rfart_107142_ft.pdf.avif', ''),
    ('d_av', 'Fresenius Medical Care. Ultraflux AV 400 S / 600 S / 1000 S: kullanma talimatı / instructions for use (FDA)', 'https://fda.gov/media/137527/download', ''),
    ('d_emic', 'Fresenius Medical Care. Ultraflux EMiC 2: ürün föyü / product sheet (AT)', 'https://freseniusmedicalcare.com/content/dam/fresenius-medical-care/austria/pdf/Ultraflux_EMiC_2_4-Pager_11_24_EN-AT.pdf', ''),
    ('d_sol', 'Fresenius Medical Care. multiFiltrate / multiFiltratePRO: ürün listesi / product list (AT)', 'https://freseniusmedicalcare.com/content/dam/fresenius-medical-care/austria/pdf/Lieferuebersicht_multiFiltrate-multiFiltratePRO.pdf', ''),
]}

# id, ad, cihaz, zar, yüzey m², set/filtre kan hacmi mL, en az kilo (bu kilonun üstü), Qb aralığı mL/dk, kaynak
FILTRE = [
    ('st60', 'ST60', 'prisma', 'AN69 ST', 0.6, 97, 11, 50, 180, 'd_st,d_set'),
    ('st100', 'ST100', 'prisma', 'AN69 ST', 1.0, 155, 30, 75, 400, 'd_st,d_set'),
    ('st150', 'ST150', 'prisma', 'AN69 ST', 1.5, 193, 30, 100, 450, 'd_st,d_set'),
    ('hf1400', 'HF1400', 'prisma', 'PAES', 1.4, 184, 30, 100, 450, 'd_hf14'),
    ('av400', 'Ultraflux AV 400 S', 'multi', 'Polysulfone', 0.7, 52, None, 50, 200, 'd_av'),
    ('av600', 'Ultraflux AV 600 S', 'multi', 'Polysulfone', 1.4, 100, None, 100, 350, 'd_av'),
    ('av1000', 'Ultraflux AV 1000 S', 'multi', 'Polysulfone', 1.8, 130, None, 200, 500, 'd_av'),
]
STD = ('Standart yüksek geçirgenlikli hemofiltre', 'Standard high-flux haemofilter')
OZEL_YOK = ('Özel zar önerilmez.{srlf25}', 'No special membrane is advised.{srlf25}')


def D(id, icon, ad, alt, filtre, mod, notlar):
    return dict(id=id, ik=icon, ad=ad, alt=alt, filtre=filtre, mod=mod, notlar=notlar)


DURUMLAR = [
    ('neden', 'droplets', ('CRRT neden gerekiyor?', 'Why is CRRT needed?'), ('Endikasyonu seçin', 'Select the indication'), [
        D('k', 'zap', ('Hiperkalemi', 'Hyperkalaemia'), ('dirençli', 'refractory'), STD,
          ('Hemodinamisi stabil hastada aralıklı hemodiyaliz de seçenektir.{srlf25} CRRT kullanılıyorsa doz geçici olarak yükseltilebilir.{cjasn23}', 'Intermittent haemodialysis is also an option in stable patients.{srlf25} With CRRT, the dose can be raised temporarily.{cjasn23}'),
          [('Tedaviye rağmen K &gt;6,5 mmol/L ise acil RRT; anüri, EKG değişikliği ve kötüleşme riski kararı güçlendirir.{srlf25}', 'Urgent KRT if K &gt;6.5 mmol/L despite treatment; anuria, ECG changes and risk of worsening strengthen the decision.{srlf25}'),
           ('Diyalizat veya replasman hızını artırmak potasyumu düşürür;{delphi26} geçici yüksek dozda K, P ve Mg’yi sık ölçün.', 'Raising dialysate or replacement flow lowers potassium;{delphi26} check K, P and Mg often during a temporary high dose.')]),
        D('asidoz', 'flask-conical', ('Metabolik asidoz', 'Metabolic acidosis'), ('ağır, dirençli', 'severe, refractory'), STD,
          ('CVVHD veya CVVHDF. Laktat yüksekse sitratı yakın izlemle kullanın.{delphi26}', 'CVVHD or CVVHDF. If lactate is high, use citrate with close monitoring.{delphi26}'),
          [('Asidoz tek başına başlama ölçütü olmamalıdır.{srlf25}', 'Acidosis should not be the only criterion for starting.{srlf25}'),
           ('Laktat yerine bikarbonat tamponlu çözelti kullanın; şokta öneri daha güçlüdür (1B).{kdigo12}', 'Use bicarbonate rather than lactate buffer; the recommendation is stronger in shock (1B).{kdigo12}')]),
        D('yuk', 'droplet', ('Sıvı yükü', 'Fluid overload'), ('akciğer ödemi', 'pulmonary oedema'), STD,
          ('Her mod uygundur; belirleyici olan net ultrafiltrasyon hızıdır.', 'Any mode works; the net ultrafiltration rate is what matters.'),
          [('Tedaviye rağmen orta-ağır hipoksemi yapan akciğer ödeminde RRT başlayın.{srlf25}', 'Start KRT for pulmonary oedema with moderate to severe hypoxaemia despite treatment.{srlf25}'),
           ('Net UF &gt;1,75 mL/kg/saat, &lt;1,01’e göre daha yüksek mortaliteyle ilişkiliydi (gözlemsel).{nufrenal} Randomize fizibilite çalışması gruplar arasında yeterli hız farkı sağlayamadı; kanıtlanmış bir hedef yoktur.{relieve}', 'Net UF &gt;1.75 mL/kg/h was associated with higher mortality than &lt;1.01 (observational).{nufrenal} A randomised feasibility trial did not separate the groups enough; there is no proven target.{relieve}')]),
        D('uremi', 'activity', ('ABH evre 3, üremi', 'AKI stage 3, uraemia'), ('acil ölçüt yok', 'no urgent criterion'), STD,
          ('Modlar mortalite açısından eşdeğer;{srlf25,modsr} filtre ömrü için CVVHD veya CVVHDF.{modsr}', 'Modes are equivalent for mortality;{srlf25,modsr} CVVHD or CVVHDF for filter life.{modsr}'),
          [('Acil ölçüt yoksa ilk 72 saatte başlamayın.{srlf25} Erken başlama mortaliteyi azaltmadı.{starrt}', 'Without an urgent criterion, do not start within the first 72 h.{srlf25} Early initiation did not reduce mortality.{starrt}'),
           ('Üre &gt;40 mmol/L (BUN yaklaşık 112 mg/dL) ve düzelme yoksa başlamayı düşünün; kreatinin için eşik yoktur.{srlf25} Daha da geciktirmek yarar sağlamadı ve zararlı olabilir.{akiki2}', 'Consider starting if urea &gt;40 mmol/L (BUN about 112 mg/dL) without recovery; there is no creatinine threshold.{srlf25} Delaying further brought no benefit and may harm.{akiki2}')]),
        D('sepsis', 'thermometer', ('Septik şok', 'Septic shock'), ('ABH ile birlikte', 'with AKI'), ('Standart yüksek geçirgenlikli hemofiltre. oXiris, CytoSorb ve polimiksin B rutin önerilmez.{ssc26}', 'Standard high-flux haemofilter. oXiris, CytoSorb and polymyxin B are not advised routinely.{ssc26}'),
          ('Sürekli veya aralıklı RRT;{ssc26} standart doz. Yüksek hacimli hemofiltrasyon (70’e karşı 35 mL/kg/saat) yarar sağlamadı.{ivoire}', 'Continuous or intermittent KRT;{ssc26} standard dose. High-volume haemofiltration (70 vs 35 mL/kg/h) gave no benefit.{ivoire}'),
          [('Sepsis tek başına RRT nedeni değildir; kesin endikasyon arayın.{ssc26}', 'Sepsis alone is not a reason for KRT; look for a definitive indication.{ssc26}'),
           ('Adsorban filtre çalışmaları: oXiris ve Toraymyxin endotoksin veya sitokinde belirgin düşüş göstermedi (n=30);{endox} CytoSorb meta-analizinde mortalite değişmedi.{cyto25}', 'Adsorptive filters: oXiris and Toraymyxin showed no clear reduction (n=30);{endox} CytoSorb did not change mortality in a meta-analysis.{cyto25}'),
           ('Polimiksin B: EUPHRATES’te yarar yok.{euph} Endotoksin aktivitesi 0,60–0,89 olan seçilmiş hastalarda Tigris (açık etiketli, n=157) olası yarar bildirdi (28 günlük ölüm %39’a karşı %45).{tigris}', 'Polymyxin B: no benefit in EUPHRATES.{euph} In selected patients with endotoxin activity 0.60–0.89, Tigris (open-label, n=157) reported a probable benefit (28-day death 39% vs 45%).{tigris}')]),
        D('rabdo', 'bandage', ('Rabdomiyoliz', 'Rhabdomyolysis'), ('ABH ile birlikte', 'with AKI'), ('Standart yüksek geçirgenlikli hemofiltre. Miyoglobini daha hızlı uzaklaştırmak isteniyorsa EMiC2 seçenektir; klinik yararı gösterilmedi.{weidhase19,rabdo25}', 'Standard high-flux haemofilter. EMiC2 is an option for faster myoglobin removal; no clinical benefit has been shown.{weidhase19,rabdo25}'),
          ('Konvektif bileşen için CVVHDF. Konveksiyon orta molekülleri daha iyi uzaklaştırır, filtre ömrü ise kısalır.{xu22}', 'CVVHDF for a convective component. Convection clears middle molecules better but shortens filter life.{xu22}'),
          [('EMiC2 ile miyoglobin klirensi 8,0’a karşı 0,2 mL/dk; albümin farkı yok.{weidhase19}', 'Myoglobin clearance with EMiC2: 8.0 vs 0.2 mL/min; no difference in albumin.{weidhase19}'),
           ('Rabdomiyolizde yöntemleri karşılaştıran pilot çalışmada (n=15) klirens farkı anlamlı değildi.{rabdo25}', 'A pilot trial comparing techniques in rhabdomyolysis (n=15) found no significant clearance difference.{rabdo25}')]),
        D('amonyak', 'brain', ('Akut karaciğer yetmezliği', 'Acute liver failure'), ('hiperamonyemi', 'hyperammonaemia'), STD,
          ('Hasta stabil olsa da aralıklı diyaliz yerine CRRT.{tujios22} Amonyak klirensi modlar arasında benzerdir.{fisher22}', 'CRRT rather than intermittent dialysis even if stable.{tujios22} Ammonia clearance is similar across modes.{fisher22}'),
          [('Başlama ölçütleri: oligüri, kreatininde &gt;0,3 mg/dL artış, amonyak &gt;150 µmol/L, sıvı yükü, kafa içi basınç artışı.{tujios22}', 'Start for oliguria, creatinine rise &gt;0.3 mg/dL, ammonia &gt;150 µmol/L, fluid overload or intracranial hypertension.{tujios22}'),
           ('CRRT daha iyi sağkalımla ilişkili; veri gözlemseldir.{crrtalf}', 'CRRT is associated with better survival; data are observational.{crrtalf}'),
           ('Sitrat birikme riski yüksektir; ağır koagülopatide antikoagülansız devre düşünülebilir.{delphi26}', 'Citrate accumulation risk is high; no anticoagulation may be considered with severe coagulopathy.{delphi26}')]),
        D('na', 'scale', ('Ağır disnatremi', 'Severe dysnatraemia'), ('Na &lt;120 veya &gt;165', 'Na &lt;120 or &gt;165'), STD,
          ('Aralıklı diyaliz yerine CRRT;{cjasn23} sıvının sodyumu hastaya göre ayarlanır.', 'CRRT rather than intermittent dialysis;{cjasn23} fluid sodium is adjusted to the patient.'),
          [('Kronik hiponatremide günlük hedef artış 4–6 mmol/L, üst sınır 8–12.{chen23} Sodyumu girin; araç gerekli sıvı sodyumunu hesaplar.', 'In chronic hyponatraemia aim for a 4–6 mmol/L rise per day, limit 8–12.{chen23} Enter the sodium and the tool calculates the fluid sodium needed.'),
           ('Düşük sodyumlu (119 veya 126 mmol/L) diyalizat güvenli bulundu.{tandukar20}', 'Low-sodium dialysate (119 or 126 mmol/L) was found safe.{tandukar20}')]),
        D('li', 'pill', ('Lityum zehirlenmesi', 'Lithium poisoning'), '', STD, ('Önce aralıklı hemodiyaliz; yoksa CRRT kabul edilir.{li15}', 'Intermittent haemodialysis first; CRRT is acceptable if unavailable.{li15}'),
          [('Böbrek işlevi bozuk ve Li &gt;4 mmol/L ise veya düzeyden bağımsız bilinç bozukluğu, nöbet ya da yaşamı tehdit eden aritmi varsa önerilir.{li15}', 'Recommended if kidney function is impaired and Li &gt;4 mmol/L, or for reduced consciousness, seizures or life-threatening dysrhythmia at any level.{li15}')]),
        D('met', 'pill', ('Metformin zehirlenmesi', 'Metformin poisoning'), ('laktik asidoz', 'lactic acidosis'), STD, ('Önce aralıklı hemodiyaliz; yapılamıyorsa CRRT.{met15}', 'Intermittent haemodialysis first; CRRT if not possible.{met15}'),
          [('Laktat &gt;20 mmol/L, pH ≤7,0 veya destek tedavisine yanıtsızlık varsa; şok, böbrek ya da karaciğer yetmezliği ve bilinç bozukluğu eşiği düşürür. Laktat &lt;3 ve pH &gt;7,35 olunca kesin.{met15}', 'For lactate &gt;20 mmol/L, pH ≤7.0 or failure of supportive care; shock, kidney or liver failure and reduced consciousness lower the threshold. Stop at lactate &lt;3 and pH &gt;7.35.{met15}')]),
        D('eg', 'flask-conical', ('Etilen glikol', 'Ethylene glycol'), ('zehirlenme', 'poisoning'), STD, ('Önce aralıklı hemodiyaliz; yoksa CRRT.{eg23}', 'Intermittent haemodialysis first; otherwise CRRT.{eg23}'),
          [('Ölçütler arasında glikolat &gt;12 mmol/L veya anyon açığı (K dahil) &gt;27 mmol/L vardır; antidotla birlikte uygulayın.{eg23}', 'Criteria include glycolate &gt;12 mmol/L or anion gap (including K) &gt;27 mmol/L; give alongside the antidote.{eg23}')]),
    ]),
    ('ek', 'clipboard-list', ('Hastada başka ne var?', 'What else does the patient have?'), ('Mod, filtre ve antikoagülanı değiştirir', 'Changes mode, filter and anticoagulant'), [
        D('sok', 'heart-pulse', ('Hemodinamik instabilite', 'Haemodynamic instability'), ('vazopresör alıyor', 'on vasopressors'), STD,
          ('KDIGO sürekli yöntemi önerir (2B);{kdigo12} SRLF 2025 yöntemleri prognoz açısından eşdeğer sayar.{srlf25}', 'KDIGO suggests continuous therapy (2B);{kdigo12} SRLF 2025 considers modalities equivalent for prognosis.{srlf25}'),
          [('Gözlemsel karşılaştırmalar çelişkili: AKIKI/IDEAL-ICU verisinde CRRT daha kötü,{gaudry22} STARRT-AKI verisinde daha iyi.{wald23}', 'Observational comparisons conflict: CRRT was worse in AKIKI/IDEAL-ICU data{gaudry22} and better in STARRT-AKI data.{wald23}')]),
        D('kib', 'brain', ('Kafa içi basınç artışı', 'Raised intracranial pressure'), ('beyin ödemi, akut hasar', 'brain oedema, acute injury'), STD,
          ('Aralıklı diyaliz yerine CRRT (2B).{kdigo12}', 'CRRT rather than intermittent dialysis (2B).{kdigo12}'),
          [('Üre çok yüksekse veya KİB riski varsa düşük klirensli yöntemle başlayın.{srlf25}', 'If urea is very high or ICP is at risk, start with a low-clearance technique.{srlf25}')]),
        D('hipovol', 'battery-low', ('Hipovolemi', 'Hypovolaemia'), '', STD, ('Net ultrafiltrasyon başlatmayın; gelişirse durdurun.{srlf25}', 'Do not start net ultrafiltration; stop it if hypovolaemia appears.{srlf25}'), []),
        D('kanama', 'droplet-off', ('Kanama riski yüksek', 'High bleeding risk'), ('kanama veya yeni cerrahi', 'bleeding or recent surgery'), STD,
          ('Bölgesel sitrat.{kdigo12,srlf25} Sitratla kanama %5,1, heparinle %16,9 oldu.{rich}', 'Regional citrate.{kdigo12,srlf25} Bleeding was 5.1% with citrate vs 16.9% with heparin.{rich}'),
          [('Bölgesel heparinizasyondan (protaminli) kaçının.{kdigo12} Sitrat verilemiyorsa antikoagülansız devre.{srlf15}', 'Avoid regional heparinisation (with protamine).{kdigo12} If citrate cannot be used, run without anticoagulation.{srlf15}')]),
        D('hit', 'shield-alert', ('HIT (şüphe veya tanı)', 'HIT (suspected or confirmed)'), '', ('Heparin kaplı filtre kullanmayın. oXiris kontrendikedir.{d_oxi}', 'Do not use heparin-coated filters. oXiris is contraindicated.{d_oxi}'),
          ('Mod değişmez.', 'Mode does not change.'),
          [('Tüm heparini kesin (yıkama ve kilitleme dahil). Direkt trombin veya faktör Xa inhibitörü verin (1A); ağır karaciğer yetmezliği yoksa argatroban (2C).{kdigo12}', 'Stop all heparin, including flushes and locks. Use a direct thrombin or factor Xa inhibitor (1A); argatroban if there is no severe liver failure (2C).{kdigo12}'),
           ('Sitrat, HIT tedavisinin yerini tutmaz; sistemik tedaviye eklenebilir.{srlf15}', 'Citrate does not treat HIT; it can complement systemic therapy.{srlf15}')]),
        D('karaciger', 'activity-square', ('Ağır karaciğer yetmezliği', 'Severe liver failure'), ('kronik veya hipoksik', 'chronic or hypoxic'), STD,
          ('CVVHD veya CVVHDF.{delphi26}', 'CVVHD or CVVHDF.{delphi26}'),
          [('Sitrat mutlak kontrendike değildir, ama yakın izlem ve yük ayarı gerekir.{delphi26} Bikarbonat tamponlu çözelti kullanın (2B).{kdigo12}', 'Citrate is not absolutely contraindicated but needs close monitoring and load adjustment.{delphi26} Use bicarbonate-buffered fluid (2B).{kdigo12}')]),
        D('ahep', 'syringe', ('Sistemik antikoagülan alıyor', 'On systemic anticoagulation'), ('etkin dozda', 'at an effective dose'), STD,
          ('Mod değişmez.', 'Mode does not change.'), [('Etkin sistemik antikoagülasyon varsa devreye ek antikoagülan gerekmeyebilir.{kdigo12}', 'With effective systemic anticoagulation, the circuit may not need additional anticoagulant.{kdigo12}')]),
        D('acei', 'pill', ('ACE inhibitörü alıyor', 'On an ACE inhibitor'), '', ('AN69 zarlardan (ST setleri, oXiris) kaçının; PAES veya polisülfon zar seçin.{an69ace,d_st}', 'Avoid AN69 membranes (ST sets, oXiris); choose PAES or polysulfone.{an69ace,d_st}'),
          ('Mod değişmez.', 'Mode does not change.'), [('AN69 ile ACE inhibitörü birlikteliğinde ağır anafilaktoid reaksiyon bildirildi.{an69ace}', 'Severe anaphylactoid reactions have been reported with AN69 and ACE inhibitors.{an69ace}')]),
    ]),
]

# hesap iletileri: tür ('d' tehlike, 'u' uyarı), metin; %1 %2 … JS'te sayıyla dolar
MSG = {
    'hipovol': ('d', 'Hipovolemi varken net UF girildi. Net UF’yi sıfırlayın.{srlf25}', 'Net UF was entered despite hypovolaemia. Set net UF to zero.{srlf25}'),
    'hithep': ('d', 'HIT varken heparin seçilemez. Tüm heparini kesin.{kdigo12}', 'Heparin cannot be used with HIT. Stop all heparin.{kdigo12}'),
    'hit': ('d', 'HIT: sitrat yalnız devreyi korur. Heparin dışı sistemik antikoagülan ayrıca gerekir.{kdigo12,srlf15}', 'HIT: citrate only protects the circuit. A non-heparin systemic anticoagulant is needed as well.{kdigo12,srlf15}'),
    'ff': ('d', 'Filtrasyon fraksiyonu %1: pıhtılaşma riski. Kan akımını artırın, ön dilüsyona geçin veya CVVHD seçin. Hedef en çok %20–25.{tandon20}', 'Filtration fraction %1: clotting risk. Raise blood flow, move to predilution or choose CVVHD. Target at most 20–25%.{tandon20}'),
    'citfazla': ('d', 'Regiocit hacmi (%1 mL/saat) planlanan dozu aşıyor. Kan akımını veya sitrat dozunu düşürün.', 'The Regiocit volume (%1 mL/h) exceeds the planned dose. Lower blood flow or citrate dose.'),
    'ufdoz': ('d', 'Net UF planlanan efluentin tamamını aşıyor. Değerleri denetleyin.', 'Net UF exceeds the whole planned effluent. Check the values.'),
    'aceian': ('u', 'ACE inhibitörü: ST setleri ve oXiris (AN69) yerine PAES veya polisülfon zar.{an69ace}', 'ACE inhibitor: PAES or polysulfone instead of ST sets and oXiris (AN69).{an69ace}'),
    'sitrisk': ('u', 'Sitrat birikme riski yüksek. Toplam/iyonize kalsiyum oranını sık ölçün; ≥2,5 olursa kan akımını azaltın veya efluenti artırın, sürerse sitratı kesin.{delphi26}', 'High risk of citrate accumulation. Check the total/ionised calcium ratio often; if ≥2.5, lower blood flow or raise effluent, and stop citrate if it persists.{delphi26}'),
    'laktat': ('u', 'Sitrat öncesi laktatı ölçün; yükselen laktat birikme riskini gösterir.{delphi26}', 'Measure lactate before citrate; a rising lactate signals accumulation risk.{delphi26}'),
    'dusuk': ('u', 'Ön dilüsyon sonrası etkin doz %1 mL/kg/saat, 20’nin altında. Dozu artırmayı düşünün.{kdigo12}', 'Effective dose after predilution is %1 mL/kg/h, below 20. Consider raising the dose.{kdigo12}'),
    'yuksek': ('u', '25 mL/kg/saat üstü rutin doz yarar sağlamaz:{atn,renal} SRLF 2025 üst sınırı 25’tir.{srlf25} Yüksek dozda hipofosfatemi artar.{renal}', 'Routine doses above 25 mL/kg/h bring no benefit;{atn,renal} SRLF 2025 sets 25 as the maximum.{srlf25} Hypophosphataemia increases at high dose.{renal}'),
    'gecici': ('u', 'Yüksek doz yalnız geçici olmalı; düzelince 25 mL/kg/saat veya altına inin.{cjasn23,srlf25}', 'A high dose should be temporary; return to 25 mL/kg/h or less once corrected.{cjasn23,srlf25}'),
    'oran': ('u', 'Kan akımı diyalizatın 2,5 katından az (oran %1). Diyalizatın doyması için kan akımını artırın.{cjasn23}', 'Blood flow is below 2.5 times dialysate flow (ratio %1). Raise blood flow so the dialysate saturates.{cjasn23}'),
    'nufyuk': ('u', 'Net UF %1 mL/kg/saat. 1,75’in üstü daha yüksek mortaliteyle ilişkili (gözlemsel).{nufrenal}', 'Net UF is %1 mL/kg/h. Above 1.75 is associated with higher mortality (observational).{nufrenal}'),
    'nufsok': ('u', 'Vazopresör alan hastada net UF’yi düşük başlayın, perfüzyonu izleyerek artırın.', 'On vasopressors, start net UF low and increase it while watching perfusion.'),
    'nufoner': ('u', 'Sıvı yükü seçildi, net UF girilmedi. Gözlemsel veride en düşük mortalite 1,0–1,75 mL/kg/saat aralığındaydı;{cjasn23} bu hastada %1–%2 mL/saat.', 'Fluid overload selected but no net UF entered. In observational data mortality was lowest at 1.0–1.75 mL/kg/h;{cjasn23} for this patient %1–%2 mL/h.'),
    'hiponat': ('d', 'Sodyum: Na+K toplamı 140 mmol/L olan sıvıyla 24 saatte tahmini artış %1 mmol/L (en çok 8–12).{chen23} 4–6 mmol/L artış için sıvının Na+K toplamı %2–%3 mmol/L olmalı. Sodyumu sık ölçün.', 'Sodium: with fluid of Na+K 140 mmol/L the estimated 24 h rise is %1 mmol/L (limit 8–12).{chen23} For a rise of 4–6 mmol/L the fluid Na+K should be %2–%3 mmol/L. Check sodium often.'),
    'hiponasit': ('u', 'Sitrat çözeltileri sodyum yükler (%4 trisodyum sitratta yaklaşık 408 mmol/L); hiponatremide bu yükü hesaba katın.{chen23}', 'Citrate solutions add sodium (about 408 mmol/L in 4% trisodium citrate); account for it in hyponatraemia.{chen23}'),
    'hipernat': ('u', 'Sodyum: Na+K toplamı 140 mmol/L olan sıvıyla 24 saatte tahmini düşüş %1 mmol/L. Hızı sık sodyum ölçümüyle denetleyin.{chen23}', 'Sodium: with fluid of Na+K 140 mmol/L the estimated 24 h fall is %1 mmol/L. Control the rate with frequent sodium checks.{chen23}'),
    'kacil': ('u', 'K &gt;6,5 mmol/L: tedaviye yanıt yoksa acil RRT ölçütüdür.{srlf25} Hasta stabilse aralıklı diyaliz de seçenektir.', 'K &gt;6.5 mmol/L: an urgent KRT criterion if refractory to treatment.{srlf25} Intermittent dialysis is an option if stable.'),
    'zehir': ('u', 'Zehirlenmede ilk seçenek aralıklı hemodiyalizdir; CRRT yalnız o yapılamıyorsa.{li15,met15,eg23}', 'In poisoning, intermittent haemodialysis comes first; CRRT only if it cannot be done.{li15,met15,eg23}'),
    'sepsis': ('u', 'Sepsiste adsorban filtre ve yüksek hacimli hemofiltrasyon önerilmez.{ssc26}', 'Adsorptive filters and high-volume haemofiltration are not advised in sepsis.{ssc26}'),
    'kib': ('u', 'KİB riski: üre çok yüksekse düşük klirensle başlayın.{srlf25}', 'ICP risk: if urea is very high, start with low clearance.{srlf25}'),
    'obez': ('u', 'BKİ %1: doz düzeltilmiş ağırlığa göre hesaplandı. Obezitede en iyi ağırlık kesinleşmedi; tek merkezli gözlemsel bir çalışma ideal ağırlığı daha güvenli buldu.{obez23}', 'BMI %1: the dose uses adjusted weight. The best weight in obesity is not settled; a single-centre observational study found ideal weight safer.{obez23}'),
    'boygir': ('u', 'Boy ve cinsiyet girilirse obezitede doz ağırlığı düzeltilir. Şu an gerçek ağırlık kullanılıyor.', 'Enter height and sex to adjust the dosing weight in obesity. Actual weight is used for now.'),
    'regdf': ('u', 'Regiocit filtreden önce replasman sıvısı olarak verilir; bu nedenle devre CVVHDF olarak hesaplandı.', 'Regiocit runs before the filter as replacement fluid, so the circuit is calculated as CVVHDF.'),
    'fosfat': ('u', 'Fosfat düşük: fosfatlı çözelti kullanın ve eksikliği yerine koyun.{phos26,cjasn23}', 'Phosphate is low: use phosphate-containing fluid and replace the deficit.{phos26,cjasn23}'),
}


def page(L, icon, head, nav, footer):
    en = L('', 'x') == 'x'
    pick = lambda p: p if isinstance(p, str) else p[1 if en else 0]
    used = []

    def cite(s):
        def f(m):
            out = []
            for k in m.group(1).split(','):
                if k not in REF:
                    raise KeyError(k)
                if k not in used:
                    used.append(k)
                out.append(f'<a href="#k{used.index(k) + 1}">{used.index(k) + 1}</a>')
            return '<sup class="cite">' + ','.join(out) + '</sup>'
        return re.sub(r'\{([a-z0-9_,]+)\}', f, s)

    c = lambda tr, eng: cite(L(tr, eng))
    ul = lambda items: '<ul>' + ''.join(f'<li>{cite(pick(x))}</li>' for x in items) + '</ul>'
    num = lambda v: f'{v:g}' if en else f'{v:g}'.replace('.', ',')

    def tablo(ad, cols, rows):
        th = ''.join(f'<th scope="col">{x}</th>' for x in cols)
        tr = ''.join('<tr>' + f'<th scope="row">{r[0]}</th>' + ''.join(f'<td data-label="{E(cols[i + 1])}">{x}</td>' for i, x in enumerate(r[1:])) + '</tr>' for r in rows)
        return f'<div class="cmp-wrap" role="region" aria-label="{E(ad)}" tabindex="0"><table class="cmp"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'

    def acilir(id, ik, ad, ic):
        return f'<details class="pd-i cr-b" id="{id}"><summary>{icon(ik)}<h2>{ad}</h2>{icon("chevron-down")}</summary><div class="pd-ic prose">{ic}</div></details>'

    def alan(id, ad, birim, ph, ek=''):
        return f'<div class="pd-f"><label for="cr-{id}">{ad} <i>{birim}</i></label><input id="cr-{id}" type="text" inputmode="decimal" maxlength="6" placeholder="{ph}"{ek}></div>'

    def sec(id, ad, ops, sinif=''):
        return f'<div class="pd-f{sinif}"><label for="cr-{id}">{ad}</label><select id="cr-{id}">' + ''.join(f'<option value="{v}">{t}</option>' for v, t in ops) + '</select></div>'

    root = '../'
    title = L('CRRT: Filtre, Mod ve Reçete', 'CRRT: Filter, Mode and Prescription')
    lead = L('Yoğun bakımda endikasyona göre hemofiltre ve CRRT modu seçin; kilo, hematokrit ve laboratuvar değerleriyle başlangıç reçetesini oluşturun.',
             'Choose the haemofilter and CRRT mode by indication, then build a starting prescription from weight, haematocrit and laboratory values.')

    secim = kartlar = ''
    for gid, gik, gad, galt, ds in DURUMLAR:
        secim += (f'<fieldset class="ms-grup ms-g-{"durum" if gid == "neden" else "hastalik"}"><legend><span class="ms-gi">{icon(gik)}</span><span class="ms-gt"><b>{pick(gad)}</b><small>{pick(galt)}</small></span>'
                  f'<span class="ms-say" hidden></span></legend><div class="ms-chips">')
        for d in ds:
            alt = f'<small>{pick(d["alt"])}</small>' if d['alt'] else ''
            secim += (f'<label class="ms-chip"><input type="checkbox" value="{d["id"]}"><span class="ms-k"><span class="ms-ki">{icon(d["ik"])}</span><span class="ms-kt"><b>{pick(d["ad"])}</b>{alt}</span><span class="ms-tik">{icon("check")}</span></span></label>')
            kartlar += (f'<details class="pd-i cr-d" data-id="{d["id"]}"><summary><h3>{pick(d["ad"])}</h3><span>{pick(d["alt"]) if d["alt"] else ""}</span>{icon("chevron-down")}</summary><div class="pd-ic">'
                        f'<dl><dt>{L("Filtre", "Filter")}</dt><dd>{cite(pick(d["filtre"]))}</dd><dt>{L("Mod", "Mode")}</dt><dd>{cite(pick(d["mod"]))}</dd></dl>{ul(d["notlar"]) if d["notlar"] else ""}</div></details>')
        secim += '</div></fieldset>'

    form = (alan('kg', L('Kilo', 'Weight'), 'kg', L('ör. 75', 'e.g. 75')) + alan('boy', L('Boy', 'Height'), 'cm', L('ör. 172', 'e.g. 172'))
            + sec('cins', L('Cinsiyet', 'Sex'), [('', '—'), ('e', L('Erkek', 'Male')), ('k', L('Kadın', 'Female'))])
            + alan('hct', L('Hematokrit', 'Haematocrit'), '%', '30') + alan('na', 'Na', 'mmol/L', '140') + alan('k', 'K', 'mmol/L', '5')
            + alan('po4', L('Fosfat', 'Phosphate'), 'mg/dL', '4') + alan('lak', L('Laktat', 'Lactate'), 'mmol/L', '2')
            + alan('nuf', 'Net UF', L('mL/saat', 'mL/h'), '0')
            + sec('cihaz', L('Cihaz', 'Machine'), [('prisma', 'Prismaflex / PrisMax'), ('multi', 'multiFiltrate / PRO'), ('diger', L('Diğer', 'Other'))], ' cr-f2'))
    oto = L('Otomatik', 'Automatic')
    ayar = (sec('mod', L('Mod', 'Mode'), [('', oto), ('CVVHD', 'CVVHD'), ('CVVHDF', 'CVVHDF'), ('CVVH', 'CVVH')])
            + sec('ak', L('Antikoagülasyon', 'Anticoagulation'), [('', oto), ('sit', L('Bölgesel sitrat', 'Regional citrate')), ('hep', L('Sistemik heparin', 'Systemic heparin')), ('yok', L('Yok', 'None'))])
            + sec('coz', L('Sitrat çözeltisi', 'Citrate solution'), [('', oto), ('18', 'Regiocit (18 mmol/L)'), ('136', L('%4 trisodyum sitrat', '4% trisodium citrate'))])
            + sec('agr', L('Doz ağırlığı', 'Dosing weight'), [('', oto), ('g', L('Gerçek', 'Actual')), ('d', L('Düzeltilmiş', 'Adjusted')), ('i', L('İdeal', 'Ideal'))])
            + alan('doz', L('Doz', 'Dose'), L('mL/kg/saat', 'mL/kg/h'), '25') + alan('qb', L('Kan akımı', 'Blood flow'), L('mL/dk', 'mL/min'), oto)
            + alan('cit', L('Sitrat dozu', 'Citrate dose'), 'mmol/L', oto) + alan('pre', L('Ön dilüsyon payı', 'Predilution share'), '%', oto))

    modlar = tablo(L('Mod karşılaştırması', 'Mode comparison'), ['', 'CVVHD', 'CVVHDF', 'CVVH'], [
        (L('Temizleme', 'Clearance'), L('Difüzyon', 'Diffusion'), L('Difüzyon + konveksiyon', 'Diffusion + convection'), L('Konveksiyon', 'Convection')),
        (L('Sıvı', 'Fluid'), L('Diyalizat', 'Dialysate'), L('Diyalizat + replasman', 'Dialysate + replacement'), L('Replasman', 'Replacement')),
        (L('Filtre ömrü', 'Filter life'), c('CVVH’den uzun: 26,6’ya karşı 21,8 saat{mann23}', 'Longer than CVVH: 26.6 vs 21.8 h{mann23}'), c('CVVH’den uzun: 37,5’e karşı 20 saat{xu22}', 'Longer than CVVH: 37.5 vs 20 h{xu22}'), L('En kısa', 'Shortest')),
        (L('Orta moleküller', 'Middle molecules'), L('Daha az', 'Less'), L('Orta', 'Intermediate'), c('Daha iyi{xu22}', 'Better{xu22}')),
        (L('Kan akımı', 'Blood flow'), c('Diyalizatın en az 2,5 katı;{cjasn23} 100–150 mL/dk yeterli olabilir{tandon20}', 'At least 2.5 times dialysate flow;{cjasn23} 100–150 mL/min can suffice{tandon20}'), L('İkisinin koşulu birlikte', 'Conditions of both apply'), c('En az 200–250 mL/dk{cjasn23}', 'At least 200–250 mL/min{cjasn23}')),
        (L('Ne zaman?', 'When?'), L('Varsayılan; sitrat ve düşük kan akımıyla uyumlu', 'Default; suits citrate and low blood flow'), L('Regiocit kullanılan devre, konvektif bileşen istenen durum', 'Regiocit circuits, or when a convective component is wanted'), L('Diyalizat kullanılamıyorsa', 'When dialysate cannot be used'))]) + ul([
            ('Modlar arasında mortalite farkı yoktur (13 çalışma, 1146 hasta); difüzyonla pıhtılaşma %31 daha azdır.{modsr}', 'There is no mortality difference between modes (13 studies, 1146 patients); clotting is 31% less with diffusion.{modsr}'),
            ('Ön dilüsyon filtreyi korur, ama klirensi düşürür.{cjasn23} Araç bu kaybı etkin dozda gösterir.', 'Predilution protects the filter but lowers clearance.{cjasn23} The tool shows this loss in the effective dose.')])

    alb = L('mL', 'mL')
    filtreler = '<p>' + c('Tüm endikasyonlarda başlangıç standart, biyouyumlu, yüksek geçirgenlikli hemofiltredir.{kdigo12} SRLF 2025 yüksek geçirgenlik sınırlı (high cut-off) ve diğer özel zarların kullanılmamasını önerir (uzman görüşü).{srlf25}', 'The starting point for every indication is a standard biocompatible high-flux haemofilter.{kdigo12} SRLF 2025 suggests not using high cut-off or other special membranes (expert opinion).{srlf25}') + '</p>'
    filtreler += tablo(L('Standart filtreler', 'Standard filters'), [L('Filtre', 'Filter'), L('Zar', 'Membrane'), L('Yüzey', 'Surface'), L('Kan hacmi', 'Blood volume'), L('En az kilo', 'Minimum weight'), L('Kan akımı', 'Blood flow')],
                       [(f'{ad}{cite("{" + src + "}")}', L(z.replace('Polysulfone', 'Polisülfon'), z), f'{num(m)} m²', f'{v} mL', f'&gt;{w} kg' if w else '—', f'{a}–{b} {L("mL/dk", "mL/min")}') for _, ad, _, z, m, v, w, a, b, src in FILTRE])
    filtreler += '<h3>' + L('Özel zarlar: ne işe yarar, kanıt ne diyor?', 'Special membranes: purpose and evidence') + '</h3>' + tablo(L('Özel zarlar', 'Special membranes'), [L('Ürün', 'Product'), L('Özelliği', 'Feature'), L('Kanıt', 'Evidence'), L('Dikkat', 'Caution')], [
        ('oXiris' + cite('{d_oxi}'), L('AN69 + polietilenimin + bağlı heparin; endotoksin ve sitokin adsorpsiyonu, 1,5 m²', 'AN69 + polyethyleneimine + grafted heparin; adsorbs endotoxin and cytokines, 1.5 m²'), c('Rutin önerilmez{ssc26,srlf25}', 'Not advised routinely{ssc26,srlf25}'), c('HIT ve heparin alerjisinde kontrendike; 24 saatte bir değiştirilmesi önerilir{d_oxi}', 'Contraindicated in HIT and heparin allergy; change every 24 h advised{d_oxi}')),
        ('Ultraflux EMiC 2' + cite('{d_emic}'), L('Orta kesim (yaklaşık 40 kDa), 1,8 m²; miyoglobin eleme katsayısı 0,8, albümin 0,01', 'Medium cut-off (about 40 kDa), 1.8 m²; sieving coefficient 0.8 for myoglobin, 0.01 for albumin'), c('Miyoglobin klirensi artar;{weidhase19} klinik sonuç kanıtı yok', 'Raises myoglobin clearance;{weidhase19} no outcome evidence'), c('Kan akımı 100–350 mL/dk, en çok 72 saat{d_emic}', 'Blood flow 100–350 mL/min, 72 h maximum{d_emic}')),
        ('CytoSorb', L('Devreye eklenen sitokin adsorban kartuşu', 'Cytokine adsorber cartridge added to the circuit'), c('Mortalite değişmedi{cyto25}', 'No change in mortality{cyto25}'), c('Sepsiste önerilmez{ssc26}', 'Not advised in sepsis{ssc26}')),
        ('Toraymyxin', L('Polimiksin B hemoperfüzyonu (endotoksin)', 'Polymyxin B haemoperfusion (endotoxin)'), c('EUPHRATES olumsuz,{euph} Tigris olası yarar{tigris}', 'EUPHRATES negative,{euph} Tigris probable benefit{tigris}'), c('Sepsiste önerilmez{ssc26}', 'Not advised in sepsis{ssc26}'))])
    filtreler += '<p class="muted small">' + L('Değerler üretici belgelerindendir; bazıları yurt dışı belgesidir. Eldeki setin kullanma talimatını esas alın.', 'Values come from manufacturer documents, some of them non-Turkish. Rely on the instructions of the set in hand.') + '</p>'

    sivi = tablo(L('Çözeltiler', 'Solutions'), [L('Çözelti', 'Solution'), 'K', 'Ca', L('Bikarbonat', 'Bicarbonate'), L('Fosfat', 'Phosphate'), L('Kullanım', 'Use')], [
        ('Regiocit' + cite('{parma23}'), '—', '0', '0', '0', L('Sitrat 18 mmol/L; filtre öncesi', 'Citrate 18 mmol/L; before the filter')),
        ('Biphozyl' + cite('{parma23}'), '—', '0', '22', num(1.0), L('Sitratla; fosfatlı', 'With citrate; contains phosphate')),
        ('Ci-Ca Dialysate K2 / K4' + cite('{d_sol}'), '2 / 4', '0', '20', '0', L('Sitratlı CVVHD', 'Citrate CVVHD')),
        ('Ci-Ca Dialysate K2 / K4 Plus' + cite('{d_sol}'), '2 / 4', '0', '20', num(1.25), L('Sitratlı CVVHD; fosfatlı', 'Citrate CVVHD; contains phosphate')),
        ('multiBic' + cite('{d_sol}'), '0 / 2 / 3 / 4', num(1.5), '35', '0', L('Sitratsız devre', 'Circuit without citrate')),
        ('multiPlus' + cite('{d_sol}'), '2', '—', '35', num(1.0), L('Fosfatlı', 'Contains phosphate'))]) + ul([
            ('Değerler mmol/L’dir. Sitratlı devrede diyalizat ve replasman kalsiyumsuz olmalıdır.{delphi26}', 'Values are in mmol/L. With citrate, dialysate and replacement must be calcium-free.{delphi26}'),
            ('Fosfatlı çözelti hipofosfatemiyi %68,9’dan %15,6’ya indirdi; glukozsuz üründe hipoglisemi %8,9 oldu.{phos26} Glukozu izleyin.', 'Phosphate-containing fluid cut hypophosphataemia from 68.9% to 15.6%; hypoglycaemia occurred in 8.9%.{phos26} Monitor glucose.'),
            ('Çözelti potasyumunu seçmek için karşılaştırmalı çalışma bulunamadı; araçtaki öneri klinik pratiğe dayanır.', 'No comparative trial was found to guide fluid potassium; the tool’s suggestion follows clinical practice.')])

    izlem = ul([
        ('<b>Elektrolit, asit-baz, fosfat, Mg, iyonize Ca:</b> 6–12 saatte bir.{cjasn23}', '<b>Electrolytes, acid–base, phosphate, Mg, ionised Ca:</b> every 6–12 h.{cjasn23}'),
        ('<b>Sitrat:</b> filtre sonrası iyonize Ca 0,25–0,35 mmol/L, birikme riski yüksekse 0,40’a kadar;{delphi26} sistemik iyonize Ca 1,1–1,3 mmol/L.{tandon20}', '<b>Citrate:</b> post-filter ionised Ca 0.25–0.35 mmol/L, up to 0.40 if accumulation risk is high;{delphi26} systemic ionised Ca 1.1–1.3 mmol/L.{tandon20}'),
        ('<b>Sitrat birikimi:</b> toplam/iyonize Ca ≥2,5. Kan akımını azaltın veya efluenti artırın; sürerse sitratı kesin.{delphi26}', '<b>Citrate accumulation:</b> total/ionised Ca ≥2.5. Lower blood flow or raise effluent; stop citrate if it persists.{delphi26}'),
        ('<b>Sitrat fazlası (metabolik alkaloz):</b> efluenti artırın veya sıvının bikarbonatını azaltın.{delphi26}', '<b>Excess citrate (metabolic alkalosis):</b> raise effluent or lower fluid bicarbonate.{delphi26}'),
        ('<b>Heparin:</b> RICH çalışmasında aPTT hedefi 45–60 sn idi. Sitrat filtre ömrünü uzattı (47’ye karşı 26 saat), kanamayı azalttı, ama yeni enfeksiyon daha sıktı (%68,0’a karşı %55,4).{rich}', '<b>Heparin:</b> RICH targeted aPTT 45–60 s. Citrate prolonged filter life (47 vs 26 h) and reduced bleeding, but new infections were more frequent (68.0% vs 55.4%).{rich}'),
        ('<b>Kateter:</b> sırasıyla sağ juguler, femoral, sol juguler; subklavyenden kaçının. 12F; sağ juguler 12 cm, sol juguler 20 cm, femoral en az 24 cm.{srlf25} İşlev bozukluğu sağ jugulerde %6,6, femoralde %10,3, sol jugulerde %19,5.{parienti10}', '<b>Catheter:</b> right jugular, then femoral, then left jugular; avoid subclavian. 12F; right jugular 12 cm, left jugular 20 cm, femoral at least 24 cm.{srlf25} Dysfunction: right jugular 6.6%, femoral 10.3%, left jugular 19.5%.{parienti10}'),
        ('<b>Antibiyotik:</b> meropenem ve piperasilin/tazobaktam dozu RRT yoğunluğuna ve idrar miktarına göre değişir.{smarrt25} CRRT başlarken, durunca ve doz değişince antibiyotikleri gözden geçirin.', '<b>Antibiotics:</b> meropenem and piperacillin/tazobactam doses depend on KRT intensity and urine output.{smarrt25} Review antibiotics when CRRT starts, stops or changes dose.'),
        ('<b>Kesme:</b> idrarı her gün değerlendirin; filtre bittiğinde acil ölçüt yoksa hemen yenisini başlatmayın.{srlf25} Stabil hastalarda yalnız gerektikçe diyaliz, düzeltilmemiş analizde daha çok böbrek iyileşmesi sağladı (%64’e karşı %50).{liberate}', '<b>Stopping:</b> assess urine output daily; when a filter ends, do not restart at once without urgent criteria.{srlf25} In stable patients, dialysis only when indicated gave more kidney recovery in the unadjusted analysis (64% vs 50%).{liberate}')])

    yontem = ul([
        ('Efluent = diyalizat + replasman + net UF; doz = efluent / doz ağırlığı.{cjasn23}', 'Effluent = dialysate + replacement + net UF; dose = effluent / dosing weight.{cjasn23}'),
        ('Reçete dozu 25 mL/kg/saat, gerçekleşen hedef 20–25 mL/kg/saat (1A).{kdigo12}', 'Prescribed dose 25 mL/kg/h, delivered target 20–25 mL/kg/h (1A).{kdigo12}'),
        ('Etkin doz = efluent × Qb / (Qb + ön dilüsyon) / ağırlık.', 'Effective dose = effluent × Qb / (Qb + predilution) / weight.'),
        ('Filtrasyon fraksiyonu = (replasman + net UF) / (plazma akımı + ön dilüsyon); plazma akımı = Qb × (1 − Hct).{tandon20} Hct boşsa %30 alınır.', 'Filtration fraction = (replacement + net UF) / (plasma flow + predilution); plasma flow = Qb × (1 − Hct).{tandon20} Hct defaults to 30% if empty.'),
        ('Sitrat hızı = sitrat dozu (mmol/L kan) × Qb / çözelti derişimi. Aralık 3–6 mmol/L,{cjasn23} basitleştirilmiş protokolde 2,5–3.{parma23} Araç 3, birikme riskinde 2,5 ile başlar.', 'Citrate rate = citrate dose (mmol/L blood) × Qb / solution concentration. Range 3–6 mmol/L,{cjasn23} 2.5–3 in a simplified protocol.{parma23} The tool starts at 3, or 2.5 when accumulation risk is high.'),
        ('Sodyum tahmini tek kompartmanlı karışım modelidir;{chen23} toplam vücut suyu erkekte 0,6, kadında ve cinsiyet boşsa 0,5 × doz ağırlığı alınır. İdrar, ilaç ve beslenme sıvıları hesaba katılmaz.', 'The sodium estimate is a single-compartment mixing model;{chen23} total body water is 0.6 (men) or 0.5 (women, or sex not entered) × dosing weight. Urine, drugs and feeds are not included.'),
        ('İdeal ağırlık Devine formülüyle, düzeltilmiş ağırlık = ideal + 0,4 × (gerçek − ideal). BKİ ≥30 ise düzeltilmiş ağırlık kullanılır.', 'Ideal weight uses the Devine formula; adjusted = ideal + 0.4 × (actual − ideal). Adjusted weight is used when BMI ≥30.')])

    msg = {k: [t, cite(L(a, b))] for k, (t, a, b) in MSG.items()}
    data = dict(
        ad={d['id']: pick(d['ad']) for *_, ds in DURUMLAR for d in ds}, m=msg,
        f=[dict(ad=ad, c=ci, an=z.startswith('AN69'), z=L(z.replace('Polysulfone', 'polisülfon'), z), m2=m, v=v, w=w or 0, a=a, b=b) for _, ad, ci, z, m, v, w, a, b, _ in FILTRE],
        t=dict(
            std=pick(STD), saat=L('mL/saat', 'mL/h'), dk=L('mL/dk', 'mL/min'), kgsa=L('mL/kg/saat', 'mL/kg/h'), sayi=L('seçili', 'selected'), kilo=L('Kilo girince akımlar hesaplanır.', 'Enter weight to calculate flows.'),
            mod=L('Mod', 'Mode'), filtre=L('Filtre', 'Filter'), ak=L('Antikoagülasyon', 'Anticoagulation'), doz=L('Reçete dozu', 'Prescribed dose'), dikkat=L('Dikkat', 'Caution'), dur=L('Önce bunu düzeltin', 'Fix this first'),
            sit=L('Bölgesel sitrat', 'Regional citrate'), hep=L('Sistemik heparin', 'Systemic heparin'), yok=L('Antikoagülansız', 'No anticoagulation'),
            aksit=L('Filtre sonrası iyonize Ca %1 mmol/L', 'Post-filter ionised Ca %1 mmol/L'), akhep=L('Kurum protokolü; aPTT 45–60 sn (RICH)', 'Local protocol; aPTT 45–60 s (RICH)'), akahep=L('Mevcut sistemik antikoagülan yeterli olabilir', 'Existing systemic anticoagulation may suffice'),
            endikasyon=L('Endikasyon', 'Indication'), agirlik=L('Doz ağırlığı', 'Dosing weight'), ag=dict(g=L('gerçek', 'actual'), d=L('düzeltilmiş', 'adjusted'), i=L('ideal', 'ideal')),
            qb=L('Kan akımı (Qb)', 'Blood flow (Qb)'), qd=L('Diyalizat (Qd)', 'Dialysate (Qd)'), pre=L('Replasman, ön dilüsyon', 'Replacement, predilution'), post=L('Replasman, son dilüsyon', 'Replacement, postdilution'),
            reg='Regiocit', tsc=L('%4 trisodyum sitrat', '4% trisodium citrate'), regn=L('filtre öncesi; efluente dahil', 'before the filter; included in effluent'), tscn=L('dozun dışında; cihazın çektiği sıvıya ekleyin', 'on top of the dose; add to fluid removed by the machine'),
            nuf=L('Net ultrafiltrasyon', 'Net ultrafiltration'), eff=L('Toplam efluent', 'Total effluent'), etkin=L('Etkin doz (ön dilüsyon düzeltmeli)', 'Effective dose (predilution-corrected)'), sure=L('20 mL/kg/saat için en az çalışma', 'Minimum run time for 20 mL/kg/h'), gun=L('saat/gün', 'h/day'),
            ff=L('Filtrasyon fraksiyonu', 'Filtration fraction'), cozelti=L('Çözelti', 'Fluid'), ca=L('Kalsiyum', 'Calcium'), can=L('Sistemik iyonize Ca 1,1–1,3 mmol/L olacak şekilde, cihaz veya kurum protokolüyle', 'To systemic ionised Ca 1.1–1.3 mmol/L, by machine or local protocol'),
            bik=L('Bikarbonat tamponlu', 'Bicarbonate-buffered'), cayok=L('kalsiyumsuz', 'calcium-free'), k02=L('K 0–2 mmol/L, sık K ölçümüyle', 'K 0–2 mmol/L with frequent K checks'), k4=L('K 4 mmol/L', 'K 4 mmol/L'), k2=L('K 2–4 mmol/L, düzeye göre', 'K 2–4 mmol/L by level'),
            fos=L('fosfatlı', 'with phosphate'), fosyok=L('fosfatsız, düzey normale inince fosfatlı', 'phosphate-free, then with phosphate once normal'),
            izlem=L('İzlem', 'Monitoring'), izl=L('Elektrolit, kan gazı, P, Mg, iyonize Ca 6–12 saatte bir; idrar günlük', 'Electrolytes, blood gas, P, Mg, ionised Ca every 6–12 h; urine output daily'), izs=L('toplam/iyonize Ca oranı günlük, riskte daha sık', 'total/ionised Ca ratio daily, more often if at risk'),
            degis=L('Filtre değişimi', 'Filter change'), degisn=L('Pıhtılaşma veya basınç artışında; üretici süresini (genellikle 72 saat) aşmayın', 'On clotting or rising pressures; do not exceed the manufacturer limit (usually 72 h)'),
            kat=L('Kateter', 'Catheter'), katn=L('12F; sağ juguler 12 cm, femoral ≥24 cm, sol juguler 20 cm', '12F; right jugular 12 cm, femoral ≥24 cm, left jugular 20 cm'),
            varsay=L('Hct girilmedi, %30 varsayıldı', 'Hct not entered, 30% assumed'), baslik=L('CRRT başlangıç reçetesi (taslak)', 'CRRT starting prescription (draft)'), notlar=L('Uyarılar', 'Warnings'),
            altbilgi=L('Karar desteğidir; uygulamadan önce sorumlu hekim onaylar. anestezim.com/ybu-crrt/', 'Decision support; the responsible physician must approve before use. anestezim.com/en/ybu-crrt/'), kop=L('Kopyalandı', 'Copied'), kopyok=L('Kopyalanamadı', 'Could not copy'),
            h=dict(kg=L('Kilo 30–300 kg arasında olmalı.', 'Weight must be 30–300 kg.'), boy=L('Boy 120–230 cm arasında olmalı.', 'Height must be 120–230 cm.'), hct=L('Hematokrit %10–65 arasında olmalı.', 'Haematocrit must be 10–65%.'), na=L('Na 90–200 arasında olmalı.', 'Na must be 90–200.'), k=L('K 1–12 arasında olmalı.', 'K must be 1–12.'),
                   po4=L('Fosfat 0,1–25 mg/dL arasında olmalı.', 'Phosphate must be 0.1–25 mg/dL.'), lak=L('Laktat 0–40 arasında olmalı.', 'Lactate must be 0–40.'), nuf=L('Net UF 0–1000 mL/saat arasında olmalı.', 'Net UF must be 0–1000 mL/h.'), doz=L('Doz 10–60 mL/kg/saat arasında olmalı.', 'Dose must be 10–60 mL/kg/h.'),
                   qb=L('Kan akımı 50–450 mL/dk arasında olmalı.', 'Blood flow must be 50–450 mL/min.'), cit=L('Sitrat dozu 1,5–6 mmol/L arasında olmalı.', 'Citrate dose must be 1.5–6 mmol/L.'), pre=L('Ön dilüsyon payı %0–100 arasında olmalı.', 'Predilution share must be 0–100%.'))))
    js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')

    refs = ''
    for i, k in enumerate(used):
        t, u, pm = REF[k]
        doi = u.startswith('10.')
        links = [f'<a class="verify" href="{E("https://doi.org/" + u if doi else u)}" target="_blank" rel="noopener noreferrer">{E("DOI: " + u) if doi else L("Belgeyi aç", "Open document")}</a>'] if u else []
        if pm:
            links.append(f'<a class="verify" href="https://pubmed.ncbi.nlm.nih.gov/{pm}/" target="_blank" rel="noopener noreferrer">PMID: {pm}</a>')
        refs += f'<li id="k{i + 1}"><span class="n">{i + 1}</span><span>{E(t)}<br>{" · ".join(links)}</span></li>'

    body = f"""    <div id="cr" class="last ms cr">
      <section class="card ms-arac" id="secim" aria-labelledby="ms-h">
        <div class="ms-sol">
          <div class="ms-bas"><h2 id="ms-h">{L('Hastayı tanımlayın', 'Describe the patient')}</h2><button type="button" class="ms-temizle" id="ms-temizle" hidden>{icon('rotate-ccw')}{L('Temizle', 'Clear')}</button></div>
          <p class="muted small">{L('Erişkin hasta içindir. Birden fazla durum seçebilirsiniz. Bilgiler cihazınızdan çıkmaz ve saklanmaz.', 'For adult patients. You can select several conditions. Data are not stored and never leave your device.')}</p>
          {secim}
          <form id="cr-form" autocomplete="off">
            <fieldset class="ms-grup ms-g-hastalik"><legend><span class="ms-gi">{icon('user')}</span><span class="ms-gt"><b>{L('Hasta bilgileri', 'Patient data')}</b><small>{L('Yalnız kilo zorunlu', 'Only weight is required')}</small></span></legend>
            <div class="cr-alan">{form}</div></fieldset>
            <details class="pd-i cr-ayar"><summary>{icon('sliders-horizontal')}<h3>{L('Mod, doz ve akımları elle ayarla', 'Set mode, dose and flows manually')}</h3>{icon('chevron-down')}</summary><div class="pd-ic cr-alan">{ayar}</div></details>
            <p class="pd-uy" id="cr-hata" role="status" hidden></p>
          </form>
        </div>
        <div class="ms-sag"><div class="ms-sonuc" id="ms-sonuc" aria-live="polite"></div></div>
        <a class="ms-bar" id="ms-bar" href="#ms-sonuc" hidden><span><small></small><b></b></span>{icon('chevron-down')}</a>
      </section>

      <section class="card cr-rx" id="recete" aria-labelledby="rx-h" hidden>
        <div class="ms-bas"><h2 id="rx-h">{L('CRRT başlangıç reçetesi', 'CRRT starting prescription')}</h2><div class="cr-dug"><button type="button" class="btn btn-ghost" id="cr-kopya">{icon('copy')}<span>{L('Kopyala', 'Copy')}</span></button><button type="button" class="btn btn-ghost" id="cr-yazdir">{icon('file-text')}<span>{L('Yazdır', 'Print')}</span></button></div></div>
        <p class="cr-kimlik" aria-hidden="true"><span>{L('Hasta', 'Patient')}:</span><span>{L('Tarih / saat', 'Date / time')}:</span><span>{L('Hekim / imza', 'Physician / signature')}:</span></p>
        <dl id="cr-liste"></dl>
        <p class="muted small">{L('Taslaktır. Uygulamadan önce sorumlu hekim cihaz ve kurum protokolüyle doğrular. Heparin ve kalsiyum infüzyon dozları burada verilmez.', 'A draft. The responsible physician must verify it against the machine and local protocol. Heparin and calcium infusion doses are not given here.')}</p>
      </section>

      <section aria-labelledby="durumlar">
        <h2 id="durumlar">{L('Endikasyona göre filtre ve mod', 'Filter and mode by indication')}</h2>
        <p class="muted small" id="cr-durnot">{L('Başlığa dokununca açılır. Yukarıda seçim yaparsanız yalnız seçtikleriniz gösterilir.', 'Tap a heading to open it. If you select conditions above, only those are shown.')}</p>
        <div class="pd-liste">{kartlar}</div>
      </section>

      <section class="cr-bil" aria-label="{L('Bilgi', 'Reference information')}">
        {acilir('modlar', 'arrow-left-right', L('Modlar: CVVHD, CVVHDF, CVVH', 'Modes: CVVHD, CVVHDF, CVVH'), modlar)}
        {acilir('filtreler', 'layers', L('Filtreler ve özel zarlar', 'Filters and special membranes'), filtreler)}
        {acilir('sivilar', 'droplets', L('Diyalizat ve replasman çözeltileri', 'Dialysate and replacement fluids'), sivi)}
        {acilir('izlem', 'clipboard-check', L('İzlem, antikoagülasyon ve kesme', 'Monitoring, anticoagulation and stopping'), izlem)}
        {acilir('yontem', 'sigma', L('Hesap nasıl yapılır?', 'How is it calculated?'), yontem)}
        @@KAY@@
      </section>

      <aside class="callout"><strong>{L('Klinik kararın yerine geçmez.', 'Does not replace clinical judgement.')}</strong> {L('Sağlık çalışanları için karar desteğidir. Bir üretici tarafından desteklenmemiştir; ürün adları karşılaştırma içindir ve Türkiye’de satışta olduklarını göstermez. Çocuk hasta kapsam dışıdır.', 'Decision support for healthcare professionals. Not sponsored by any manufacturer; product names are for comparison and do not indicate availability. Children are out of scope.')}</aside>
    </div>
    <script type="application/json" id="ms-veri">{js}</script>"""
    kay = acilir('kaynaklar', 'book-open', L(f'Kaynaklar ({len(used)})', f'References ({len(used)})'),
                 f'<ol class="ref-list">{refs}</ol><p class="muted small">{L("Son güncelleme", "Last updated")}: {pick(TARIH)}. ' + L('SRLF 2025, SRLF/SFAR 2015, sitrat Delphi 2026 ve derlemeler tam metinden, KDIGO 2012 kılavuz belgesinden, SSC 2026 önerileri kuruluşun öneri sayfasından, çalışma sonuçlarının çoğu PubMed özetlerinden alındı. KDIGO’nun ABH güncellemesi bu tarihte görüşe açık taslaktı; öneri kaynağı olarak kullanılmadı.', 'SRLF 2025, SRLF/SFAR 2015, the 2026 citrate Delphi and the reviews were read in full text, KDIGO 2012 from the guideline document, SSC 2026 from the society’s recommendations page, and most trial results from PubMed abstracts. The KDIGO AKI update was still a public review draft on this date and was not used.') + '</p>')
    body = body.replace('@@KAY@@', kay)
    return head(f'{title} — Anestezim', lead, root, 'ybu-crrt/') + nav(root, 'yogun-bakim') + f"""
<main id="icerik">
<header class="page-hero icu">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="../">{L('Ana sayfa', 'Home')}</a>{icon("chevron-right")}<a href="../yogun-bakim/">{L('Yoğun Bakım', 'Intensive Care')}</a>{icon("chevron-right")}<span aria-current="page">{E(title)}</span></nav>
    <h1>{E(title)}</h1>
    <p class="lead">{E(lead)}</p>
  </div>
</header>
<section style="--c:var(--icu-ink)">
  <div class="container tool-page wide">
{body}
  </div>
</section>
</main>
""" + footer(root).replace('</body>', '<script src="../assets/js/ybu-crrt.js" defer></script></body>')
