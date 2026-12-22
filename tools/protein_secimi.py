"""YBÜ'de protein ve amino asit seçimi (/ybu-protein-amino-asit/, /en/...). tools/build.py çağırır.

Kural (mama_secimi.py ile aynı): her tıbbi cümle doğrulanmış bir kaynağa, her ürün değeri bir ürün belgesine dayanır.
Belgesi okunamayan ürünün değeri yazılmaz. Seçim kuralları DURUM içindeki alanlardır; assets/js/ybu-protein-secimi.js
yalnız birleştirir (öncelik = ONCELIK sırası).
"""
import html, json, re

import mama_secimi as M

E = html.escape
TARIH = M.TARIH

EK_REF = [
    ('protection24', 'Landoni G, Monaco F, Ti LK, et al. A Randomized Trial of Intravenous Amino Acids for Kidney Protection. N Engl J Med. 2024;391(8):687-698.', '10.1056/NEJMoa2403769', '38865168'),
    ('doigaa15', 'Doig GS, Simpson F, Bellomo R, et al. Intravenous amino acid therapy for kidney function in critically ill patients: a randomized controlled trial. Intensive Care Med. 2015;41(7):1197-1208.', '10.1007/s00134-015-3827-9', '25925203'),
    ('stehle17', 'Stehle P, Ellger B, Kojic D, et al. Glutamine dipeptide-supplemented parenteral nutrition improves the clinical outcomes of critically ill patients: a systematic evaluation of randomised controlled trials. Clin Nutr ESPEN. 2017;17:75-85.', '10.1016/j.clnesp.2016.09.007', '28361751'),
    ('ivgln26', 'Lee JG, Kwon IG, Baik SM, et al. The effects of intravenous glutamine supplementation in critically ill patients: a systematic review and meta-analysis. Acute Crit Care. 2026;41(4):896-907.', '10.4266/acc.002132', '42875940'),
    ('engln24', 'Liang B, Su J, Chen J, et al. Glutamine enteral therapy for critically ill adult patients: an updated meta-analysis of randomized controlled trials and trial sequential analysis. Clin Nutr. 2024;43(1):124-133.', '10.1016/j.clnu.2023.11.011', '38041938'),
    ('bcaa26', 'Aamann L, Deshpande N, Dam G, et al. Branched-chain amino acids for people with cirrhosis and hepatic encephalopathy. Cochrane Database Syst Rev. 2026;1:CD001939.', '10.1002/14651858.CD001939.pub5', '41542879'),
    ('lola18', 'Goh ET, Stokes CS, Sidhu SS, et al. L-ornithine L-aspartate for prevention and treatment of hepatic encephalopathy in people with cirrhosis. Cochrane Database Syst Rev. 2018;5:CD012410.', '10.1002/14651858.CD012410.pub2', '29762873'),
    ('hmb25', 'Ren Y, Gao YB, Yu DX, et al. Beta-hydroxy-beta-methyl butyrate supplementation in critically ill patients: a systematic review and meta-analysis of randomized controlled trials. Front Nutr. 2025;12:1505797.', '10.3389/fnut.2025.1505797', '39917745'),
    ('abound14', 'Armstrong DG, Hanft JR, Driver VR, et al. Effect of oral nutritional supplementation on wound healing in diabetic foot ulcers: a prospective randomized controlled trial. Diabet Med. 2014;31(9):1069-1077.', '10.1111/dme.12509', '24867069'),
    ('aamuscle24', 'Wittholz K, Bidgood E, Fetterplace K, et al. A systematic review to assess the impact of amino acids or their derivatives on skeletal muscle wasting in critically ill patients. Clin Nutr. 2024;43(10):2458-2472.', '10.1016/j.clnu.2024.09.025', '39305756'),
]

# Ürün belgeleri: anahtar -> (kısa ad, adres)
KAYNAK = {
    'hepaselamin': ('KÜB (TR, Osel)', 'https://www.haver.com.tr/uploads/media/content/products/hepaselamin-aminoasit-iv-infuzyon-cozeltisi-setsiz-sise-kub.pdf'),
    'abound': ('Abbott ES', 'https://dam.abbott.com/es-es/nutrition/a/Nutricion%20(adulta%20e%20infantil)%20-%20Cicatrizacion%20de%20heridas%20-%20ABOUND.pdf'),
    'rglut': ('Apteline (PL) ürün sayfası', 'https://apteline.pl/resourcer-glutamin-20-saszetek'),
    'aminoven10': ('Fresenius KÜB (HR)', 'https://halmed.hr/upl/lijekovi/SPC/Aminoven-SPC.pdf'),
    'aminoven15': ('Fresenius KÜB (ES)', 'https://cima.aemps.es/cima/dochtml/ft/62983/FT_62983.html'),
    'aminoplasmal': ('B. Braun KÜB (UK)', 'https://www.medicines.org.uk/emc/product/15230/smpc'),
    'freselamin': ('KÜB (TR, Osel)', 'https://www.haver.com.tr/uploads/media/content/products/freselamin-10-aminoasit-iv-infuzyon-cozeltisi-kub.pdf'),
    'freamine': ('KÜB (TR)', 'https://kub.ilacprospektusu.com/ilac/1368-yuzde-10-freamine-iii-enjektabl-amimoasit-solusyonu-kub'),
    'nephrotect': ('Fresenius KÜB (HR)', 'https://halmed.hr/upl/lijekovi/SPC/Nephrotect-SPC.pdf'),
    'nefrasin': ('KÜB (TR, Osel)', 'https://farmalog.info/kub.php?barcode=52198733842185-nefrasin-amino-asit-i-v-infuzyon-solusyonu-500-ml-setli-sise'),
    'nephramine': ('KT (TR)', 'https://pdf.ilacprospektusu.com/13393-nephramine-enjektabl-yuzde-5-4-esansiyel-aminoasit-sol-kt.pdf'),
    'nhepa': ('Fresenius KÜB (ZA)', 'https://pi-pil-repository.sahpra.org.za/wp-content/uploads/2026/03/Approved-Aminosteril-N-Hepa-pi-Dec-2025.pdf'),
    'plasmalhepa': ('B. Braun KÜB (ES)', 'https://cima.aemps.es/cima/dochtml/ft/59755/FichaTecnica_59755.html'),
    'hepatamine': ('HepatAmine (US)', 'https://www.drugs.com/pro/hepatamine.html'),
    'dipeptiven': ('Fresenius KÜB (HR)', 'https://halmed.hr/upl/lijekovi/SPC/Dipeptiven-SPC.pdf'),
    'olimel9': ('KT (TİTCK)', 'https://titck.gov.tr/storage/Archive/2022/kubKtAttachments/OLIMELN9840EKT_850ef390-1a60-46b3-bb70-3aaa08919864.pdf'),
    'olimel7': ('KÜB (TİTCK)', 'https://titck.gov.tr/storage/Archive/2022/kubKtAttachments/OLIMELN7960KUB_c4775b6a-5328-4c4b-9115-8aa4800ef667.pdf'),
    'olimel12': ('Baxter KÜB (DE)', 'https://clinicalnutrition.baxter.de/sites/g/files/ebysai2871/files/2021-08/common-spc-olimel-n12-track-EOP_1.pdf'),
    'smofk': ('KÜB (TİTCK)', 'https://titck.gov.tr/storage/Archive/2020/kubKtAttachments/TTCKSMOFKABIVENINFUZYONLUKUYGUNKB_b88fe118-8729-43b0-95ba-1713efa53343.pdf'),
    'smofke': ('Fresenius KÜB (SE)', 'https://docetp.mpa.se/LMF/SmofKabiven%20extra%20Nitrogen%20emulsion%20for%20infusion%20ENG%20SmPC_09001bee807a7c30.pdf'),
    'nutriflex': ('B. Braun KÜB (SE)', 'https://docetp.mpa.se/LMF/Nutriflex%20Omega%20special%20emulsion%20for%20infusion%20ENG%20SmPC_09001bee807a5ec4.pdf'),
    'fkpp': ('Fresenius 2021', 'https://fresubindev.fresenius-kabi.com/sites/default/files/2024-12/Fresubin_ProteinPowder_FS_Apr21.pdf'),
    'protifar': ('Nutricia AU 2020', 'https://nutricia.com.au/adult/wp-content/uploads/sites/7/2021/02/Protifar-Factsheet-AUS-Dec-2020.pdf'),
    'resource': ('Nestlé CH', 'https://ch.factory.nestlehealthscience.com/sites/default/files/2021-09/012_PDB%20Resource%20whey%20protein_06.pdf'),
}

