/*
  Test della logica pura di index.html (senza browser).
  Uso:  node tests/test_logica.js [percorso/index.html]
  Estrae lo <script> della pagina e lo esegue in una sandbox senza "document",
  così parte solo la logica (l'avvio dell'interfaccia viene saltato).
*/
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const assert = require('assert');

const file = process.argv[2] || path.join(__dirname, '..', 'index.html');
const html = fs.readFileSync(file, 'utf8');
const script = html.match(/<script>([\s\S]*)<\/script>/)[1];
const ctx = { console, Intl, Date, Math, JSON };
vm.createContext(ctx);
vm.runInContext(script + '\n;this.__esporta = { VERSIONE, fasciaVoto, testoVotoParziale, rigaVisibile, alternaFiltro, filtroAttivo, completiVisibili, tipiDellaVerifica, nuovoDb, migraDb, parseElencoStudenti, unisciStudenti, classiDi, studentiDiClasse, rigaDi, righeCorrezione, statoStudente, calcolaVoto, formatta2, votoQuarti, costruisciVista, esportaLargo, esportaLungo, avanzamento, studentiSenzaEsercizi, serveBackup, esc, nEsercizi, idValido };', ctx);
const L = ctx.__esporta;

let ok = 0;
function test(nome, fn) {
  try { fn(); ok++; } catch (e) { console.error('✗ ' + nome + '\n  ' + e.message); process.exitCode = 1; }
}

function dbProva() {
  const db = L.nuovoDb();
  const { studenti } = L.parseElencoStudenti('Cognome\tNome\tClasse\tDSA\nRossi\tMario\t3b\t\nBianchi\tAnna\t3B\tsì\nVerdi\tLuca\t3B\tx\nNeri\tGiulia\t4A\t');
  L.unisciStudenti(db, studenti);
  const ver = { id: 'v1', classe: '3B', data: '2026-12-01', argomento: 'Equazioni', esercizi: { t_norm: 4, t_dsa: 3, t_rec: 2 }, righe: {} };
  db.verifiche.push(ver);
  return { db, ver };
}

test('versione nel formato X.Y.Z', () => assert.match(L.VERSIONE, /^\d+\.\d+\.\d+$/));

test('parse elenco: intestazione saltata, classe maiuscola, DSA', () => {
  const r = L.parseElencoStudenti('Cognome\tNome\tClasse\tDSA\nRossi\tMario\t3b\t\nBianchi\tAnna\t3B\tsì\nriga sbagliata\n');
  assert.strictEqual(r.studenti.length, 2);
  assert.strictEqual(r.studenti[0].classe, '3B');
  assert.strictEqual(r.studenti[0].dsa, false);
  assert.strictEqual(r.studenti[1].dsa, true);
  assert.deepStrictEqual(Array.from(r.scartate), [4]);
});

test('parse elenco: intestazione dopo righe vuote saltata', () => {
  const r = L.parseElencoStudenti('\n\nCognome\tNome\tClasse\nRossi\tMario\t3B');
  assert.strictEqual(r.studenti.length, 1);
  assert.strictEqual(r.studenti[0].cognome, 'Rossi');
});

test('unisci: niente duplicati, aggiorna DSA', () => {
  const { db } = dbProva();
  const r = L.unisciStudenti(db, [{ cognome: 'rossi', nome: 'mario', classe: '3B', dsa: true }, { cognome: 'Gialli', nome: 'Ugo', classe: '3B', dsa: false }]);
  assert.strictEqual(r.aggiunti, 1);
  assert.strictEqual(r.aggiornati, 1);
  assert.strictEqual(db.studenti.length, 5);
});

test('classi ordinate', () => {
  const { db } = dbProva();
  assert.deepStrictEqual(Array.from(L.classiDi(db)), ['3B', '4A']);
});

test('tipo predefinito: DSA per studenti DSA', () => {
  const { db, ver } = dbProva();
  const anna = db.studenti.find(s => s.nome === 'Anna');
  const mario = db.studenti.find(s => s.nome === 'Mario');
  assert.strictEqual(L.rigaDi(db, ver, anna).tipo, 't_dsa');
  assert.strictEqual(L.rigaDi(db, ver, mario).tipo, 't_norm');
});

