// Veri katmanı: DDInter 2.0'dan derlenen ilaç listesi ve etkileşim çiftleri.
//
// pairs.bin gzip ile sıkıştırılmıştır; açıldığında düzeni (little-endian, sütun düzeninde):
//   "DDI2"            4 bayt sihirli sözcük
//   n                 u32  çift sayısı
//   interactionId[n]  u32  DDInter etkileşim kaydı (ddinter2.scbdd.com/server/interact/<id>/)
//   a[n]              u16  ilaç dizini (drugs[] içindeki sıra), a < b
//   b[n]              u16
//   level[n]          u8   3 Majör · 2 Orta · 1 Minör · 0 Sınıflandırılmamış
//   mech[n]           u8   mekanizma bitleri (bkz. MECHANISMS)

import { L } from './lang';

export type Level = 0 | 1 | 2 | 3;

export interface Drug {
  /** drugs[] içindeki sıra; çiftler bu sırayla kodlanır */
  idx: number;
  /** DDInter numarası: DDInter<id> */
  id: number;
  name: string;
  atc: string[];
  drugbank: string;
  type: string;
}

export interface Pair {
  a: number;
  b: number;
  level: Level;
  mech: number;
  interactionId: number;
}

export interface Meta {
  schema: number;
  source: { name: string; url: string; license: string; licenseUrl: string; retrieved: string };
  counts: { drugs: number; pairs: number; levels: Record<string, number> };
  atc: Record<string, string>;
  drugs: [number, string, string, string, string][];
}

export interface Db {
  meta: Meta;
  drugs: Drug[];
  byDdinterId: Map<number, number>;
  pairCount: number;
  pairAt(p: number): Pair;
  /** iki ilaç arasındaki çift (sıra önemsiz) ya da null */
  pair(i: number, j: number): Pair | null;
  /** bir ilacın tüm çiftlerinin dizinleri */
  pairsOf(i: number): Int32Array;
}

export const MECHANISMS = [
  'absorption',
  'distribution',
  'metabolism',
  'excretion',
  'synergy',
  'antagonism',
  'other',
] as const;
export type Mechanism = (typeof MECHANISMS)[number];

export function mechanismsOf(mask: number): Mechanism[] {
  return MECHANISMS.filter((_, bit) => mask & (1 << bit));
}

export function parsePairs(buf: ArrayBuffer) {
  const head = new Uint8Array(buf, 0, 4);
  if (String.fromCharCode(...head) !== 'DDI2') throw new Error('pairs.bin: tanınmayan biçim');
  const n = new DataView(buf).getUint32(4, true);
  let off = 8;
  const interactionId = new Uint32Array(buf, off, n);
  off += 4 * n;
  const a = new Uint16Array(buf, off, n);
  off += 2 * n;
  const b = new Uint16Array(buf, off, n);
  off += 2 * n;
  const level = new Uint8Array(buf, off, n);
  off += n;
  const mech = new Uint8Array(buf, off, n);
  off += n;
  if (off !== buf.byteLength) throw new Error('pairs.bin: beklenmeyen uzunluk');
  return { n, interactionId, a, b, level, mech };
}

export function buildDb(meta: Meta, buf: ArrayBuffer): Db {
  const drugs: Drug[] = meta.drugs.map(([id, name, atc, drugbank, type], idx) => ({
    idx,
    id,
    name,
    atc: atc ? atc.split(' ') : [],
    drugbank,
    type,
  }));
  const byDdinterId = new Map(drugs.map((d) => [d.id, d.idx]));
  const cols = parsePairs(buf);
  const { n, a, b } = cols;
  const D = drugs.length;

  // Çift arama tablosu ve her ilaç için komşu listesi (CSR düzeni).
  const key = new Map<number, number>();
  const degree = new Int32Array(D + 1);
  for (let p = 0; p < n; p++) {
    key.set(a[p] * 65536 + b[p], p);
    degree[a[p]]++;
    degree[b[p]]++;
  }
  const start = new Int32Array(D + 1);
  for (let i = 0; i < D; i++) start[i + 1] = start[i] + degree[i];
  const fill = start.slice(0, D);
  const adj = new Int32Array(2 * n);
  for (let p = 0; p < n; p++) {
    adj[fill[a[p]]++] = p;
    adj[fill[b[p]]++] = p;
  }

  const pairAt = (p: number): Pair => ({
    a: cols.a[p],
    b: cols.b[p],
    level: cols.level[p] as Level,
    mech: cols.mech[p],
    interactionId: cols.interactionId[p],
  });

  return {
    meta,
    drugs,
    byDdinterId,
    pairCount: n,
    pairAt,
    pair(i, j) {
      if (i === j) return null;
      const lo = Math.min(i, j);
      const hi = Math.max(i, j);
      const p = key.get(lo * 65536 + hi);
      return p === undefined ? null : pairAt(p);
    },
    pairsOf(i) {
      return adj.subarray(start[i], start[i + 1]);
    },
  };
}

/** pairs.bin gzip ile sıkıştırılmış olarak dağıtılır; sunucu zaten açmışsa olduğu gibi kullanılır. */
export async function gunzipIfNeeded(buf: ArrayBuffer): Promise<ArrayBuffer> {
  const head = new Uint8Array(buf, 0, 2);
  if (head[0] !== 0x1f || head[1] !== 0x8b) return buf;
  if (typeof DecompressionStream === 'undefined') {
    throw new Error(L('Tarayıcınız sıkıştırılmış veriyi açamıyor; lütfen tarayıcınızı güncelleyin', 'Your browser cannot open the compressed data; please update it'));
  }
  const stream = new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'));
  return new Response(stream).arrayBuffer();
}

export async function loadDb(metaUrl: string, pairsUrl: string): Promise<Db> {
  const [metaRes, pairsRes] = await Promise.all([fetch(metaUrl), fetch(pairsUrl)]);
  if (!metaRes.ok || !pairsRes.ok) throw new Error(L('Veri dosyaları yüklenemedi', 'The data files could not be loaded'));
  const [meta, buf] = await Promise.all([metaRes.json() as Promise<Meta>, pairsRes.arrayBuffer()]);
  return buildDb(meta, await gunzipIfNeeded(buf));
}

export const ddinterDrugUrl = (d: Drug) => `https://ddinter2.scbdd.com/server/drug-detail/DDInter${d.id}/`;
export const ddinterPairUrl = (p: Pair) => `https://ddinter2.scbdd.com/server/interact/${p.interactionId}/`;
export const drugbankUrl = (d: Drug) => (d.drugbank ? `https://go.drugbank.com/drugs/${d.drugbank}` : '');
