/*
  Correttore Verifiche — service worker v1.11.1
  Mette in cache i file dell'app per farla funzionare offline.
  Strategia: risponde subito dalla cache e intanto scarica la versione
  aggiornata (visibile alla riapertura successiva).
  Non tocca i dati dell'utente, che stanno in localStorage.
*/
const CACHE = 'correttore-v1.11.1';
const FILE_APP = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png', './icon-maskable-512.png'];

self.addEventListener('install', evento => {
  evento.waitUntil(caches.open(CACHE).then(c => c.addAll(FILE_APP.map(u => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', evento => {
  evento.waitUntil(
    caches.keys()
      .then(chiavi => Promise.all(chiavi.filter(k => k.startsWith('correttore-') && k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', evento => {
  const req = evento.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;
  evento.respondWith(
    caches.open(CACHE).then(cache =>
      cache.match(req, { ignoreSearch: true }).then(inCache => {
        const daRete = fetch(req)
          .then(risp => { if (risp && risp.ok) cache.put(req, risp.clone()); return risp; })
          .catch(() => inCache || Response.error());
        if (inCache) {
          evento.waitUntil(daRete.catch(() => {}));
          return inCache;
        }
        return daRete;
      })
    )
  );
});
