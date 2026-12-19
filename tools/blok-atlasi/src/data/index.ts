import type { Block } from './types';
import { headNeckBlocks } from './blocks/headNeck';
import { upperExtremityBlocks } from './blocks/upperExtremity';
import { lowerExtremityBlocks } from './blocks/lowerExtremity';
import { trunkBlocks } from './blocks/trunk';

export { regions, regionById } from './regions';
export { references, referenceHref } from './references';
export { quiz } from './quiz';
export { catalog, catalogById, catalogInRegion, embedUrl, kindLabel, regionIndex } from './nysora';
export type { LinkKind, NysoraBlock, NysoraLink } from './nysora';
export type * from './types';

/**
 * Ek Türkçe literatür özetleri. Ana içerik NYSORA sayfalarıdır (bkz. nysora.ts);
 * bu notlar yalnızca bazı bloklar için, hakemli kaynaklara atıfla hazırlanmış
 * ikincil bir çalışma materyalidir. Kimlikleri katalogdaki bloklarla aynıdır.
 */
export const notes: Block[] = [...headNeckBlocks, ...upperExtremityBlocks, ...lowerExtremityBlocks, ...trunkBlocks];

export const noteById: Record<string, Block> = Object.fromEntries(notes.map((b) => [b.id, b]));

const CITE = /\[\[([a-z0-9-]+)\]\]/g;

/** Bir notun tüm metin alanlarını tek dizi olarak döndürür (atıf ve arama için). */
export function blockTexts(b: Block): string[] {
  return [
    b.summary,
    ...b.quick.map((q) => q.value),
    ...b.indications,
    ...b.contraindications,
    ...b.anatomy,
    ...b.coverage.sensory,
    ...b.coverage.motor,
    ...b.coverage.notCovered,
    b.coverage.note ?? '',
    b.position.patient,
    b.position.probe,
    b.position.view,
    ...b.steps.flatMap((s) => [s.title, s.text]),
    ...b.localAnesthetic,
    ...b.pearls,
    ...b.complications.flatMap((c) => [c.title, c.text]),
    ...b.evidence,
  ];
}

/**
 * Notta kullanılan kaynakları ilk görünme sırasıyla döndürür. Hızlı bilgi
 * satırlarındaki `src` alanları da dahildir; böylece numaralandırma sayfa
 * genelinde tutarlı olur.
 */
export function citationOrder(b: Block): string[] {
  const order: string[] = [];
  const add = (id: string) => {
    if (id !== 'nysora' && !order.includes(id)) order.push(id);
  };
  b.quick.forEach((q) => q.src && add(q.src));
  for (const t of blockTexts(b)) {
    for (const m of t.matchAll(CITE)) add(m[1]);
  }
  return order;
}

export function stripCitations(text: string): string {
  return text.replace(CITE, '').replace(/\s+([.,;:])/g, '$1').trim();
}

export { CITE };
