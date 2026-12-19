// DDInter 2.0 etkileşim kaydının metnini (ne olur, yönetim, literatür) getirir.
//
// Neden sunucu işlevi: DDInter sayfaları tarayıcıdan doğrudan okunamaz (CORS izni
// yok) ve 295 bin kaydın tamamını önceden indirmek hem günler sürer hem de sunucuya
// aşırı yük bindirir. Bu işlev yalnızca kullanıcı bir kartı açtığında tek sayfa çeker;
// sonuç CDN'de bir hafta önbelleğe alınır, aynı çift bir daha DDInter'e gitmez.
//
// Güvenlik: yalnızca sayısal kimlik kabul edilir ve istek her zaman sabit adrese
// gider (başka bir adrese yönlendirme mümkün değildir).

import { parseInteraction } from '../../src/lib/ddinter-parse';

const ORIGIN = 'https://ddinter2.scbdd.com';
const ID = /^[1-9]\d{0,6}$/;

const json = (body: unknown, status: number, cache: string) =>
  new Response(JSON.stringify(body), {
    status,
    headers: {
      'content-type': 'application/json; charset=utf-8',
      'cache-control': cache,
      ...(status === 200 ? { 'netlify-cdn-cache-control': 'public, max-age=604800, stale-while-revalidate=86400' } : {}),
    },
  });

export async function lookup(rawId: string | undefined, fetchFn: typeof fetch = fetch): Promise<Response> {
  if (!rawId || !ID.test(rawId)) return json({ error: 'Geçersiz kayıt numarası' }, 400, 'no-store');
  const id = Number(rawId);
  let page: Response;
  try {
    page = await fetchFn(`${ORIGIN}/server/interact/${id}/`, {
      headers: { 'user-agent': 'etkilesim-atlasi (akademik, ticari olmayan)', accept: 'text/html' },
      signal: AbortSignal.timeout(9000),
    });
  } catch {
    return json({ error: 'DDInter’e ulaşılamadı' }, 502, 'no-store');
  }
  if (page.status === 404) return json({ error: 'Kayıt bulunamadı' }, 404, 'public, max-age=3600');
  if (!page.ok) return json({ error: `DDInter yanıtı: ${page.status}` }, 502, 'no-store');
  const detail = parseInteraction(await page.text(), id);
  if (!detail) return json({ error: 'DDInter sayfa biçimi tanınmadı' }, 502, 'no-store');
  return json(detail, 200, 'public, max-age=3600');
}

export default async (_req: Request, context: { params: Record<string, string> }) => lookup(context.params.id);

export const config = { path: '/api/interaction/:id' };
