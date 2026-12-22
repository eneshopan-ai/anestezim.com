"""YBÜ'de mama seçimi sayfasının içeriği (/ybu-mama-secimi/, /en/ybu-mama-secimi/). tools/build.py çağırır.

Kural: her tıbbi cümle REF'teki doğrulanmış bir kaynağa, her ürün değeri URUN_KAYNAK'taki üretici belgesine dayanır.
Üretici belgesi bulunamayan ürünün değeri yazılmaz. Birden çok durum seçildiğinde çıkan özet, tek tek önerilerin
birleştirilmesidir (assets/js/ybu-mama-secimi.js); kural eklerken iki dosyayı birlikte güncelleyin.
"""
import html, json, re

E = html.escape
TARIH = ('22 Aralık 2026', '22 December 2026')

# (anahtar, künye, DOI, PMID) — hepsi PubMed kaydından alındı
REF = [
    ('espen23', 'Singer P, Blaser AR, Berger MM, et al. ESPEN practical and partially revised guideline: Clinical nutrition in the intensive care unit. Clin Nutr. 2023;42(9):1671-1689.', '10.1016/j.clnu.2023.07.011', '37517372'),
    ('aspen16', 'McClave SA, Taylor BE, Martindale RG, et al. Guidelines for the Provision and Assessment of Nutrition Support Therapy in the Adult Critically Ill Patient: Society of Critical Care Medicine (SCCM) and American Society for Parenteral and Enteral Nutrition (A.S.P.E.N.). JPEN J Parenter Enteral Nutr. 2016;40(2):159-211.', '10.1177/0148607115621863', '26773077'),
    ('aspen22', 'Compher C, Bingham AL, McCall M, et al. Guidelines for the provision of nutrition support therapy in the adult critically ill patient: The American Society for Parenteral and Enteral Nutrition. JPEN J Parenter Enteral Nutr. 2022;46(1):12-41.', '10.1002/jpen.2267', '34784064'),
    ('esicm17', 'Reintam Blaser A, Starkopf J, Alhazzani W, et al. Early enteral nutrition in critically ill patients: ESICM clinical practice guidelines. Intensive Care Med. 2017;43(3):380-398.', '10.1007/s00134-016-4665-0', '28168570'),
    ('kidney24', 'Sabatino A, Fiaccadori E, Barazzoni R, et al. ESPEN practical guideline on clinical nutrition in hospitalized patients with acute or chronic kidney disease. Clin Nutr. 2024;43(9):2238-2254.', '10.1016/j.clnu.2024.08.002', '39178492'),
    ('liver19', 'Plauth M, Bernal W, Dasarathy S, et al. ESPEN guideline on clinical nutrition in liver disease. Clin Nutr. 2019;38(2):485-521.', '10.1016/j.clnu.2018.12.022', '30712783'),
    ('panc24', 'Arvanitakis M, Ockenga J, Bezmarevic M, et al. ESPEN practical guideline on clinical nutrition in acute and chronic pancreatitis. Clin Nutr. 2024;43(2):395-412.', '10.1016/j.clnu.2023.12.019', '38169174'),
    ('surg25', 'Weimann A, Bezmarevic M, Braga M, et al. ESPEN guideline on clinical nutrition in surgery - Update 2025. Clin Nutr. 2025;53:222-261.', '10.1016/j.clnu.2025.08.029', '40957230'),
    ('poly23', 'Wunderle C, Gomes F, Schuetz P, et al. ESPEN guideline on nutritional support for polymorbid medical inpatients. Clin Nutr. 2023;42(9):1545-1568.', '10.1016/j.clnu.2023.06.023', '37478809'),
    ('burn13', 'Rousseau AF, Losser MR, Ichai C, et al. ESPEN endorsed recommendations: nutritional therapy in major burns. Clin Nutr. 2013;32(4):497-502.', '10.1016/j.clnu.2013.02.012', '23582468'),
    ('rfs20', 'da Silva JSV, Seres DS, Sabino K, et al. ASPEN Consensus Recommendations for Refeeding Syndrome. Nutr Clin Pract. 2020;35(2):178-195.', '10.1002/ncp.10474', '32115791'),
    ('doig15', 'Doig GS, Simpson F, Heighes PT, et al. Restricted versus continued standard caloric intake during the management of refeeding syndrome in critically ill adults: a randomised, parallel-group, multicentre, single-blind controlled trial. Lancet Respir Med. 2015;3(12):943-52.', '10.1016/S2213-2600(15)00418-X', '26597128'),
    ('target18', 'TARGET Investigators; Chapman M, Peake SL, et al. Energy-Dense versus Routine Enteral Nutrition in the Critically Ill. N Engl J Med. 2018;379(19):1823-1834.', '10.1056/NEJMoa1811687', '30346225'),
    ('effort23', 'Heyland DK, Patel J, Compher C, et al. The effect of higher protein dosing in critically ill patients with high nutritional risk (EFFORT Protein): an international, multicentre, pragmatic, registry-based randomised trial. Lancet. 2023;401(10376):568-576.', '10.1016/S0140-6736(22)02469-2', '36708732'),
    ('effortaki', 'Stoppe C, Patel JJ, Zarbock A, et al. The impact of higher protein dosing on outcomes in critically ill patients with acute kidney injury: a post hoc analysis of the EFFORT protein trial. Crit Care. 2023;27(1):399.', '10.1186/s13054-023-04663-8', '37853490'),
    ('precise24', 'Bels JLM, Thiessen S, van Gassel RJJ, et al. Effect of high versus standard protein provision on functional recovery in people with critical illness (PRECISe): an investigator-initiated, double-blinded, multicentre, parallel-group, randomised controlled trial in Belgium and the Netherlands. Lancet. 2024;404(10453):659-669.', '10.1016/S0140-6736(24)01304-7', '39153816'),
    ('targetp25', 'Summers MJ, Chapple LS, Karahalios A, et al. Augmented Enteral Protein During Critical Illness: The TARGET Protein Randomized Clinical Trial. JAMA. 2025;334(4):319-328.', '10.1001/jama.2025.9110', '40495743'),
    ('nutrirea3', 'Reignier J, Plantefeve G, Mira JP, et al. Low versus standard calorie and protein feeding in ventilated adults with shock: a randomised, controlled, multicentre, open-label, parallel-group trial (NUTRIREA-3). Lancet Respir Med. 2023;11(7):602-612.', '10.1016/S2213-2600(23)00092-9', '36958363'),
    ('cara21', 'Cara KC, Beauchesne AR, Wallace TC, et al. Safety of Using Enteral Nutrition Formulations Containing Dietary Fiber in Hospitalized Critical Care Patients: A Systematic Review and Meta-Analysis. JPEN J Parenter Enteral Nutr. 2021;45(5):882-906.', '10.1002/jpen.2210', '34165812'),
    ('carteron21', 'Carteron L, Samain E, Winiszewski H, et al. Semi-elemental versus polymeric formula for enteral nutrition in brain-injured critically ill patients: a randomized trial. Crit Care. 2021;25(1):31.', '10.1186/s13054-020-03456-7', '33472680'),
    ('bhur24', 'Bhurayanontachai R, Wacharasint P, Somboonviboon D, et al. Comparative efficacy of peptide-based versus standard polymeric enteral nutrition in ICU patients at high nutritional risk: a multicenter randomized controlled trial. Sci Rep. 2024;14(1):14349.', '10.1038/s41598-024-65277-w', '38906990'),
    ('petrov09', 'Petrov MS, Loveday BP, Pylypchuk RD, et al. Systematic review and meta-analysis of enteral nutrition formulations in acute pancreatitis. Br J Surg. 2009;96(11):1243-52.', '10.1002/bjs.6862', '19847860'),
    ('dm26', 'Hamdy O, Bannuru RR, Christofides EA, et al. Diabetes-specific nutritional formulas for tube feeding in patients with hyperglycemia: a systematic review and meta-analysis. BMJ Open Diabetes Res Care. 2026;14(5):e006281.', '10.1136/bmjdrc-2026-006281', '42716575'),
    ('mesejo15', 'Mesejo A, Montejo-González JC, Vaquerizo-Alonso C, et al. Diabetes-specific enteral nutrition formula in hyperglycemic, mechanically ventilated, critically ill patients: a prospective, open-label, blind-randomized, multicenter study. Crit Care. 2015;19:390.', '10.1186/s13054-015-1108-1', '26549276'),
    ('steen18', 'van Steen SC, Rijkenberg S, Sechterberger MK, et al. Glycemic Effects of a Low-Carbohydrate Enteral Formula Compared With an Enteral Formula of Standard Composition in Critically Ill Patients: An Open-Label Randomized Controlled Clinical Trial. JPEN J Parenter Enteral Nutr. 2018;42(6):1035-1045.', '10.1002/jpen.1045', '30133840'),
    ('omega11', 'Rice TW, Wheeler AP, Thompson BT, et al. Enteral omega-3 fatty acid, gamma-linolenic acid, and antioxidant supplementation in acute lung injury. JAMA. 2011;306(14):1574-81.', '10.1001/jama.2011.1435', '21976613'),
    ('coch19', 'Dushianthan A, Cusack R, Burgess VA, et al. Immunonutrition for acute respiratory distress syndrome (ARDS) in adults. Cochrane Database Syst Rev. 2019;1(1):CD012041.', '10.1002/14651858.CD012041.pub2', '30677127'),
    ('metaplus14', 'van Zanten AR, Sztark F, Kaisers UX, et al. High-protein enteral nutrition enriched with immune-modulating nutrients vs standard high-protein enteral nutrition and nosocomial infections in the ICU: a randomized clinical trial. JAMA. 2014;312(5):514-24.', '10.1001/jama.2014.7698', '25096691'),
    ('redoxs13', 'Heyland D, Muscedere J, Wischmeyer PE, et al. A randomized trial of glutamine and antioxidants in critically ill patients. N Engl J Med. 2013;368(16):1489-97.', '10.1056/NEJMoa1212722', '23594003'),
    ('reen22', 'Heyland DK, Wibbenmeyer L, Pollack J, et al. A Randomized Trial of Enteral Glutamine for Treatment of Burn Injuries. N Engl J Med. 2022;387(11):1001-1010.', '10.1056/NEJMoa2203364', '36082909'),
    ('bertolini03', 'Bertolini G, Iapichino G, Radrizzani D, et al. Early enteral immunonutrition in patients with severe sepsis: results of an interim analysis of a randomized multicentre clinical trial. Intensive Care Med. 2003;29(5):834-40.', '10.1007/s00134-003-1711-5', '12684745'),
    ('talpers92', 'Talpers SS, Romberger DJ, Bunce SB, et al. Nutritionally associated increased carbon dioxide production. Excess total calories vs high proportion of carbohydrate calories. Chest. 1992;102(2):551-5.', '10.1378/chest.102.2.551', '1643946'),
    ('cereda15', 'Cereda E, Klersy C, Serioli M, et al. A nutritional formula enriched with arginine, zinc, and antioxidants for the healing of pressure ulcers: a randomized trial. Ann Intern Med. 2015;162(3):167-74.', '10.7326/M14-0696', '25643304'),
    ('pan24', 'Pan S, Cheah L, Bushra R, et al. Impact of early enteral feed composition on the rate of chyle leak post-esophagectomy. Dis Esophagus. 2024;37(6):doae008.', '10.1093/dote/doae008', '38366666'),
]

