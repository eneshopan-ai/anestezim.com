// Bir etkileşim kaydının DDInter metni (ne olur, yönetim, literatür).
// Kayıt, kart açıldığında /api/interaction/<kayıt no> işleviyle getirilir.

import type { InteractionDetail } from './ddinter-parse';
import { L } from './lang';
import { fold } from './search';

export type { InteractionDetail };

const memory = new Map<number, Promise<InteractionDetail>>();

/** Dönen kaydın iki ilacı, kartın ilaçlarıyla (sıra önemsiz) aynı mı? */
export function sameDrugs(d: InteractionDetail, a: string, b: string): boolean {
  const got = [fold(d.a), fold(d.b)].sort().join('|');
  const want = [fold(a), fold(b)].sort().join('|');
  return got === want;
}

export class DetailError extends Error {
  constructor(
    message: string,
    readonly kind: 'offline' | 'mismatch' | 'upstream' | 'unavailable',
  ) {
    super(message);
  }
}

// Açıklama işlevinin adresi. Netlify'da '/api/interaction/'. Sunucu işlevi olmayan statik
// yayında (anestezim.com, GitHub Pages) derleme VITE_DETAIL_API='' ile yapılır: açıklama
// istenmez, kart DDInter kaydına bağlantı verir.
const API: string = import.meta.env.VITE_DETAIL_API ?? '/api/interaction/';

export function fetchDetail(interactionId: number, a: string, b: string): Promise<InteractionDetail> {
  const hit = memory.get(interactionId);
  if (hit) return hit;
  const key = `ea:ix:${interactionId}`;
  try {
    const cached = sessionStorage.getItem(key);
    if (cached) {
      const d = JSON.parse(cached) as InteractionDetail;
      if (sameDrugs(d, a, b)) {
        const p = Promise.resolve(d);
        memory.set(interactionId, p);
        return p;
      }
    }
  } catch {
    /* oturum belleği kapalı olabilir */
  }
  if (!API) return Promise.reject(new DetailError(L('Açıklama bu sürümde DDInter kaydında okunur', 'In this version the description is read in the DDInter record'), 'unavailable'));
  const p = (async () => {
    let res: Response;
    try {
      res = await fetch(`${API}${interactionId}`);
    } catch {
      throw new DetailError(L('Bağlantı kurulamadı', 'No connection'), 'offline');
    }
    if (!res.ok) {
      const body = (await res.json().catch(() => ({}))) as { error?: string };
      throw new DetailError(body.error ?? `${L('Sunucu yanıtı', 'Server response')}: ${res.status}`, 'upstream');
    }
    const d = (await res.json()) as InteractionDetail;
    // Veri sürümleri ayrışmışsa yanlış çiftin metni gösterilmez.
    if (!sameDrugs(d, a, b)) throw new DetailError(L('DDInter kaydı bu ilaç çiftiyle eşleşmiyor', 'The DDInter record does not match this drug pair'), 'mismatch');
    try {
      sessionStorage.setItem(key, JSON.stringify(d));
    } catch {
      /* kota dolmuş olabilir */
    }
    return d;
  })();
  p.catch(() => memory.delete(interactionId));
  memory.set(interactionId, p);
  return p;
}
