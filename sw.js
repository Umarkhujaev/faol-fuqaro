// Faol Fuqaro — service worker: oflayn zaxira (avval tarmoq), API keshlanmaydi, bildirishnomani bosish ilovani ochadi
const CACHE = 'faol-fuqaro-v4';
const CORE = ["./", "ilova.html", "index.html", "css/app.css", "css/base.css", "css/web.css", "js/app.js", "js/art.js", "js/data.js", "js/emb.js", "js/geo.js", "js/map.js", "js/store.js", "js/ui.js", "js/web.js", "js/pwa.js", "manifest.webmanifest", "vendor/icons.css", "icons/icon-192.png", "icons/icon-512.png"];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).catch(() => {}).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.pathname.includes('/api/')) return;
  e.respondWith(fetch(e.request).then(r => {
    if (r.ok) { const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); }
    return r;
  }).catch(() => caches.match(e.request, { ignoreSearch: true })));
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const url = (e.notification.data && e.notification.data.url) || 'ilova.html#notif';
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(ws => {
    const w = ws.find(x => x.url.includes('ilova.html'));
    if (w) { w.navigate(url).catch(() => {}); return w.focus(); }
    return self.clients.openWindow(url);
  }));
});
