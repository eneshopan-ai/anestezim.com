import { describe, expect, it } from 'vitest';
import { db } from './load';
import { buildIndex, distance, fold, parseList, phonetic, search } from '../src/lib/search';
import { checkList, summaryText } from '../src/lib/check';
import { fdaTerms, findMentions, pickLabel, splitSentences, termRegex, type Label } from '../src/lib/fda';
import { parseHash, shareHash } from '../src/lib/storage';
import { LEVELS } from '../src/lib/severity';

const index = buildIndex(db);
const top = (q: string) => search(index, q, 1)[0]?.drugs.map((d) => d.name);
const byName = (n: string) => db.drugs.find((d) => d.name === n)!;

describe('Türkçe yazımla arama', () => {
  it('fold Türkçe karakterleri ve tireyi kaldırır', () => {
    expect(fold('İnsülin  Ş-Ğ')).toBe('insulin sg');
    expect(fold('co-trimoxazole')).toBe('cotrimoxazole');
  });

  it.each([
    ['warfarin', 'varfarin'],
    ['ciprofloxacin', 'siprofloksasin'],
    ['amiodarone', 'amiodaron'],
    ['clarithromycin', 'klaritromisin'],
    ['phenytoin', 'fenitoin'],
    ['dexamethasone', 'deksametazon'],
    ['quinidine', 'kinidin'],
    ['theophylline', 'teofilin'],
    ['amoxicillin', 'amoksisilin'],
    ['ceftriaxone', 'seftriakson'],
    ['carbamazepine', 'karbamazepin'],
    ['hydrochlorothiazide', 'hidroklorotiyazid'],
    ['furosemide', 'furosemid'],
    ['acetylsalicylic acid', 'asetilsalisilik asit'],
  ])('%s ≡ %s', (en, tr) => {
    expect(phonetic(en)).toBe(phonetic(tr));
  });

  it.each([
    ['varfarin', 'Warfarin'],
    ['siprofloksasin', 'Ciprofloxacin'],
    ['amiodaron', 'Amiodarone'],
    ['klaritromisin', 'Clarithromycin'],
    ['parasetamol', 'Acetaminophen'],
    ['adrenalin', 'Epinephrine'],
    ['lityum', 'Lithium carbonate'],
    ['fenitoin', 'Phenytoin'],
    ['deksametazon', 'Dexamethasone'],
    ['rifampin', 'Rifampicin'],
    ['aspirin', 'Acetylsalicylic acid'],
    ['asetilsalisilik asit', 'Acetylsalicylic acid'],
    ['warfarn', 'Warfarin'],
    ['SİLDENAFİL', 'Sildenafil'],
  ])('“%s” → %s', (q, name) => {
    expect(top(q)).toEqual([name]);
  });

  it('kombinasyon adı birden çok etkin madde döndürür', () => {
    expect(top('kotrimoksazol')).toEqual(['Sulfamethoxazole', 'Trimethoprim']);
    expect(top('amoksisilin klavulanat')).toEqual(['Amoxicillin', 'Clavulanic acid']);
  });

  it('olmayan ilaç için sonuç yok', () => {
    expect(search(index, 'qqqzzzxx')).toEqual([]);
  });

  it('sınırlı uzaklık', () => {
    expect(distance('varfarin', 'varfarn', 2)).toBe(1);
    expect(distance('abcd', 'badc', 1)).toBe(2);
    expect(distance('ab', 'ba', 1)).toBe(1);
  });

  it('yapıştırılan liste doz ve formu yok sayar', () => {
    const r = parseList(index, 'Metoprolol 50 mg tb 1x1\nAsetilsalisilik asit 100 mg; Atorvastatin 40mg\nqqqzzzxx');
    expect(r.found.map((h) => h.drugs.map((d) => d.name).join('+'))).toEqual(['Metoprolol', 'Acetylsalicylic acid', 'Atorvastatin']);
    expect(r.unmatched).toEqual(['qqqzzzxx']);
  });
});

