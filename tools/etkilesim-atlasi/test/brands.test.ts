// Piyasa adları: TİTCK eşlemesinin bütünlüğü, arama, kalem modeli ve uyarılar.
// Örneklerdeki etkin maddeler TİTCK Ruhsatlı Beşeri Tıbbi Ürünler Listesi'nin
// kendi ETKİN MADDE sütunundan gelir; testler eşleştirme kurallarını korur.
import { describe, expect, it } from 'vitest';
import { brandItem, FLAG_SUSPENDED, FLAG_TR, FLAG_US, viewItems, type Brand, type Item } from '../src/lib/brands';
import { checkList, splitSameProduct } from '../src/lib/check';
import { buildIndex, parseList, phonetic, search } from '../src/lib/search';
import { brandMeta, brands, db } from './load';

const tr = (name: string): Brand => {
  const b = brands.brands.find((x) => x.name === name && x.flags & FLAG_TR);
  if (!b) throw new Error(`TİTCK piyasa adı yok: ${name}`);
  return b;
};
const names = (b: Brand) => b.drugs.map((d) => d.name);
const index = buildIndex(db, brands);

describe('piyasa adı verisi', () => {
  it('her kayıt DDInter’deki ilaçlara bağlanır', () => {
    expect(brands.brands.length).toBe(brandMeta.brands.length);
    for (const [, ids] of brandMeta.brands) for (const id of ids) expect(db.byDdinterId.has(id)).toBe(true);
  });

  it('kaynak bilgisi var', () => {
    expect(brandMeta.sources.tr.url).toBe('https://www.titck.gov.tr/dinamikmodul/85');
    expect(brandMeta.sources.tr.date).toMatch(/^\d{4}-\d{2}-\d{2}$/);
  });

  it('TİTCK ürünlerinin en az %70’inin tüm bileşenleri eşlenir', () => {
    const c = brandMeta.counts;
    expect(c['tamamı eşlenen'] / c['ürün']).toBeGreaterThan(0.7);
  });

  it.each([
    ['AUGMENTIN', ['Amoxicillin', 'Clavulanic acid']],
    ['EXFORGE', ['Valsartan', 'Amlodipine']],
    ['CO-DIOVAN', ['Valsartan', 'Hydrochlorothiazide']],
    ['ESMERON', ['Rocuronium']],
    ['CORDARONE', ['Amiodarone']],
    ['LUSTRAL', ['Sertraline']],
    ['KETALAR', ['Ketamine']],
  ])('%s → %j', (name, expected) => {
    expect(names(tr(name))).toEqual(expected);
  });

  it('kombinasyondaki DDInter dışı bileşen “denetlenemez” olarak saklanır', () => {
    const b = tr('MAJEZIK DUO');
    expect(names(b)).toEqual(['Flurbiprofen']);
    expect(b.missing.join(' ')).toMatch(/tiyokol/i);
    const nov = brands.brands.filter((x) => x.name === 'NOVALGIN');
    expect(nov.length).toBeGreaterThan(0);
    for (const x of nov) {
      expect(x.drugs).toEqual([]);
      expect(x.missing.join(' ')).toMatch(/metamizol/i);
    }
  });

  it('göz formu DDInter’in göz kaydına bağlanır', () => {
    const forms = brands.brands.filter((x) => x.name === 'DEKORT').map(names);
    expect(forms).toContainEqual(['Dexamethasone']);
    expect(forms).toContainEqual(['Dexamethasone (ophthalmic)']);
  });

  it('ruhsatı askıda ürün işaretlenir ama aranabilir', () => {
    const b = tr('BRIDION');
    expect(b.flags & FLAG_SUSPENDED).toBeTruthy();
    expect(names(b)).toEqual(['Sugammadex']);
  });

  it('ilaç sayfası için etkin madde → piyasa adları', () => {
    const amox = db.drugs.find((d) => d.name === 'Amoxicillin')!;
    const list = brands.byDrug.get(amox.idx)!.map((b) => b.name);
    expect(list).toContain('AUGMENTIN');
    expect(list.length).toBeGreaterThan(10);
  });
});