test('righe di correzione: n esercizi per tipo, assenti esclusi', () => {
  const { db, ver } = dbProva();
  // Bianchi DSA 3 + Rossi 4 + Verdi DSA 3 = 10
  assert.strictEqual(L.righeCorrezione(db, ver).length, 10);
  const verdi = db.studenti.find(s => s.cognome === 'Verdi');
  L.rigaDi(db, ver, verdi).assente = true;
  assert.strictEqual(L.righeCorrezione(db, ver).length, 7);
});

test('formula voto: 0,9 × media + 1', () => {
  assert.strictEqual(L.calcolaVoto(40, 4), 10);
  assert.ok(Math.abs(L.calcolaVoto(4, 4) - 1.9) < 1e-9);
  assert.ok(Math.abs(L.calcolaVoto(26, 4) - 6.85) < 1e-9);
  assert.strictEqual(L.calcolaVoto(5, 0), null);
});

test('formatta con due decimali e virgola', () => {
  assert.strictEqual(L.formatta2(6.85), '6,85');
  assert.strictEqual(L.formatta2(10), '10,00');
  assert.strictEqual(L.formatta2(6.005), '6,01');
  assert.strictEqual(L.formatta2(null), '');
});

test('voto a quarti', () => {
  const casi = [[6, '6'], [6.1, '6'], [6.13, '6+'], [6.25, '6+'], [6.5, '6½'], [6.75, '7-'], [6.85, '7-'], [6.88, '7'],
    [5.75, '6-'], [5.25, '5+'], [1.9, '2'], [10, '10'], [9.8, '10-'], [4.4, '4½']];
  casi.forEach(([v, atteso]) => assert.strictEqual(L.votoQuarti(v), atteso, v + ' → ' + L.votoQuarti(v)));
  assert.strictEqual(L.votoQuarti(null), '');
});

test('fascia di colore del voto (dal voto al successivo meno)', () => {
  const casi = [[5, 5], [5.25, 5], [5.5, 5], [5.75, 5], [5.8, 5], [5.9, 6], [6, 6], [6.74, 6], [6.75, 6], [6.88, 7],
    [4.3, 4], [1.9, 2], [10, 10], [9.8, 9]];
  casi.forEach(([v, f]) => assert.strictEqual(L.fasciaVoto(v), f, v + ' → ' + L.fasciaVoto(v)));
  assert.strictEqual(L.fasciaVoto(null), null);
});

test('stato studente: voto solo se completo', () => {
  const { db, ver } = dbProva();
  const mario = db.studenti.find(s => s.nome === 'Mario');
  const r = L.rigaDi(db, ver, mario);
  r.punti = [7, 6, 8];
  let s = L.statoStudente(db, ver, mario);
  assert.strictEqual(s.totale, 21);
  assert.strictEqual(s.completo, false);
  assert.strictEqual(s.voto, null);
  r.punti[3] = 5;
  s = L.statoStudente(db, ver, mario);
  assert.strictEqual(s.completo, true);
  assert.strictEqual(L.formatta2(s.voto), '6,85');
});

test('voto provvisorio: mancanti contano 1', () => {
  const { db, ver } = dbProva();
  const mario = db.studenti.find(s => s.nome === 'Mario');
  const r = L.rigaDi(db, ver, mario);
  let s = L.statoStudente(db, ver, mario);
  assert.strictEqual(s.votoParziale, null);
  assert.strictEqual(L.testoVotoParziale(s), '');
  r.punti = [7, 6, 8];
  s = L.statoStudente(db, ver, mario);
  // (7+6+8+1) = 22 → 0,9 × 22/4 + 1 = 5,95
  assert.strictEqual(L.formatta2(s.votoParziale), '5,95');
  assert.strictEqual(s.totaleParziale, 22);
  assert.strictEqual(s.totale, 21);
  assert.strictEqual(s.voto, null);
  assert.strictEqual(L.testoVotoParziale(s), 'provv. 5,95 (6)');
  r.punti[3] = 5;
  s = L.statoStudente(db, ver, mario);
  assert.strictEqual(s.votoParziale, s.voto);
  assert.strictEqual(L.testoVotoParziale(s), '6,85 (7-)');
});

test('voto provvisorio: assente senza voto', () => {
  const { db, ver } = dbProva();
  const mario = db.studenti.find(s => s.nome === 'Mario');
  const r = L.rigaDi(db, ver, mario);
  r.punti = [7];
  r.assente = true;
  assert.strictEqual(L.statoStudente(db, ver, mario).votoParziale, null);
});

