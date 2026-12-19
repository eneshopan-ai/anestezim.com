// Dış doğrulama sonuçları: ONC yüksek öncelikli etkileşimler (Phansalkar 2012, Tablo 2).
// Değerler test/benchmark.test.ts tarafından veriden yeniden hesaplanır ve bu tabloyla
// karşılaştırılır; Kaynaklar sayfasında gösterilen tablo budur.

/** [sınıf no, sınıf, test edilen çift, DDInter'de kayıtlı, majör] */
export const ONC_RESULTS: [string, string, number, number, number][] = [
  ['3', 'Amfetamin türevleri – MAO inhibitörleri', 60, 60, 60],
  ['4', 'Atazanavir – proton pompası inhibitörleri', 5, 5, 5],
  ['6', 'Febuksostat – azatiyoprin/merkaptopürin', 2, 2, 2],
  ['8', 'SSRI/SNRI – MAO inhibitörleri', 55, 55, 55],
  ['11', 'İrinotekan – CYP3A4 inhibitörleri', 23, 21, 13],
  ['16', 'Narkotik analjezikler – MAO inhibitörleri', 30, 30, 30],
  ['20', 'Trisiklik antidepresanlar – MAO inhibitörleri', 50, 50, 50],
  ['22', 'Ramelteon – CYP1A2 inhibitörleri', 4, 4, 1],
  ['23', 'Güçlü CYP3A4 indükleyicileri – proteaz inhibitörleri', 60, 60, 35],
  ['25', 'Simvastatin/lovastatin – CYP3A4 inhibitörleri', 40, 38, 38],
  ['27', 'CYP3A4 inhibitörleri – ergot alkaloidleri', 60, 52, 52],
  ['28', 'Tizanidin – CYP1A2 inhibitörleri', 7, 7, 7],
  ['30', 'Tranilsipromin – prokarbazin', 1, 1, 1],
  ['31', 'Triptanlar – MAO inhibitörleri', 12, 12, 12],
];
