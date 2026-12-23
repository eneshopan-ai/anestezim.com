/* anestezim.com — çevrimdışı (offline) klinik erişim için hafif Service Worker */
const CACHE = 'anestezim-v12';
const CORE = [
  '/',
  '/kilavuzlar/',
  '/anestezi/',
  '/yogun-bakim/',
  '/blok-zamanlama/',
  '/rejyonel/',
  '/hesaplayici/kan-gazi-analizi/',
  '/anestezi-skorlari/',
  '/yogun-bakim-skorlari/',
  '/assets/css/fonts.css',
  '/assets/fonts/inter-latin.woff2',
  '/assets/fonts/inter-latin-ext.woff2',
  '/assets/fonts/plus-jakarta-sans-latin.woff2',
  '/assets/fonts/plus-jakarta-sans-latin-ext.woff2',
  '/assets/css/tokens.css',
  '/assets/css/site.css',
  '/assets/css/palette.css',
  '/assets/css/consent.css',
  '/assets/css/nav-dd.css',
  '/assets/js/site.js',
  '/assets/js/search.js',
  '/assets/js/consent.js',
  '/assets/js/nav-dd.js',
  '/assets/js/lang.js',
  '/en/',
  '/assets/data/araclar.json',
  '/assets/img/logo.svg',
  '/apple-touch-icon.png',
  '/manifest.webmanifest'
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE).then((c) => c.addAll(CORE).catch(() => {})).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;

  /* PDF, görsel ve yazı tipleri: önce önbellek, yoksa ağdan alıp önbelleğe ekle */
  if (url.pathname.startsWith('/kilavuzlar/pdf/') || url.pathname.startsWith('/assets/img/') || url.pathname.startsWith('/assets/fonts/')) {
    e.respondWith(
      caches.match(e.request).then((hit) => hit || fetch(e.request).then((res) => {
        if (res.ok) { const cl = res.clone(); caches.open(CACHE).then((c) => c.put(e.request, cl)); }
        return res;
      }))
    );
    return;
  }

  /* HTML/CSS/JS/JSON: önce ağ, ağ yoksa önbellek. no-cache: tarayıcının 10 dakikalık kopyası sunucuya sorulmadan
     kullanılmaz; yoksa yeni sayfa bir dilde görünüp ötekinde görünmeyebiliyor */
  e.respondWith(
    fetch(e.request, { cache: 'no-cache' }).then((res) => {
      if (res.ok) { const cl = res.clone(); caches.open(CACHE).then((c) => c.put(e.request, cl)); }
      return res;
    }).catch(() => caches.match(e.request))
  );
});