REF_N = {k: i + 1 for i, (k, *_) in enumerate(REF)}

# Ürün değerlerinin alındığı üretici belgeleri: anahtar -> (kısa ad, adres)
URUN_KAYNAK = {
    'abbott-nz': ('Abbott NZ 2023', 'https://www.family.abbott/content/dam/an/familyabbott/au-en/abbott-family/documents/Abbott-Range-Card-NZ-Aug23.pdf'),
    'abbott-pt': ('Abbott PT', 'https://dam.abbott.com/pt-prt/products/nutrition/vademecum-Ani-portugal.pdf'),
    'abbott-es': ('Abbott ES', 'https://dam.abbott.com/es-es/nutrition/a/Nutricion%20(adulta%20e%20infantil)%20-%20Cicatrizacion%20de%20heridas%20-%20ABOUND.pdf'),
    'nut-se': ('Nutricia SE', 'https://cdn.hjm.aws.inera.se/6bce8fa6-7e54-43f4-b563-8491e635d7c4/b41d11e1-4eb2-491d-9c8f-adac9065ebb2/NutrisonAdvancedSjukdomsspecifika.pdf'),
    'nut-std': ('Nutricia NZ 2025', 'https://nutricia.com.au/paediatrics/wp-content/uploads/sites/6/2025/04/NUT1398_Nutrison-Factsheet_NZ-3-04-25.pdf'),
    'nut-en': ('Nutricia NZ 2025', 'https://nutricia.com.au/paediatrics/wp-content/uploads/sites/6/2025/04/NUT1398_Nutrison-Energy-Factsheet_NZ-3-04-25.pdf'),
    'nut-mf': ('Nutricia AU 2020', 'https://nutricia.com.au/adult/wp-content/uploads/sites/7/2020/11/Nutrison-MF-Factsheet-AUS-Sept-2020_NEW.pdf'),
    'nut-pp': ('Nutricia AU 2024', 'https://nutricia.com.au/adult/wp-content/uploads/sites/7/2024/03/DRM0016_Nutrison_Protein_Plus_Fact_Sheet_AU_Feb_2024.pdf'),
    'nut-ppmf': ('Nutricia AU 2024', 'https://nutricia.com.au/adult/wp-content/uploads/sites/7/2024/03/DRM0016_Nutrison_Protein_Plus_MF_AU_Feb_2024.pdf'),
    'nes-dk': ('Nestlé DK 2026', 'https://sw.dk/wp-content/uploads/2026/06/2605_Sondnaring_ProdGuide_A6_DK_dig.pdf'),
    'nes-nd': ('Nestlé SE', 'https://cdn.hjm.aws.inera.se/1700321f-3d2f-4046-86b8-de89df36035d/8dd004e4-3197-46da-8c96-861663e8c9b8/novasource%20diabet.pdf'),
    'nes-imp': ('Nestlé', 'https://nl.factory.nestlehealthscience.com/sites/default/files/asset-library/documents/nutritional-table-fr/nutritionnelle_impact_enteral.pdf'),
    'fk-nl': ('Fresenius NL 2024', 'https://fresenius-kabi.com/nl/documents/Productoverzicht_Sonde_jul24.pdf'),
    'fk-hepa': ('Fresenius 2019', 'https://www.fresubin.com/ua/sites/default/files/2020-02/Productsheet_Hepa_2019.pdf'),
    'fk-diben': ('Fresenius SE', 'https://cdn.hjm.aws.inera.se/8ea7154b-15cd-4be6-bd07-b443f675a31c/8f59109c-4919-4823-b846-4e9b873a1b49/FKSEN550022022_produktblad_diben.pdf'),
    'nes-tr': ('Nestlé TR', 'https://www.nestlehealthscience.com.tr/markalar/impact/impact-glutamin'),
    'fk-rec': ('Fresenius DE 2024', 'https://fresubin.com/de/sites/default/files/2024-07/Datenblatt_LMIV_Reconvan_2024.pdf'),
}
KG = ' mOsm/kg'
# (ad, 100 mL'de kcal, protein g, lif g, Na mg, K mg, P mg, ozmolarite mOsm/L ya da 'n mOsm/kg', kaynak, not TR, not EN); None = belgede okunamadı
URUNLER = [
    ('standart', ('Standart polimerik, lifsiz', 'Standard polymeric, fibre-free'), [
        ('Nutrison', 100, 4.0, 0, 100, 150, 72, '305' + KG, 'nut-std', '', ''),
        ('Osmolite', 100, 4.0, 0, 88, 148, 68, 244, 'abbott-nz', '', '')]),
    ('lifli', ('Standart polimerik, lifli', 'Standard polymeric, with fibre'), [
        ('Nutrison Multi Fibre', 103, 4.0, 1.5, 100, 150, 72, '300' + KG, 'nut-mf', '', ''),
        ('Jevity', 105, 4.0, 1.76, 93, 157, 72, 249, 'abbott-nz', '', ''),
        ('Isosource Standard Fibre', 103, 3.9, 1.5, 80, 135, 60, 266, 'nes-dk', 'çözünür/çözünmez 50:50', 'soluble/insoluble 50:50'),
        ('Novasource GI Control', 110, 4.1, 2.1, 70, 155, 65, 285, 'nes-dk', 'çözünür lif', 'soluble fibre')]),
    ('protein', ('Yüksek proteinli', 'High protein'), [
        ('Nutrison Protein Plus', 125, 6.3, 0, 111, 168, 90, '340' + KG, 'nut-pp', 'lifsiz', 'fibre-free'),
        ('Nutrison Protein Plus Multi Fibre', 128, 6.3, 1.5, 111, 168, 90, '360' + KG, 'nut-ppmf', '', ''),
        ('Isosource Protein', 130, 6.7, 0, 90, 150, 75, 283, 'nes-dk', 'lifsiz', 'fibre-free'),
        ('Jevity Plus', 120, 5.55, 2.2, 108, 185, 80, 361, 'abbott-nz', '', ''),
        ('Fresubin 1800 Complete', 120, 6.0, 2.0, None, None, None, 345, 'fk-nl', '', '')]),
    ('enerji', ('Enerji yoğun (≥1,5 kcal/mL)', 'Energy-dense (≥1.5 kcal/mL)'), [
        ('Nutrison Energy', 150, 6.0, 0, 134, 201, 108, None, 'nut-en', 'lifsiz', 'fibre-free'),
        ('Isosource Energy', 157, 6.1, 0, 120, 190, 90, 372, 'nes-dk', 'lifsiz', 'fibre-free'),
        ('Ensure Plus', 150, 6.25, 0, 92, 160, 100, 509, 'abbott-nz', 'oral / tüp', 'oral / tube'),
        ('Ensure TwoCal', 200, 8.4, 1.0, 80, 175, 120, 527, 'abbott-nz', 'oral / tüp; Türkiye tablosunda “Ensure 2 Cal”', 'oral / tube; “Ensure 2 Cal” in Türkiye')]),
    ('diyabet', ('Diyabete özgü', 'Diabetes-specific'), [
        ('Glucerna Select', 100, 5.0, 2.11, 94, 130, 65, 378, 'abbott-nz', '', ''),
        ('Nutrison Advanced Diason', 103, 4.3, 1.5, 100, 150, 72, 300, 'nut-se', '', ''),
        ('Nutrison Advanced Diason Low Energy', 78, 3.2, 1.5, 75, 113, 54, 225, 'nut-se', '', ''),
        ('Diben', 100, 4.5, 2.4, 85, 143, 59, 270, 'fk-diben', '', ''),
        ('Novasource Diabetes', 106, 4.8, 2.0, 70, 122, 70, None, 'nes-nd', 'çözünür lif', 'soluble fibre')]),
    ('renal', ('Böbreğe özgü, konsantre', 'Renal, concentrated'), [
        ('Nepro HP', 180, 8.1, 1.26, 70, 106, 72, 538, 'abbott-pt', 'diyaliz hastası için formül', 'formula for dialysis patients')]),
    ('hepatik', ('Dallı zincirli amino asitten (DZAA) zengin', 'Branched-chain amino acid (BCAA) enriched'), [
        ('Fresubin Hepa', 130, 4.0, 1.0, 75, 120, None, 330, 'fk-hepa', 'proteinin %44’ü DZAA', 'BCAA 44% of protein')]),
    ('peptid', ('Peptid bazlı (semi-elemental)', 'Peptide-based (semi-elemental)'), [
        ('Nutrison Advanced Peptisorb', 100, 4.0, 0, 100, 150, 72, 455, 'nut-se', 'düşük yağ: 1,7 g (0,8 g MCT)', 'low fat: 1.7 g (0.8 g MCT)'),
        ('Vital 1.5', 147, 6.75, 0, 169, 200, 100, 487, 'abbott-nz', '', '')]),
    ('immun', ('İmmünomodülatör', 'Immune-modulating'), [
        ('Impact Enteral', 101, 5.6, None, 107, 134, None, 298, 'nes-imp', 'arjinin 1,3 g, omega-3 0,33 g, nükleotid', 'arginine 1.3 g, omega-3 0.33 g, nucleotides'),
        ('Impact Glutamin', 113, 6.3, 1.4, 107, 150, 72, 390, 'nes-tr', 'glutamin 1,0 g, arjinin 1,4 g, omega-3 0,3 g, RNA 0,1 g; laktoz ve gluten içerir', 'glutamine 1.0 g, arginine 1.4 g, omega-3 0.3 g, RNA 0.1 g; contains lactose and gluten'),
        ('Reconvan', 100, 5.5, None, 138, 207, 60, 270, 'fk-rec', 'glutamin 1,0 g, arjinin 0,67 g, EPA+DHA 0,25 g', 'glutamine 1.0 g, arginine 0.67 g, EPA+DHA 0.25 g'),
        ('Nutrison Advanced Cubison', 104, 5.5, 1.5, 100, 150, 72, 315, 'nut-se', 'arjinin 0,7 g; yara iyileşmesi ürünü', 'arginine 0.7 g; wound-healing product'),
        ('Oxepa', 152, 6.25, None, 131, 196, 100, 384, 'abbott-pt', 'EPA + GLA + antioksidan; enerjinin %56’sı yağ', 'EPA + GLA + antioxidants; 56% of energy as fat')]),
]
SINIF = {k: v for k, v, _ in URUNLER}