SINIF = {
    'std': ('Standart amino asit solüsyonu', 'Standard amino acid solution'),
    'yogun': ('Yüksek konsantrasyonlu (%15) amino asit', 'Concentrated (15%) amino acid solution'),
    'renal': ('Böbrek yetmezliğine özgü amino asit', 'Kidney-specific amino acid solution'),
    'hepatik': ('Dallı zincirden zengin karaciğer solüsyonu', 'BCAA-enriched liver solution'),
    'modul': ('Protein modülü (toz) veya yüksek proteinli mama', 'Protein module (powder) or high-protein formula'),
    'glnen': ('Enteral glutamin', 'Enteral glutamine'),
    'arj': ('Arjininli immünonütrisyon / yara ürünü', 'Arginine-containing immunonutrition / wound formula'),
    'sase': ('Yara desteği saşesi (arjinin + glutamin + HMB)', 'Wound support sachet (arginine + glutamine + HMB)'),
}
MARKA = {  # seçim aracında görünen piyasa adları
    'std': ['Freselamin %10', 'Freamine III %10', 'Aminoven %10', 'Aminoplasmal %10', 'PF Hiperalamine %10'],
    'yogun': ['Aminoven %15'],
    'renal': ['Nephrotect', 'Nefrasin', 'Nephramine'],
    'hepatik': ['Hepaselamin %8', 'Aminosteril N-Hepa %8', 'Aminoplasmal Hepa %10', 'Hepatamine %8'],
    'modul': ['Fresubin Protein Powder', 'Protifar', 'Resource whey protein'],
    'glnen': ['Resource Glutamine'],
    'arj': ['Impact Enteral', 'Reconvan', 'Nutrison Advanced Cubison'],
    'sase': ['Abound'],
}
# Verilmemesi gerekenler
YASAK = {
    'glniv': (('Damar yolundan glutamin (Dipeptiven, Glutaviven)', 'Intravenous glutamine (Dipeptiven, Glutaviven)'), '{espen23}'),
    'glnen': (('Enteral glutamin (yanık ve travma dışında)', 'Enteral glutamine (outside burns and trauma)'), '{espen23}'),
    'arj': (('Arjininli immünomodülatör ürünü rutin vermeyin', 'No routine arginine-containing immunonutrition'), '{aspen16}'),
    'yuksek': (('Yüksek protein yüklemesi (≥2,2 g/kg/gün)', 'High protein loading (≥2.2 g/kg/day)'), '{effortaki}'),
    'kisit': (('Protein kısıtlamayın', 'Do not restrict protein'), '{liver19,kidney24}'),
}

# Her durum: ikon, kutu başlığı, alt yazı, derece, hedef (büyük yazı, birim), iv/en sınıfları, yasaklar, yap, dikkat
def D(id, ik, ad, alt, derece, hedef, birim, iv=('std',), en=('modul',), yasak=(), yap=(), kac=()):
    return dict(id=id, ik=ik, ad=ad, alt=alt, derece=derece, hedef=hedef, birim=birim, iv=list(iv), en=list(en), yasak=list(yasak), yap=list(yap), kac=list(kac))

G = ('g/kg/gün', 'g/kg/day')
VARSAYILAN = dict(hedef=('1,3', '1.3'), birim=('g/kg/gün, kademeli', 'g/kg/day, progressively'), iv=['std'], en=['modul'])

