// Faol Fuqaro — oflayn ishlash uchun oddiy service worker
const CACHE = 'faol-fuqaro-v1';
const CORE = ["./", "css/app.css", "css/base.css", "css/web.css", "icons/apple-touch-icon.png", "icons/icon-192.png", "icons/icon-512.png", "icons/maskable-512.png", "ilova.html", "index.html", "js/app.js", "js/art.js", "js/data.js", "js/emb.js", "js/geo.js", "js/map.js", "js/store.js", "js/ui.js", "js/web.js", "manifest.webmanifest", "vendor/icons.css", "vendor/manrope-latin-ext.woff2", "vendor/manrope-latin.woff2", "vendor/tabler-sub.woff2"];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  e.respondWith(caches.match(e.request, {ignoreSearch: true}).then(hit => hit || fetch(e.request).then(r => {
    if (r.ok) { const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); }
    return r;
  })));
});
