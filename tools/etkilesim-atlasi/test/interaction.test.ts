// Etkileşim açıklaması: DDInter sayfa ayrıştırıcısı, sunucu işlevi ve istemci denetimi.
// Fixture'lar DDInter 2.0'ın gerçek sayfalarından kesilmiştir (CC BY-NC-SA 4.0).
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { decodeEntities, parseInteraction, plainText } from '../src/lib/ddinter-parse';
import { sameDrugs } from '../src/lib/detail';
import { lookup } from '../netlify/functions/interaction';

const fx = (id: number) => readFileSync(new URL(`./fixtures/ddinter-interact-${id}.html`, import.meta.url), 'utf8');
const page = (id: number) => new Response(fx(id), { status: 200 });

describe('DDInter sayfa ayrıştırıcısı', () => {
  it('majör kayıt: ilaçlar, düzey, mekanizma, açıklama, yönetim, literatür', () => {
    const d = parseInteraction(fx(34719), 34719)!;
    expect([d.a, d.b]).toEqual(['Sildenafil', 'Atazanavir']);
    expect(d.level).toBe('Major');
    expect(d.mechanisms).toEqual(['Metabolism']);
    expect(d.interaction).toMatch(/^Coadministration with protease inhibitors/);
    expect(d.interaction).toMatch(/CYP450 3A4/);
    expect(d.management).toMatch(/25 mg in any given 48-hour period/);
    expect(d.references.length).toBeGreaterThan(10);
    expect(d.references[0]).toMatch(/^\[1\] Muirhead GJ/);
    expect(d.references[0]).toContain('"Pharmacokinetic interactions'); // &quot; çözülmüş
  });

  it('minör kayıt', () => {
    const d = parseInteraction(fx(285493), 285493)!;
    expect(d.level).toBe('Minor');
    expect(d.mechanisms).toEqual(['Synergy']);
    expect(d.interaction).toMatch(/evening primrose/i);
  });

  it('sınıflandırılmamış kayıtta metin alanları null, literatür boş', () => {
    const d = parseInteraction(fx(208234), 208234)!;
    expect([d.a, d.b]).toEqual(['Cimetidine', 'Latanoprost']);
    expect(d.level).toBe('Unknown');
    expect(d.interaction).toBeNull();
    expect(d.management).toBeNull();
    expect(d.references).toEqual([]);
  });

  it('beklenmeyen sayfa için null döner', () => {
    expect(parseInteraction('<html><body>Hata</body></html>', 1)).toBeNull();
  });

  it('HTML varlıkları ve etiketler temizlenir', () => {
    expect(decodeEntities('A &amp; B &quot;x&quot; &#39;y&#39; &#x41; &unknown;')).toBe('A & B "x" \'y\' A &unknown;');
    expect(plainText('<b>Ad</b>\n  <i>soyad</i> &nbsp;1')).toBe('Ad soyad 1');
  });
});

describe('sunucu işlevi', () => {
  it.each(['', 'abc', '0', '-5', '12.3', '1234567890', '../etc/passwd', '1/../2'])('geçersiz kimlik %j reddedilir', async (id) => {
    let called = false;
    const r = await lookup(id, (async () => {
      called = true;
      return page(34719);
    }) as typeof fetch);
    expect(r.status).toBe(400);
    expect(called).toBe(false);
  });

  it('yalnızca sabit DDInter adresine istek atar', async () => {
    let url = '';
    const r = await lookup('34719', (async (u: RequestInfo | URL) => {
      url = String(u);
      return page(34719);
    }) as typeof fetch);
    expect(url).toBe('https://ddinter2.scbdd.com/server/interact/34719/');
    expect(r.status).toBe(200);
    expect(r.headers.get('netlify-cdn-cache-control')).toMatch(/max-age=604800/);
    const body = await r.json();
    expect(body.a).toBe('Sildenafil');
    expect(body.id).toBe(34719);
  });

  it('DDInter 404 → 404, ulaşılamıyor → 502, bozuk sayfa → 502 (önbelleğe alınmaz)', async () => {
    const nf = await lookup('5', (async () => new Response('', { status: 404 })) as typeof fetch);
    expect(nf.status).toBe(404);
    const down = await lookup('5', (async () => {
      throw new Error('ağ');
    }) as typeof fetch);
    expect(down.status).toBe(502);
    expect(down.headers.get('cache-control')).toBe('no-store');
    const bad = await lookup('5', (async () => new Response('<html></html>', { status: 200 })) as typeof fetch);
    expect(bad.status).toBe(502);
    expect(bad.headers.get('netlify-cdn-cache-control')).toBeNull();
    const err = await lookup('5', (async () => new Response('', { status: 500 })) as typeof fetch);
    expect(err.status).toBe(502);
  });
});

describe('istemci denetimi', () => {
  const d = parseInteraction(fx(34719), 34719)!;
  it('dönen kayıt kartın ilaçlarıyla aynıysa (sıra önemsiz) kabul edilir', () => {
    expect(sameDrugs(d, 'Sildenafil', 'Atazanavir')).toBe(true);
    expect(sameDrugs(d, 'Atazanavir', 'Sildenafil')).toBe(true);
  });
  it('farklı çift reddedilir', () => {
    expect(sameDrugs(d, 'Sildenafil', 'Warfarin')).toBe(false);
  });
});