DURUMLAR = [
    ('durum', ('Hastanın mevcut durumu', 'Current status'), [
        D('sok', 'siren', ('Kontrolsüz şok', 'Uncontrolled shock'), ('Hipoksemi, asidoz', 'Hypoxaemia, acidosis'), 'ESPEN B',
          ('Ertele', 'Delay'), ('önce hastayı stabilize edin', 'stabilise the patient first'), iv=(), en=(), yasak=('glniv', 'yuksek'),
          yap=[('Kontrolsüz şok, hipoksemi veya asidozda enteral beslenme ertelenir; şok kontrol altına alınınca düşük dozda başlanır.{espen23,esicm17}', 'Delay enteral nutrition in uncontrolled shock, hypoxaemia or acidosis; start at a low dose once shock is controlled.{espen23,esicm17}')],
          kac=[('Şokta erken tam doz kalori-protein, düşük doza göre bağırsak iskemisini artırdı; mortalite farklı değildi.{nutrirea3}', 'In shock, early full calorie-protein dosing increased bowel ischaemia compared with low dosing; mortality did not differ.{nutrirea3}')]),
        D('sepsis', 'thermometer', ('Sepsis', 'Sepsis'), ('Septik şok (stabil)', 'Septic shock (stable)'), 'ESPEN 0',
          ('1,3', '1.3'), ('g/kg/gün, kademeli', 'g/kg/day, progressively'), yasak=('glniv', 'arj'),
          yap=[('Proteini kademeli olarak 1,3 g/kg/güne çıkarın.{espen23}', 'Increase protein progressively to 1.3 g/kg/day.{espen23}')],
          kac=[('İmmünomodülatör ürünü ağır sepsiste rutin kullanmayın.{aspen16}', 'Do not use immune-modulating formulas routinely in severe sepsis.{aspen16}')]),
        D('pn', 'syringe', ('Enteral yol kullanılamıyor', 'Enteral route not possible'), ('Parenteral beslenme gerekiyor', 'Parenteral nutrition needed'), 'ESPEN B',
          ('1,3', '1.3'), ('g/kg/gün, damar yolundan', 'g/kg/day, intravenous'), en=(),
          yap=[('Ağızdan ve enteral beslenme kontrendikeyse parenteral beslenmeyi 3–7 gün içinde başlatın.{espen23}', 'If oral and enteral nutrition are contraindicated, start parenteral nutrition within 3–7 days.{espen23}'),
               ('Ağır malnütrisyonda erken ve kademeli PN, hiç beslememeye tercih edilebilir.{espen23}', 'In severe malnutrition early, progressive PN may be preferred to no nutrition.{espen23}')],
          kac=[('Aşırı beslemeden ve refeeding sendromundan kaçının.{espen23,rfs20}', 'Avoid overfeeding and refeeding syndrome.{espen23,rfs20}')]),
        D('sivi', 'droplet-off', ('Sıvı kısıtlaması', 'Fluid restriction'), ('Hipervolemi', 'Volume overload'), ('Ürün özelliği', 'Product property'),
          ('1,3', '1.3'), ('g/kg/gün, az hacimle', 'g/kg/day, in less volume'), iv=('yogun',),
          yap=[('%15’lik solüsyon aynı amino asidi üçte bir daha az hacimle verir (tablodan hesaplandı). Ozmolaritesi yüksektir.', 'A 15% solution gives the same amino acids in one third less volume (calculated from the table). Its osmolarity is high.')]),
        D('elektrolit', 'zap', ('Hiperkalemi', 'Hyperkalaemia'), ('Hiperfosfatemi, sıvı dengesizliği', 'Hyperphosphataemia, fluid imbalance'), 'ESPEN GPP',
          ('1,3', '1.3'), ('g/kg/gün; ürünü elektrolite göre seçin', 'g/kg/day; choose product by electrolytes'), iv=('renal',),
          yap=[('Elektrolit veya sıvı dengesizliğinde konsantre, elektroliti düşük böbrek ürünü tercih edilebilir.{kidney24}', 'With electrolyte or fluid imbalance, a concentrated renal product with less electrolytes may be preferred.{kidney24}')],
          kac=[('Hastalığa özgü solüsyonu rutin kullanmayın; seçim bireyselleştirilir.{kidney24}', 'Do not use disease-specific solutions routinely; individualise.{kidney24}')]),
        D('refeeding', 'battery-low', ('Refeeding riski', 'Refeeding risk'), ('Hipofosfatemi', 'Low phosphate'), 'ESPEN B',
          ('1,3', '1.3'), ('g/kg/gün; enerjiyi kısıtlayın', 'g/kg/day; restrict energy'),
          yap=[('Refeeding hipofosfatemisinde enerjiyi 48 saat kısıtlayın, sonra kademeli artırın; fosfat, potasyum ve magnezyumu yerine koyun.{espen23}', 'In refeeding hypophosphataemia restrict energy for 48 h, then increase gradually; replace phosphate, potassium and magnesium.{espen23}')]),
        D('kalp', 'heart-pulse', ('Kalp cerrahisi', 'Cardiac surgery'), ('ABH’den korunma', 'AKI prevention'), ('Tek büyük RKÇ', 'One large RCT'),
          ('2', '2'), ('g/kg ideal ağırlık/gün IV, en çok 3 gün', 'g/kg ideal weight/day IV, up to 3 days'), iv=('std',), en=(),
          yap=[('PROTECTION çalışmasında (3511 hasta) dengeli amino asit infüzyonu ABH’yi %31,7’den %26,9’a indirdi (RR 0,85); evre 3 ABH %3,0 yerine %1,6 idi.{protection24}', 'In PROTECTION (3511 patients) a balanced amino acid infusion lowered AKI from 31.7% to 26.9% (RR 0.85); stage 3 AKI 1.6% vs 3.0%.{protection24}')],
          kac=[('Bu sonuç KPB ile kalp cerrahisine özgüdür. Genel YBÜ hastasında damar yolundan amino asit böbrek işlev bozukluğunun süresini değiştirmedi.{doigaa15}', 'The result applies to cardiac surgery with bypass. In general ICU patients, IV amino acids did not change the duration of renal dysfunction.{doigaa15}')]),
    ]),
    ('hastalik', ('Ek hastalık ve tanı', 'Comorbidity and diagnosis'), [
        D('abh', 'bean', ('ABH / KBH', 'AKI / CKD'), ('RRT almıyor', 'Not on KRT'), 'ESPEN B',
          ('1,0 → 1,3', '1.0 → 1.3'), ('g/kg/gün (yatış öncesi ağırlık)', 'g/kg/day (pre-admission weight)'), iv=('std',), yasak=('glniv', 'yuksek'),
          yap=[('1,0 g/kg/gün ile başlayın, tolere ederse 1,3’e çıkın.{kidney24}', 'Start at 1.0 g/kg/day and go up to 1.3 if tolerated.{kidney24}')],
          kac=[('RRT’yi geciktirmek için proteini kısıtlamayın (ESPEN A).{kidney24}', 'Do not restrict protein to delay KRT (ESPEN A).{kidney24}'),
               ('Yüksek protein dozu ABH alt grubunda 60 günlük mortalite artışıyla ilişkiliydi (RR 1,4).{effortaki}', 'High protein dosing was associated with higher 60-day mortality in AKI (RR 1.4).{effortaki}')]),
        D('rrt', 'refresh-cw', ('Diyaliz', 'Dialysis'), ('Sürekli RRT', 'Continuous KRT'), 'ESPEN 0',
          ('1,3–1,7', '1.3–1.7'), ('g/kg/gün (HD 1,3–1,5; sürekli RRT 1,5–1,7)', 'g/kg/day (HD 1.3–1.5; continuous KRT 1.5–1.7)'), yasak=('glniv',),
          yap=[('Sürekli RRT ile amino asit kaybı günde 15–20 grama ulaşabilir; hedefi buna göre tutun.{kidney24}', 'Amino acid losses on continuous KRT can reach 15–20 g/day; set the target accordingly.{kidney24}')],
          kac=[('Ek yüksek doz damar yolu glutamin vermeyin (ESPEN A).{kidney24}', 'Do not give additional high-dose IV glutamine (ESPEN A).{kidney24}')]),
        D('karaciger', 'test-tube', ('Siroz', 'Cirrhosis'), ('Karaciğer yetmezliği', 'Liver failure'), 'ESPEN B',
          ('1,2–1,5', '1.2–1.5'), ('g/kg/gün (malnütrisyonda 1,5)', 'g/kg/day (1.5 if malnourished)'), yasak=('glniv', 'kisit'),
          yap=[('Malnütrisyonsuz kompanse sirozda 1,2; malnütrisyon veya sarkopenide 1,5 g/kg/gün.{liver19}', '1.2 g/kg/day in compensated cirrhosis without malnutrition; 1.5 with malnutrition or sarcopenia.{liver19}')]),
        D('he', 'moon-star', ('Hepatik ensefalopati', 'Hepatic encephalopathy'), ('DZAA seçeneği', 'BCAA option'), 'ESPEN B',
          ('1,2–1,5', '1.2–1.5'), ('g/kg/gün, kısıtlamadan', 'g/kg/day, without restriction'), iv=('std', 'hepatik'), yasak=('glniv', 'kisit'),
          yap=[('Ensefalopati proteini kısıtlama nedeni değildir (ESPEN B).{liver19}', 'Encephalopathy is no reason to restrict protein (ESPEN B).{liver19}'),
               ('Dallı zincirli amino asitler ensefalopatiyi azaltabilir; kanıt kesinliği düşüktür ve mortaliteye etkisi belirsizdir.{bcaa26}', 'BCAAs may reduce encephalopathy; certainty is low and the effect on mortality is unknown.{bcaa26}'),
               ('L-ornitin L-aspartat için kanıt kesinliği çok düşüktür.{lola18}', 'Evidence for L-ornithine L-aspartate is of very low quality.{lola18}')],
          kac=[('Karaciğer solüsyonlarının KÜB endikasyonu ağır karaciğer yetmezliğidir; enteral yol açıksa öncelik enteraldir.{liver19}', 'Liver solutions are labelled for severe hepatic insufficiency; if the gut works, enteral comes first.{liver19}')]),
        D('alf', 'octagon-alert', ('Akut karaciğer yetmezliği', 'Acute liver failure'), ('Amonyak yüksek', 'High ammonia'), 'ESPEN GPP',
          ('24–48 sa', '24–48 h'), ('protein ertelenebilir (hiperakut, amonyak çok yüksek)', 'protein may be deferred (hyperacute, very high ammonia)'), iv=(), en=(), yasak=('glniv',),
          yap=[('Hiperakut yetmezlikte protein desteği, hiperamonyemi kontrol altına alınana kadar 24–48 saat ertelenebilir; sonra amonyak izlenerek başlanır.{liver19}', 'In hyperacute failure protein support can be deferred for 24–48 h until hyperammonaemia is controlled, then started with ammonia monitoring.{liver19}')]),
        D('cerrahi', 'scissors', ('Majör cerrahi', 'Major surgery'), ('Özellikle tümör', 'Especially cancer'), 'ESPEN B',
          ('1,3', '1.3'), ('g/kg/gün', 'g/kg/day'), en=('arj', 'modul'),
          yap=[('Majör tümör cerrahisinde peri-operatif immünonütrisyon (arjinin + omega-3 + nükleotid) önerilir.{surg25}', 'Peri-operative immunonutrition (arginine + omega-3 + nucleotides) is advised in major cancer surgery.{surg25}')]),
        D('travma', 'ambulance', ('Ağır travma', 'Severe trauma'), None, 'ESPEN 0',
          ('1,3', '1.3'), ('g/kg/gün', 'g/kg/day'), en=('modul', 'glnen'),
          yap=[('Enteral glutamin ilk 5 gün 0,2–0,3 g/kg/gün eklenebilir.{espen23}', 'Enteral glutamine 0.2–0.3 g/kg/day can be added for the first 5 days.{espen23}')]),
        D('yanik', 'flame', ('Majör yanık', 'Major burns'), ('Yüzey >%20', 'TBSA >20%'), ('Güçlü öneri', 'Strong recommendation'),
          ('1,5–2,0', '1.5–2.0'), ('g/kg/gün', 'g/kg/day'), en=('modul', 'glnen'),
          yap=[('Protein 1,5–2 g/kg/gün.{burn13}', 'Protein 1.5–2 g/kg/day.{burn13}'),
               ('ESPEN enteral glutamini 10–15 gün önerir (B);{espen23} 1200 hastalık RE-ENERGIZE çalışmasında ise taburculuk süresi ve mortalite değişmedi.{reen22}', 'ESPEN recommends enteral glutamine for 10–15 days (B);{espen23} in the 1200-patient RE-ENERGIZE trial time to discharge and mortality did not change.{reen22}')]),
        D('obezite', 'scale', ('Obezite', 'Obesity'), ('BKİ ≥30', 'BMI ≥30'), ('ESPEN GPP', 'ESPEN GPP'),
          ('1,3', '1.3'), ('g/kg düzeltilmiş ağırlık/gün', 'g/kg adjusted weight/day'),
          yap=[('ESPEN: 1,3 g/kg düzeltilmiş ağırlık/gün.{espen23}', 'ESPEN: 1.3 g/kg adjusted weight/day.{espen23}'),
               ('ASPEN/SCCM daha yüksek hedef verir: 2,0–2,5 g/kg ideal ağırlık/gün.{aspen16}', 'ASPEN/SCCM gives a higher target: 2.0–2.5 g/kg ideal weight/day.{aspen16}')],
          kac=[('ABH’de yüksek hedeften kaçının.{effortaki}', 'Avoid the high target in AKI.{effortaki}')]),
        D('yara', 'bandage', ('Basınç yarası', 'Pressure injury'), None, ('Tek RKÇ', 'One RCT'),
          ('1,3', '1.3'), ('g/kg/gün', 'g/kg/day'), en=('arj', 'sase', 'modul'),
          yap=[('Arjinin, glutamin ve HMB saşesi (günde 2, 16 hafta) diyabetik ayak ülserinde genel iyileşmeyi artırmadı; albümini düşük veya bacak perfüzyonu bozuk alt grupta yarar bildirildi (yoğun bakım dışı, post-hoc).{abound14}', 'An arginine, glutamine and HMB sachet (twice daily, 16 weeks) did not improve overall healing of diabetic foot ulcers; benefit was reported in the post-hoc subgroup with low albumin or poor limb perfusion (non-ICU).{abound14}'),
               ('Arjinin, çinko ve antioksidanlı yüksek proteinli formül basınç yarası alanını daha fazla küçülttü (yoğun bakım dışı, malnütre hastalar).{cereda15}', 'A high-protein formula with arginine, zinc and antioxidants reduced pressure ulcer area more (malnourished, non-ICU patients).{cereda15}')],
          kac=[('Abound bir saşede 7,4 g glutamin içerir; bu çalışma yoğun bakım hastasında yapılmadı. Kritik veya unstabil hastada ve böbrek ya da karaciğer yetmezliğinde kullanmayın (glutamin uyarısı).{espen23}', 'Abound contains 7.4 g glutamine per sachet and the trial was not in ICU patients. Do not use it in critically ill or unstable patients or with kidney or liver failure (glutamine warning).{espen23}')]),
        D('pankreatit', 'flask-conical', ('Akut pankreatit', 'Acute pancreatitis'), None, ('ESPEN', 'ESPEN'),
          ('1,3', '1.3'), ('g/kg/gün', 'g/kg/day'), yasak=('arj',),
          yap=[('Standart polimerik mamayla enteral beslenme önceliklidir; immünonütrisyon ve probiyotik önerilmez.{panc24}', 'Enteral feeding with a standard polymeric formula comes first; immunonutrition and probiotics are not recommended.{panc24}')]),
    ]),
]

