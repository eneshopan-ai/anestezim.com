// Etkileşim Atlası service worker
// Gezinme istekleri ağ öncelikli (güncel sürüm), aynı kaynaktan gelen statik
// dosyalar önbellek önceliklidir. Vite dosya adlarına içerik özeti eklediği için
// yeni veri ya da kod yeni dosya adıyla gelir; eski önbellekler etkinleştirmede
// silinir. openFDA istekleri önbelleğe alınmaz.

const CACHE = 'etkilesim-atlasi-v4';
const SHELL = ['./', './index.html', './manifest.webmanifest', './icons/icon.svg'];

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  // Sitenin ortak dosyaları (/assets/…) bu önbelleğe girmez; yoksa güncellenince eski kopyaları sunulurdu.
  if (!url.pathname.startsWith(new URL('./', self.location.href).pathname)) return;
  // Etkileşim metni işlevi (/api/…) önbelleğe alınmaz: önbellek-öncelikli sunum bayat kalır.
  if (url.pathname.startsWith('/api/') || url.pathname.startsWith('/.netlify/')) return;

  if (req.mode === 'navigate') {
    event.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put('./index.html', copy));
          return res;
        })
        .catch(() => caches.match('./index.html')),
    );
    return;
  }

  event.respondWith(
    caches.match(req).then(
      (hit) =>
        hit ||
        fetch(req).then((res) => {
          if (res.ok) {
            const copy = res.clone();
            caches.open(CACHE).then((c) => c.put(req, copy));
          }
          return res;
        }),
    ),
  );
});