# Durum kartları. sinif: önce düşünülen ürün sınıf(lar)ı (URUNLER anahtarı); derece: önerinin gücü.
# Metinlerde {anahtar} -> kaynak numarası.
DURUMLAR = [
    ('durum', ('Hastanın mevcut durumu', 'Current status'), [
        dict(id='sok', ad=('Kontrolsüz şok, hipoksemi veya aktif GİS kanaması', 'Uncontrolled shock, hypoxaemia or active GI bleeding'), sinif=[], derece='ESPEN B',
             sec=('Mama seçmeyin: enteral beslenmeyi erteleyin.', 'Do not choose a formula: delay enteral nutrition.'),
             yap=[('Kontrolsüz şok; kontrolsüz ve hayatı tehdit eden hipoksemi, hiperkapni veya asidoz; aktif üst GİS kanaması; aşikâr bağırsak iskemisi; distal erişimi olmayan yüksek debili fistül; abdominal kompartman sendromu veya gastrik aspirat &gt;500 mL/6 sa varken enteral beslenme ertelenir.{espen23,esicm17}',
                   'Delay enteral nutrition in uncontrolled shock; uncontrolled life-threatening hypoxaemia, hypercapnia or acidosis; active upper GI bleeding; overt bowel ischaemia; high-output fistula without distal access; abdominal compartment syndrome; or gastric aspirate &gt;500 mL/6 h.{espen23,esicm17}'),
                  ('Şok sıvı ve vazopresör/inotropla kontrol altına alınınca düşük dozda başlayın.{esicm17}', 'Start low-dose feeding once shock is controlled with fluids and vasopressors/inotropes.{esicm17}'),
                  ('Prone pozisyon, ECMO veya nöromüsküler bloker tek başına erteleme nedeni değildir.{esicm17}', 'Prone position, ECMO or neuromuscular blockers alone are not reasons to delay.{esicm17}')],
             kac=[('Şokta erken tam doz: NUTRIREA-3’te düşük kalori-protein kolunda bağırsak iskemisi (HR 0,50), kusma ve ishal daha azdı; mortalite farklı değildi.{nutrirea3}',
                   'Early full dose in shock: in NUTRIREA-3 the low calorie-protein arm had less bowel ischaemia (HR 0.50), vomiting and diarrhoea; mortality did not differ.{nutrirea3}')]),
        dict(id='sepsis', ad=('Sepsis / septik şok (stabil)', 'Sepsis / septic shock (stable)'), sinif=['standart', 'lifli'], derece='ASPEN/SCCM',
             sec=('Standart polimerik ürün.', 'Standard polymeric formula.'),
             yap=[('Hemodinamik stabilizasyondan sonra erken başlayın, dozu kademeli artırın.{espen23}', 'Start early after haemodynamic stabilisation and increase the dose progressively.{espen23}')],
             kac=[('İmmünomodülatör ürünleri ağır sepsiste rutin kullanmayın.{aspen16} Küçük bir çalışmanın ara analizinde ağır sepsiste enteral immünonütrisyon kolunda YBÜ mortalitesi parenteral beslenmeden yüksekti (%44,4’e karşı %14,3).{bertolini03}',
                   'Do not use immune-modulating formulas routinely in severe sepsis.{aspen16} In the interim analysis of a small trial, ICU mortality in severe sepsis was higher with enteral immunonutrition than with parenteral nutrition (44.4% vs 14.3%).{bertolini03}')]),
        dict(id='sivi', ad=('Sıvı kısıtlaması / hipervolemi', 'Fluid restriction / volume overload'), sinif=['enerji'], derece='ASPEN/SCCM',
             sec=('Enerji yoğun ürün (1,5–2 kcal/mL).', 'Energy-dense formula (1.5–2 kcal/mL).'),
             yap=[('Akut solunum yetmezliğinde, özellikle hacim yükü varsa, sıvısı kısıtlı enerji yoğun ürün düşünülebilir (uzman görüşü).{aspen16}', 'In acute respiratory failure, especially with volume overload, a fluid-restricted energy-dense formula may be considered (expert consensus).{aspen16}'),
                  ('Aynı hızda verilirse kalori de artar: hızı kcal hedefine göre düşürün.', 'At the same rate it also delivers more calories: lower the rate to match the kcal target.')],
             kac=[('Sıvı sorunu yokken rutin seçmeyin: TARGET çalışmasında (3957 hasta) 1,5 kcal/mL ürün 90 günlük sağkalımı iyileştirmedi.{target18}', 'Do not choose it routinely without a fluid problem: in TARGET (3957 patients) a 1.5 kcal/mL formula did not improve 90-day survival.{target18}')]),
        dict(id='elektrolit', ad=('Hiperkalemi / hiperfosfatemi', 'Hyperkalaemia / hyperphosphataemia'), sinif=['renal'], derece='ESPEN GPP',
             sec=('Elektroliti düşük, konsantre böbrek ürünü.', 'Concentrated renal formula with lower electrolyte content.'),
             yap=[('Elektrolit ve sıvı dengesizliği olan <b>seçilmiş</b> böbrek hastalarında standart ürüne tercih edilebilir.{kidney24} ASPEN/SCCM de böbreğe özgü ürünü yalnız belirgin elektrolit bozukluğunda önerir.{aspen16}',
                   'May be preferred to standard formulas in <b>selected</b> kidney patients with electrolyte and fluid imbalance.{kidney24} ASPEN/SCCM also reserves renal formulas for significant electrolyte abnormalities.{aspen16}'),
                  ('Aynı 1000 kcal ile verilen potasyum yaklaşık 590 mg (Nepro HP), standart üründe 1500 mg (Nutrison); fosfor 400 mg’a karşı 720 mg (aşağıdaki tablodan hesaplandı).', 'For the same 1000 kcal, potassium is about 590 mg (Nepro HP) versus 1500 mg (Nutrison); phosphorus 400 mg versus 720 mg (calculated from the table below).')],
             kac=[('Elektrolit düzelince ürünü yeniden değerlendirin; renal replasman tedavisi (RRT) başlayınca elektrolitleri yakından izleyin.{kidney24}', 'Reassess the formula once electrolytes normalise; monitor electrolytes closely after kidney replacement therapy (KRT) starts.{kidney24}')]),
        dict(id='ishal', ad=('İnatçı ishal / malabsorpsiyon', 'Persistent diarrhoea / malabsorption'), sinif=['lifli', 'peptid'], derece='ASPEN/SCCM',
             sec=('Önce karışık lifli ürün; yanıt yoksa veya malabsorpsiyon şüphesinde peptid bazlı.', 'Mixed-fibre formula first; peptide-based if no response or malabsorption is suspected.'),
             yap=[('Bu sıralama ASPEN/SCCM uzman görüşüdür.{aspen16} İshal enteral beslenmeyi geciktirme nedeni değildir.{esicm17}', 'This sequence is ASPEN/SCCM expert consensus.{aspen16} Diarrhoea is not a reason to delay enteral nutrition.{esicm17}'),
                  ('Meta-analizde lifli ürünlerle GİS komplikasyonları toplamda daha azdı (RR 0,61; %95 GA 0,47–0,79); mortalite ve yatış süresi farklı değildi.{cara21}', 'In a meta-analysis overall GI complications were fewer with fibre (RR 0.61; 95% CI 0.47–0.79); mortality and length of stay did not differ.{cara21}')],
             kac=[('Peptid bazlı ürünü ilk seçenek yapmayın: beyin hasarlı 195 hastalık randomize çalışmada enerji alımını ve GİS toleransını iyileştirmedi.{carteron21} 63 hastalık başka bir çalışmada kalori hedefine daha erken ulaşıldı, diğer sonuçlar farklı değildi.{bhur24}',
                   'Do not make peptide-based formula the first choice: in a randomised trial analysing 195 brain-injured patients it did not improve energy intake or GI tolerance.{carteron21} In another trial of 63 patients the calorie target was reached earlier, with no difference in other outcomes.{bhur24}')]),
        dict(id='iskemi', ad=('Bağırsak iskemisi riski / ağır dismotilite', 'Risk of bowel ischaemia / severe dysmotility'), sinif=['standart'], derece='ASPEN/SCCM',
             sec=('Lifsiz standart ürün.', 'Fibre-free standard formula.'),
             yap=[('Bağırsak iskemisi riski yüksek veya ağır dismotilitesi olan hastada çözünür ve çözünmez liften kaçının (uzman görüşü).{aspen16}', 'Avoid both soluble and insoluble fibre in patients at high risk of bowel ischaemia or with severe dysmotility (expert consensus).{aspen16}')],
             kac=[('Diyabete özgü ürünlerin tümü ve Nepro HP de lif içerir (tabloya bakın).', 'All the diabetes-specific products and Nepro HP also contain fibre (see the table).')]),
        dict(id='refeeding', ad=('Refeeding riski / hipofosfatemi', 'Refeeding risk / hypophosphataemia'), sinif=['standart', 'lifli'], derece='ESPEN B',
             sec=('Ürün değil doz önemlidir: standart ürün, kısıtlı enerji.', 'The dose matters, not the product: standard formula, restricted energy.'),
             yap=[('Refeeding hipofosfatemisinde enerjiyi 48 saat kısıtlayın, sonra kademeli artırın; potasyum, magnezyum ve fosfatı günde 2–3 kez ölçüp yerine koyun.{espen23}', 'In refeeding hypophosphataemia restrict energy for 48 h, then increase gradually; measure potassium, magnesium and phosphate 2–3 times daily and replace them.{espen23}'),
                  ('Randomize çalışmada kalori kısıtlaması birincil sonucu (YBÜ sonrası yaşanan gün) değiştirmedi, ancak 60. günde sağ kalan oranı daha yüksekti (%91’e karşı %78).{doig15}', 'In a randomised trial caloric restriction did not change the primary outcome (days alive after ICU discharge), but more patients were alive at day 60 (91% vs 78%).{doig15}')],
             kac=[('Beslenmeye başladıktan sonraki 5 gün içinde fosfor, potasyum veya magnezyumda ≥%10 düşüş refeeding sendromu ölçütüdür; tiamin eksikliğini de düşünün.{rfs20}', 'A fall of ≥10% in phosphorus, potassium or magnesium within 5 days of restarting calories meets the refeeding criteria; also consider thiamine deficiency.{rfs20}')]),
    ]),
    ('hastalik', ('Ek hastalık ve tanı', 'Comorbidity and diagnosis'), [
        dict(id='diyabet', ad=('Diyabet / stres hiperglisemisi', 'Diabetes / stress hyperglycaemia'), sinif=['standart', 'lifli', 'diyabet'], derece=('Kanıt: orta–düşük', 'Evidence: moderate–low'),
             sec=('Standart ürün uygundur; glukoz kontrolü zorsa diyabete özgü ürün seçilebilir.', 'A standard formula is suitable; a diabetes-specific one is an option if glucose is hard to control.'),
             yap=[('Yoğun bakımda 5 RKÇ’nin (483 hasta) meta-analizinde diyabete özgü ürün ortalama glukozu 0,54 mmol/L (yaklaşık 10 mg/dL) düşürdü; diğer klinik sonuçlar belirsizdi. Yazarların bir kısmının üretici firmalarla ilişkisi vardır.{dm26}',
                   'In a meta-analysis of 5 ICU RCTs (483 patients) diabetes-specific formula lowered mean glucose by 0.54 mmol/L (about 10 mg/dL); other clinical outcomes were uncertain. Some authors had ties to manufacturers.{dm26}'),
                  ('İnsülin gereksinimi iki randomize çalışmada azaldı; yatış süresi ve mortalite (bakılan çalışmada) değişmedi.{mesejo15,steen18}', 'Insulin requirement fell in two randomised trials; hospital stay and mortality were unchanged in the trial that reported them.{mesejo15,steen18}'),
                  ('Kan glukozu &gt;10 mmol/L (180 mg/dL) olunca insülin başlanır.{espen23}', 'Start insulin when blood glucose exceeds 10 mmol/L (180 mg/dL).{espen23}')],
             kac=[('ASPEN/SCCM, hastalığa özgü ürünlerin rutin kullanımını önermez.{aspen16}', 'ASPEN/SCCM advises against routine use of disease-specific formulas.{aspen16}')]),
        dict(id='abh', ad=('ABH / KBH, RRT almıyor', 'AKI / CKD, not on KRT'), sinif=['standart', 'lifli'], derece='ESPEN B',
             sec=('Standart ürün; böbrek ürünü rutin değil.', 'Standard formula; renal formula is not routine.'),
             yap=[('Böbreğe özgü ürünü rutin kullanmayın; seçimi kalori/protein oranına göre yapın.{kidney24}', 'Do not use renal formulas routinely; choose by the calorie-to-protein ratio.{kidney24}'),
                  ('Kritik hastada protein: 1,0 g/kg/gün ile başlayın, tolere ederse 1,3’e çıkın; güncel değil, yatış öncesi veya olağan ağırlığı kullanın.{kidney24}', 'Protein in critical illness: start at 1.0 g/kg/day and go up to 1.3 if tolerated; use pre-hospital or usual weight, not actual weight.{kidney24}')],
             kac=[('RRT’yi geciktirmek için proteini kısıtlamayın (ESPEN A).{kidney24}', 'Do not restrict protein to delay KRT (ESPEN A).{kidney24}'),
                  ('Yüksek proteinden (≥2,2 g/kg/gün hedefi) kaçının: EFFORT ABH alt analizinde 60 günlük mortalite daha yüksekti (RR 1,4; %95 GA 1,1–1,8).{effortaki}', 'Avoid high protein (target ≥2.2 g/kg/day): in the EFFORT AKI analysis 60-day mortality was higher (RR 1.4; 95% CI 1.1–1.8).{effortaki}')]),
        dict(id='rrt', ad=('Diyaliz / sürekli RRT', 'Dialysis / continuous KRT'), sinif=['protein'], derece=('ESPEN 0 (protein)', 'ESPEN 0 (protein)'),
             sec=('Yüksek proteinli standart ürün.', 'High-protein standard formula.'),
             yap=[('Kritik hastada protein: aralıklı hemodiyalizde 1,3–1,5; sürekli veya uzatılmış RRT’de 1,5–1,7 g/kg/gün.{kidney24}', 'Protein in critical illness: 1.3–1.5 g/kg/day on intermittent haemodialysis; 1.5–1.7 g/kg/day on continuous or prolonged KRT.{kidney24}'),
                  ('Diyalizat ve replasman sıvısındaki sitrat, laktat ve glukozun kalorisini toplam enerjiye ekleyin.{kidney24}', 'Count calories from citrate, lactate and glucose in KRT solutions towards total energy.{kidney24}')],
             kac=[('Elektroliti düşük böbrek ürününü alışkanlıkla sürdürmeyin; RRT sırasında elektrolit bozuklukları sıktır, fosfat, potasyum ve magnezyumu izleyin.{kidney24}', 'Do not continue a low-electrolyte renal formula by habit; electrolyte disorders are common on KRT, so monitor phosphate, potassium and magnesium.{kidney24}')]),
        dict(id='karaciger', ad=('Siroz / akut karaciğer yetmezliği', 'Cirrhosis / acute liver failure'), sinif=['standart', 'enerji'], derece='ESPEN GPP',
             sec=('Standart ürün; asit veya sıvı kısıtlaması varsa enerji yoğun.', 'Standard formula; energy-dense if there is ascites or fluid restriction.'),
             yap=[('Akut karaciğer yetmezliğinde standart ürün verilebilir; hastalığa özgü bileşimin yararına dair veri yoktur.{liver19} Ağır alkolik steatohepatitte standart ve tercihen ≥1,5 kcal/mL ürün kullanılır.{liver19}', 'Standard formulas can be given in acute liver failure; there are no data for disease-specific composition.{liver19} In severe alcoholic steatohepatitis use standard formulas, preferably ≥1.5 kcal/mL.{liver19}'),
                  ('Sirozda protein: malnütrisyon yoksa 1,2, malnütrisyon/sarkopeni varsa 1,5 g/kg/gün.{liver19}', 'Protein in cirrhosis: 1.2 g/kg/day if not malnourished, 1.5 g/kg/day with malnutrition or sarcopenia.{liver19}'),
                  ('Özofagus varisi nazogastrik sonda için mutlak kontrendikasyon değildir.{liver19}', 'Oesophageal varices are not an absolute contraindication to a nasogastric tube.{liver19}')],
             kac=[('Protein kısıtlamayın.{liver19,aspen16} İstisna: serebral ödem riski olan, amonyağı çok yüksek hiperakut karaciğer yetmezliğinde protein 24–48 saat ertelenebilir.{liver19}', 'Do not restrict protein.{liver19,aspen16} Exception: in hyperacute liver failure with very high ammonia and risk of cerebral oedema, protein can be deferred for 24–48 h.{liver19}')]),
        dict(id='he', ad=('Hepatik ensefalopati', 'Hepatic encephalopathy'), sinif=['standart', 'hepatik'], derece='ESPEN 0',
             sec=('Standart ürünle başlayın; DZAA’dan zengin ürün bir seçenektir.', 'Start with a standard formula; a BCAA-enriched formula is an option.'),
             yap=[('ESPEN: enteral beslenme gereken ensefalopatili hastada DZAA’dan zengin ürün <b>kullanılabilir</b> (derece 0, %79 görüş birliği).{liver19}', 'ESPEN: BCAA-enriched formulas <b>can be used</b> in patients with encephalopathy who need enteral nutrition (grade 0, 79% agreement).{liver19}'),
                  ('ASPEN/SCCM: birinci basamak tedaviyi alan hastada DZAA ürününün koma derecesine ek yararı gösterilmemiştir.{aspen16}', 'ASPEN/SCCM: no added benefit of BCAA formulas on coma grade in patients already on first-line therapy.{aspen16}')],
             kac=[('Ensefalopatili siroz hastasında proteini kısıtlamayın (ESPEN B).{liver19}', 'Do not restrict protein in cirrhosis with encephalopathy (ESPEN B).{liver19}')]),
        dict(id='koah', ad=('KOAH / hiperkapnik solunum yetmezliği', 'COPD / hypercapnic respiratory failure'), sinif=['standart', 'lifli'], derece='ASPEN/SCCM',
             sec=('Standart ürün; “pulmoner” ürün önerilmez.', 'Standard formula; “pulmonary” formulas are not advised.'),
             yap=[('CO₂ yükünü azaltmak için toplam kaloriyi aşmayın: ventile hastalarda CO₂ üretimi toplam kaloriyle arttı, karbonhidrat oranıyla değişmedi (20 hasta).{talpers92}', 'To limit CO₂ load avoid excess total calories: in ventilated patients CO₂ production rose with total calories, not with the carbohydrate proportion (20 patients).{talpers92}')],
             kac=[('Yüksek yağlı/düşük karbonhidratlı ürünler (ör. Pulmocare) CO₂ üretimini azaltmak amacıyla kullanılmamalıdır.{aspen16}', 'High-fat/low-carbohydrate formulas (e.g. Pulmocare) should not be used to reduce CO₂ production.{aspen16}')]),
        dict(id='ards', ad=('ARDS', 'ARDS'), sinif=['standart', 'lifli'], derece='ESPEN B',
             sec=('Standart ürün; hipervolemi varsa enerji yoğun.', 'Standard formula; energy-dense with volume overload.'),
             yap=[('Besinsel dozda omega-3 içeren ürün verilebilir.{espen23}', 'Formulas with omega-3 at nutritional doses can be given.{espen23}')],
             kac=[('Yüksek doz omega-3’lü ürünü rutin veya bolus vermeyin.{espen23} OMEGA çalışmasında bolus omega-3 + GLA + antioksidan ventilatörsüz günü azalttı (14,0’a karşı 17,2).{omega11}', 'Do not give high-dose omega-3 formulas routinely or as boluses.{espen23} In OMEGA, bolus omega-3 + GLA + antioxidants reduced ventilator-free days (14.0 vs 17.2).{omega11}'),
                  ('EPA + GLA içeren ürünlerde (ör. Oxepa) kanıt çelişkilidir: ASPEN/SCCM öneri vermemiş,{aspen16} Cochrane derlemesi mortalitede fark bulmamıştır (RR 0,79; %95 GA 0,59–1,07).{coch19}', 'Evidence for EPA + GLA products (e.g. Oxepa) conflicts: ASPEN/SCCM made no recommendation,{aspen16} and a Cochrane review found no mortality difference (RR 0.79; 95% CI 0.59–1.07).{coch19}')]),
        dict(id='pankreatit', ad=('Akut pankreatit', 'Acute pancreatitis'), sinif=['standart', 'lifli'], derece='ESPEN A',
             sec=('Standart polimerik ürün.', 'Standard polymeric formula.'),
             yap=[('24–72 saat içinde enteral başlayın; nazogastrik yol uygundur, intolerans olursa nazojejunal tercih edin.{panc24}', 'Start enteral feeding within 24–72 h; the nasogastric route is suitable, nasojejunal if there is intolerance.{panc24}'),
                  ('Meta-analizde (semi)elemental ürün, polimerik ürüne göre intolerans, enfeksiyon veya ölümü azaltmadı.{petrov09}', 'In a meta-analysis (semi)elemental formula did not reduce intolerance, infection or death compared with polymeric.{petrov09}')],
             kac=[('İntraabdominal basınç &gt;20 mmHg veya kompartman sendromunda enteral beslenmeyi geçici durdurun.{panc24} İmmünonütrisyon ve probiyotik önerilmez.{panc24}', 'Stop enteral feeding temporarily if intra-abdominal pressure is &gt;20 mmHg or with compartment syndrome.{panc24} Immunonutrition and probiotics are not recommended.{panc24}')]),
        dict(id='cerrahi', ad=('Majör cerrahi (özellikle tümör)', 'Major surgery (especially cancer)'), sinif=['immun'], derece='ESPEN B',
             sec=('Arjinin + omega-3 + nükleotidli immünomodülatör ürün.', 'Immune-modulating formula with arginine + omega-3 + nucleotides.'),
             yap=[('ESPEN 2025: majör tümör cerrahisinde preoperatif veya perioperatif önerilir.{surg25} ASPEN/SCCM: enteral beslenen postoperatif cerrahi YBÜ hastasında arjinin + balık yağı içeren ürün önerir.{aspen16}', 'ESPEN 2025: offer pre- or perioperatively in major tumour surgery.{surg25} ASPEN/SCCM: suggests formulas with arginine + fish oil for postoperative surgical ICU patients on enteral nutrition.{aspen16}'),
                  ('Stabil hastada beslenmeye cerrahiden sonraki ilk saatlerde başlayın.{surg25}', 'In stable patients start feeding within the first hours after surgery.{surg25}')],
             kac=[('Ağır sepsis gelişirse standart ürüne geçin.{aspen16}', 'Switch to a standard formula if severe sepsis develops.{aspen16}')]),
        dict(id='travma', ad=('Ağır travma', 'Severe trauma'), sinif=['protein', 'immun'], derece='ASPEN/SCCM',
             sec=('Yüksek proteinli polimerik ürün; immünomodülatör ürün düşünülebilir.', 'High-protein polymeric formula; an immune-modulating formula may be considered.'),
             yap=[('Hasta stabilse 24–48 saat içinde başlayın; arjinin + balık yağı içeren ürün ağır travmada düşünülebilir (çok düşük kanıt).{aspen16}', 'Start within 24–48 h if stable; formulas with arginine + fish oil may be considered in severe trauma (very low evidence).{aspen16}'),
                  ('Enteral glutamin ilk 5 gün 0,2–0,3 g/kg/gün eklenebilir (derece 0).{espen23}', 'Enteral glutamine 0.2–0.3 g/kg/day can be added for the first 5 days (grade 0).{espen23}')], kac=[]),
        dict(id='tbh', ad=('Travmatik beyin hasarı', 'Traumatic brain injury'), sinif=['standart', 'immun'], derece='ASPEN/SCCM',
             sec=('Standart ürün; arjininli immünomodülatör ürün veya EPA/DHA eki düşünülebilir.', 'Standard formula; an arginine-containing immune-modulating formula or EPA/DHA supplement may be considered.'),
             yap=[('Bu öneri uzman görüşüdür.{aspen16} Erken enteral beslenme önerilir.{esicm17}', 'This is expert consensus.{aspen16} Early enteral nutrition is suggested.{esicm17}')],
             kac=[('Semi-elemental ürünün beyin hasarında polimerik ürüne üstünlüğü gösterilmemiştir.{carteron21}', 'Semi-elemental formula was not superior to polymeric in brain injury.{carteron21}')]),
        dict(id='yanik', ad=('Majör yanık', 'Major burns'), sinif=['protein'], derece=('Güçlü öneri', 'Strong recommendation'),
             sec=('Yüksek proteinli ürün.', 'High-protein formula.'),
             yap=[('Erken enteral beslenme; protein 1,5–2 g/kg/gün. Yağın enerjinin ≤%30’unda tutulması daha zayıf bir öneridir.{burn13}', 'Early enteral feeding; protein 1.5–2 g/kg/day. Keeping fat ≤30% of energy is a weaker suggestion.{burn13}'),
                  ('Glutamin tartışmalıdır: ESPEN 2023, &gt;%20 yanıkta 0,3–0,5 g/kg/gün önerir;{espen23} 1200 hastalık RE-ENERGIZE çalışması taburculuk süresi ve mortalitede yarar göstermedi.{reen22}', 'Glutamine is debated: ESPEN 2023 recommends 0.3–0.5 g/kg/day for burns &gt;20%;{espen23} the RE-ENERGIZE trial (1200 patients) showed no benefit in time to discharge or mortality.{reen22}')], kac=[]),
        dict(id='obezite', ad=('Obezite (BKİ ≥30)', 'Obesity (BMI ≥30)'), sinif=['protein'], derece=('Uzman görüşü', 'Expert opinion'),
             sec=('Protein/kalori oranı yüksek ürün.', 'Formula with a high protein-to-calorie ratio.'),
             yap=[('ESPEN: enerjiyi indirekt kalorimetriyle, yoksa düzeltilmiş ağırlıkla belirleyin; protein 1,3 g/kg düzeltilmiş ağırlık/gün.{espen23}', 'ESPEN: set energy by indirect calorimetry or, if unavailable, adjusted body weight; protein 1.3 g/kg adjusted weight/day.{espen23}'),
                  ('ASPEN/SCCM: BKİ 30–50’de 11–14 kcal/kg gerçek ağırlık, BKİ &gt;50’de 22–25 kcal/kg ideal ağırlık; protein 2,0–2,5 g/kg ideal ağırlık/gün.{aspen16}', 'ASPEN/SCCM: 11–14 kcal/kg actual weight for BMI 30–50, 22–25 kcal/kg ideal weight for BMI &gt;50; protein 2.0–2.5 g/kg ideal weight/day.{aspen16}')],
             kac=[('İki kılavuzun protein hedefi farklıdır; ABH’de yüksek hedeften kaçının.{effortaki}', 'The two guidelines differ on protein; avoid the high target in AKI.{effortaki}')]),
        dict(id='yara', ad=('Basınç yarası', 'Pressure injury'), sinif=['protein'], derece='ESPEN 0',
             sec=('Yüksek proteinli ürün; arjinin içeren yara ürünü eklenebilir.', 'High-protein formula; an arginine-containing wound product can be added.'),
             yap=[('Çoklu hastalığı olan yatan hastada arjinin, glutamin ve HMB enteral ürüne eklenebilir.{poly23} Bir saşe Abound: 89 kcal, 7,4 g arjinin, 7,4 g glutamin, 1,3 g HMB (<a href="https://dam.abbott.com/es-es/nutrition/a/Nutricion%20(adulta%20e%20infantil)%20-%20Cicatrizacion%20de%20heridas%20-%20ABOUND.pdf" target="_blank" rel="noopener noreferrer">üretici belgesi</a>).',
                   'Arginine, glutamine and HMB can be added to enteral feeds in polymorbid inpatients.{poly23} One sachet of Abound: 89 kcal, 7.4 g arginine, 7.4 g glutamine, 1.3 g HMB (<a href="https://dam.abbott.com/es-es/nutrition/a/Nutricion%20(adulta%20e%20infantil)%20-%20Cicatrizacion%20de%20heridas%20-%20ABOUND.pdf" target="_blank" rel="noopener noreferrer">manufacturer document</a>).')],
             kac=[('Kanıt yoğun bakım dışındandır (uzun süreli ve evde bakım, malnütrisyonlu hastalar).{cereda15} Yanık ve travma dışındaki YBÜ hastasında ek enteral glutamin önerilmez;{espen23} çoklu organ yetmezliğinde glutamin mortalite artışıyla ilişkilidir.{redoxs13}', 'The evidence comes from outside the ICU (malnourished patients in long-term and home care).{cereda15} Additional enteral glutamine is not advised in ICU patients other than burns and trauma;{espen23} in multi-organ failure glutamine was associated with higher mortality.{redoxs13}')]),
        dict(id='silo', ad=('Şilöz kaçak / şilotoraks', 'Chyle leak / chylothorax'), sinif=['peptid'], derece=('Zayıf kanıt', 'Weak evidence'),
             sec=('MCT’den zengin peptid bazlı ürün düşünülebilir.', 'An MCT-rich peptide-based formula may be considered.'),
             yap=[('Özofajektomi sonrası 329 hastalık tek merkezli retrospektif çalışmada MCT’den zengin peptid bazlı ürünle (Nutrison Peptisorb Plus HEHP) şilöz kaçak daha azdı (%9,6’ya karşı %24,5).{pan24}', 'In a single-centre retrospective study of 329 patients after oesophagectomy, chyle leak was less frequent with an MCT-rich peptide-based feed (Nutrison Peptisorb Plus HEHP) (9.6% vs 24.5%).{pan24}')],
             kac=[('Bu çalışma önleme içindir; yerleşik kaçağın tedavisi için kılavuz önerisi taranan kaynaklarda bulunamadı.', 'This study addressed prevention; no guideline recommendation for treating an established leak was found in the sources reviewed.')]),
    ]),
]


