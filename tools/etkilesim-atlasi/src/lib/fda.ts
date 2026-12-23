// FDA onaylı prospektüs metinleri (openFDA drug/label uç noktası).
//
// Her seçili ilaç için en güncel prospektüs bir kez indirilir; ardından her
// çift için, A ilacının prospektüsünde B ilacının adının geçtiği cümleler
// aranır (ve tersi). Bu, DDInter kaydından bağımsız ikinci bir kanıt katmanıdır.
// Kaynak: Kass-Hout TA ve ark. J Am Med Inform Assoc. 2016;23(3):596-600.

import { isoDate, L } from './lang';
import type { Drug } from './data';
import { SYNONYMS } from './synonyms';

export const SECTIONS = [
  'boxed_warning',
  'contraindications',
  'warnings_and_cautions',
  'warnings',
  'precautions',
  'drug_interactions',
] as const;
export type SectionKey = (typeof SECTIONS)[number];

export const SECTION_LABEL: Record<SectionKey, string> = {
  boxed_warning: L('Kutulu uyarı', 'Boxed warning'),
  contraindications: L('Kontrendikasyonlar', 'Contraindications'),
  warnings_and_cautions: L('Uyarılar ve önlemler', 'Warnings and precautions'),
  warnings: L('Uyarılar', 'Warnings'),
  precautions: L('Önlemler', 'Precautions'),
  drug_interactions: L('İlaç etkileşimleri', 'Drug interactions'),
};

export interface Label {
  setId: string;
  title: string;
  generic: string;
  effective: string;
  sections: { key: SectionKey; text: string }[];
}

export interface Mention {
  section: SectionKey;
  before: string;
  match: string;
  after: string;
}

/** Prospektüste aranacak adlar: parantezli form bilgisi atılmış ad + eş adlar. */
export function fdaTerms(drug: Drug): string[] {
  const base = drug.name.replace(/\s*\(.*?\)\s*/g, ' ').trim();
  const terms = [base, ...(SYNONYMS[drug.name] ?? [])];
  return [...new Set(terms.map((t) => t.toLowerCase()))].filter((t) => t.length >= 4);
}

const escape = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

export function termRegex(terms: string[]): RegExp | null {
  if (!terms.length) return null;
  const alt = terms
    .slice()
    .sort((a, b) => b.length - a.length)
    .map((t) => escape(t).replace(/\s+/g, '[\\s-]+'))
    .join('|');
  return new RegExp(`(?<![A-Za-z])(${alt})(?![A-Za-z])`, 'i');
}

/** Bir prospektüste verilen adların geçtiği cümleler (bölüm başına en çok iki). */
export function findMentions(label: Label, terms: string[], perSection = 2): Mention[] {
  const re = termRegex(terms);
  if (!re) return [];
  const out: Mention[] = [];
  // Prospektüsler aynı cümleyi özet ve tam metin olarak iki kez içerebilir.
  const seen = new Set<string>();
  for (const s of label.sections) {
    let n = 0;
    for (const sentence of sentencesOf(s)) {
      const m = re.exec(sentence);
      if (!m) continue;
      const key = sentence.toLowerCase();
      if (seen.has(key)) continue;
      seen.add(key);
      const i = m.index;
      const end = i + m[0].length;
      let from = Math.max(0, i - 220);
      if (from > 0) from = sentence.indexOf(' ', from) + 1 || from; // sözcük ortasından başlama
      let to = Math.min(sentence.length, end + 260);
      if (to < sentence.length) to = sentence.lastIndexOf(' ', to) > end ? sentence.lastIndexOf(' ', to) : to;
      out.push({
        section: s.key,
        before: (from > 0 ? '…' : '') + sentence.slice(from, i),
        match: m[0],
        after: sentence.slice(end, to) + (to < sentence.length ? '…' : ''),
      });
      if (++n >= perSection) break;
    }
  }
  return out;
}

const sentenceCache = new WeakMap<object, string[]>();
function sentencesOf(section: { text: string }): string[] {
  let s = sentenceCache.get(section);
  if (!s) {
    s = splitSentences(section.text);
    sentenceCache.set(section, s);
  }
  return s;
}

export function splitSentences(text: string): string[] {
  return text
    .replace(/\s+/g, ' ')
    .split(/(?<=[.;:!?])\s+(?=[A-Z0-9(•])|\s+•\s+/)
    .map((s) => s.trim())
    .filter(Boolean);
}

interface FdaResult {
  set_id?: string;
  effective_time?: string;
  openfda?: { generic_name?: string[]; brand_name?: string[] };
  [k: string]: unknown;
}

export function pickLabel(results: FdaResult[], terms: string[]): Label | null {
  let best: { r: FdaResult; score: number } | null = null;
  for (const r of results) {
    const generic = (r.openfda?.generic_name?.[0] ?? '').toLowerCase();
    let score = 0;
    if (terms.some((t) => generic === t)) score += 20;
    else if (terms.some((t) => generic.startsWith(t + ' '))) score += 12;
    if (!/ and |,|\//.test(generic)) score += 4;
    if (r.drug_interactions) score += 3;
    if (!best || score > best.score) best = { r, score };
  }
  if (!best) return null;
  const r = best.r;
  const sections = SECTIONS.flatMap((key) => {
    const v = r[key];
    return Array.isArray(v) && v.length ? [{ key, text: (v as string[]).join(' ').slice(0, 80000) }] : [];
  });
  return {
    setId: r.set_id ?? '',
    title: r.openfda?.brand_name?.[0] ?? r.openfda?.generic_name?.[0] ?? '',
    generic: r.openfda?.generic_name?.[0] ?? '',
    effective: r.effective_time ?? '',
    sections,
  };
}

export function labelQuery(terms: string[]): string {
  const q = terms.map((t) => `"${t.replace(/"/g, '')}"`).join(' OR ');
  const search = `(openfda.generic_name:(${q}) OR openfda.substance_name:(${q}))`;
  const params = new URLSearchParams({ search, limit: '20', sort: 'effective_time:desc' });
  return `https://api.fda.gov/drug/label.json?${params}`;
}

const memory = new Map<number, Promise<Label | null>>();

export function fetchLabel(drug: Drug): Promise<Label | null> {
  const hit = memory.get(drug.id);
  if (hit) return hit;
  const key = `ea:fda:${drug.id}`;
  try {
    const cached = sessionStorage.getItem(key);
    if (cached) {
      const p = Promise.resolve(JSON.parse(cached) as Label | null);
      memory.set(drug.id, p);
      return p;
    }
  } catch {
    /* oturum belleği kapalı olabilir */
  }
  const terms = fdaTerms(drug);
  const p = fetch(labelQuery(terms))
    .then(async (res) => {
      if (res.status === 404) return null; // openFDA eşleşme yoksa 404 döner
      if (!res.ok) throw new Error(`openFDA ${res.status}`);
      const body = (await res.json()) as { results?: FdaResult[] };
      return pickLabel(body.results ?? [], terms);
    })
    .then((label) => {
      try {
        sessionStorage.setItem(key, JSON.stringify(label));
      } catch {
        /* kota dolmuş olabilir; yalnızca bellekte tutulur */
      }
      return label;
    });
  p.catch(() => memory.delete(drug.id));
  memory.set(drug.id, p);
  return p;
}

export const dailymedUrl = (l: Label) => `https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=${l.setId}`;

export function formatFdaDate(s: string): string {
  return /^\d{8}$/.test(s) ? isoDate(`${s.slice(0, 4)}-${s.slice(4, 6)}-${s.slice(6, 8)}`) : s;
}
