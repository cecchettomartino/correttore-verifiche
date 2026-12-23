/* Archivio della beta su IndexedDB: i dati correnti e le ultime copie di sicurezza.
   I dati sono un testo JSON con il proprio numero di schema, controllato dall'app. */
'use strict';
const Archivio = (() => {
  const NOME = 'registro-beta', MAX_COPIE = 3;
  let apertura = null;

  function apri() {
    if (!apertura) apertura = new Promise((ok, no) => {
      const r = indexedDB.open(NOME, 1);
      r.onupgradeneeded = () => {
        r.result.createObjectStore('dati');
        r.result.createObjectStore('copie', { autoIncrement: true });
      };
      r.onsuccess = () => ok(r.result);
      r.onerror = () => no(r.error);
    });
    return apertura;
  }

  /* Esegue un'operazione e risponde solo a transazione conclusa. */
  async function esegui(store, modo, operazione) {
    const base = await apri();
    return new Promise((ok, no) => {
      const t = base.transaction(store, modo), r = operazione(t.objectStore(store));
      t.oncomplete = () => ok(r && r.result);
      t.onerror = t.onabort = () => no(t.error);
    });
  }

  async function copia(testo, motivo) {
    await esegui('copie', 'readwrite', s => s.add({ testo, motivo, quando: new Date().toISOString() }));
    const chiavi = await esegui('copie', 'readonly', s => s.getAllKeys());
    for (const k of chiavi.slice(0, -MAX_COPIE)) await esegui('copie', 'readwrite', s => s.delete(k));
  }

  return {
    leggi: () => esegui('dati', 'readonly', s => s.get('corrente')),
    scrivi: testo => esegui('dati', 'readwrite', s => s.put(testo, 'corrente')),
    copie: async () => (await esegui('copie', 'readonly', s => s.getAll())).reverse(),
    copia,
  };
})();
