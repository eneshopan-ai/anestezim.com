import { describe, expect, it } from 'vitest';
import {
  catalog,
  catalogById,
  embedUrl,
  notes as blocks,
  blockTexts,
  citationOrder,
  CITE,
  quiz,
  references,
  regionIndex,
  regions,
  referenceHref,
} from '../src/data';

describe('NYSORA kataloğu', () => {
  it('blok kimlikleri benzersizdir', () => {
    const ids = catalog.map((b) => b.id);
    expect(new Set(ids).size).toBe(ids.length);
  });

  it('her bölgede blok vardır', () => {
    for (const r of regions) expect(catalog.some((b) => b.region === r.id), r.id).toBe(true);
  });

  it('her blokta en az bir NYSORA sayfası vardır ve bir blokta aynı sayfa tekrarlanmaz', () => {
    for (const b of catalog) {
      expect(b.links.length, b.id).toBeGreaterThan(0);
      expect(new Set(b.links.map((l) => l.url)).size, b.id).toBe(b.links.length);
    }
  });

  it('tüm bağlantılar yalnızca https://nysora.com alan adına gider', () => {
    const all = [...catalog.flatMap((b) => b.links), ...Object.values(regionIndex).flat()];
    for (const l of all) {
      const u = new URL(l.url);
      expect(u.protocol, l.url).toBe('https:');
      expect(u.hostname.replace(/^www\./, ''), l.url).toBe('nysora.com');
      expect(l.title.trim().length, l.url).toBeGreaterThan(3);
    }
  });

  it('gömme adresi WordPress embed uç noktasını üretir', () => {
    expect(embedUrl('https://nysora.com/erector-spinae-plane-block/')).toBe('https://nysora.com/erector-spinae-plane-block/embed/');
    expect(embedUrl('https://www.nysora.com/a/b')).toBe('https://www.nysora.com/a/b/embed/');
  });
});

describe('ek Türkçe özetler', () => {
  it('her özet katalogdaki bir bloğa aittir ve aynı bölgededir', () => {
    for (const b of blocks) {
      expect(catalogById[b.id], b.id).toBeDefined();
      expect(catalogById[b.id].region, b.id).toBe(b.region);
    }
  });

  it('metindeki her [[atıf]] kaynakçada tanımlıdır', () => {
    for (const b of blocks) {
      for (const t of blockTexts(b)) {
        for (const m of t.matchAll(CITE)) {
          expect(references[m[1]], `${b.id}: ${m[1]}`).toBeDefined();
        }
      }
    }
  });

  it('hızlı bilgilerdeki kaynaklar geçerlidir', () => {
    for (const b of blocks) {
      for (const q of b.quick) {
        if (q.src && q.src !== 'nysora') expect(references[q.src], `${b.id}: ${q.src}`).toBeDefined();
      }
    }
  });

  it('her özet en az bir doğrulanmış kaynağa atıf yapar', () => {
    for (const b of blocks) expect(citationOrder(b).length, b.id).toBeGreaterThan(0);
  });

  it('kaynakçada kullanılmayan künye kalmaz', () => {
    const used = new Set(blocks.flatMap(citationOrder));
    // LAST sayfası ek olarak bu kaynakları kullanır.
    ['neal2021', 'barrington2013'].forEach((id) => used.add(id));
    for (const id of Object.keys(references)) expect(used.has(id), id).toBe(true);
  });

  it('kaynak bağlantıları doi.org, PubMed ya da doğrulanmış yayıncı sayfasına gider', () => {
    for (const r of Object.values(references)) {
      const host = new URL(referenceHref(r)).hostname;
      expect(['doi.org', 'pubmed.ncbi.nlm.nih.gov', 'rapm.bmj.com', 'search.worldcat.org']).toContain(host);
    }
  });

  it('DOI biçimleri geçerlidir', () => {
    for (const r of Object.values(references)) {
      if (r.doi) expect(r.doi, r.id).toMatch(/^10\.\d{4,9}\/\S+$/);
      if (r.pmid) expect(r.pmid, r.id).toMatch(/^\d{6,8}$/);
    }
  });
});

describe('soru bankası', () => {
  it('her soru var olan bir bloğa bağlıdır ve doğru yanıt geçerlidir', () => {
    const ids = new Set(blocks.map((b) => b.id));
    for (const q of quiz) {
      expect(catalogById[q.blockId], q.id).toBeDefined();
      expect(ids.has(q.blockId), q.id).toBe(true);
      expect(q.answer).toBeGreaterThanOrEqual(0);
      expect(q.answer).toBeLessThan(q.options.length);
      expect(new Set(q.options).size, q.id).toBe(q.options.length);
    }
  });

  it('soru kimlikleri benzersizdir', () => {
    expect(new Set(quiz.map((q) => q.id)).size).toBe(quiz.length);
  });
});

describe('sono-şemalar', () => {
  it('koordinatlar 400×300 görüntü alanının içindedir', () => {
    for (const b of blocks) {
      const n = b.sono.needle;
      if (n) {
        for (const v of [n.x1, n.x2]) {
          expect(v).toBeGreaterThanOrEqual(0);
          expect(v).toBeLessThanOrEqual(400);
        }
        for (const v of [n.y1, n.y2]) {
          expect(v).toBeGreaterThanOrEqual(0);
          expect(v).toBeLessThanOrEqual(300);
        }
      }
      for (const s of b.sono.shapes) {
        if ('cx' in s) {
          expect(s.cx).toBeGreaterThanOrEqual(0);
          expect(s.cx).toBeLessThanOrEqual(400);
          expect(s.cy).toBeLessThanOrEqual(300);
        }
      }
    }
  });
});