# Seçim kutuları: ikon, kısa başlık, alt satır (tam ad kartlarda ve sonuçta yazar)
KUTU = {
    'sok': ('siren', ('Kontrolsüz şok', 'Uncontrolled shock'), ('Hipoksemi, aktif GİS kanaması', 'Hypoxaemia, active GI bleeding')),
    'sepsis': ('thermometer', ('Sepsis', 'Sepsis'), ('Septik şok (stabil)', 'Septic shock (stable)')),
    'sivi': ('droplet-off', ('Sıvı kısıtlaması', 'Fluid restriction'), ('Hipervolemi', 'Volume overload')),
    'elektrolit': ('zap', ('Hiperkalemi', 'Hyperkalaemia'), ('Hiperfosfatemi', 'High phosphate')),
    'ishal': ('toilet', ('İnatçı ishal', 'Persistent diarrhoea'), ('Malabsorpsiyon', 'Malabsorption')),
    'iskemi': ('heart-pulse', ('Bağırsak iskemisi riski', 'Bowel ischaemia risk'), ('Ağır dismotilite', 'Severe dysmotility')),
    'refeeding': ('battery-low', ('Refeeding riski', 'Refeeding risk'), ('Hipofosfatemi', 'Low phosphate')),
    'diyabet': ('candy', ('Diyabet', 'Diabetes'), ('Stres hiperglisemisi', 'Stress hyperglycaemia')),
    'abh': ('bean', ('ABH / KBH', 'AKI / CKD'), ('RRT almıyor', 'Not on KRT')),
    'rrt': ('refresh-cw', ('Diyaliz', 'Dialysis'), ('Sürekli RRT', 'Continuous KRT')),
    'karaciger': ('test-tube', ('Siroz', 'Cirrhosis'), ('Akut karaciğer yetmezliği', 'Acute liver failure')),
    'he': ('moon-star', ('Hepatik ensefalopati', 'Hepatic encephalopathy'), None),
    'koah': ('lungs', ('KOAH', 'COPD'), ('Hiperkapnik solunum yetmezliği', 'Hypercapnic respiratory failure')),
    'ards': ('wind', ('ARDS', 'ARDS'), ('Akut solunum sıkıntısı sendromu', 'Acute respiratory distress syndrome')),
    'pankreatit': ('flask-conical', ('Akut pankreatit', 'Acute pancreatitis'), None),
    'cerrahi': ('scissors', ('Majör cerrahi', 'Major surgery'), ('Özellikle tümör', 'Especially cancer')),
    'travma': ('ambulance', ('Ağır travma', 'Severe trauma'), None),
    'tbh': ('brain', ('Travmatik beyin hasarı', 'Traumatic brain injury'), None),
    'yanik': ('flame', ('Majör yanık', 'Major burns'), None),
    'obezite': ('scale', ('Obezite', 'Obesity'), ('BKİ ≥30', 'BMI ≥30')),
    'yara': ('bandage', ('Basınç yarası', 'Pressure injury'), None),
    'silo': ('milk', ('Şilöz kaçak', 'Chyle leak'), ('Şilotoraks', 'Chylothorax')),
}
GRUP = {
    'durum': ('activity', ('Şu an hastada ne var?', 'What is happening now?')),
    'hastalik': ('clipboard-list', ('Eşlik eden hastalık veya yatış tanısı', 'Coexisting disease or admission diagnosis')),
}


