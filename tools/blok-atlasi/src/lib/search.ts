import { blockTexts, catalog, noteById, regionById, stripCitations, type NysoraBlock } from '../data';

/** Türkçe karakterleri ve büyük/küçük harfi yok sayan karşılaştırma anahtarı. */
export function fold(s: string): string {
  return s
    .toLocaleLowerCase('tr')
    .replace(/ı/g, 'i')
    .replace(/ğ/g, 'g')
    .replace(/ü/g, 'u')
    .replace(/ş/g, 's')
    .replace(/ö/g, 'o')
    .replace(/ç/g, 'c')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '');
}

export interface SearchHit {
  block: NysoraBlock;
  score: number;
  snippet?: string;
}

interface IndexedBlock {
  block: NysoraBlock;
  title: string;
  aka: string;
  body: string[];
}

// Katalogdaki her blok; NYSORA sayfa başlıkları ve varsa Türkçe özetin metni
// üzerinden aranır.
const index: IndexedBlock[] = catalog.map((b) => {
  const note = noteById[b.id];
  return {
    block: b,
    title: fold(`${b.name} ${b.nameEn}`),
    aka: fold(`${b.aka.join(' ')} ${regionById[b.region].name}`),
    body: [...b.links.map((l) => l.title), ...(note ? blockTexts(note).map(stripCitations) : [])].filter(Boolean),
  };
});

export function search(query: string): SearchHit[] {
  const terms = fold(query).split(/\s+/).filter((t) => t.length > 1);
  if (!terms.length) return [];

  const hits: SearchHit[] = [];
  for (const item of index) {
    let score = 0;
    let allMatched = true;

    for (const t of terms) {
      let termScore = 0;
      if (item.title.includes(t)) termScore += 10;
      if (item.aka.includes(t)) termScore += 6;
      for (const text of item.body) if (fold(text).includes(t)) termScore += 1;
      if (termScore === 0) allMatched = false;
      score += termScore;
    }

    if (allMatched && score > 0) hits.push({ block: item.block, score, snippet: bestSnippet(item.body, terms) });
  }
  return hits.sort((a, b) => b.score - a.score);
}

/**
 * En çok terimi içeren metni seçer ve ilk eşleşmenin biraz öncesinden
 * başlatır; böylece iki satırlık önizlemede eşleşme görünür kalır.
 */
function bestSnippet(texts: string[], terms: string[]): string | undefined {
  let best: { text: string; hits: number; at: number } | undefined;
  for (const text of texts) {
    const f = fold(text);
    const positions = terms.map((t) => f.indexOf(t)).filter((i) => i >= 0);
    if (!positions.length) continue;
    if (!best || positions.length > best.hits) best = { text, hits: positions.length, at: Math.min(...positions) };
  }
  if (!best) return undefined;
  if (best.at <= 30) return best.text;
  const cut = best.text.lastIndexOf(' ', best.at - 20);
  return '…' + best.text.slice(cut > 0 ? cut + 1 : best.at - 20);
}

/** Eşleşen terimleri vurgulamak için metni parçalara ayırır. */
export function highlight(text: string, query: string): { text: string; hit: boolean }[] {
  const terms = fold(query).split(/\s+/).filter((t) => t.length > 1);
  if (!terms.length) return [{ text, hit: false }];
  const folded = fold(text);
  const marks = new Array<boolean>(text.length).fill(false);
  for (const t of terms) {
    let i = folded.indexOf(t);
    while (i !== -1) {
      for (let k = i; k < i + t.length; k++) marks[k] = true;
      i = folded.indexOf(t, i + t.length);
    }
  }
  const parts: { text: string; hit: boolean }[] = [];
  for (let i = 0; i < text.length; i++) {
    const last = parts[parts.length - 1];
    if (last && last.hit === marks[i]) last.text += text[i];
    else parts.push({ text: text[i], hit: marks[i] });
  }
  return parts;
}