describe('liste denetimi', () => {
  const list = ['Sildenafil', 'Nitroglycerin', 'Atazanavir', 'Acetaminophen'].map((n) => byName(n).idx);
  const r = checkList(db, list);

  it('tüm çiftler denetlenir', () => {
    expect(r.totalPairs).toBe(6);
    expect(r.found.length + r.none.length).toBe(6);
  });

  it('en yüksek düzey önce gelir', () => {
    expect(r.highest).toBe(3);
    for (let k = 1; k < r.found.length; k++) {
      const order = [3, 2, 1, 0];
      expect(order.indexOf(r.found[k - 1].pair.level)).toBeLessThanOrEqual(order.indexOf(r.found[k].pair.level));
    }
  });

  it('özet metni kaynak ve uyarı içerir', () => {
    const t = summaryText(db, list, r, new Date(2026, 0, 2));
    expect(t).toContain('02.01.2026');
    expect(t).toContain('Sildenafil + Nitroglycerin');
    expect(t).toContain('ddinter2.scbdd.com/server/interact/');
    expect(t).toContain('DDInter 2.0');
    expect(t).toContain('yerine geçmez');
  });

  it('her düzeyin Türkçe tanımı var', () => {
    for (const l of [0, 1, 2, 3] as const) {
      expect(LEVELS[l].definition.length).toBeGreaterThan(40);
      expect(LEVELS[l].original.length).toBeGreaterThan(40);
    }
  });
});

describe('FDA prospektüs eşleştirmesi', () => {
  const label: Label = {
    setId: 'x',
    title: 'TEST',
    generic: 'SILDENAFIL CITRATE',
    effective: '20260101',
    sections: [
      {
        key: 'contraindications',
        text: 'Do not use with nitrates. Concomitant use with Nitroglycerin is contraindicated. Riociguat: may cause hypotension.',
      },
      { key: 'drug_interactions', text: '7.1 Nitrates Sildenafil potentiates nitroglycerin-induced hypotension. Nitroglycerine-free text.' },
    ],
  };

  it('ad sözcük sınırıyla eşleşir', () => {
    const m = findMentions(label, ['nitroglycerin']);
    expect(m.map((x) => x.section)).toEqual(['contraindications', 'drug_interactions']);
    expect(m[0].match).toBe('Nitroglycerin');
    expect(termRegex(['nitroglycerin'])!.test('nitroglycerine')).toBe(false);
  });

  it('aynı cümle bir kez gösterilir; alıntı sözcük ortasından başlamaz', () => {
    const long = 'Word '.repeat(80) + 'with amiodarone here ' + 'tail '.repeat(80) + 'end.';
    const dup: Label = {
      ...label,
      sections: [
        { key: 'warnings_and_cautions', text: long },
        { key: 'warnings_and_cautions', text: long },
      ],
    };
    const m = findMentions(dup, ['amiodarone']);
    expect(m).toHaveLength(1);
    expect(m[0].before.startsWith('…Word')).toBe(true);
    expect(m[0].after.endsWith('tail…')).toBe(true);
  });

  it('eş adlar ve parantezli form bilgisi', () => {
    expect(fdaTerms(byName('Acetylsalicylic acid'))).toEqual(['acetylsalicylic acid', 'aspirin']);
    const oph = db.drugs.find((d) => /\(ophthalmic\)/.test(d.name))!;
    expect(fdaTerms(oph)[0]).not.toContain('(');
  });

  it('cümlelere bölme', () => {
    expect(splitSentences('A one. B two; C three.')).toEqual(['A one.', 'B two;', 'C three.']);
  });

  it('tek bileşenli ve adı tam eşleşen prospektüs seçilir', () => {
    const picked = pickLabel(
      [
        { set_id: 'combo', openfda: { generic_name: ['AMLODIPINE AND ATORVASTATIN'] }, drug_interactions: ['x'] },
        { set_id: 'single', openfda: { generic_name: ['ATORVASTATIN CALCIUM'] }, drug_interactions: ['y'] },
      ],
      ['atorvastatin'],
    );
    expect(picked?.setId).toBe('single');
    expect(pickLabel([], ['x'])).toBeNull();
  });
});

describe('adres çubuğu', () => {
  it('rotalar ve paylaşım', () => {
    expect(parseHash('#/kaynaklar').route).toEqual({ page: 'sources' });
    expect(parseHash('#/ilac/1666').route).toEqual({ page: 'drug', id: 1666 });
    expect(parseHash('').route).toEqual({ page: 'check' });
    expect(parseHash(shareHash([1666, 1304])).shared).toEqual({ ids: [1666, 1304], brands: [] });
    expect(parseHash('#/?l=1.x.-3.4').shared).toEqual({ ids: [1, 4], brands: [] });
    const h = shareHash([76], ['TR:AUGMENTIN', 'US:Coumadin', 'TR:CO-DIOVAN 160/12.5']);
    expect(parseHash(h).shared).toEqual({ ids: [76], brands: ['TR:AUGMENTIN', 'US:Coumadin', 'TR:CO-DIOVAN 160/12.5'] });
    expect(parseHash('#/?b=XX:foo').shared).toBeNull();
  });
});
