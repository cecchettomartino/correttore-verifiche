/* © 2026 Martino Cecchetto. Tutti i diritti riservati.
   Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA. */
/*
  Correttore Verifiche — service worker v1.35.0
  Mette in cache i file dell'app per farla funzionare offline.
  Strategia: risponde subito dalla cache e intanto scarica la versione
  aggiornata (visibile alla riapertura successiva).
  Non tocca i dati dell'utente, che stanno in localStorage.
*/
const CACHE = 'correttore-v1.35.0';
/* Appoggio temporaneo del file ricevuto da «Condividi»: il nome non inizia per 'correttore-', così non viene
   eliminato agli aggiornamenti. Stessi nomi in index.html, che legge e cancella. */
const CACHE_CONDIVISO = 'condivisione-correttore';
const CHIAVE_CONDIVISO = './file-condiviso';

/* Riceve il file condiviso (resta sul dispositivo, nulla va in rete) e riapre l'app. */
async function riceviCondivisione(req) {
  try {
    await caches.delete(CACHE_CONDIVISO);
    const file = (await req.formData()).get('backup');
    if (file && typeof file.text === 'function') {
      const cache = await caches.open(CACHE_CONDIVISO);
      await cache.put(CHIAVE_CONDIVISO, new Response(await file.text()));
    }
  } catch (e) {
    console.warn('Condivisione non ricevuta', e);
  }
  return Response.redirect('./?condiviso=1', 303);
}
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
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (req.method === 'POST' && url.pathname === new URL('./condividi', self.location).pathname) {
    evento.respondWith(riceviCondivisione(req));
    return;
  }
  if (req.method !== 'GET') return;
  evento.respondWith(
    caches.open(CACHE).then(cache =>
      cache.match(req, { ignoreSearch: true }).then(inCache => {
        const daRete = fetch(req)
          .then(risp => { if (risp && risp.ok && !url.search) cache.put(req, risp.clone()); return risp; })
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
