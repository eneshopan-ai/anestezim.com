// Piyasa adları: TİTCK Ruhsatlı Beşeri Tıbbi Ürünler Listesi (Türkiye) ve RxNorm (ABD).
// Veri scripts/build_brands.py ile üretilir; biçim:
//   brands: [ad, [DDInter no…], [eşlenemeyen bileşen…], örnek ürün, ürün sayısı, bayraklar]
//   bayraklar: 1 = Türkiye (TİTCK), 2 = ABD (RxNorm), 4 = Türkiye'de ruhsatı askıda

import { L } from './lang';
import type { Db, Drug } from './data';

export const FLAG_TR = 1;
export const FLAG_US = 2;
export const FLAG_SUSPENDED = 4;

export interface BrandSource {
  name: string;
  url: string;
  file?: string;
  date?: string;
  retrieved: string;
}

export interface BrandMeta {
  sources: { tr: BrandSource; us?: BrandSource };
  counts: Record<string, number>;
  brands: [string, number[], string[], string, number, number][];
}

export interface Brand {
  name: string;
  drugs: Drug[];
  /** DDInter 2.0'da karşılığı bulunamayan bileşenler (TİTCK/RxNorm'daki yazımıyla) */
  missing: string[];
  example: string;
  products: number;
  flags: number;
}

export interface BrandDb {
  meta: BrandMeta;
  brands: Brand[];
  /** DDInter sırası → o maddeyi içeren piyasa adları */
  byDrug: Map<number, Brand[]>;
}

export function buildBrandDb(db: Db, meta: BrandMeta): BrandDb {
  const byDrug = new Map<number, Brand[]>();
  const brands: Brand[] = [];
  for (const [name, ids, missing, example, products, flags] of meta.brands) {
    const drugs = ids.map((id) => db.byDdinterId.get(id)).filter((i): i is number => i !== undefined).map((i) => db.drugs[i]);
    if (drugs.length !== ids.length) continue; // veri sürümleri uyuşmuyorsa eksik kayıt gösterilmez
    const b: Brand = { name, drugs, missing, example, products, flags };
    brands.push(b);
    for (const d of drugs) {
      const list = byDrug.get(d.idx);
      if (list) list.push(b);
      else byDrug.set(d.idx, [b]);
    }
  }
  return { meta, brands, byDrug };
}

export async function loadBrands(db: Db, url: string): Promise<BrandDb> {
  const res = await fetch(url);
  if (!res.ok) throw new Error(L('Piyasa adları yüklenemedi', 'Brand names could not be loaded'));
  return buildBrandDb(db, (await res.json()) as BrandMeta);
}

/** Ürünün bulunduğu kaynak(lar): TR = TİTCK, ABD = RxNorm. */
export const brandCountries = (flags: number) => [flags & FLAG_TR ? 'TR' : '', flags & FLAG_US ? 'ABD' : ''].filter(Boolean);

/** Listeye eklenen bir kalem: tek etkin madde ya da bir piyasa adı. */
export type Item =
  | { kind: 'drug'; id: number }
  | { kind: 'brand'; name: string; ids: number[]; missing: string[]; flags: number };

export const itemKey = (it: Item) => (it.kind === 'drug' ? `d:${it.id}` : `b:${it.flags & FLAG_TR ? 'TR' : 'US'}:${it.name}`);

export function brandItem(b: Brand): Item {
  return { kind: 'brand', name: b.name, ids: b.drugs.map((d) => d.id), missing: b.missing, flags: b.flags };
}

export interface ItemView {
  /** listedeki denetlenen etkin maddeler (DDInter sırası), ekleme sırasıyla, tekrarsız */
  list: number[];
  /** etkin madde → onu getiren piyasa adları */
  brandsOf: Map<number, string[]>;
  /** birden fazla kalemde bulunan etkin maddeler (terapötik çakışma) */
  duplicates: { idx: number; sources: string[] }[];
  /** DDInter'de bulunmayan bileşenler */
  unchecked: { ingredient: string; brand: string }[];
  /** aynı piyasa adının bileşenleri arasındaki çiftler */
  sameProduct: Set<string>;
}

export const pairKey = (i: number, j: number) => `${Math.min(i, j)}-${Math.max(i, j)}`;

export function viewItems(db: Db, items: Item[]): ItemView {
  const list: number[] = [];
  const brandsOf = new Map<number, string[]>();
  const sourceCount = new Map<number, string[]>();
  const unchecked: ItemView['unchecked'] = [];
  const sameProduct = new Set<string>();
  for (const it of items) {
    const ids = it.kind === 'drug' ? [it.id] : it.ids;
    const idxs = ids.map((id) => db.byDdinterId.get(id)).filter((i): i is number => i !== undefined);
    const label = it.kind === 'drug' ? db.drugs[idxs[0]]?.name ?? '' : it.name;
    for (const i of idxs) {
      if (!list.includes(i)) list.push(i);
      const src = sourceCount.get(i) ?? [];
      src.push(label);
      sourceCount.set(i, src);
      if (it.kind === 'brand') brandsOf.set(i, [...(brandsOf.get(i) ?? []), it.name]);
    }
    if (it.kind === 'brand') {
      for (const m of it.missing) unchecked.push({ ingredient: m, brand: it.name });
      for (let a = 0; a < idxs.length; a++) for (let b = a + 1; b < idxs.length; b++) sameProduct.add(pairKey(idxs[a], idxs[b]));
    }
  }
  const duplicates = [...sourceCount].filter(([, s]) => s.length > 1).map(([idx, sources]) => ({ idx, sources }));
  return { list, brandsOf, duplicates, unchecked, sameProduct };
}