describe('ABD piyasa adları (RxNorm)', () => {
  it.each([
    ['Coumadin', ['Warfarin']],
    ['Zocor', ['Simvastatin']],
    ['Precedex', ['Dexmedetomidine']],
  ])('%s → %j', (name, expected) => {
    const b = brands.brands.find((x) => x.name === name && x.flags & FLAG_US);
    expect(b && names(b)).toEqual(expected);
    expect(search(index, name.toLowerCase(), 1)[0].brand?.name).toBe(name);
  });

  it('kaynak bilgisi var', () => {
    expect(brandMeta.sources.us?.name).toMatch(/RxNorm/);
    expect(brandMeta.counts['ABD piyasa adı']).toBeGreaterThan(2000);
  });
});

describe('piyasa adıyla arama', () => {
  it.each([
    ['augmentin', 'AUGMENTIN'],
    ['Esmeron', 'ESMERON'],
    ['majezik duo', 'MAJEZIK DUO'],
  ])('“%s” → %s', (q, name) => {
    const [hit] = search(index, q, 1);
    expect(hit.brand?.name).toBe(name);
  });

  it('etkin madde adı piyasa adlarının önüne geçer', () => {
    expect(search(index, 'amoxicillin', 1)[0].brand).toBeUndefined();
  });

  it('Türkçe ses kuralları: j → g, ö → eu', () => {
    expect(phonetic('lamotrijin')).toBe(phonetic('lamotrigine'));
    expect(search(index, 'psödoefedrin', 1)[0].drugs.map((d) => d.name)).toEqual(['Pseudoephedrine']);
  });

  it('reçete yapıştırma piyasa adlarını tanır', () => {
    const r = parseList(index, 'Esmeron 50 mg\nCordarone 200 mg tb 1x1');
    expect(r.found.map((h) => h.brand?.name)).toEqual(['ESMERON', 'CORDARONE']);
    expect(r.unmatched).toEqual([]);
  });
});

describe('kalem modeli', () => {
  const augmentin = brandItem(tr('AUGMENTIN'));
  const amoxId = db.drugs.find((d) => d.name === 'Amoxicillin')!.id;
  const warfarin = db.drugs.find((d) => d.name === 'Warfarin')!;

  it('piyasa adı tüm bileşenleri listeye ekler ve etiketler', () => {
    const v = viewItems(db, [augmentin, { kind: 'drug', id: warfarin.id }]);
    expect(v.list.map((i) => db.drugs[i].name)).toEqual(['Amoxicillin', 'Clavulanic acid', 'Warfarin']);
    expect(v.brandsOf.get(v.list[0])).toEqual(['AUGMENTIN']);
    expect(v.brandsOf.has(warfarin.idx)).toBe(false);
  });

  it('aynı etkin madde iki kalemde → terapötik çakışma', () => {
    const items: Item[] = [augmentin, { kind: 'drug', id: amoxId }];
    const v = viewItems(db, items);
    expect(v.duplicates.map((d) => [db.drugs[d.idx].name, d.sources])).toEqual([['Amoxicillin', ['AUGMENTIN', 'Amoxicillin']]]);
  });

  it('denetlenemeyen bileşenler ürünüyle birlikte raporlanır', () => {
    const v = viewItems(db, [brandItem(tr('MAJEZIK DUO'))]);
    expect(v.unchecked).toHaveLength(1);
    expect(v.unchecked[0].brand).toBe('MAJEZIK DUO');
  });

  it('aynı ürünün bileşenleri arasındaki çift ana sonuçtan ayrılır', () => {
    const v = viewItems(db, [augmentin, { kind: 'drug', id: warfarin.id }]);
    const all = checkList(db, v.list);
    const split = splitSameProduct(all, v.sameProduct);
    const amox = db.byDdinterId.get(amoxId)!;
    const clav = db.drugs.find((d) => d.name === 'Clavulanic acid')!.idx;
    const inMain = (r: { found: { i: number; j: number }[]; none: [number, number][] }) =>
      r.found.some((c) => new Set([c.i, c.j]).has(amox) && new Set([c.i, c.j]).has(clav)) ||
      r.none.some(([i, j]) => new Set([i, j]).has(amox) && new Set([i, j]).has(clav));
    expect(inMain(split)).toBe(false);
    expect(split.totalPairs).toBe(2);
  });
});