test('filtro: tipi, studenti ed esercizi nascosti', () => {
  const { db, ver } = dbProva();
  assert.strictEqual(L.filtroAttivo(ver), false);
  L.alternaFiltro(ver, 'tipi', 't_norm', true);
  let v = L.costruisciVista(db, ver, 'studente', 'cognome', 1);
  assert.deepStrictEqual(Array.from(v.map(g => g.label)), ['Bianchi Anna', 'Verdi Luca']);
  L.alternaFiltro(ver, 'esercizi', 2, true);
  v = L.costruisciVista(db, ver, 'studente', 'cognome', 1);
  assert.strictEqual(v[0].keys.length, 2);
  const anna = db.studenti.find(s => s.nome === 'Anna');
  L.alternaFiltro(ver, 'studenti', anna.id, true);
  L.alternaFiltro(ver, 'studenti', anna.id, true); // nessun doppione
  assert.strictEqual(ver.filtro.studenti.length, 1);
  assert.strictEqual(L.costruisciVista(db, ver, 'studente', 'cognome', 1).length, 1);
  L.alternaFiltro(ver, 'tipi', 't_norm', false);
  assert.strictEqual(L.filtroAttivo(ver), true);
  // l'avanzamento totale non dipende dal filtro
  assert.strictEqual(L.avanzamento(db, ver).totale, 10);
});

test('filtro: completi tra le righe visibili', () => {
  const { db, ver } = dbProva();
  const anna = db.studenti.find(s => s.nome === 'Anna');
  const mario = db.studenti.find(s => s.nome === 'Mario');
  L.rigaDi(db, ver, anna).punti = [5, 6, 7];
  L.rigaDi(db, ver, mario).punti = [8, 8, 8];
  let c = L.completiVisibili(db, ver);
  assert.deepStrictEqual(Array.from(c.studenti), [anna.id]);
  assert.deepStrictEqual(Array.from(c.esercizi), []);
  L.alternaFiltro(ver, 'esercizi', 3, true); // Es.4 nascosto: Mario diventa completo
  c = L.completiVisibili(db, ver);
  assert.ok(c.studenti.includes(mario.id));
});

test('filtro: solo righe da correggere', () => {
  const { db, ver } = dbProva();
  const anna = db.studenti.find(s => s.nome === 'Anna');
  const mario = db.studenti.find(s => s.nome === 'Mario');
  L.rigaDi(db, ver, anna).punti = [5, 6, 7];
  L.rigaDi(db, ver, mario).punti = [8];
  assert.strictEqual(L.filtroAttivo(ver), false); // crea il filtro vuoto
  ver.filtro.soloDaCorreggere = true;
  assert.strictEqual(L.filtroAttivo(ver), true);
  const v = L.costruisciVista(db, ver, 'studente', 'cognome', 1);
  assert.deepStrictEqual(Array.from(v.map(g => g.label)), ['Rossi Mario', 'Verdi Luca']);
  assert.strictEqual(v[0].keys.length, 3);
  // chi è completo si calcola ignorando "solo da correggere"
  assert.deepStrictEqual(Array.from(L.completiVisibili(db, ver).studenti), [anna.id]);
});

test('tipi della verifica con conteggio studenti', () => {
  const { db, ver } = dbProva();
  const t = L.tipiDellaVerifica(db, ver);
  assert.deepStrictEqual(Array.from(t.map(x => x.nome + ':' + x.studenti)), ['Normale:1', 'DSA:2']);
});

test('migra: filtro normalizzato e conservato', () => {
  const { db, ver } = dbProva();
  ver.filtro = { tipi: ['t_dsa', 'x"y'], studenti: ['abc', 'abc'], esercizi: [1, -1, 99, 'z'] };
  const m = L.migraDb(JSON.parse(JSON.stringify(db)));
  assert.deepStrictEqual(JSON.parse(JSON.stringify(m.verifiche[0].filtro)), { tipi: ['t_dsa'], studenti: ['abc'], esercizi: [1], soloDaCorreggere: false });
  delete ver.filtro;
  const m2 = L.migraDb(JSON.parse(JSON.stringify(db)));
  assert.deepStrictEqual(JSON.parse(JSON.stringify(m2.verifiche[0].filtro)), { tipi: [], studenti: [], esercizi: [], soloDaCorreggere: false });
});

