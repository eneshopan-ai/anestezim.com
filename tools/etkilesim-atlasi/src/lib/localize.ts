// DDInter metinlerinin Türkçe gösterimi: cümle düzeyinde çeviri belleği.
//
// DDInter, ~300 bin kaydı yaklaşık 8 bin farklı metinle anlatır; cümleler büyük ölçüde
// kalıptır ("Central nervous system- and/or respiratory-depressant effects may be …").
// Kalıp cümleler bir kez yapay zekâ (Claude) ile Türkçeleştirilip src/data/tm.json içine konmuştur
// (bir tıp çevirmeni ya da farmakolog gözden geçirmemiştir); bu
// modül bir kaydın metnini cümlelere böler, çiftin iki ilaç adını yer tutucuya çevirir
// ({1}, {2}) ve belleğe BİREBİR eşleşen cümleleri Türkçe gösterir.
//
// Güvenlik ilkesi: eşleşmeyen cümle özgün İngilizcesiyle kalır. Bellek hiçbir cümleyi
// tahmin etmez ya da çevirmez; bu yüzden hata yönü "yanlış çeviri" değil, "çevrilmemiş
// cümle"dir.

export interface Segment {
  text: string;
  lang: 'tr' | 'en';
}

export interface Localized {
  segments: Segment[];
  translated: number;
  total: number;
}

export type Memory = Record<string, string>;

/** Cümlelere böler. Kısaltmalarda ("e.g.") yanlış bölünürse cümle eşleşmez, İngilizce kalır. */
export function splitSentences(text: string): string[] {
  return text
    .replace(/\s+/g, ' ')
    .trim()
    .split(/(?<=[.!?])\s+(?=[A-Z0-9{(\[])/)
    .map((s) => s.trim())
    .filter(Boolean);
}

const escapeRe = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

/** "Bupivacaine (liposome)" → "Bupivacaine" */
export const baseName = (name: string) => name.replace(/\s*\([^)]*\)\s*/g, ' ').replace(/\s+/g, ' ').trim();

export interface Masked {
  key: string;
  /** {1}, {2} yer tutucularının gerçek adları (cümledeki ilk geçiş sırasıyla) */
  slots: string[];
}

/**
 * İki ilacın adını, cümlede ilk geçtikleri sıraya göre {1}, {2} yapar. Sıraya göre
 * numaralama, aynı kalıbın (A, B) ve (B, A) sırasındaki kayıtlarda aynı anahtarı
 * üretmesini sağlar.
 */
export function maskNames(sentence: string, names: [string, string]): Masked {
  const variants = new Map<string, string>(); // küçük harf ad → temel ad
  for (const n of names) {
    for (const v of new Set([n, baseName(n)])) if (v.length >= 4) variants.set(v.toLowerCase(), baseName(n));
  }
  const alt = [...variants.keys()].sort((a, b) => b.length - a.length).map(escapeRe).join('|');
  if (!alt) return { key: sentence, slots: [] };
  const re = new RegExp(`(?<![A-Za-z])(${alt})(?![A-Za-z])`, 'gi');
  const slots: string[] = [];
  const key = sentence.replace(re, (m) => {
    const base = variants.get(m.toLowerCase())!;
    let i = slots.indexOf(base);
    if (i < 0) i = slots.push(base) - 1;
    return `{${i + 1}}`;
  });
  return { key, slots };
}

const fill = (tr: string, slots: string[]) => tr.replace(/\{(\d)\}/g, (m, d: string) => slots[Number(d) - 1] ?? m);

export function localize(text: string, names: [string, string], memory: Memory): Localized {
  const segments: Segment[] = [];
  let translated = 0;
  const sentences = splitSentences(text);
  for (const s of sentences) {
    const { key, slots } = maskNames(s, names);
    const tr = memory[key];
    // Çeviri, kaynak cümlenin kullandığından fazla yer tutucu isterse kullanılmaz.
    if (tr !== undefined && (tr.match(/\{\d\}/g) ?? []).every((p) => slots[Number(p[1]) - 1] !== undefined)) {
      segments.push({ text: fill(tr, slots), lang: 'tr' });
      translated++;
    } else segments.push({ text: s, lang: 'en' });
  }
  return { segments, translated, total: sentences.length };
}

/** Bir çeviri girdisinin tutarlılık denetimi (testlerde tüm bellek için çalışır). */
export function checkEntry(key: string, tr: string): string[] {
  const problems: string[] = [];
  const slots = (s: string) => (s.match(/\{\d\}/g) ?? []).sort().join('');
  if (!tr.trim()) problems.push('boş çeviri');
  if (slots(key) !== slots(tr)) problems.push(`yer tutucular farklı: ${slots(key)} ≠ ${slots(tr)}`);
  // Sayılar (doz, süre, yüzde) kaynakta geçtiği kadar çeviride de geçmeli.
  const nums = (s: string) =>
    (s.replace(/\{\d\}/g, ' ').match(/\d+(?:[.,]\d+)?/g) ?? []).map((n) => n.replace(',', '.')).sort();
  const a = nums(key);
  const b = nums(tr);
  const pool = [...b];
  for (const n of a) {
    const i = pool.indexOf(n);
    if (i < 0) problems.push(`sayı kayıp: ${n}`);
    else pool.splice(i, 1);
  }
  // Büyük harfli kısaltmalar (CYP3A4, QT, P-gp, INR…) aynen korunmalı.
  const abbr = (s: string) =>
    (s.match(/\b[A-Z][A-Za-z]*[A-Z0-9][A-Za-z0-9-]*\b/g) ?? []).map((x) => x.replace(/-[a-z]+$/, '').replace(/([A-Z])s$/, '$1')).filter((x) => x.length >= 2);
  // Türkçe karşılığı yerleşik olanlar: CNS = MSS, ECG = EKG, NSAID = NSAİİ, MAOI = MAOİ.
  const equiv: Record<string, string> = { CNS: 'MSS', ECG: 'EKG', NSAID: 'NSAİİ', MAOI: 'MAOİ' };
  for (const x of abbr(key)) if (!tr.includes(x) && !(equiv[x] && tr.includes(equiv[x]))) problems.push(`kısaltma kayıp: ${x}`);
  return problems;
}
