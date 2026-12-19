// Tarayıcıda yalnızca kullanım kolaylığı için tutulan ayarlar. Her erişim
// try/catch içindedir: gizli pencerede ya da depolama kapalıyken uygulama
// yine çalışır, yalnızca liste hatırlanmaz.

export function read<T>(key: string, fallback: T): T {
  try {
    const v = localStorage.getItem(key);
    return v == null ? fallback : (JSON.parse(v) as T);
  } catch {
    return fallback;
  }
}

export function write(key: string, value: unknown) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    /* depolama kapalı */
  }
}

export type Route = { page: 'check' } | { page: 'sources' } | { page: 'drug'; id: number };

export interface Shared {
  /** DDInter numaraları */
  ids: number[];
  /** piyasa adları: "TR:AUGMENTIN" ya da "US:Coumadin" */
  brands: string[];
}

/** #/ · #/kaynaklar · #/ilac/1666 · paylaşım: #/?l=1666.1304&b=TR:AUGMENTIN|US:Coumadin */
export function parseHash(hash: string): { route: Route; shared: Shared | null } {
  const [path, query = ''] = hash.replace(/^#/, '').split('?');
  const params = new URLSearchParams(query);
  const l = params.get('l');
  const b = params.get('b');
  const ids = l
    ? l
        .split('.')
        .map((x) => Number(x))
        .filter((x) => Number.isInteger(x) && x > 0)
    : [];
  const brands = b ? b.split('|').filter((x) => /^(TR|US):./.test(x)) : [];
  const shared = ids.length || brands.length ? { ids, brands } : null;
  const parts = path.split('/').filter(Boolean);
  if (parts[0] === 'kaynaklar') return { route: { page: 'sources' }, shared };
  if (parts[0] === 'ilac' && Number(parts[1]) > 0) return { route: { page: 'drug', id: Number(parts[1]) }, shared };
  return { route: { page: 'check' }, shared };
}

export function shareHash(ids: number[], brands: string[] = []): string {
  const p = new URLSearchParams();
  if (ids.length) p.set('l', ids.join('.'));
  if (brands.length) p.set('b', brands.join('|'));
  return `#/?${p.toString().replace(/%2E/g, '.').replace(/%3A/g, ':').replace(/%7C/g, '|')}`;
}
