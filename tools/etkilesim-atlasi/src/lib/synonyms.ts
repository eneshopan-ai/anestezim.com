// Arama için eş adlar.
//
// DDInter ilaçları çoğunlukla ABD adlarıyla (USAN) ya da INN ile kaydeder.
// Aşağıdaki liste, aynı etkin maddenin uluslararası (INN), ABD (USAN) ve İngiliz
// (BAN) adları arasındaki yerleşik karşılıklardır; yeni bir veri değildir, yalnızca
// arama kutusuna ve FDA prospektüs eşleştirmesine yardım eder. Her hedef adın
// DDInter listesinde bulunduğu test/data.test.ts ile denetlenir.
//
// Türkçe yazımlar (varfarin, siprofloksasin, amoksisilin…) ayrıca eş ad
// gerektirmez: search.ts içindeki ses benzerliği anahtarı bunları İngilizce
// adla aynı anahtara indirger.

/** DDInter adı → diğer adlar */
export const SYNONYMS: Record<string, string[]> = {
  Acetaminophen: ['paracetamol'],
  'Acetylsalicylic acid': ['aspirin'],
  Acyclovir: ['aciclovir'],
  'Ascorbic acid': ['vitamin c'],
  Cholecalciferol: ['vitamin d3'],
  Cholestyramine: ['colestyramine'],
  Cyanocobalamin: ['vitamin b12'],
  Cyclosporine: ['ciclosporin'],
  'Dabigatran etexilate': ['dabigatran'],
  Epinephrine: ['adrenaline'],
  Ergometrine: ['ergonovine'],
  Metamfetamine: ['methamphetamine'],
  Methylergometrine: ['methylergonovine'],
  Ethinylestradiol: ['ethinyl estradiol'],
  'Folic acid': ['vitamin b9'],
  Furosemide: ['frusemide'],
  Glyburide: ['glibenclamide'],
  Isoprenaline: ['isoproterenol'],
  Lidocaine: ['lignocaine'],
  'Lithium carbonate': ['lithium'],
  Meperidine: ['pethidine'],
  Mesalazine: ['mesalamine'],
  Nitroglycerin: ['glyceryl trinitrate'],
  Pyridoxine: ['vitamin b6'],
  Norepinephrine: ['noradrenaline'],
  Rifampicin: ['rifampin'],
  Salbutamol: ['albuterol'],
  Levosalbutamol: ['levalbuterol'],
  Levamlodipine: ['s-amlodipine'],
  Scopolamine: ['hyoscine'],
  Valaciclovir: ['valacyclovir'],
  'Valproic acid': ['valproate', 'sodium valproate'],
};

/** Sabit kombinasyonlar: bir arama birden çok etkin maddeyi listeye ekler. */
export const COMBINATIONS: { names: string[]; parts: string[] }[] = [
  { names: ['co-trimoxazole', 'trimethoprim-sulfamethoxazole'], parts: ['Sulfamethoxazole', 'Trimethoprim'] },
  { names: ['amoxicillin-clavulanate', 'co-amoxiclav'], parts: ['Amoxicillin', 'Clavulanic acid'] },
  { names: ['piperacillin-tazobactam'], parts: ['Piperacillin', 'Tazobactam'] },
  { names: ['ampicillin-sulbactam'], parts: ['Ampicillin', 'Sulbactam'] },
  { names: ['sacubitril-valsartan'], parts: ['Sacubitril', 'Valsartan'] },
  { names: ['carbidopa-levodopa'], parts: ['Carbidopa', 'Levodopa'] },
  // Lopinavir yalnızca ritonavirle sabit kombinasyon olarak bulunur; ritonavir
  // çiftleri (ör. simvastatin, ergot alkaloidleri) ancak ikisi birlikte eklenince görünür.
  { names: ['lopinavir-ritonavir'], parts: ['Lopinavir', 'Ritonavir'] },
];
