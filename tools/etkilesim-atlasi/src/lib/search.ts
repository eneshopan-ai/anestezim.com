// İlaç arama: büyük/küçük harf, Türkçe karakter ve Türkçe-İngilizce yazım
// farklarına duyarsız eşleştirme.

import type { Brand, BrandDb } from './brands';
import type { Db, Drug } from './data';
import { COMBINATIONS, SYNONYMS } from './synonyms';

const TR: Record<string, string> = { ı: 'i', İ: 'i', ş: 's', ç: 'c', ğ: 'g', ö: 'o', ü: 'u', â: 'a', î: 'i', û: 'u' };

/** Küçük harf, aksansız, yalnızca harf-rakam-boşluk. Tire kaldırılır (co-trimoxazole → cotrimoxazole). */
export function fold(s: string): string {
  return s
    .replace(/[ıİşçğöüâîû]/g, (c) => TR[c] ?? c)
    .toLowerCase()
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[-‐–]/g, '')
    .replace(/[^a-z0-9 ]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

/**
 * Ses benzerliği anahtarı. İngilizce ilaç adı ile Türkçe okunuşa göre yazılmış
 * biçimi aynı anahtara indirger:
 *   warfarin → varfarin · ciprofloxacin → siprofloksasin · amiodarone → amiodaron
 *   clarithromycin → klaritromisin · phenytoin → fenitoin · quinidine → kinidin
 */
export function phonetic(s: string): string {
  return fold(s)
    .split(' ')
    .map((w) => {
      let x = w
        .replace(/ph/g, 'f')
        .replace(/th/g, 't')
        .replace(/ch/g, 'k')
        .replace(/sh/g, 's')
        .replace(/ck/g, 'k')
        .replace(/qu/g, 'k')
        .replace(/x/g, 'ks')
        .replace(/w/g, 'v')
        .replace(/y/g, 'i')
        .replace(/eu/g, 'o') // pseudoephedrine ≡ psödoefedrin
        .replace(/j/g, 'g') // lamotrigine ≡ lamotrijin, glargine ≡ glarjin
        .replace(/ae|oe/g, 'e')
        .replace(/c(?=[ei])/g, 's')
        .replace(/c/g, 'k')
        .replace(/z/g, 's')
        .replace(/(.)\1+/g, '$1');
      if (x.length > 4 && x.endsWith('e')) x = x.slice(0, -1);
      // Sözcük sonu ötümsüzleşmesi: acid → asit; furosemide/furosemid → aynı anahtar
      if (x.length > 3 && x.endsWith('d')) x = x.slice(0, -1) + 't';
      return x;
    })
    .join(' ');
}

export interface Hit {
  drugs: Drug[];
  /** eşleşmenin nedeni: eş ad ya da kombinasyon adı */
  via?: string;
  /** piyasa adıyla eşleşmeyse ürün bilgisi */
  brand?: Brand;
  score: number;
}

interface Entry {
  drugs: Drug[];
  label: string;
  via?: string;
  brand?: Brand;
  folded: string;
  key: string;
  flat: string;
  words: string[];
}

export interface SearchIndex {
  entries: Entry[];
}

function entry(drugs: Drug[], label: string, via?: string, brand?: Brand): Entry {
  const key = phonetic(label);
  return { drugs, label, via, brand, folded: fold(label), key, flat: key.replace(/ /g, ''), words: key.split(' ') };
}

export function buildIndex(db: Db, brands?: BrandDb | null): SearchIndex {
  const byName = new Map(db.drugs.map((d) => [d.name, d]));
  const entries: Entry[] = db.drugs.map((d) => entry([d], d.name));
  for (const [name, alts] of Object.entries(SYNONYMS)) {
    const d = byName.get(name);
    if (!d) continue;
    for (const alt of alts) entries.push(entry([d], alt, alt));
  }
  for (const c of COMBINATIONS) {
    const parts = c.parts.map((p) => byName.get(p)).filter((d): d is Drug => !!d);
    if (parts.length !== c.parts.length) continue;
    for (const n of c.names) entries.push(entry(parts, n, n));
  }
  for (const b of brands?.brands ?? []) entries.push(entry(b.drugs, b.name, undefined, b));
  return { entries };
}

/** Kısa dizeler için sınırlı Damerau–Levenshtein uzaklığı. */
export function distance(a: string, b: string, max: number): number {
  if (Math.abs(a.length - b.length) > max) return max + 1;
  const prev2 = new Array(b.length + 1).fill(0);
  let prev = Array.from({ length: b.length + 1 }, (_, j) => j);
  for (let i = 1; i <= a.length; i++) {
    const cur = [i];
    let rowMin = i;
    for (let j = 1; j <= b.length; j++) {
      const cost = a[i - 1] === b[j - 1] ? 0 : 1;
      let v = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost);
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, prev2[j - 2] + 1);
      cur.push(v);
      rowMin = Math.min(rowMin, v);
    }
    for (let j = 0; j <= b.length; j++) prev2[j] = prev[j];
    prev = cur;
    if (rowMin > max) return max + 1;
  }
  return prev[b.length];
}