def page(L, icon, head, nav, footer):
    en = L('', 'x') == 'x'
    pick = lambda p: p if isinstance(p, str) else p[1 if en else 0]

    def cite(s):
        return re.sub(r'\{([a-z0-9,]+)\}', lambda m: '<sup class="cite">' + ','.join(
            f'<a href="#k{REF_N[k]}">{REF_N[k]}</a>' for k in m.group(1).split(',')) + '</sup>', s)

    def num(v, d=2):
        s = f'{v:.{d}f}'.rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
        return s if en else s.replace('.', ',')

    def ul(items):
        return '<ul>' + ''.join(f'<li>{cite(pick(x))}</li>' for x in items) + '</ul>'

    root = '../'
    title = L('YBÜ’de Mama Seçimi', 'ICU Enteral Formula Selection')
    lead = L('Yoğun bakımda ek hastalığa ve hastanın mevcut durumuna göre hangi enteral ürün: ESPEN ve ASPEN/SCCM kılavuzlarına dayalı seçim aracı ve ürün karşılaştırma tablosu.',
             'Which enteral formula for which ICU patient: a selection tool by comorbidity and current status based on ESPEN and ASPEN/SCCM guidelines, with a product comparison table.')

    secim = kartlar = ''
    for gid, gad, ds in DURUMLAR:
        gik, galt = GRUP[gid]
        secim += (f'<fieldset class="ms-grup ms-g-{gid}"><legend><span class="ms-gi">{icon(gik)}</span><span class="ms-gt"><b>{E(pick(gad))}</b><small>{E(pick(galt))}</small></span>'
                  f'<span class="ms-say" hidden></span></legend><div class="ms-chips">')
        for d in ds:
            ik, kad, kalt = KUTU[d['id']]
            secim += (f'<label class="ms-chip"><input type="checkbox" value="{d["id"]}"><span class="ms-k"><span class="ms-ki">{icon(ik)}</span><span class="ms-kt"><b>{E(pick(kad))}</b>'
                      + (f'<small>{E(pick(kalt))}</small>' if kalt else '') + f'</span><span class="ms-tik">{icon("check")}</span></span></label>')
        secim += '</div></fieldset>'
        kartlar += f'<h3 class="ms-gh" data-g="{gid}">{E(pick(gad))}</h3><div class="ms-kartlar" data-g="{gid}">'
        for d in ds:
            sinif = ''.join(f'<a class="ms-s" href="#s-{k}">{E(pick(SINIF[k]))}</a>' for k in d['sinif'])
            kartlar += (f'<article class="card ms-kart{" ms-dur" if not d["sinif"] else ""}" id="d-{d["id"]}" data-id="{d["id"]}">'
                        f'<header><h4>{E(pick(d["ad"]))}</h4><span class="ms-der">{E(pick(d["derece"]))}</span></header>'
                        f'<p class="ms-sec">{pick(d["sec"])}</p>'
                        + (f'<p class="ms-ss">{sinif}</p>' if sinif else '') + ul(d['yap'])
                        + (f'<div class="ms-kac"><b>{L("Dikkat", "Caution")}</b>{ul(d["kac"])}</div>' if d['kac'] else '') + '</article>')
        kartlar += '</div>'

    cols = [L('Ürün', 'Product'), 'kcal', L('Protein (g)', 'Protein (g)'), L('Protein / 1000 kcal', 'Protein / 1000 kcal'), L('Lif (g)', 'Fibre (g)'), 'Na / K / P (mg)',
            L('Ozmolarite (mOsm/L)', 'Osmolarity (mOsm/L)'), L('Kaynak', 'Source')]
    tablo = ''
    na = lambda v: '—' if v is None else num(v)
    for k, ad, us in URUNLER:
        rows = ''
        for n, kc, pr, lif, sna, sk, sp, osm, src, nt, ne in us:
            s = URUN_KAYNAK[src]
            note = ne if en else nt
            cells = [num(kc), num(float(pr)), f'{round(pr / kc * 1000)} g', '0' if lif == 0 else na(lif), f'{na(sna)} / {na(sk)} / {na(sp)}', na(osm),
                     f'<a href="{E(s[1])}" target="_blank" rel="noopener noreferrer">{E(s[0])}</a>']
            rows += f'<tr><th scope="row">{E(n)}{f"<small>{E(note)}</small>" if note else ""}</th>' + ''.join(f'<td data-label="{E(cols[i + 1])}">{x}</td>' for i, x in enumerate(cells)) + '</tr>'
        th = ''.join(f'<th scope="col">{c}</th>' for c in cols)
        tablo += (f'<h3 id="s-{k}">{E(pick(ad))}</h3><div class="cmp-wrap" role="region" aria-label="{E(pick(ad))}" tabindex="0">'
                  f'<table class="cmp ms-t"><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table></div>')

    refs = ''.join(
        f'<li id="k{i + 1}"><span class="n">{i + 1}</span><span>{E(cit)}<br><a class="verify" href="https://doi.org/{E(doi)}" target="_blank" rel="noopener noreferrer">DOI: {E(doi)}</a>'
        f' · <a class="verify" href="https://pubmed.ncbi.nlm.nih.gov/{pm}/" target="_blank" rel="noopener noreferrer">PMID: {pm}</a></span></li>' for i, (_, cit, doi, pm) in enumerate(REF))

    # JS'nin kullandığı metinler: ürün sınıfı adları ve birden çok durum seçildiğinde gösterilen uyarılar
    urunler = {k: [u[0] for u in us] for k, _, us in URUNLER}
    lifsiz = lambda k: [u[0] for u in dict((a, c) for a, _, c in URUNLER)[k] if u[3] == 0]
    data = dict(
        ad={d['id']: pick(d['ad']) for _, _, ds in DURUMLAR for d in ds}, sinif={k: pick(v) for k, v in SINIF.items()}, urun=urunler,
        sec={d['id']: pick(d['sec']) for _, _, ds in DURUMLAR for d in ds},
        lifsiz={k: lifsiz(k) for k in ('standart', 'protein', 'enerji', 'peptid')},
        t=dict(
            dur=L('Enteral beslenmeyi erteleyin', 'Delay enteral nutrition'),
            dur2=L('Önce hastayı stabilize edin. Aşağıdaki seçim, beslenme başlatılabildiğinde geçerlidir.', 'Stabilise the patient first. The selection below applies once feeding can start.'),
            sonra=L('Beslenme başlayınca', 'Once feeding starts'), once=L('Önce stabilizasyon', 'Stabilise first'), ilk=L('Önerilen mama', 'Suggested formula'), veya=L('veya', 'or'), tablo=L('Değerleri karşılaştır', 'Compare values'), diger=L('Diğer seçilen durum için', 'For the other selected condition'), icin=L('Neden', 'Because of'),
            ornek=L('Ürünler', 'Products'), dikkat=L('Birlikte dikkat edilecekler', 'Points to watch together'),
            immun_sepsis=L('Sepsis seçili: immünomodülatör ürün rutin önerilmez, standart veya yüksek proteinli ürün kullanın.', 'Sepsis is selected: immune-modulating formula is not routinely advised; use a standard or high-protein formula.'),
            immun_gln=L('Impact Glutamin ve Reconvan glutamin içerir: yanık ve travma dışındaki yoğun bakım hastasında ek enteral glutamin önerilmez (ESPEN).', 'Impact Glutamine and Reconvan contain glutamine: additional enteral glutamine is not advised in ICU patients other than burns and trauma (ESPEN).'),
            iskemi=L('Bağırsak iskemisi riski veya dismotilite seçili: listeden yalnız lifsiz ürünler gösterildi; içeriği doğrulanamayan veya lif içeren sınıflar çıkarıldı.', 'Bowel ischaemia risk or dysmotility is selected: only fibre-free products are shown; classes containing fibre or with unverified content were removed.'),
            elektrolit_lif=L('Böbrek ürünü Nepro HP lif içerir (1,26 g/100 mL). İskemi riski nedeniyle lifsiz ürün listelendi; elektrolitleri tıbbi tedavi veya RRT ile yönetin.', 'The renal product Nepro HP contains fibre (1.26 g/100 mL). Fibre-free products are listed because of the ischaemia risk; manage electrolytes medically or with KRT.'),
            elektrolit_dm=L('Diyabet ve hiperkalemi/hiperfosfatemi birlikte: ürünü elektrolite göre seçin, glukozu insülinle yönetin.', 'Diabetes with hyperkalaemia/hyperphosphataemia: choose the product by electrolytes and manage glucose with insulin.'),
            refeeding=L('Refeeding riski: hangi ürün seçilirse seçilsin enerjiyi ilk 48 saat kısıtlayın; enerji yoğun üründe hızı buna göre düşürün.', 'Refeeding risk: whichever product is chosen, restrict energy for the first 48 h; lower the rate accordingly with energy-dense formulas.'),
            abh_protein=L('ABH (RRT yok) seçili: protein hedefini 1,0–1,3 g/kg/gün aralığında tutun; diğer durumlar için yazan yüksek hedefleri uygulamayın.', 'AKI without KRT is selected: keep protein at 1.0–1.3 g/kg/day; do not apply the higher targets listed for other conditions.'),
            yara_gln=L('Basınç yarası için glutaminli eklerden böbrek/karaciğer yetmezliği veya sepsis varken kaçının (çoklu organ yetmezliğinde mortalite artışı bildirilmiştir).', 'Avoid glutamine-containing wound supplements with renal/hepatic failure or sepsis (higher mortality was reported in multi-organ failure).'),
            abh_rrt=L('“RRT almıyor” ve “Diyaliz / sürekli RRT” birlikte seçildi; hastanın durumuna uyanı bırakın.', '“Not on KRT” and “Dialysis / continuous KRT” are both selected; keep the one that applies.'),
            sayi=L('seçili', 'selected')))
    js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')

    toc = ''.join(f'<a class="sss-chip" href="#{i}"><span>{t}</span></a>' for i, t in (
        ('secim', L('Seçim aracı', 'Selection tool')), ('ilkeler', L('Temel ilkeler', 'Principles')), ('durumlar', L('Durumlara göre öneri', 'By condition')),
        ('urunler', L('Ürün tablosu', 'Product table')), ('kaynaklar', L('Kaynaklar', 'References'))))
    body = f"""    <nav class="sss-toc last-toc" aria-label="{L('Bu sayfada', 'On this page')}">{toc}</nav>
    <div id="ms" class="last ms">
      <section class="card ms-arac" id="secim" aria-labelledby="ms-h">
        <div class="ms-sol">
          <div class="ms-bas"><h2 id="ms-h">{L('Hastanın durumunu seçin', 'Select the patient’s conditions')}</h2><button type="button" class="ms-temizle" id="ms-temizle" hidden>{icon('rotate-ccw')}{L('Temizle', 'Clear')}</button></div>
          <p class="muted small">{L('Birden fazla seçebilirsiniz. Seçim cihazınızdan çıkmaz ve saklanmaz.', 'You can select more than one. The selection is not stored and never leaves your device.')}</p>
          {secim}
        </div>
        <div class="ms-sag">
        <div class="ms-sonuc" id="ms-sonuc" aria-live="polite">
          <div class="ms-o">
            <p class="ms-et">{L('Seçim yoksa başlangıç', 'Default starting point')}</p>
            <p class="ms-ana">{E(pick(SINIF['standart']))}</p>
            <p class="ms-veya"><span>{L('veya', 'or')}</span></p>
            <p class="ms-ana">{E(pick(SINIF['lifli']))}</p>
            <p class="ms-not">{L('ASPEN/SCCM: yoğun bakımda enteral beslenmeye standart polimerik ürünle başlayın.', 'ASPEN/SCCM: start enteral nutrition in the ICU with a standard polymeric formula.')}{cite('{aspen16}')}</p>
          </div>
        </div>
        <p class="muted small">{L('Birden fazla durum seçildiğinde çıkan özet, tek tek kılavuz önerilerinin birleştirilmesidir; ayrı bir kılavuz önerisi değildir.', 'With several conditions, the summary combines the individual guideline recommendations; it is not itself a guideline recommendation.')}</p>
        </div>
        <a class="ms-bar" id="ms-bar" href="#ms-sonuc" hidden><span><small></small><b></b></span>{icon('chevron-down')}</a>
      </section>

      <section class="card prose" aria-labelledby="ilkeler">
        <h2 id="ilkeler">{L('Temel ilkeler', 'Principles')}</h2>
        {ul([
            ('<b>Çoğu hasta için standart polimerik ürün yeterlidir.</b> ASPEN/SCCM başlangıçta 1–1,5 kcal/mL standart ürünü önerir; hastalığa özgü ürünlerin rutin kullanımını önermez.{aspen16}', '<b>A standard polymeric formula suits most patients.</b> ASPEN/SCCM advises starting with a 1–1.5 kcal/mL standard formula and against routine use of disease-specific formulas.{aspen16}'),
            ('<b>Zamanlama:</b> ağızdan alamayan hastada 48 saat içinde başlayın.{espen23}', '<b>Timing:</b> start within 48 h if oral intake is not possible.{espen23}'),
            ('<b>Enerji:</b> erken dönemde enerji harcamasının %70’ini aşmayın; 3. günden sonra ölçülen harcamanın %80–100’üne çıkılabilir.{espen23} ASPEN 2022 ilk 7–10 gün için 12–25 kcal/kg/gün aralığını önerir.{aspen22}', '<b>Energy:</b> do not exceed 70% of energy expenditure in the early phase; after day 3 delivery can rise to 80–100% of measured expenditure.{espen23} ASPEN 2022 suggests 12–25 kcal/kg/day over the first 7–10 days.{aspen22}'),
            ('<b>Protein:</b> kademeli olarak 1,3 g/kg/gün.{espen23} Daha yüksek protein üç büyük randomize çalışmada yarar sağlamadı;{effort23,precise24,targetp25} PRECISe’de yaşam kalitesi daha kötüydü.{precise24}', '<b>Protein:</b> progressively to 1.3 g/kg/day.{espen23} Higher protein gave no benefit in three large randomised trials;{effort23,precise24,targetp25} quality of life was worse in PRECISe.{precise24}'),
            ('<b>İmmünonütrisyon seçilmiş hastaya:</b> genel YBÜ hastasında enfeksiyonu azaltmadı; medikal alt grupta 6 aylık mortalite daha yüksekti (%54’e karşı %35).{metaplus14}', '<b>Immunonutrition only for selected patients:</b> it did not reduce infections in general ICU patients; 6-month mortality was higher in the medical subgroup (54% vs 35%).{metaplus14}'),
            ('<b>Uygulama:</b> bolus yerine sürekli infüzyon.{espen23}', '<b>Delivery:</b> continuous rather than bolus feeding.{espen23}')])}
        <p><a class="btn btn-ghost" href="../ybu-kalori-protein/">{L('Günlük kalori ve proteini hesapla', 'Calculate daily calories and protein')}{icon('arrow-right')}</a></p>
      </section>

      <section aria-labelledby="durumlar">
        <h2 id="durumlar">{L('Durumlara göre öneri', 'Recommendation by condition')}</h2>
        <p class="muted small" id="ms-filtre">{L('Yukarıdan seçim yapınca yalnız seçilen durumlar gösterilir. Etiketler önerinin derecesini veya kaynağını gösterir (ESPEN: A en güçlü, sonra B ve 0; GPP iyi uygulama önerisi).', 'When you select conditions above, only those are shown. Labels give the grade or source of the recommendation (ESPEN: A is the strongest, then B and 0; GPP is a good practice point).')}</p>
        {kartlar}
      </section>

      <section class="card prose" aria-labelledby="urunler">
        <h2 id="urunler">{L('Ürün karşılaştırma tablosu (100 mL’de)', 'Product comparison table (per 100 mL)')}</h2>
        <p>{L('Değerler üreticilerin sağlık çalışanlarına yönelik belgelerinden alındı; çoğu Avrupa, Avustralya veya Yeni Zelanda belgesidir. <b>Türkiye’deki formülasyon farklı olabilir: kullanmadan önce kutunun etiketini esas alın.</b> “—” belgede bulunamayan değerdir. mOsm/kg yazanlar ozmolalitedir ve mOsm/L ile doğrudan karşılaştırılamaz.', 'Values come from manufacturers’ documents for healthcare professionals, mostly European, Australian or New Zealand editions. <b>The formulation sold in Türkiye may differ: rely on the pack label before use.</b> “—” means the value was not found in the document. Values in mOsm/kg are osmolality and cannot be compared directly with mOsm/L.')}</p>
        {tablo}
        <p class="muted small">{L('Pulmocare, Alitraq, Isosource MCT ve Modulen IBD’nin güncel üretici belgesi doğrulanamadığı için değerleri yazılmadı. Yalnız ağızdan kullanılan ürünler ve kıvam artırıcılar bu sayfanın kapsamı dışındadır.', 'Values for Pulmocare, Alitraq, Isosource MCT and Modulen IBD are not given because a current manufacturer document could not be verified. Oral-only products and thickeners are outside the scope of this page.')}</p>
      </section>

      <aside class="callout"><strong>{L('Klinik kararın yerine geçmez.', 'Does not replace clinical judgement.')}</strong> {L('Bu sayfa sağlık çalışanları içindir. Ürünü ve dozu hastayı izleyen hekim ve beslenme ekibi belirler. Sayfa hiçbir üretici tarafından desteklenmemiştir; ürün adları yalnızca karşılaştırma içindir.', 'This page is for healthcare professionals. The treating physician and nutrition team decide on product and dose. It is not sponsored by any manufacturer; product names are for comparison only.')}</aside>

      <section class="card prose" aria-labelledby="kaynaklar">
        <h2 id="kaynaklar">{L('Kaynaklar', 'References')}</h2>
        <ol class="ref-list">{refs}</ol>
        <p class="muted small">{L('Son güncelleme', 'Last updated')}: {pick(TARIH)}. {L('ASPEN/SCCM 2016 önerileri kılavuzun özet metninden, ESPEN önerileri tam metinden, çalışma sonuçları PubMed özetlerinden alındı.', 'ASPEN/SCCM 2016 recommendations were taken from the guideline summary, ESPEN recommendations from the full texts, and trial results from PubMed abstracts.')}</p>
      </section>
    </div>
    <script type="application/json" id="ms-veri">{js}</script>"""
    return head(f'{title} — Anestezim', lead, root, 'ybu-mama-secimi/') + nav(root, 'ybu-kalori-protein') + f"""
<main id="icerik">
<header class="page-hero icu">
  <div class="mesh" aria-hidden="true"></div>
  <div class="container">
    <nav class="crumbs" aria-label="{L('Konum', 'Breadcrumb')}"><a href="../">{L('Ana sayfa', 'Home')}</a>{icon("chevron-right")}<span aria-current="page">{E(title)}</span></nav>
    <span class="eyebrow">{L('Yoğun Bakım', 'Intensive Care')}</span>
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
""" + footer(root).replace('</body>', '<script src="../assets/js/ybu-mama-secimi.js" defer></script></body>')
