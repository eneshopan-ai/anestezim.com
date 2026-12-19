// Dış doğrulama: uygulamanın verisi, ONC yüksek öncelikli etkileşim listesine
// (Phansalkar 2012) karşı ölçülür. Bkz. test/onc.ts.
import { describe, expect, it } from 'vitest';
import type { Level } from '../src/lib/data';
import { buildIndex, search } from '../src/lib/search';
import { db } from './load';
import { ONC_RESULTS } from '../src/lib/validation';
import { ONC, ONC_ALIAS } from './onc';

const byName = new Map(db.drugs.map((d) => [d.name, d.idx]));
const resolve = (name: string): number[] | null => {
  if (name.startsWith('@ATC:')) {
    const code = name.slice(5);
    return db.drugs.filter((d) => d.atc.some((c) => c.startsWith(code)) && !d.name.includes('(')).map((d) => d.idx);
  }
  const idx = byName.get(ONC_ALIAS[name] ?? name);
  return idx === undefined ? null : [idx];
};

interface Tally {
  testable: number;
  found: number;
  levels: Record<Level, number>;
  misses: string[];
}

const missing = new Set<string>();
const perDdi = ONC.map((ddi) => {
  const t: Tally = { testable: 0, found: 0, levels: { 0: 0, 1: 0, 2: 0, 3: 0 }, misses: [] };
  const seen = new Set<string>();
  const obj = ddi.object.flatMap((n) => resolve(n) ?? (missing.add(ONC_ALIAS[n] ?? n), []));
  const pre = ddi.precipitant.flatMap((n) => resolve(n) ?? (missing.add(ONC_ALIAS[n] ?? n), []));
  for (const a of obj)
    for (const b of pre) {
      const key = [a, b].sort((x, y) => x - y).join('-');
      if (a === b || seen.has(key)) continue;
      seen.add(key);
      t.testable++;
      const p = db.pair(a, b);
      if (!p) t.misses.push(`${db.drugs[a].name} × ${db.drugs[b].name}`);
      else {
        t.found++;
        t.levels[p.level]++;
      }
    }
  return { ddi, t };
});
const total = perDdi.reduce(
  (s, { t }) => ({ testable: s.testable + t.testable, found: s.found + t.found, major: s.major + t.levels[3] }),
  { testable: 0, found: 0, major: 0 },
);

describe('ONC yüksek öncelikli etkileşimler (Phansalkar 2012)', () => {
  it('referanstaki ilaçlardan yalnızca moklobemid DDInter’de yok', () => {
    expect([...missing]).toEqual(['Moclobemide']);
  });

  it('409 test edilebilir çiftin en az 397’si (%97) kayıtlı, en az 361’i majör', () => {
    expect(total.testable).toBe(409);
    expect(total.found).toBeGreaterThanOrEqual(397);
    expect(total.major).toBeGreaterThanOrEqual(361);
  });

  it('Kaynaklar sayfasında yayımlanan tablo veriden hesaplananla aynı', () => {
    const computed = perDdi.map(({ ddi, t }) => [ddi.id, t.testable, t.found, t.levels[3]]);
    expect(ONC_RESULTS.map(([id, , pairs, found, major]) => [id, pairs, found, major])).toEqual(computed);
    expect(ONC_RESULTS.map(([id, label]) => [id, label.replace(/ \(ATC N06AA\)/, '')])).toEqual(
      ONC.map((d) => [d.id, d.label.replace(/ \(ATC N06AA\)/, '')]),
    );
  });

  it.each(['3', '4', '6', '8', '16', '20', '28', '30', '31'])('#%s sınıfındaki tüm çiftler majör', (id) => {
    const { t } = perDdi.find((x) => x.ddi.id === id)!;
    expect(t.levels[3]).toBe(t.testable);
  });

  it('kayıtsız çiftler yalnızca lopinavir ve tipranavir çiftleridir', () => {
    const misses = perDdi.flatMap(({ t }) => t.misses);
    expect(misses.length).toBe(total.testable - total.found);
    for (const m of misses) expect(m).toMatch(/Lopinavir|Tipranavir/);
  });

  it('lopinavir kombinasyonla aranınca ritonavir çiftleri bu boşlukları kapatır', () => {
    const [hit] = search(buildIndex(db), 'lopinavir ritonavir', 1);
    expect(hit.drugs.map((d) => d.name)).toEqual(['Lopinavir', 'Ritonavir']);
    const rit = byName.get('Ritonavir')!;
    for (const other of ['Simvastatin', 'Lovastatin', 'Irinotecan', 'Ergotamine', 'Dihydroergotamine', 'Ergometrine', 'Methylergometrine']) {
      expect(db.pair(rit, byName.get(other)!)?.level).toBe(3);
    }
  });
});

describe('USAN adlarıyla arama', () => {
  const index = buildIndex(db);
  it.each([
    ['ergonovine', 'Ergometrine'],
    ['methylergonovine', 'Methylergometrine'],
    ['methamphetamine', 'Metamfetamine'],
    ["st john's wort", "St. John's Wort"],
  ])('“%s” → %s', (q, name) => {
    expect(search(index, q, 1)[0]?.drugs.map((d) => d.name)).toEqual([name]);
  });
});
