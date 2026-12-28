/* © 2026 Martino Cecchetto. Tutti i diritti riservati.
   Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA. */
/*
  Crea un backup FINTO nel formato di una versione dell'app, per le prove di compatibilità (tests/test_dati.js).
  Uso:  git show <commit>:index.html > /tmp/v.html && node tests/genera_dati_vecchi.js /tmp/v.html
  Il file nasce in tests/dati_vecchi/vX.Y.Z.json passando i dati finti dalla migraDb di quella versione, che tiene solo
  i campi che conosce. I file già presenti NON si rigenerano e non si modificano mai: sono la memoria dei formati usati.
  Quando una versione aggiunge un campo: aggiungilo ai dati finti qui sotto e crea il file della nuova versione.
*/
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');

const JPEG = 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCAAIABADASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwCxRRRXYch//9k=';
const finti = () => ({
  schema: 1,
  studenti: [
    { id: 's1', cognome: 'Alfa', nome: 'Finto', classe: '1Z', etichette: [] },
    { id: 's2', cognome: 'Beta', nome: 'Finto', classe: '1Z', etichette: ['e1'] },
    { id: 's3', cognome: 'Gamma', nome: 'Finto', classe: '2Z', etichette: [] },
  ],
  tipi: [{ id: 't_norm', nome: 'Normale' }, { id: 't_dsa', nome: 'DSA' }],
  tipoDefault: 't_norm',
  etichette: [{ id: 'e1', nome: 'Etichetta finta', tipoId: 't_dsa' }], formula: 'media',
  proposte: { s1: { '1° Trimestre': 7, '2° Pentamestre': 8 } },
  verifiche: [
    { id: 'v_test', classe: '1Z', data: '2026-11-20', argomento: 'Test finto', prova: 'test', esercizi: { t_norm: 3 },
      test: { valeCome: 'orale', chiave: { t_norm: [{ t: 'vf', n: 2, ok: 'V', p: 1 }, { t: 'sm', n: 4, ok: 'C', p: 2 }, { t: 'vf', n: 2, ok: 'F', p: 1 }] } },
      righe: { s1: { tipo: 't_norm', assente: false, punti: [], risposte: ['V', 'B', '-'] } } },
    { id: 'v1', classe: '1Z', data: '2026-10-05', argomento: 'Argomento finto', esercizi: { t_norm: 3, t_dsa: 2 },
      righe: {
        s1: { tipo: 't_norm', assente: false, punti: [9, 7, 10], chip: { 0: ['c1'] }, nota: 'Nota finta' },
        s2: { tipo: 't_dsa', assente: true, punti: [] },
      },
      filtro: { tipi: ['t_norm'], studenti: ['s1'], esercizi: [0], soloDaCorreggere: true, chip: 'c1' },
      titoloStampa: 'Titolo finto', provaCartellina: 'Prova finta', periodo: '1° Trimestre', consegna: '2026-10-12',
      tipologie: { 0: 'calcolo' }, pesi: { t_norm: [2, 1, 1] }, formula: 'media * 0,9 + 1', dateTipi: { t_dsa: '2026-10-07' }, bloccata: true },
    { id: 'v2', classe: '1Z', data: '2026-11-09', argomento: '', esercizi: {}, prova: 'orale', interrogandi: ['s1'],
      righe: { s1: { tipo: 't_norm', assente: false, punti: [], orale: { rifiuto: false, p: [4, 3.5], data: '2026-10-08' }, nota: 'Nota orale finta' },
        s2: { tipo: 't_dsa', assente: false, punti: [], orale: { rifiuto: true, p: [] } } } },
  ],
  ultimoBackup: '2026-11-10T08:00:00.000Z', ultimaModifica: '2026-11-10T07:00:00.000Z', scambio: 'abc123',
  stampa: { intestazione: 'Intestazione finta', voto: 'entrambi', firma: true, formato: 'a5', taglio: false, osservazioni: true },
  griglia: [{ punti: '9-10', voci: ['Testo finto alto'] }, { punti: '6', voci: ['Testo finto medio'] }],
  cartellina: { immagine: JPEG, dirigente: 'Persona Finta', insegnante: 'Altra Finta', as: '2026/27', titolo: 'TITOLO FINTO' },
  opzioni: { chip: true, noteChip: true, pesi: true },
  chip: [{ id: 'c1', nome: 'segno', tipologie: ['calcolo'] }, { id: 'c2', nome: 'metodo' }],
  grigliaOrale: { rifiuto: { punti: 2, testo: 'Rifiuto finto' }, indicatori: [
    { nome: 'Primo', descrizione: 'Descrizione finta', voci: [{ punti: 5, testo: 'alto finto' }, { punti: 2, testo: 'basso finto' }] },
    { nome: 'Secondo', descrizione: '', voci: [{ punti: 5, testo: 'alto finto' }, { punti: 1, testo: 'basso finto' }] } ] },
  grigliaNomi: { scritto: 'Griglia A', orale: 'Griglia A' },
  grigliaAltre: {
    scritto: [{ id: 'g_s1', nome: 'Griglia B', contenuto: [{ punti: '6-10', voci: ['Testo finto B'] }] }],
    orale: [{ id: 'g_o1', nome: 'Griglia B', contenuto: { rifiuto: null, indicatori: [
      { nome: 'Primo', descrizione: '', voci: [{ punti: 6, testo: 'alto finto B' }, { punti: 3, testo: 'basso finto B' }] },
      { nome: 'Secondo', descrizione: '', voci: [{ punti: 4, testo: 'alto finto B' }, { punti: 1, testo: 'basso finto B' }] } ] } }] },
  ui: { promOre: 3, tab: 'riepilogo', verificaId: 'v1', gruppo: 'studente', ordine: 'cognome', dir: -1, avanza: false,
    sezioni: { 'ver:1Z': true }, riepilogo: { c_1Z: 'v1' }, confronto: { scritto: 'g_s1', orale: 'g_o1' } },
});

function carica(file) {
  const script = fs.readFileSync(file, 'utf8').match(/<script>([\s\S]*)<\/script>/)[1];
  const ctx = { console, Intl, Date, Math, JSON, atob: s => Buffer.from(String(s), 'base64').toString('latin1') };
  vm.createContext(ctx);
  vm.runInContext(script + '\n;this.__e = { VERSIONE, migraDb, testoBackup: typeof testoBackup === "function" ? testoBackup : (db => JSON.stringify(db, null, 1)) };', ctx);
  return ctx.__e;
}

module.exports = { finti, carica };
if (require.main === module) {
  const L = carica(process.argv[2]);
  const out = path.join(__dirname, 'dati_vecchi', 'v' + L.VERSIONE + '.json');
  if (fs.existsSync(out)) { console.error('Esiste già, non si rigenera: ' + out); process.exit(1); }
  const db = L.migraDb(finti());
  fs.writeFileSync(out, L.testoBackup(db, db.ultimoBackup) + '\n');
  console.log('creato ' + out);
}
