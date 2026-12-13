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

let ok = 0;
function test(nome, fn) {
  try { fn(); ok++; } catch (e) { console.error('✗ ' + nome + '\n  ' + e.message); process.exitCode = 1; }
}

const file = fs.readdirSync(cartella).filter(f => f.endsWith('.json'));
test('ci sono i backup delle versioni precedenti', () => assert.ok(file.length >= 8, String(file.length)));
file.forEach(f => {
  test(f + ': si legge senza perdere nulla, anche al secondo salvataggio', () => {
    const vecchio = JSON.parse(fs.readFileSync(path.join(cartella, f), 'utf8'));
    const letto = semplice(L.migraDb(semplice(vecchio)));
    assert.deepStrictEqual(persi(vecchio, letto), []);
    assert.deepStrictEqual(semplice(L.migraDb(semplice(letto))), letto);
  });
});
test('i dati finti di oggi sono tutti riconosciuti', () => assert.deepStrictEqual(persi(finti(), semplice(L.migraDb(finti()))), []));
test('il controllo si accorge di una perdita', () => assert.deepStrictEqual(persi({ a: [{ b: 1, c: 2 }] }, { a: [{ b: 1 }] }), ['db.a.0.c']));

console.log('dati: ' + ok + ' test superati' + (process.exitCode ? ' (con errori)' : ''));