test('punteggi fuori range ignorati', () => {
  const { db, ver } = dbProva();
  const mario = db.studenti.find(s => s.nome === 'Mario');
  L.rigaDi(db, ver, mario).punti = [0, 11, 'x', 5];
  const s = L.statoStudente(db, ver, mario);
  assert.strictEqual(s.corretti, 1);
});

test('vista per studente: studenti in ordine alfabetico, esercizi in ordine', () => {
  const { db, ver } = dbProva();
  const v = L.costruisciVista(db, ver, 'studente', 'cognome', 1);
  assert.deepStrictEqual(Array.from(v.map(g => g.label)), ['Bianchi Anna', 'Rossi Mario', 'Verdi Luca']);
  assert.deepStrictEqual(Array.from(v[1].keys.map(k => k.split('|')[1])), ['0', '1', '2', '3']);
});

test('vista per esercizio: Es.4 solo per chi ha 4 esercizi', () => {
  const { db, ver } = dbProva();
  const v = L.costruisciVista(db, ver, 'esercizio', 'cognome', 1);
  assert.deepStrictEqual(Array.from(v.map(g => g.label)), ['Esercizio 1', 'Esercizio 2', 'Esercizio 3', 'Esercizio 4']);
  assert.strictEqual(v[0].keys.length, 3);
  assert.strictEqual(v[3].keys.length, 1);
});

test('ordine inverso: gruppi studente Z→A', () => {
  const { db, ver } = dbProva();
  const v = L.costruisciVista(db, ver, 'studente', 'cognome', -1);
  assert.strictEqual(v[0].label, 'Verdi Luca');
});

test('raggruppa per punteggio: "Da correggere" per primo', () => {
  const { db, ver } = dbProva();
  const mario = db.studenti.find(s => s.nome === 'Mario');
  L.rigaDi(db, ver, mario).punti = [5, 8];
  const v = L.costruisciVista(db, ver, 'punteggio', 'cognome', 1);
  assert.deepStrictEqual(Array.from(v.map(g => g.label)), ['Da correggere', 'Punteggio 5', 'Punteggio 8']);
});

test('raggruppa per tipo con recupero DSA personalizzato', () => {
  const { db, ver } = dbProva();
  ver.esercizi.t_recdsa = 2;
  const anna = db.studenti.find(s => s.nome === 'Anna');
  L.rigaDi(db, ver, anna).tipo = 't_recdsa';
  const v = L.costruisciVista(db, ver, 'tipo', 'cognome', 1);
  assert.deepStrictEqual(Array.from(v.map(g => g.label)), ['Normale', 'DSA', 'Recupero DSA']);
  assert.strictEqual(v[2].keys.length, 2);
});

test('studenti con tipo senza esercizi segnalati', () => {
  const { db, ver } = dbProva();
  delete ver.esercizi.t_dsa;
  assert.strictEqual(L.studentiSenzaEsercizi(db, ver).length, 2);
});

test('esportazione larga: intestazione e voto', () => {
  const { db, ver } = dbProva();
  const mario = db.studenti.find(s => s.nome === 'Mario');
  L.rigaDi(db, ver, mario).punti = [7, 6, 8, 5];
  const righe = L.esportaLargo(db, ver).split('\n');
  assert.strictEqual(righe[0], 'Cognome\tNome\tClasse\tTipo\tEs1\tEs2\tEs3\tEs4\tTotale\tVoto\tVoto (quarti)');
  const rm = righe.find(r => r.startsWith('Rossi'));
  assert.strictEqual(rm, 'Rossi\tMario\t3B\tNormale\t7\t6\t8\t5\t26\t6,85\t7-');
  assert.strictEqual(righe.length, 4);
});

test('esportazione larga: assente', () => {
  const { db, ver } = dbProva();
  const verdi = db.studenti.find(s => s.cognome === 'Verdi');
  L.rigaDi(db, ver, verdi).assente = true;
  const rv = L.esportaLargo(db, ver).split('\n').find(r => r.startsWith('Verdi'));
  assert.ok(rv.includes('\tassente\t'));
});

test('esportazione lunga: una riga per esercizio', () => {
  const { db, ver } = dbProva();
  const righe = L.esportaLungo(db, ver).split('\n');
  assert.strictEqual(righe.length, 11);
  assert.strictEqual(righe[1].split('\t')[0], '01/12/2026');
});