function scoreEntry(e: Entry, qFold: string, qKey: string, qFlat: string): number {
  if (!qFlat) return 0;
  if (e.folded === qFold || e.key === qKey) return 100;
  if (e.flat.startsWith(qFlat) || e.folded.startsWith(qFold)) return 80 + 15 * (qFlat.length / e.flat.length);
  if (e.words.some((w) => w.startsWith(qFlat))) return 60 + 10 * (qFlat.length / e.flat.length);
  if (qFlat.length >= 3 && (e.flat.includes(qFlat) || e.folded.includes(qFold))) return 40;
  if (qFlat.length >= 4) {
    const max = qFlat.length >= 7 ? 2 : 1;
    const head = e.flat.slice(0, qFlat.length);
    const d = Math.min(distance(qFlat, head, max), distance(qFlat, e.flat, max));
    if (d <= max) return 30 - d * 8;
  }
  return 0;
}

export function search(index: SearchIndex, query: string, limit = 8): Hit[] {
  const qFold = fold(query);
  const qKey = phonetic(query);
  const qFlat = qKey.replace(/ /g, '');
  const best = new Map<string, Hit>();
  for (const e of index.entries) {
    const s = scoreEntry(e, qFold, qKey, qFlat);
    if (s <= 0) continue;
    // Etkin madde adı, eş ad ve piyasa adı sırasıyla tercih edilir.
    const score = s - (e.via ? 1 : 0) - (e.brand ? 2 : 0) - e.label.length / 1000;
    const k = e.brand ? `b:${e.brand.flags & 1 ? 'TR' : 'US'}:${e.brand.name}` : e.drugs.map((d) => d.idx).join('+');
    const prev = best.get(k);
    if (!prev || prev.score < score) best.set(k, { drugs: e.drugs, via: e.via, brand: e.brand, score });
  }
  return [...best.values()].sort((x, y) => y.score - x.score).slice(0, limit);
}

const DOSE_WORDS = new Set(
  'mg mcg µg g ml iu ü ünite tb tab tablet kap kapsül amp ampul flakon şurup surup film draje iv im po sc sl gün günde saat dk x'.split(
    ' ',
  ),
);

/** Yapıştırılan listeyi (satır, virgül, noktalı virgül ya da + ile ayrılmış) ilaçlara çevirir. */
export function parseList(index: SearchIndex, text: string): { found: Hit[]; unmatched: string[] } {
  const found: Hit[] = [];
  const unmatched: string[] = [];
  for (const raw of text.split(/[\n,;+]+/)) {
    // Doz, sıklık ve form bilgisi atılır: "Metoprolol 50 mg tb 2x1" → "Metoprolol"
    const term = raw
      .split(/\s+/)
      .filter((w) => w && !/^[\d%]/.test(w) && !DOSE_WORDS.has(w.toLocaleLowerCase('tr').replace(/[.)]$/, '')))
      .join(' ');
    if (!term) continue;
    const [hit] = search(index, term, 1);
    if (hit && hit.score >= 57) found.push(hit);
    else unmatched.push(raw.trim());
  }
  return { found, unmatched };
}
