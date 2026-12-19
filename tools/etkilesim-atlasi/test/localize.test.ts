// Türkçe gösterim: cümle bölme, ilaç adı maskeleme, bellek eşleşmesi ve bellek tutarlılığı.
import { describe, expect, it } from 'vitest';
import { checkEntry, localize, maskNames, splitSentences, type Memory } from '../src/lib/localize';
import tm from '../src/data/tm.json';

describe('cümle bölme', () => {
  it('nokta + büyük harfte böler, kısaltmada bölmez', () => {
    expect(splitSentences('First one. Second one (e.g., this) stays. Third!')).toEqual([
      'First one.',
      'Second one (e.g., this) stays.',
      'Third!',
    ]);
  });
  it('boşlukları sadeleştirir', () => {
    expect(splitSentences('  A   b.\n\nC d. ')).toEqual(['A b.', 'C d.']);
  });
});

describe('ilaç adı maskeleme', () => {
  const s = 'Coadministration with warfarin may increase the plasma concentrations of Amiodarone.';
  it('adları cümledeki ilk geçiş sırasına göre numaralar', () => {
    const m = maskNames(s, ['Amiodarone', 'Warfarin']);
    expect(m.key).toBe('Coadministration with {1} may increase the plasma concentrations of {2}.');
    expect(m.slots).toEqual(['Warfarin', 'Amiodarone']);
  });
  it('çiftin sırası anahtarı değiştirmez', () => {
    expect(maskNames(s, ['Warfarin', 'Amiodarone']).key).toBe(maskNames(s, ['Amiodarone', 'Warfarin']).key);
  });
  it('parantezli adın temel adını da yakalar; sözcük ortasını yakalamaz', () => {
    expect(maskNames('Bupivacaine may accumulate.', ['Bupivacaine (liposome)', 'X']).key).toBe('{1} may accumulate.');
    expect(maskNames('Ironically, iron matters.', ['Iron', 'Other']).key).toBe('Ironically, {1} matters.');
  });
  it('yalnızca bir ilaç geçiyorsa tek yer tutucu', () => {
    expect(maskNames('Levels of Digoxin rise.', ['Amiodarone', 'Digoxin']).key).toBe('Levels of {1} rise.');
  });
});

describe('Türkçe gösterim', () => {
  const memory: Memory = {
    'Coadministration with {1} may increase the plasma concentrations of {2}.':
      '{1} ile birlikte kullanım, {2} ilacının plazma konsantrasyonlarını artırabilir.',
    'Monitor the patient.': 'Hasta izlenmelidir.',
    'Needs two names {2}.': 'İki ad gerekir {2}.',
  };
  const names: [string, string] = ['Amiodarone', 'Warfarin'];
  const text = 'Coadministration with warfarin may increase the plasma concentrations of Amiodarone. Monitor the patient.';

  it('eşleşen cümleler Türkçe, ad gerçek ilaç adıyla doldurulur', () => {
    const l = localize(text, names, memory);
    expect(l.translated).toBe(2);
    expect(l.total).toBe(2);
    expect(l.segments.map((x) => x.text).join(' ')).toBe(
      'Warfarin ile birlikte kullanım, Amiodarone ilacının plazma konsantrasyonlarını artırabilir. Hasta izlenmelidir.',
    );
  });
  it('eşleşmeyen cümle özgün İngilizcesiyle kalır (kısmi)', () => {
    const l = localize(`${text} Something unusual happens.`, names, memory);
    expect(l.translated).toBe(2);
    expect(l.total).toBe(3);
    expect(l.segments[2]).toEqual({ text: 'Something unusual happens.', lang: 'en' });
  });
  it('bellek boşsa hiçbir şey çevrilmez', () => {
    const l = localize(text, names, {});
    expect(l.translated).toBe(0);
    expect(l.segments.every((x) => x.lang === 'en')).toBe(true);
  });
  it('çeviri cümlede olmayan yer tutucu isterse kullanılmaz', () => {
    const l = localize('Needs two names Warfarin.', names, memory);
    expect(l.translated).toBe(0);
  });
});

describe('çeviri belleği tutarlılığı', () => {
  it('denetim: kayıp sayı, yer tutucu ve kısaltma yakalanır', () => {
    expect(checkEntry('Give 25 mg of {1} for 48 hours.', '{1} 25 mg verilir, 48 saat.')).toEqual([]);
    expect(checkEntry('Give 25 mg of {1}.', '{1} verilir.')).toEqual(['sayı kayıp: 25']);
    expect(checkEntry('Use {1} with {2}.', '{1} kullanılır.')).toHaveLength(1);
    expect(checkEntry('CYP3A4 inhibitors raise {1}.', 'İnhibitörler {1} düzeyini artırır.')).toContain('kısaltma kayıp: CYP3A4');
    expect(checkEntry('Dose 0.5 mg.', 'Doz 0,5 mg.')).toEqual([]);
  });

  const entries = Object.entries(tm.sentences as Memory);
  it('gömülü belleğin her girdisi denetimden geçer', () => {
    const bad = entries.flatMap(([k, v]) => checkEntry(k, v).map((p) => `${k.slice(0, 60)}… → ${p}`));
    expect(bad).toEqual([]);
  });
  it('anahtarlar ve çeviriler boşluksuz uçlu, tek satırlı', () => {
    for (const [k, v] of entries) {
      expect(k).toBe(k.trim());
      expect(v).toBe(v.trim());
      expect(k).not.toMatch(/\n/);
      expect(v).not.toMatch(/\n/);
    }
  });
});
