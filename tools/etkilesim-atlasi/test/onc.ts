// Referans standart: ONC yüksek öncelikli ilaç-ilaç etkileşimleri.
// Phansalkar S, Desai AA, Bell D, Yoshida E, Doole J, Czochanski M, et al.
// High-priority drug-drug interactions for use in electronic health records.
// J Am Med Inform Assoc. 2012;19(5):735-743. doi:10.1136/amiajnl-2011-000612. PMID: 22539083.
//
// Uzman paneli 31 aday etkileşimden 15'ini birlikte kullanımı kontrendike düzeyde
// kritik olarak kabul etmiştir. Aşağıdaki listeler makalenin Tablo 2'sindeki
// "Final DDI pair and suggested membership" sütunundan, makaledeki yazımla alınmıştır.
// İstisnalar:
//   #20 Trisiklik antidepresanlar makalede ilaç ilaç sayılmaz; üyeler DDInter'in
//       gösterdiği WHO ATC N06AA grubundan (sistemik formlar) alınır.
//   #21 QT uzatan ilaçlar sınıfı makalede dış bir listeye (torsades.org, 2011)
//       atıf yapar ve ilaç ilaç verilmez; teste alınmamıştır.

export interface OncDdi {
  id: string;
  label: string;
  object: string[];
  precipitant: string[];
}

/** Makaledeki yazım → DDInter adı (yazım hatası ya da INN/USAN farkı). */
export const ONC_ALIAS: Record<string, string> = {
  Esmoprazole: 'Esomeprazole',
  Voreconazole: 'Voriconazole',
  Moclobamide: 'Moclobemide',
  Rifampin: 'Rifampicin',
  Lisdexamefetamine: 'Lisdexamfetamine',
  Methamphetamine: 'Metamfetamine',
  Ergonovine: 'Ergometrine',
  Methylergonovine: 'Methylergometrine',
  "St John's wort": "St. John's Wort",
};

const MAOI = ['Tranylcypromine', 'Phenelzine', 'Isocarboxazid', 'Procarbazine', 'Selegiline'];
const PI = ['Ritonavir', 'Nelfinavir', 'Atazanavir', 'Indinavir', 'Saquinavir', 'Amprenavir', 'Darunavir', 'Lopinavir', 'Tipranavir'];
const MACROLIDE = ['Clarithromycin', 'Erythromycin', 'Telithromycin'];

export const ONC: OncDdi[] = [
  {
    id: '3',
    label: 'Amfetamin türevleri – MAO inhibitörleri',
    object: ['Dexmethylphenidate', 'Dextroamphetamine', 'Methylphenidate', 'Lisdexamefetamine', 'Methamphetamine', 'Phendimetrazine', 'Pseudoephedrine', 'Amphetamine', 'Benzphetamine', 'Diethylpropion', 'Phentermine', 'Atomoxetine'],
    precipitant: MAOI,
  },
  { id: '4', label: 'Atazanavir – proton pompası inhibitörleri', object: ['Atazanavir'], precipitant: ['Omeprazole', 'Lansoprazole', 'Pantoprazole', 'Rabeprazole', 'Esmoprazole'] },
  { id: '6', label: 'Febuksostat – azatiyoprin/merkaptopürin', object: ['Febuxostat'], precipitant: ['Azathioprine', 'Mercaptopurine'] },
  {
    id: '8',
    label: 'SSRI/SNRI – MAO inhibitörleri',
    object: ['Fluoxetine', 'Paroxetine', 'Citalopram', 'Escitalopram', 'Sertraline', 'Fluvoxamine', 'Duloxetine', 'Nefazodone', 'Desvenlafaxine', 'Milnacipran', 'Venlafaxine'],
    precipitant: MAOI,
  },
  {
    id: '11',
    label: 'İrinotekan – CYP3A4 inhibitörleri',
    object: ['Irinotecan'],
    precipitant: [...PI, 'Fosamprenavir', ...MACROLIDE, 'Amiodarone', 'Verapamil', 'Diltiazem', 'Ketoconazole', 'Itraconazole', 'Fluconazole', 'Voriconazole', 'Nefazodone', 'Aprepitant', 'Cimetidine'],
  },
  { id: '16', label: 'Narkotik analjezikler – MAO inhibitörleri', object: ['Meperidine', 'Methadone', 'Tapentadol', 'Fentanyl', 'Tramadol', 'Dextromethorphan'], precipitant: MAOI },
  { id: '20', label: 'Trisiklik antidepresanlar (ATC N06AA) – MAO inhibitörleri', object: ['@ATC:N06AA'], precipitant: MAOI },
  { id: '22', label: 'Ramelteon – CYP1A2 inhibitörleri', object: ['Ramelteon'], precipitant: ['Fluvoxamine', 'Amiodarone', 'Ticlopidine', 'Ciprofloxacin'] },
  {
    id: '23',
    label: 'Güçlü CYP3A4 indükleyicileri – proteaz inhibitörleri',
    object: ['Bosentan', 'Rifapentine', 'Carbamazepine', 'Rifabutin', 'Rifampin', "St John's wort"],
    precipitant: ['Ritonavir', 'Amprenavir', 'Atazanavir', 'Darunavir', 'Fosamprenavir', 'Indinavir', 'Lopinavir', 'Nelfinavir', 'Saquinavir', 'Tipranavir'],
  },
  {
    id: '25',
    label: 'Simvastatin/lovastatin – CYP3A4 inhibitörleri',
    object: ['Simvastatin', 'Lovastatin'],
    precipitant: [...PI, ...MACROLIDE, 'Amiodarone', 'Verapamil', 'Diltiazem', 'Ketoconazole', 'Itraconazole', 'Fluconazole', 'Voreconazole', 'Nefazodone'],
  },
  {
    id: '27',
    label: 'CYP3A4 inhibitörleri – ergot alkaloidleri',
    object: [...PI, ...MACROLIDE, 'Ketoconazole', 'Itraconazole', 'Voreconazole'],
    precipitant: ['Ergotamine', 'Methylergonovine', 'Dihydroergotamine', 'Ergonovine'],
  },
  { id: '28', label: 'Tizanidin – CYP1A2 inhibitörleri', object: ['Tizanidine'], precipitant: ['Ciprofloxacin', 'Fluvoxamine', 'Mexiletine', 'Propafenone', 'Zileuton', 'Amiodarone', 'Ticlopidine'] },
  { id: '30', label: 'Tranilsipromin – prokarbazin', object: ['Tranylcypromine'], precipitant: ['Procarbazine'] },
  {
    id: '31',
    label: 'Triptanlar – MAO inhibitörleri',
    object: ['Sumatriptan', 'Zolmitriptan', 'Rizatriptan'],
    precipitant: ['Tranylcypromine', 'Phenelzine', 'Isocarboxazid', 'Moclobamide', 'Methylene blue'],
  },
];