test('esportazione: tabulazioni nei testi rimosse', () => {
  const { db, ver } = dbProva();
  ver.argomento = 'A\tB';
  assert.ok(L.esportaLungo(db, ver).split('\n')[1].split('\t').length === 8);
});

test('migra: backup valido e non valido', () => {
  const { db } = dbProva();
  const copia = L.migraDb(JSON.parse(JSON.stringify(db)));
  assert.strictEqual(copia.studenti.length, 4);
  assert.throws(() => L.migraDb({ foo: 1 }));
  assert.throws(() => L.migraDb(Object.assign({}, db, { schema: 99 })));
});

test('migra: id ostili rifiutati (XSS, __proto__, duplicati)', () => {
  const base = () => JSON.parse(JSON.stringify(dbProva().db));
  let o = base(); o.studenti[0].id = 'x"><img src=x onerror=alert(1)>';
  assert.throws(() => L.migraDb(o));
  o = base(); o.studenti[0].id = '__proto__';
  assert.throws(() => L.migraDb(o));
  o = base(); o.tipi[1].id = o.tipi[0].id;
  assert.throws(() => L.migraDb(o));
  o = base(); o.verifiche[0].id = 'a|b';
  assert.throws(() => L.migraDb(o));
  o = base(); o.studenti.push(null);
  assert.throws(() => L.migraDb(o));
  assert.strictEqual(L.idValido('t_norm'), true);
  assert.strictEqual(L.idValido('constructor'), false);
});

test('migra: campi malformati normalizzati senza bloccare l\'app', () => {
  const { db } = dbProva();
  const o = JSON.parse(JSON.stringify(db));
  const mario = o.studenti.find(s => s.nome === 'Mario');
  o.verifiche[0].righe = { [mario.id]: 5, altro: { tipo: 't_norm', punti: 'xx' } };
  o.verifiche[0].esercizi = 'abc';
  o.studenti[3].classe = 4;
  o.ultimoBackup = 'non una data';
  o.ui = { dir: 'x', gruppo: '<b>', tab: 'correzione' };
  const m = L.migraDb(o);
  const v = m.verifiche[0];
  assert.deepStrictEqual(Object.keys(v.righe), ['altro']);
  assert.ok(Array.isArray(v.righe.altro.punti));
  assert.deepStrictEqual(Object.keys(v.esercizi), []);
  assert.strictEqual(m.studenti[3].classe, '4');
  assert.strictEqual(m.ultimoBackup, null);
  assert.strictEqual(m.ui.dir, 1);
  assert.strictEqual(m.ui.gruppo, 'studente');
  assert.strictEqual(m.ui.tab, 'correzione');
  // le funzioni di calcolo non devono più andare in errore
  v.esercizi = { t_norm: 2 };
  assert.strictEqual(L.righeCorrezione(m, v).length, 2); // solo Rossi (Normale): i DSA hanno 0 esercizi
});

test('migra: "__proto__" in cima al file non cambia il prototipo', () => {
  const { db } = dbProva();
  const o = JSON.parse(JSON.stringify(db).replace('{', '{"__proto__":{"inquinato":1},'));
  const m = L.migraDb(o);
  assert.strictEqual(m.inquinato, undefined);
  assert.strictEqual(Object.getPrototypeOf(m), Object.getPrototypeOf(L.nuovoDb()));
});

test('migra: tipo predefinito mancante corretto', () => {
  const { db } = dbProva();
  const o = JSON.parse(JSON.stringify(db));
  o.tipoDefault = 'inesistente';
  assert.strictEqual(L.migraDb(o).tipoDefault, 't_norm');
});

test('promemoria backup', () => {
  const { db, ver } = dbProva();
  assert.strictEqual(L.serveBackup(db, new Date()), false);
  ver.righe.x = { tipo: 't_norm', assente: false, punti: [5] };
  assert.strictEqual(L.serveBackup(db, new Date()), true);
  db.ultimoBackup = new Date().toISOString();
  assert.strictEqual(L.serveBackup(db, new Date()), false);
});

test('escape HTML', () => {
  assert.strictEqual(L.esc('<b>"x"&\'</b>'), '&lt;b&gt;&quot;x&quot;&amp;&#39;&lt;/b&gt;');
});

console.log(ok + ' test superati' + (process.exitCode ? ' (con errori)' : ''));