# Büyük yazıda hangi durumun hedefi gösterilir (soldan sağa öncelik)
ONCELIK = ['sok', 'alf', 'abh', 'rrt', 'kalp', 'yanik', 'he', 'karaciger', 'obezite', 'elektrolit', 'sivi', 'pn', 'refeeding', 'travma', 'cerrahi', 'sepsis', 'yara', 'pankreatit']

# IV solüsyonlar, litrede: (ad, AA g, N g, ozmolarite, DZAA g, arjinin g, kaynak, not TR, not EN)
IV = [
    ('std', [
        ('Freselamin %10', 97, 15.3, 950, 22.6, 9.5, 'freselamin', 'Türkiye KÜB’ü var', 'Turkish SmPC'),
        ('Freamine III %10', 97, 15.3, 950, 22.6, 9.5, 'freamine', 'Türkiye KÜB’ü var', 'Turkish SmPC'),
        ('Aminoven %10', 100, 16.2, 990, 18.6, 12.0, 'aminoven10', 'taurin içerir', 'contains taurine'),
        ('Aminoplasmal %10', 100, 15.8, 864, 20.1, 11.5, 'aminoplasmal', 'glutamik ve aspartik asit içerir', 'contains glutamic and aspartic acid')]),
    ('yogun', [('Aminoven %15', 150, 25.7, 1505, 19.6, 20.0, 'aminoven15', 'santral yol', 'central line')]),
    ('renal', [
        ('Nephrotect %10', 100, 16.3, 960, 27.3, 8.2, 'nephrotect', 'esansiyel + nonesansiyel, glisil-tirozin', 'essential + non-essential, glycyl-tyrosine'),
        ('Nefrasin', 53, None, 435, 20.8, None, 'nefrasin', 'yalnız esansiyel amino asit + histidin', 'essential amino acids + histidine only'),
        ('Nephramine %5,4', 53, None, None, 20.8, None, 'nephramine', 'yalnız esansiyel amino asit + histidin', 'essential amino acids + histidine only')]),
    ('hepatik', [
        ('Hepaselamin %8', 80, 12, 785, 28.4, 6.0, 'hepaselamin', 'Türkiye KÜB’ü var; azot, doz aralığından hesaplandı', 'Turkish SmPC; nitrogen derived from its dose range'),
        ('Aminosteril N-Hepa %8', 80, 12.9, 770, 33.6, 10.7, 'nhepa', 'DZAA %42', 'BCAA 42%'),
        ('Aminoplasmal Hepa %10', 100, 15.3, 875, 33.0, 8.8, 'plasmalhepa', 'ornitin içerir', 'contains ornithine'),
        ('Hepatamine %8', 80, 12, 785, 28.4, 6.0, 'hepatamine', 'ABD etiketi', 'US label')]),
]
# Üç odacıklı torbalar, litrede: (ad, AA g, N g, toplam kcal, ozmolarite, kaynak)
TORBA = [
    ('Olimel N7', 44.3, 7.0, 1140, 1220, 'olimel7'), ('Olimel N9E', 56.9, 9.0, 1070, 1310, 'olimel9'), ('Olimel N12', 75.9, 12.0, 950, 1130, 'olimel12'),
    ('SmofKabiven', 51.0, 8.0, 1100, 1500, 'smofk'), ('SmofKabiven extra Nitrogen', 65.5, 10.5, 889, 1300, 'smofke'), ('Nutriflex Omega special', 56.0, 8.0, 1180, 1545, 'nutriflex'),
]
# Protein tozları, 100 g’da: (ad, protein g, kcal, Na mg, K mg, P mg, kaynak, not TR, not EN)
TOZ = [
    ('Fresubin Protein Powder', 87, 360, 550, 1200, 240, 'fkpp', 'peynir altı suyu (whey)', 'whey'),
    ('Protifar', 87.2, 368, 110, 140, 700, 'protifar', 'süt proteini (kazein + whey)', 'milk protein (casein + whey)'),
    ('Resource whey protein', 88, 362, 550, 1170, 220, 'resource', 'whey izolatı', 'whey isolate'),
]


