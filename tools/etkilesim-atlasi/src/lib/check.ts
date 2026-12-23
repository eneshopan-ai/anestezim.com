// Bir ilaç listesindeki tüm çiftlerin denetimi.

import { L, shortDate } from './lang';
import type { Db, Level, Pair } from './data';
import { mechanismsOf } from './data';
import { LEVELS, LEVEL_ORDER, MECH } from './severity';

export interface Checked {
  i: number;
  j: number;
  pair: Pair;
}

export interface CheckResult {
  found: Checked[];
  /** DDInter'de kaydı olmayan çiftler */
  none: [number, number][];
  counts: Record<Level, number>;
  highest: Level | null;
  totalPairs: number;
}

export function checkList(db: Db, list: number[]): CheckResult {
  const found: Checked[] = [];
  const none: [number, number][] = [];
  const counts: Record<Level, number> = { 0: 0, 1: 0, 2: 0, 3: 0 };
  for (let x = 0; x < list.length; x++) {
    for (let y = x + 1; y < list.length; y++) {
      const i = list[x];
      const j = list[y];
      const pair = db.pair(i, j);
      if (pair) {
        found.push({ i, j, pair });
        counts[pair.level]++;
      } else none.push([i, j]);
    }
  }
  const rank = (l: Level) => LEVEL_ORDER.indexOf(l);
  found.sort(
    (p, q) =>
      rank(p.pair.level) - rank(q.pair.level) ||
      db.drugs[p.i].name.localeCompare(db.drugs[q.i].name) ||
      db.drugs[p.j].name.localeCompare(db.drugs[q.j].name),
  );
  const highest = LEVEL_ORDER.find((l) => counts[l] > 0) ?? null;
  return { found, none, counts, highest, totalPairs: (list.length * (list.length - 1)) / 2 };
}

/**
 * Aynı piyasa adının bileşenleri arasındaki çiftleri (ör. AUGMENTIN içindeki amoksisilin ×
 * klavulanik asit) ana sonuçtan ayırır: bunlar bilerek birlikte formüle edilmiştir.
 */
export function splitSameProduct(r: CheckResult, sameProduct: Set<string>): CheckResult & { intra: Checked[] } {
  const k = (i: number, j: number) => `${Math.min(i, j)}-${Math.max(i, j)}`;
  const found = r.found.filter((c) => !sameProduct.has(k(c.i, c.j)));
  const intra = r.found.filter((c) => sameProduct.has(k(c.i, c.j)));
  const none = r.none.filter(([i, j]) => !sameProduct.has(k(i, j)));
  const counts: Record<Level, number> = { 0: 0, 1: 0, 2: 0, 3: 0 };
  for (const c of found) counts[c.pair.level]++;
  const highest = LEVEL_ORDER.find((l) => counts[l] > 0) ?? null;
  return { found, none, counts, highest, totalPairs: found.length + none.length, intra };
}

export interface SummaryExtras {
  brandsOf?: Map<number, string[]>;
  duplicates?: { idx: number; sources: string[] }[];
  unchecked?: { ingredient: string; brand: string }[];
}

/** Bir ilacın tüm etkileşimlerinin düzeylere göre sayısı. */
export function profile(db: Db, i: number): Record<Level, number> {
  const counts: Record<Level, number> = { 0: 0, 1: 0, 2: 0, 3: 0 };
  for (const p of db.pairsOf(i)) counts[db.pairAt(p).level]++;
  return counts;
}

export function formatDate(d: Date): string {
  return shortDate(d);
}

/** Panoya kopyalanacak düz metin özet. */
export function summaryText(db: Db, list: number[], r: CheckResult, now = new Date(), extras: SummaryExtras = {}): string {
  const name = (i: number) => {
    const b = extras.brandsOf?.get(i);
    return b?.length ? `${db.drugs[i].name} [${b.join(', ')}]` : db.drugs[i].name;
  };
  const lines = [
    `${L('İlaç etkileşim denetimi', 'Drug interaction check')} — ${formatDate(now)}`,
    `${L('İlaçlar', 'Drugs')} (${list.length}): ${list.map(name).join(', ')}`,
    `${L('Denetlenen çift', 'Pairs checked')}: ${r.totalPairs} · ${L('Kayıtlı etkileşim', 'Recorded interactions')}: ${r.found.length}`,
    '',
  ];
  if (extras.duplicates?.length) {
    lines.push(L('Aynı etkin madde birden fazla üründe:', 'Same active ingredient in more than one product:'));
    for (const d of extras.duplicates) lines.push(`  • ${db.drugs[d.idx].name}: ${d.sources.join(', ')}`);
    lines.push('');
  }
  if (extras.unchecked?.length) {
    lines.push(L('Denetlenemeyen bileşenler (DDInter 2.0’da yok):', 'Ingredients that cannot be checked (not in DDInter 2.0):'));
    for (const u of extras.unchecked) lines.push(`  • ${u.ingredient} (${u.brand})`);
    lines.push('');
  }
  for (const l of LEVEL_ORDER) {
    const group = r.found.filter((c) => c.pair.level === l);
    if (!group.length) continue;
    lines.push(`${LEVELS[l].label} (${group.length})`);
    for (const c of group) {
      const mech = mechanismsOf(c.pair.mech).map((m) => MECH[m].label);
      lines.push(
        `  • ${name(c.i)} + ${name(c.j)}${mech.length ? ` — ${mech.join(', ')}` : ''}  ` +
          `https://ddinter2.scbdd.com/server/interact/${c.pair.interactionId}/`,
      );
    }
    lines.push('');
  }
  if (r.none.length) {
    lines.push(`${L("DDInter'de kaydı bulunmayan çiftler", 'Pairs with no DDInter record')} (${r.none.length}): ${r.none.map(([i, j]) => `${name(i)} + ${name(j)}`).join('; ')}`);
    lines.push(L('Kayıt bulunmaması etkileşim olmadığı anlamına gelmez.', 'The absence of a record does not mean that there is no interaction.'));
    lines.push('');
  }
  lines.push(
    L(
      `Kaynak: DDInter 2.0 (Tian Y ve ark. Nucleic Acids Res. 2025;53(D1):D1356-D1362), veri ${db.meta.source.retrieved} tarihinde alınmıştır. CC BY-NC-SA 4.0.`,
      `Source: DDInter 2.0 (Tian Y et al. Nucleic Acids Res. 2025;53(D1):D1356-D1362), data retrieved ${db.meta.source.retrieved}. CC BY-NC-SA 4.0.`,
    ),
  );
  lines.push(
    L(
      'Klinik karar desteği yerine geçmez; kararlar güncel prospektüs ve klinik değerlendirmeyle verilmelidir.',
      'Not a substitute for clinical decision support; decisions should rest on the current product label and clinical judgement.',
    ),
  );
  return lines.join('\n');
}
