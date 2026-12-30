// index.html içindeki VERSION ile aynı olmalı: açık oyunlar yeni sürümü buradan anlar.
// Oyunun eski adı bilerek duruyor: yüklü eski sürümler güncellemeyi bu yazıyla bulur.
const CACHE = 'defter-fetih-4.0.0';
const ART = '?v=' + CACHE.split('-').pop(); // oyun görselleri sürümle çağrılır
const ASSETS = [
  './',
  './index.html',
  './manifest.webmanifest',
  './favicon.png',
  './icon-192.png?v=2',
  './icon-512.png?v=2',
  './icon-512-maskable.png?v=2',
  './apple-touch-icon.png?v=2',
  './img/logo.webp',
  './img/barbaros.webp',
  './img/cengiz.webp',
  './img/fatih.webp',
  './img/hannibal.webp',
  './img/iskender.webp',
  './img/jeanne.webp',
  './img/kanuni.webp',
  './img/napolyon.webp',
  './img/selahaddin.webp',
  './img/sezar.webp',
  './img/timur.webp',
  './img/yavuz.webp',
  './img/diyar/bahar.webp' + ART,
  './img/diyar/bahar-zemin.webp' + ART,
  './img/tok-joker.webp' + ART,
  './img/tok-raid.webp' + ART,
  './img/diyar/bahar-kucuk.webp',
  './img/diyar/col-kucuk.webp',
  './img/diyar/kis-kucuk.webp',
  './img/diyar/gece-kucuk.webp'
];

async function precache() {
  const cache = await caches.open(CACHE);
  await Promise.all(
    ASSETS.map(async (url) => {
      try {
        await cache.add(new Request(url, { cache: 'reload' }));
      } catch (_) {
        /* skip missing/redirect-only assets so install still succeeds */
      }
    })
  );
}

self.addEventListener('install', (event) => {
  event.waitUntil(precache().then(() => self.skipWaiting()));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  const same = url.origin === self.location.origin;
  if (same && url.pathname.endsWith('/sw.js')) return; // sürüm sorgusu hep sunucuya gider
  const navigate = req.mode === 'navigate' ||
    (same && (url.pathname.endsWith('/') || /\/index\.html$/.test(url.pathname)));

  if (navigate) {
    event.respondWith(
      fetch(req.url, { cache: 'no-cache', credentials: 'same-origin' }).then((res) => {
        if (res.ok) {
          const copy = res.clone();
          event.waitUntil(caches.open(CACHE).then((c) => c.put('./index.html', copy)));
        }
        return res;
      }).catch(() => caches.match('./index.html').then((hit) => hit || caches.match('./')))
    );
    return;
  }

  event.respondWith(
    caches.match(req).then((hit) => {
      if (hit) return hit;
      return fetch(req).then((res) => {
        if (!res || !res.ok) return res;
        if (same || url.hostname === 'fonts.gstatic.com' || url.hostname === 'fonts.googleapis.com') {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(req, copy));
        }
        return res;
      }).catch(() => caches.match(req));
    })
  );
});
