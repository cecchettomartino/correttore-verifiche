/* Service worker della beta: cache propria, per l'uso offline. Non tocca i dati. */
const CACHE = 'registro-beta-2.0.0-beta.1';
const FILE_APP = ['./', './index.html', './archivio.js'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILE_APP.map(u => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(k => Promise.all(k.filter(x => x.startsWith('registro-beta-') && x !== CACHE).map(x => caches.delete(x))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;
  e.respondWith(caches.open(CACHE).then(async cache => {
    const inCache = await cache.match(req, { ignoreSearch: true });
    const daRete = fetch(req).then(r => { if (r.ok) cache.put(req, r.clone()); return r; });
    if (!inCache) return daRete;
    e.waitUntil(daRete.catch(() => {}));
    return inCache;
  }));
});