def page(L, icon, head, nav, footer):
    en = L('', 'x') == 'x'
    pick = lambda p: p if isinstance(p, str) else p[1 if en else 0]
    refs_all = M.REF + EK_REF
    by = {r[0]: r for r in refs_all}
    # yalnız bu sayfada geçen kaynaklar, numaralar ilk geçiş sırasıyla
    used = []

    def cite(s):
        def f(m):
            out = []
            for k in m.group(1).split(','):
                if k not in used:
                    used.append(k)
                n = used.index(k) + 1
                out.append(f'<a href="#k{n}">{n}</a>')
            return '<sup class="cite">' + ','.join(out) + '</sup>'
        return re.sub(r'\{([a-z0-9,]+)\}', f, s)

    def num(v):
        if v is None:
            return '—'
        s = f'{v:.1f}'.rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
        return s if en else s.replace('.', ',')

    def ul(items):
        return '<ul>' + ''.join(f'<li>{cite(pick(x))}</li>' for x in items) + '</ul>'

    def link(k):
        s = KAYNAK[k]
        return f'<a href="{E(s[1])}" target="_blank" rel="noopener noreferrer">{E(s[0])}</a>'

    root = '../'
    title = L('YBÜ’de Protein ve Amino Asit Seçimi', 'ICU Protein and Amino Acid Selection')
    lead = L('Yoğun bakımda hangi hastaya ne kadar protein, hangi amino asit solüsyonu veya protein ürünü: ek hastalığa ve mevcut kliniğe göre seçim aracı ve piyasa adlarıyla ürün tabloları.',
             'How much protein and which amino acid solution or protein product for which ICU patient: a selection tool by comorbidity and clinical status, with product tables by brand name.')

    grup = {'durum': ('activity', ('Şu an hastada ne var?', 'What is happening now?')), 'hastalik': ('clipboard-list', ('Eşlik eden hastalık veya yatış tanısı', 'Coexisting disease or admission diagnosis'))}
    secim = kartlar = ''
    for gid, gad, ds in DURUMLAR:
        gik, galt = grup[gid]
        secim += (f'<fieldset class="ms-grup ms-g-{gid}"><legend><span class="ms-gi">{icon(gik)}</span><span class="ms-gt"><b>{E(pick(gad))}</b><small>{E(pick(galt))}</small></span>'
                  f'<span class="ms-say" hidden></span></legend><div class="ms-chips">')
        for d in ds:
            secim += (f'<label class="ms-chip"><input type="checkbox" value="{d["id"]}"><span class="ms-k"><span class="ms-ki">{icon(d["ik"])}</span><span class="ms-kt"><b>{E(pick(d["ad"]))}</b>'
                      + (f'<small>{E(pick(d["alt"]))}</small>' if d['alt'] else '') + f'</span><span class="ms-tik">{icon("check")}</span></span></label>')
        secim += '</div></fieldset>'
    ilkeler = ul([
        ('<b>Genel hedef:</b> 1,3 g/kg/gün protein eşdeğeri, kademeli.{espen23}', '<b>General target:</b> 1.3 g/kg/day protein equivalents, progressively.{espen23}'),
        ('<b>Daha yüksek protein yarar sağlamadı:</b> EFFORT Protein, PRECISe (yaşam kalitesi daha kötü) ve TARGET Protein çalışmaları.{effort23,precise24,targetp25}', '<b>More protein did not help:</b> EFFORT Protein, PRECISe (worse quality of life) and TARGET Protein.{effort23,precise24,targetp25}'),
        ('<b>Enteral önceliklidir;</b> damar yolu, enteral mümkün değil veya yetersizse kullanılır.{espen23}', '<b>Enteral first;</b> the intravenous route is for when enteral is impossible or insufficient.{espen23}'),
        ('<b>Glutamin:</b> yanık ve travma dışındaki YBÜ hastasında ek enteral glutamin verilmemelidir; unstabil, karmaşık hastada (özellikle karaciğer veya böbrek yetmezliğinde) damar yolu glutamin verilmemelidir.{espen23} Çoklu organ yetmezliğinde glutamin mortaliteyi artırdı.{redoxs13} 2026 meta-analizinde damar yolu glutamin sağkalımı iyileştirmedi;{ivgln26} enteral glutamin meta-analizinde de mortalite değişmedi.{engln24} Stabil, böbrek ve karaciğer yetmezliği olmayan hastalarda olumlu bildiren meta-analiz üretici bağlantılıdır.{stehle17}',
         '<b>Glutamine:</b> no additional enteral glutamine in ICU patients other than burns and trauma; no IV glutamine dipeptide in unstable, complex patients, especially with liver or kidney failure.{espen23} It raised mortality in multi-organ failure.{redoxs13} A 2026 meta-analysis found no survival benefit for IV glutamine,{ivgln26} and enteral glutamine did not change mortality.{engln24} The positive meta-analysis in stable patients without kidney or liver failure had manufacturer ties.{stehle17}'),
        ('<b>HMB ve diğer amino asit ekleri:</b> kritik hastada HMB mortaliteyi ve klinik sonuçları iyileştirmedi;{hmb25} amino asit eklerinin kas kaybına etkisi belirsizdir.{aamuscle24}', '<b>HMB and other amino acid supplements:</b> HMB did not improve mortality or clinical outcomes;{hmb25} the effect of amino acid supplements on muscle wasting is uncertain.{aamuscle24}'),
    ])

    for gid, gad, ds in DURUMLAR:
        kartlar += f'<h3 class="ms-gh" data-g="{gid}">{E(pick(gad))}</h3><div class="ms-kartlar" data-g="{gid}">'
        for d in ds:
            ad = pick(d['ad']) + (' · ' + pick(d['alt']) if d['alt'] else '')
            sn = ''.join(f'<a class="ms-s" href="#s-{k}">{E(pick(SINIF[k]))}</a>' for k in dict.fromkeys(d['iv'] + d['en']))
            kartlar += (f'<article class="card ms-kart{" ms-dur" if d["id"] == "sok" else ""}" id="d-{d["id"]}" data-id="{d["id"]}">'
                        f'<header><h4>{E(ad)}</h4><span class="ms-der">{E(pick(d["derece"]))}</span></header>'
                        f'<p class="ms-sec">{E(pick(d["hedef"]))} <span>{E(pick(d["birim"]))}</span></p>'
                        + (f'<p class="ms-ss">{sn}</p>' if sn else '') + ul(d['yap'])
                        + (f'<div class="ms-kac"><b>{L("Dikkat", "Caution")}</b>{ul(d["kac"])}</div>' if d['kac'] else '') + '</article>')
        kartlar += '</div>'

    def tablo(k, ad, cols, rows):
        th = ''.join(f'<th scope="col">{c}</th>' for c in cols)
        tr = ''.join(f'<tr><th scope="row">{n}</th>' + ''.join(f'<td data-label="{E(cols[i + 1])}">{x}</td>' for i, x in enumerate(c)) + '</tr>' for n, c in rows)
        return (f'<h3 id="s-{k}">{E(ad)}</h3><div class="cmp-wrap" role="region" aria-label="{E(ad)}" tabindex="0">'
                f'<table class="cmp ms-t"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>')

    urun = ''
    cols = [L('Ürün', 'Product'), L('Amino asit (g/L)', 'Amino acids (g/L)'), L('Azot (g/L)', 'Nitrogen (g/L)'), L('Ozmolarite (mOsm/L)', 'Osmolarity (mOsm/L)'),
            L('DZAA (g/L)', 'BCAA (g/L)'), L('Arjinin (g/L)', 'Arginine (g/L)'), L('Kaynak', 'Source')]
    for k, us in IV:
        urun += tablo(k, pick(SINIF[k]), cols, [(E(n) + f'<small>{E(ne if en else nt)}</small>', [num(aa), num(N), num(o), num(b), num(a), link(src)]) for n, aa, N, o, b, a, src, nt, ne in us])
    urun += (f'<p class="muted small" id="s-gln">{L("Damar yolu glutamin: Dipeptiven (200 mg/mL alanil-glutamin) ve Glutaviven (20 g/100 mL). Dipeptiven en çok 0,5 g/kg/gün verilir, en az 1,0 g/kg/gün protein ile birlikte, 3 haftayı geçmez; ağır böbrek (KrKl &lt;25 mL/dk) veya karaciğer yetmezliği, şok, hipoksi, çoklu organ yetmezliği ve ağır metabolik asidozda kontrendikedir.", "IV glutamine: Dipeptiven (200 mg/mL alanyl-glutamine) and Glutaviven (20 g/100 mL). Dipeptiven: at most 0.5 g/kg/day, with at least 1.0 g/kg/day protein, no longer than 3 weeks; contraindicated in severe renal (CrCl &lt;25 mL/min) or hepatic failure, shock, hypoxia, multi-organ failure and severe metabolic acidosis.")} {link("dipeptiven")}</p>')
    urun += tablo('torba', L('Üç odacıklı hazır torbalar (amino asit + glukoz + lipid)', 'Three-chamber bags (amino acids + glucose + lipid)'),
                  [L('Torba', 'Bag'), L('Amino asit (g/L)', 'Amino acids (g/L)'), L('Azot (g/L)', 'Nitrogen (g/L)'), L('Toplam kcal/L', 'Total kcal/L'), L('g AA / 1000 kcal', 'g AA / 1000 kcal'), L('Ozmolarite (mOsm/L)', 'Osmolarity (mOsm/L)'), L('Kaynak', 'Source')],
                  [(E(n), [num(aa), num(N), num(kc), str(round(aa / kc * 1000)), num(o), link(src)]) for n, aa, N, kc, o, src in TORBA])
    urun += tablo('modul', L('Enteral protein tozları (100 g’da)', 'Enteral protein powders (per 100 g)'),
                  [L('Ürün', 'Product'), L('Protein (g)', 'Protein (g)'), 'kcal', 'Na (mg)', 'K (mg)', 'P (mg)', L('Kaynak', 'Source')],
                  [(E(n) + f'<small>{E(ne if en else nt)}</small>', [num(p), num(kc), num(na), num(kk), num(pp), link(src)]) for n, p, kc, na, kk, pp, src, nt, ne in TOZ])
    urun += tablo('sase', L('Amino asit saşeleri (1 saşede)', 'Amino acid sachets (per sachet)'),
                  [L('Ürün', 'Product'), L('İçerik', 'Contents'), 'kcal', L('Dikkat', 'Caution'), L('Kaynak', 'Source')],
                  [('Abound<small>24 g</small>', [L('Arjinin 7,4 g, glutamin 7,4 g, CaHMB 1,55 g (HMB 1,3 g), kalsiyum 215 mg', 'Arginine 7.4 g, glutamine 7.4 g, CaHMB 1.55 g (HMB 1.3 g), calcium 215 mg'), '89', L('Galaktozemide uygun değil; arjinin ve glutamin kısıtlamaları geçerli', 'Not suitable in galactosaemia; arginine and glutamine restrictions apply'), link('abound')]),
                   ('Resource Glutamine<small>5 g</small>', [L('L-glutamin tozu', 'L-glutamine powder'), '20', L('Yanık ve travma dışında YBÜ’de ek enteral glutamin verilmez', 'No additional enteral glutamine in ICU outside burns and trauma'), link('rglut')])])
    urun += f'<p class="muted small" id="s-glnen">{L("Arjininli tüp mamalarının değerleri", "Values of arginine-containing tube formulas are in the")} <a id="s-arj" href="../ybu-mama-secimi/#s-immun">{L("mama seçimi tablosunda", "formula selection table")}</a>.</p>'

    data = dict(
        oncelik=ONCELIK, def_=dict(hedef=pick(VARSAYILAN['hedef']), birim=pick(VARSAYILAN['birim']), iv=VARSAYILAN['iv'], en=VARSAYILAN['en']),
        d={d['id']: dict(ad=pick(d['ad']), hedef=pick(d['hedef']), birim=pick(d['birim']), iv=d['iv'], en=d['en'], yasak=d['yasak']) for _, _, ds in DURUMLAR for d in ds},
        sinif={k: pick(v) for k, v in SINIF.items()}, marka=MARKA, yasak={k: pick(v[0]) for k, v in YASAK.items()},
        t=dict(dur=L('Beslenmeyi erteleyin', 'Delay feeding'), dur2=L('Önce hastayı stabilize edin.', 'Stabilise the patient first.'),
               ilk=L('Protein hedefi', 'Protein target'), neden=L('Belirleyen durum', 'Set by'), diger=L('Diğer seçilenlerin hedefi', 'Targets of the other selections'),
               en=L('Enteral yol (öncelikli)', 'Enteral route (first choice)'), iv=L('Damar yolu (enteral olmazsa)', 'Intravenous (if enteral is not possible)'),
               ivpn=L('Damar yolu', 'Intravenous'), yok=L('Vermeyin / kaçının', 'Do not give / avoid'), dikkat=L('Birlikte dikkat edilecekler', 'Points to watch together'),
               tablo=L('Ürün tablolarına git', 'Go to product tables'), sayi=L('seçili', 'selected'),
               eaa=L('Nefrasin ve Nephramine yalnız esansiyel amino asit ve histidin içerir; Nephrotect esansiyel olmayanları da içerir (ürün belgeleri).', 'Nefrasin and Nephramine contain only essential amino acids and histidine; Nephrotect also contains non-essential ones (product documents).'),
               gln_organ=L('Glutamin: böbrek veya karaciğer yetmezliği ya da çoklu organ yetmezliği eşlik ediyorsa vermeyin; çoklu organ yetmezliğinde mortalite artmıştır.', 'Glutamine: do not give with kidney or liver failure or multi-organ failure; mortality rose in multi-organ failure.'),
               abh_rrt=L('“RRT almıyor” ve “Diyaliz” birlikte seçildi; hastanın durumuna uyanı bırakın.', '“Not on KRT” and “Dialysis” are both selected; keep the one that applies.'),
               abh_yuksek=L('ABH (RRT yok) varken yanık, obezite veya travma için yazan yüksek protein hedeflerini uygulamayın.', 'With AKI without KRT, do not apply the higher protein targets listed for burns, obesity or trauma.'),
               kalp_abh=L('Kalp cerrahisi amino asit verisi, böbrek veya karaciğer yetmezliği olan hastaya genellenemez.', 'The cardiac surgery amino acid data cannot be generalised to patients with kidney or liver failure.'),
               ren_he=L('Böbrek ve karaciğer sorunu birlikte: tek bir hastalığa özgü solüsyon ikisini birden karşılamaz; elektrolit ve amonyağı izleyerek seçin.', 'Kidney and liver problems together: no single disease-specific solution covers both; choose while monitoring electrolytes and ammonia.')))
    js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')

    toc = ''.join(f'<a class="sss-chip" href="#{i}"><span>{t}</span></a>' for i, t in (
        ('secim', L('Seçim aracı', 'Selection tool')), ('ilkeler', L('Temel ilkeler', 'Principles')), ('durumlar', L('Durumlara göre öneri', 'By condition')),
        ('urunler', L('Ürün tabloları', 'Product tables')), ('kaynaklar', L('Kaynaklar', 'References'))))
    refs = ''.join(
        f'<li id="k{i + 1}"><span class="n">{i + 1}</span><span>{E(by[k][1])}<br><a class="verify" href="https://doi.org/{E(by[k][2])}" target="_blank" rel="noopener noreferrer">DOI: {E(by[k][2])}</a>'
        f' · <a class="verify" href="https://pubmed.ncbi.nlm.nih.gov/{by[k][3]}/" target="_blank" rel="noopener noreferrer">PMID: {by[k][3]}</a></span></li>' for i, k in enumerate(used))
    body = f"""    <nav class="sss-toc last-toc" aria-label="{L('Bu sayfada', 'On this page')}">{toc}</nav>
    <div id="ps" class="last ms ps">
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
            <p class="ms-ana">{E(pick(VARSAYILAN['hedef']))}</p>
            <p class="ms-not">{E(pick(VARSAYILAN['birim']))}{cite('{espen23}')}</p>
          </div>
        </div>
        <p class="muted small">{L('Birden fazla durum seçildiğinde çıkan özet, tek tek önerilerin birleştirilmesidir; ayrı bir kılavuz önerisi değildir.', 'With several conditions, the summary combines the individual recommendations; it is not itself a guideline recommendation.')}</p>
        </div>
        <a class="ms-bar" id="ms-bar" href="#ms-sonuc" hidden><span><small></small><b></b></span>{icon('chevron-down')}</a>
      </section>

      <section class="card prose" aria-labelledby="ilkeler">
        <h2 id="ilkeler">{L('Temel ilkeler', 'Principles')}</h2>
        {ilkeler}
        <p><a class="btn btn-ghost" href="../ybu-kalori-protein/">{L('Günlük kalori ve proteini hesapla', 'Calculate daily calories and protein')}{icon('arrow-right')}</a></p>
      </section>

      <section aria-labelledby="durumlar">
        <h2 id="durumlar">{L('Durumlara göre öneri', 'Recommendations by condition')}</h2>
        <p class="muted small">{L('Yukarıdan seçim yapınca yalnız seçilen durumlar gösterilir. Etiketler önerinin derecesini veya kaynağını gösterir (ESPEN: A en güçlü, sonra B ve 0; GPP iyi uygulama önerisi).', 'When you select conditions above, only those are shown. Labels give the grade or source of the recommendation (ESPEN: A is the strongest, then B and 0; GPP is a good practice point).')}</p>
        {kartlar}
      </section>

      <section class="card prose" aria-labelledby="urunler">
        <h2 id="urunler">{L('Ürün tabloları (piyasa adlarıyla)', 'Product tables (by brand name)')}</h2>
        <p>{L('Değerler ürün belgelerinden (KÜB, KT veya üretici föyü) alındı; bir kısmı yurt dışı belgesidir. <b>Kullanmadan önce eldeki kutunun etiketini esas alın.</b> Bir ürünün listede olması Türkiye’de şu an satışta veya geri ödemede olduğu anlamına gelmez. Liste piyasadaki tüm ürünleri kapsamayabilir. “—” belgede bulunamayan değerdir.', 'Values come from product documents (SmPC, leaflet or manufacturer sheet), some of them non-Turkish. <b>Rely on the label of the pack in hand.</b> Listing does not mean a product is currently sold or reimbursed in Türkiye, and the list may be incomplete. “—” means the value was not found.')}</p>
        {urun}
        <p class="muted small">{L('PF Hiperalamine %10’un bileşimi doğrulanamadığı için tabloda yok. Çocuk ve yenidoğan solüsyonları (Primene, TrophAmine) kapsam dışıdır.', 'PF Hiperalamine 10% is not tabulated because its composition could not be verified. Paediatric solutions (Primene, TrophAmine) are out of scope.')}</p>
      </section>

      <aside class="callout"><strong>{L('Klinik kararın yerine geçmez.', 'Does not replace clinical judgement.')}</strong> {L('Bu sayfa sağlık çalışanları içindir. Ürünü ve dozu hastayı izleyen hekim ve beslenme ekibi belirler. Sayfa hiçbir üretici tarafından desteklenmemiştir; ürün adları yalnızca karşılaştırma içindir.', 'This page is for healthcare professionals. The treating physician and nutrition team decide on product and dose. It is not sponsored by any manufacturer; product names are for comparison only.')}</aside>

      <section class="card prose" aria-labelledby="kaynaklar">
        <h2 id="kaynaklar">{L('Kaynaklar', 'References')}</h2>
        <ol class="ref-list">{refs}</ol>
        <p class="muted small">{L('Son güncelleme', 'Last updated')}: {pick(TARIH)}. {L('ASPEN/SCCM 2016 önerileri kılavuzun özet metninden, ESPEN önerileri tam metinden, çalışma sonuçları PubMed özetlerinden alındı.', 'ASPEN/SCCM 2016 recommendations were taken from the guideline summary, ESPEN recommendations from the full texts, and trial results from PubMed abstracts.')}</p>
      </section>
    </div>
    <script type="application/json" id="ms-veri">{js}</script>"""
    return head(f'{title} — Anestezim', lead, root, 'ybu-protein-amino-asit/') + nav(root, 'ybu-kalori-protein') + f"""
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
""" + footer(root).replace('</body>', '<script src="../assets/js/ybu-protein-secimi.js" defer></script></body>')
