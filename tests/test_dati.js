/* © 2026 Martino Cecchetto. Tutti i diritti riservati.
   Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA. */
/*
  Compatibilità dei dati: i backup (finti) creati dalle versioni precedenti devono essere letti dall'app attuale
  senza perdere nulla. Va superato PRIMA di ogni pubblicazione: se fallisce non si pubblica e lo si dice.
  Uso:  node tests/test_dati.js [percorso/index.html]
*/
'use strict';
const fs = require('fs'), path = require('path'), assert = require('assert');
const { finti, carica } = require('./genera_dati_vecchi');

const L = carica(process.argv[2] || path.join(__dirname, '..', 'index.html'));
const cartella = path.join(__dirname, 'dati_vecchi');
const semplice = x => JSON.parse(JSON.stringify(x));

/* Elenco dei valori di "vecchio" che in "nuovo" mancano o sono cambiati (i campi in più sono ammessi). */
function persi(vecchio, nuovo, dove = 'db', out = []) {
  if (vecchio === null || typeof vecchio !== 'object') { if (vecchio !== nuovo) out.push(dove); return out; }
  if (nuovo === null || typeof nuovo !== 'object' || Array.isArray(vecchio) !== Array.isArray(nuovo) ||
      (Array.isArray(vecchio) && vecchio.length !== nuovo.length)) { out.push(dove); return out; }
  Object.keys(vecchio).forEach(k => persi(vecchio[k], nuovo[k], dove + '.' + k, out));
  return out;
}

/* Cambi di formato voluti: il vecchio dato non resta dov'era ma il suo contenuto si ritrova altrove. */
function convertito(vecchio) {
  const v = semplice(vecchio);
  if (v.cartellina) delete v.cartellina.materia;   // 1.12.0-1.12.1: solo la materia, ora nel titolo (test dedicato)
  (v.studenti || []).forEach(s => { delete s.dsa; });   // 1.31.0: diventa un'etichetta (controllata sotto)
  delete v.tipoDefaultDsa;
  return v;
}

let ok = 0;
function test(nome, fn) {
  try { fn(); ok++; } catch (e) { console.error('✗ ' + nome + '\n  ' + e.message); process.exitCode = 1; }
}

const file = fs.readdirSync(cartella).filter(f => f.endsWith('.json'));
test('ci sono i backup delle versioni precedenti', () => assert.ok(file.length >= 34, String(file.length)));
file.forEach(f => {
  test(f + ': si legge senza perdere nulla, anche al secondo salvataggio', () => {
    const vecchio = JSON.parse(fs.readFileSync(path.join(cartella, f), 'utf8'));
    const letto = semplice(L.migraDb(semplice(vecchio)));
    assert.deepStrictEqual(persi(convertito(vecchio), letto), []);
    assert.deepStrictEqual(semplice(L.migraDb(semplice(letto))), letto);
    (vecchio.studenti || []).filter(s => s.dsa).forEach(s => {
      const e = letto.etichette.find(x => x.tipoId === vecchio.tipoDefaultDsa);
      assert.ok(e && letto.studenti.find(x => x.id === s.id).etichette.includes(e.id), 'contrassegno perso: ' + s.id);
    });
  });
});
test('i dati finti di oggi sono tutti riconosciuti', () => assert.deepStrictEqual(persi(finti(), semplice(L.migraDb(finti()))), []));
test('1.12.0-1.12.1: la materia scritta diventa il titolo della cartellina', () => {
  const db = finti();
  db.cartellina = { immagine: '', dirigente: '', insegnante: '', as: '', materia: 'Fisica' };
  assert.strictEqual(L.migraDb(db).cartellina.titolo, 'PROVA SCRITTA di FISICA');
});
test('il controllo si accorge di una perdita', () => assert.deepStrictEqual(persi({ a: [{ b: 1, c: 2 }] }, { a: [{ b: 1 }] }), ['db.a.0.c']));

console.log('dati: ' + ok + ' test superati' + (process.exitCode ? ' (con errori)' : ''));
