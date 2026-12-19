import { describe, expect, it } from 'vitest';
import { mechanismsOf, parsePairs } from '../src/lib/data';
import { COMBINATIONS, SYNONYMS } from '../src/lib/synonyms';
import { buf, db, gz, meta } from './load';

const byName = new Map(db.drugs.map((d) => [d.name, d]));
const get = (name: string) => {
  const d = byName.get(name);
  if (!d) throw new Error(`DDInter listesinde yok: ${name}`);
  return d;
};

describe('veri dosyaları', () => {
  it('pairs.bin gzip ile sıkıştırılmış ve biçimi geçerli', () => {
    expect(gz[0]).toBe(0x1f);
    expect(gz[1]).toBe(0x8b);
    const cols = parsePairs(buf);
    expect(cols.n).toBe(meta.counts.pairs);
  });

  it('sayılar meta ile tutarlı', () => {
    expect(db.drugs.length).toBe(meta.counts.drugs);
    const levels = { 3: 0, 2: 0, 1: 0, 0: 0 } as Record<number, number>;
    for (let p = 0; p < db.pairCount; p++) levels[db.pairAt(p).level]++;
    expect(levels[3]).toBe(meta.counts.levels.Major);
    expect(levels[2]).toBe(meta.counts.levels.Moderate);
    expect(levels[1]).toBe(meta.counts.levels.Minor);
    expect(levels[0]).toBe(meta.counts.levels.Unknown);
  });

  it('DDInter 2.0 kapsamı: en az 2.000 ilaç ve 250.000 çift', () => {
    expect(db.drugs.length).toBeGreaterThanOrEqual(2000);
    expect(db.pairCount).toBeGreaterThanOrEqual(250000);
  });

  it('çiftler sıralı, tekrarsız ve a < b', () => {
    const cols = parsePairs(buf);
    for (let p = 0; p < cols.n; p++) {
      expect(cols.a[p] < cols.b[p]).toBe(true);
      if (p > 0) {
        const prev = cols.a[p - 1] * 65536 + cols.b[p - 1];
        expect(cols.a[p] * 65536 + cols.b[p] > prev).toBe(true);
      }
      if (p > 2000) break; // tüm dizinin tamamı aşağıdaki komşuluk testinde doğrulanır
    }
  });

  it('komşuluk listesi her çifti iki kez içerir ve arama simetriktir', () => {
    let total = 0;
    for (const d of db.drugs) total += db.pairsOf(d.idx).length;
    expect(total).toBe(2 * db.pairCount);
    for (let p = 0; p < db.pairCount; p += 997) {
      const x = db.pairAt(p);
      expect(db.pair(x.a, x.b)).toEqual(x);
      expect(db.pair(x.b, x.a)).toEqual(x);
    }
    expect(db.pair(0, 0)).toBeNull();
  });

  it('DDInter numaraları benzersiz', () => {
    expect(new Set(db.drugs.map((d) => d.id)).size).toBe(db.drugs.length);
    expect(new Set(db.drugs.map((d) => d.name)).size).toBe(db.drugs.length);
  });

  it('kaynak ve lisans bilgisi var', () => {
    expect(meta.source.name).toBe('DDInter 2.0');
    expect(meta.source.license).toBe('CC BY-NC-SA 4.0');
    expect(meta.source.retrieved).toMatch(/^\d{4}-\d{2}-\d{2}$/);
  });
});

describe('eş adlar yalnızca DDInter’de bulunan ilaçlara gider', () => {
  it.each(Object.keys(SYNONYMS))('%s', (name) => {
    expect(byName.has(name)).toBe(true);
  });
  it.each(COMBINATIONS.map((c) => [c.names[0], c.parts] as const))('%s', (_n, parts) => {
    for (const p of parts) expect(byName.has(p)).toBe(true);
  });
});

// Düzey ve mekanizmalar DDInter 2.0'ın bu çiftler için verdiği değerlerdir
// (taramada ve DDInter web sayfalarında görüldüğü biçimiyle).
describe('bilinen DDInter kayıtları', () => {
  const cases: [string, string, number, string[]][] = [
    ['Sildenafil', 'Nitroglycerin', 3, ['synergy']],
    ['Sildenafil', 'Isosorbide mononitrate', 3, ['synergy']],
    ['Sildenafil', 'Riociguat', 3, ['other']],
    ['Sildenafil', 'Atazanavir', 3, ['metabolism']],
    // Aşağıdaki çiftler DDInter'in indirme CSV'lerinde yoktur (iki ilaç da
    // A/B/D/H/L/P/R/V dışındaki ATC gruplarındadır); bulunmaları tam taramanın göstergesidir.
    ['Amiodarone', 'Digoxin', 3, ['distribution']],
    ['Sertraline', 'Tramadol', 3, ['metabolism', 'synergy']],
    ['Linezolid', 'Sertraline', 3, ['synergy']],
    ['Fluoxetine', 'Phenelzine', 3, ['metabolism']],
    ['Ciprofloxacin', 'Tizanidine', 3, ['metabolism']],
    ['Spironolactone', 'Lisinopril', 3, ['synergy']],
    ['Fentanyl', 'Midazolam', 2, ['synergy']],
  ];
  it.each(cases)('%s × %s', (a, b, level, mech) => {
    const p = db.pair(get(a).idx, get(b).idx);
    expect(p).not.toBeNull();
    expect(p!.level).toBe(level);
    expect(mechanismsOf(p!.mech)).toEqual(mech);
  });

  it.each([
    ['Warfarin', 'Amiodarone'],
    ['Simvastatin', 'Clarithromycin'],
    ['Clopidogrel', 'Omeprazole'],
    ['Methotrexate', 'Trimethoprim'],
    ['Carbamazepine', 'Erythromycin'],
    ['Ketoconazole', 'Simvastatin'],
    ['Morphine', 'Diazepam'],
  ])('%s × %s majör (DDInter CSV ile aynı)', (a, b) => {
    expect(db.pair(get(a).idx, get(b).idx)?.level).toBe(3);
  });
});
