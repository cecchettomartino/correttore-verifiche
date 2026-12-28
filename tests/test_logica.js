/* © 2026 Martino Cecchetto. Tutti i diritti riservati.
   Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA. */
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
/* atob come nel browser: errore su caratteri non base64 o lunghezza sbagliata (Buffer invece non protesta mai). */
const atobBrowser = s => {
  let t = String(s).replace(/[\t\n\f\r ]/g, '');
  if (t.length % 4 === 0) t = t.replace(/==?$/, '');
  if (t.length % 4 === 1 || /[^A-Za-z0-9+/]/.test(t)) throw new Error('InvalidCharacterError');
  return Buffer.from(t, 'base64').toString('latin1');
};
const ctx = { console, Intl, Date, Math, JSON, atob: atobBrowser };
vm.createContext(ctx);
vm.runInContext(script + '\n;this.__esporta = { VERSIONE, fasciaVoto, testoVotoParziale, rigaVisibile, alternaFiltro, filtroAttivo, completiVisibili, tipiDellaVerifica, nuovoDb, migraDb, parseElencoStudenti, unisciStudenti, classiDi, studentiDiClasse, rigaDi, righeCorrezione, statoStudente, calcolaVoto, formatta2, votoQuarti, costruisciVista, esportaLargo, esportaLungo, avanzamento, studentiSenzaEsercizi, serveBackup, esc, nEsercizi, idValido, altreVerifiche, statoInAltra, mediaComplessiva, esportaRiepilogo, analizzaImportazione, creaVerificaImportata, parsePunteggioImport, dataBreve, mediaDi, classeCellaVoto, testoMediaStudente, datiGriglie, testoVotoStampa, nomeFilePdf, normalizzaStampa, nuovaStampa, winAnsi, larghezza, aCapo, limitaRighe, pagineGriglie, documentoPdf, parseGriglia, testoGriglia, normalizzaGriglia, ordinePerTaglio, testoBackup, nomeBackup, grigliaStaNellaPagina, altezzaDescrittori, normalizzaCartellina, nuovaCartellina, periodoAutomatico, normalizzaPeriodo, periodoDellaVerifica, infoJpeg, immaginePerPdf, datiCartellina, pagineCartellina, normalizzaVerifica, PERIODI, nuovaOpzioni, normalizzaOpzioni, chipAttivi, normalizzaCatalogoChip, normalizzaChipRiga, pulisciChipOrfani, trovaChip, creaChip, rinominaChip, usoChip, eliminaChip, chipDellaCella, cellaHaChip, alternaChipCella, chipPiuUsati, confrontoChip, reportChip, esportaReportChip, testoNoteChip, opzioniStampa, normalizzaFiltro, filtroDi, corpoGriglia, MAX_CHIP, MAX_NOME_CHIP, MAX_CHIP_CELLA, normalizzaTipologieChip, normalizzaTipologieVerifica, tipologiaEsercizio, impostaTipologiaEsercizio, chipPertinente, impostaTipologieChip, tipologieUsate, MAX_TIPOLOGIE_CHIP, MAX_NOME_TIPOLOGIA, eOrale, formattaPunti, parsePuntiOrale, separaRiga, parseGrigliaOrale, testoGrigliaOrale, normalizzaGrigliaOrale, grigliaOraleOk, statoStudenteOrale, impostaPuntoOrale, impostaRifiutoOrale, azzeraOrale, avanzamentoOrale, esportaLargoOrale, esportaLungoOrale, classeOrale, normalizzaOraleRiga, normalizzaUi, infoGruppo, GRUPPI, mediaAltre, confrontaMedia, normalizzaDateTipi, dataPerTipo, formattaData, interrogandiDi, conteggioInterrogazioni, impronta, testoConfermaRipristino, rigaDi, fasciaPerPunto, impostaNota, notaDi, MAX_NOTA, righeOsservazioni, opzioniScheda, eBloccata, dispersione, sufficienti, periodoMedia, stessoPeriodo, dueperiodi, voceCorrispondente, normalizzaNomiGriglie, normalizzaAltreGriglie, aggiungiAltraGriglia, rimuoviAltraGriglia, rendiPredefinita, trovaAltraGriglia, nomeNuovaGriglia, grigliaDiConfronto, mappaPuntiOrale, corrispondenzaIndicatori, MAX_ALTRE_GRIGLIE, creaEtichetta, rinominaEtichetta, eliminaEtichetta, etichetteDi, tipoPredefinito, normalizzaPesi, pesiDi, compilaFormula, erroreFormula, normalizzaFormula, formulaConNumeri, impostaFormulaVerifica, FORMULA_PREDEFINITA, tabellaPunteggi, CHIP_PREDEFINITI, aggiungiChipPredefiniti, impostaAssenteOrale, testoPromemoria, impostaDataOrale, statoStudenteTest, impostaRisposta, normalizzaDomanda, avanzamentoTest, leggiRigaChiave, rigaChiave, copiaChiave };', ctx);
const L = ctx.__esporta;

let ok = 0;
function test(nome, fn) {
  try { fn(); ok++; } catch (e) { console.error('✗ ' + nome + '\n  ' + e.message); process.exitCode = 1; }
}

function dbProva() {
  const db = L.nuovoDb();
  db.tipi.splice(1, 0, { id: 't_dsa', nome: 'DSA' });
  db.tipi.push({ id: 't_recdsa', nome: 'Recupero DSA' });
  db.etichette = [{ id: 'e1', nome: 'DSA', tipoId: 't_dsa' }];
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
  assert.strictEqual(r.studenti[0].colonna, '');
  assert.strictEqual(r.studenti[1].colonna, 'sì');
  assert.deepStrictEqual(Array.from(r.scartate), [4]);
});

test('parse elenco: intestazione dopo righe vuote saltata', () => {
  const r = L.parseElencoStudenti('\n\nCognome\tNome\tClasse\nRossi\tMario\t3B');
  assert.strictEqual(r.studenti.length, 1);
  assert.strictEqual(r.studenti[0].cognome, 'Rossi');
});

test('unisci: niente duplicati, aggiorna DSA', () => {
  const { db } = dbProva();
  const r = L.unisciStudenti(db, [{ cognome: 'rossi', nome: 'mario', classe: '3B', colonna: 'DSA' }, { cognome: 'Gialli', nome: 'Ugo', classe: '3B', colonna: '' }]);
  assert.strictEqual(r.aggiunti, 1);
  assert.strictEqual(r.aggiornati, 1);
  assert.strictEqual(db.studenti.length, 5);
});

/* ---------- 1.31.0: etichette, pesi, formula ---------- */
const piatto = x => JSON.parse(JSON.stringify(x));
test('nuovo db: nessuna etichetta, solo i tipi Normale e Recupero', () => {
  const db = L.nuovoDb();
  assert.deepStrictEqual(piatto(db.etichette), []);
  assert.deepStrictEqual(piatto(db.tipi.map(t => t.nome)), ['Normale', 'Recupero']);
  assert.deepStrictEqual(piatto(L.migraDb(piatto(db))), piatto(db));
});
test('dati fino alla 1.30: il contrassegno diventa un\'etichetta col nome del tipo', () => {
  const m = L.migraDb({ studenti: [{ id: 'a', cognome: 'A', nome: '', classe: '1Z', dsa: true }, { id: 'b', cognome: 'B', nome: '', classe: '1Z', dsa: false }],
    verifiche: [], tipi: [{ id: 't_norm', nome: 'Normale' }, { id: 't_x', nome: 'Ridotta' }], tipoDefault: 't_norm', tipoDefaultDsa: 't_x' });
  assert.deepStrictEqual(piatto(m.etichette), [{ id: 'et_1', nome: 'Ridotta', tipoId: 't_x' }]);
  assert.deepStrictEqual(piatto(m.studenti.map(s => s.etichette)), [['et_1'], []]);
  assert.strictEqual(L.tipoPredefinito(m, m.studenti[0]), 't_x');
});
test('etichette: vale la prima con un tipo; eliminandola si torna al predefinito', () => {
  const { db } = dbProva();
  const b = L.creaEtichetta(db, 'Seconda');
  b.tipoId = 't_rec';
  const st = db.studenti.find(s => s.cognome === 'Bianchi');
  st.etichette.push(b.id);
  assert.strictEqual(L.tipoPredefinito(db, st), 't_dsa');
  L.eliminaEtichetta(db, 'e1');
  assert.strictEqual(L.tipoPredefinito(db, st), 't_rec');
  assert.strictEqual(L.creaEtichetta(db, 'seconda'), null);
});
test('elenco incollato: nomi di etichette, sì con una sola, spunta ambigua non tocca', () => {
  const { db } = dbProva();
  const riga = (cognome, colonna) => ({ cognome, nome: 'X', classe: '3B', colonna });
  let r = L.unisciStudenti(db, [riga('Uno', 'sì'), riga('Due', 'DSA, Altra')]);
  assert.deepStrictEqual(piatto(r.create), ['Altra']);
  assert.strictEqual(L.etichetteDi(db, db.studenti.find(s => s.cognome === 'Due')).length, 2);
  r = L.unisciStudenti(db, [riga('Uno', 'x')]);
  assert.strictEqual(r.ignorate, 1);
  assert.deepStrictEqual(piatto(db.studenti.find(s => s.cognome === 'Uno').etichette), ['e1']);
});
test('pesi: voto e totale pesati, uguali = come senza', () => {
  const { db, ver } = dbProva();
  const st = db.studenti.find(s => s.cognome === 'Rossi');
  L.rigaDi(db, ver, st).punti = [10, 5, 5, 5];
  assert.ok(Math.abs(L.statoStudente(db, ver, st).voto - 6.625) < 1e-9);
  ver.pesi = { t_norm: [3, 1, 1, 1] };
  const s = L.statoStudente(db, ver, st);
  assert.strictEqual(s.totale, 45);
  assert.ok(Math.abs(s.voto - (0.9 * 45 / 6 + 1)) < 1e-9);
  L.rigaDi(db, ver, st).punti = [null, 5];
  assert.strictEqual(L.statoStudente(db, ver, st).totaleParziale, 10);   // mancanti = 1 × peso
  assert.strictEqual(L.normalizzaPesi({ t_norm: [1, 1] }), null);
  assert.deepStrictEqual(piatto(L.normalizzaPesi({ t_norm: ['1,5', -2, 'x'] })), { t_norm: [1.5, 1, 1] });
});
test('formula: operatori, precedenze, virgola, min e max', () => {
  const f = t => L.compilaFormula(t)({ somma: 30, pesi: 5, media: 6, massimo: 50, n: 5 });
  assert.strictEqual(f('2 + 3 × 4'), 14);
  assert.strictEqual(f('(2 + 3) * 4 ÷ 2'), 10);
  assert.strictEqual(f('somma / massimo * 10'), 6);
  assert.strictEqual(f('max(3; media - 0,5)'), 5.5);
  assert.strictEqual(f('-2 + media'), 4);
});
test('formula: rifiuta codice, variabili ignote e voti fuori scala', () => {
  for (const t of ['', 'alert(1)', 'somma +', 'constructor', '2 2', 'somma', 'media - 2', 'media / (n - n)', 'x'.repeat(200)]) {
    assert.notStrictEqual(L.erroreFormula(t), null, t);
    assert.strictEqual(L.normalizzaFormula(t), '', t);
  }
  assert.strictEqual(L.erroreFormula(L.FORMULA_PREDEFINITA), null);
});
test('formula per verifica: cambiare quella nuova non tocca i voti già dati', () => {
  const { db, ver } = dbProva();
  const st = db.studenti.find(s => s.cognome === 'Rossi');
  L.rigaDi(db, ver, st).punti = [6, 6, 6, 6];
  db.formula = 'media';
  assert.ok(Math.abs(L.statoStudente(db, ver, st).voto - 6.4) < 1e-9);
  L.impostaFormulaVerifica(ver, db.formula);
  assert.strictEqual(L.statoStudente(db, ver, st).voto, 6);
  const m = L.migraDb(piatto(db));
  assert.strictEqual(m.verifiche[0].formula, 'media');
  assert.strictEqual(L.formulaConNumeri('media * 0,9 + 1', 24, 4, 4), '6 · 0,9 + 1');
});

test('esporta largo: totale pesato con la virgola', () => {
  const { db, ver } = dbProva();
  const st = db.studenti.find(s => s.cognome === 'Rossi');
  ver.pesi = { t_norm: [1.5, 1, 1, 1] };
  L.rigaDi(db, ver, st).punti = [5, 5, 5, 5];
  const riga = L.esportaLargo(db, ver).split('\n').find(r => r.startsWith('Rossi'));
  assert.ok(riga.split('\t').includes('22,5'), riga);
});
test('elenco con sole 3 colonne: le etichette restano; quarta colonna vuota le toglie', () => {
  const { db } = dbProva();
  const etichette = () => piatto(db.studenti.find(s => s.cognome === 'Bianchi').etichette);
  const r = L.unisciStudenti(db, L.parseElencoStudenti('Bianchi\tAnna\t3B').studenti);
  assert.deepStrictEqual(etichette(), ['e1']);
  assert.strictEqual(r.ignorate, 0);
  L.unisciStudenti(db, L.parseElencoStudenti('Bianchi\tAnna\t3B\t').studenti);
  assert.deepStrictEqual(etichette(), []);
});
test('elenco: un\'etichetta chiamata «S» si riconosce anche con altre etichette', () => {
  const { db } = dbProva();
  const e = L.creaEtichetta(db, 'S');
  const r = L.unisciStudenti(db, L.parseElencoStudenti('Rossi\tMario\t3B\ts').studenti);
  assert.strictEqual(r.ignorate, 0);
  assert.deepStrictEqual(piatto(db.studenti.find(s => s.cognome === 'Rossi').etichette), [e.id]);
});
test('formula che divide per zero: rifiutata, e comunque mai NaN nel voto', () => {
  assert.notStrictEqual(L.erroreFormula('media * (media - 5,5) / (media - 5,5)'), null);
  assert.strictEqual(L.calcolaVoto(11, 2, 'media * (media - 5,5) / (media - 5,5)', 2), null);
});
test('griglia PDF: meno iniziale «−» e formula troppo lunga per il foglio', () => {
  assert.strictEqual(L.formulaConNumeri('−media + 11', 24, 4, 4), '-6 + 11');
  const lunga = '(media' + '+0*somma'.repeat(13) + ')';
  assert.strictEqual(L.erroreFormula(lunga), null);
  const { db, ver } = dbProva();
  const st = db.studenti.find(s => s.cognome === 'Rossi');
  L.rigaDi(db, ver, st).punti = [6.0, 6, 6, 6];
  ver.pesi = { t_norm: [99.99, 99.99, 99.99, 99.99] };
  ver.formula = lunga;
  const op = L.pagineGriglie(L.datiGriglie(db, ver).schede, L.opzioniStampa(db)).map(p => p.op.join('\n')).join('\n');
  assert.ok(op.includes('(Voto = 6,00') && !op.includes('0 \xB7'), 'riga del voto senza il calcolo');
});

test('elenco e verifica incollati con virgole o punto e virgola', () => {
  const r = L.parseElencoStudenti('Cognome, Nome, Classe\nRossi, Mario, 3b\n"Verdi";"Luca";"3B";Uno;Due\nNeri,Ada,3B,Uno,Due\nBlu\tEva\t3B\t\textra');
  assert.deepStrictEqual(JSON.parse(JSON.stringify(r.studenti.map(s => [s.cognome, s.classe, s.colonna]))),
    [['Rossi', '3B', null], ['Verdi', '3B', 'Uno,Due'], ['Neri', '3B', 'Uno,Due'], ['Blu', '3B', '']]);
  const { db } = dbProva();
  const a = L.analizzaImportazione(db, 'Rossi,Mario,3B,8,-,7');
  assert.strictEqual(a.errore, null);
  assert.deepStrictEqual(JSON.parse(JSON.stringify(a.trovati[0].punti)), [8, null, 7]);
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

test('avviso backup: giorni e ore si sommano (1.34.0)', () => {
  const { db, ver } = dbProva();
  ver.righe.x = { tipo: 't_norm', assente: false, punti: [5] };
  const ora = new Date('2026-12-28T12:00:00Z');
  const fa = h => new Date(ora - h * 3600000).toISOString();
  const testo = () => L.testoPromemoria(db, ora, true);
  db.ui.modifiche = 0; db.ui.promGiorni = 0; db.ui.promOre = 3;
  db.ultimoBackup = fa(2); assert.strictEqual(testo(), '');
  db.ultimoBackup = fa(3); assert.strictEqual(testo(), 'Ultimo backup 3 ore fa');
  db.ui.promGiorni = 1; db.ui.promOre = 12;
  db.ultimoBackup = fa(35); assert.strictEqual(testo(), '');
  db.ultimoBackup = fa(36); assert.strictEqual(testo(), 'Ultimo backup 1 giorno fa');
  db.ui.promGiorni = 0; db.ui.promOre = 0; assert.strictEqual(testo(), '');
  db.ui.promOre = 5;
  assert.strictEqual(L.migraDb(JSON.parse(JSON.stringify(db))).ui.promOre, 5);
});

test('escape HTML', () => {
  assert.strictEqual(L.esc('<b>"x"&\'</b>'), '&lt;b&gt;&quot;x&quot;&amp;&#39;&lt;/b&gt;');
});

/* ---------- 1.6.0: importazione, altre verifiche, media complessiva ---------- */
function importa(db, testo, extra) {
  const a = L.analizzaImportazione(db, testo);
  assert.strictEqual(a.errore, null, a.errore);
  return { a, ver: L.creaVerificaImportata(db, a, Object.assign({ data: '2026-10-10', argomento: 'Vecchia' }, extra || {})) };
}
const VECCHIA = 'Cognome\tNome\tClasse\tEs1\tEs2\tEs3\tEs4\nRossi\tMario\t3b\t10\t10\t10\t10\nBianchi\tAnna\t3B\t5\t5\t-\t-\nVerdi\tLuca\t3B\t-\t-\t-\t-\n';

test('import: parsePunteggioImport', () => {
  assert.deepStrictEqual(JSON.parse(JSON.stringify(L.parsePunteggioImport(' 7 '))), { vuoto: false, valore: 7 });
  assert.strictEqual(L.parsePunteggioImport('10').valore, 10);
  assert.strictEqual(L.parsePunteggioImport('-').vuoto, true);
  assert.strictEqual(L.parsePunteggioImport('').vuoto, true);
  ['0', '11', '7,5', 'x', '1.0'].forEach(x => assert.strictEqual(L.parsePunteggioImport(x).invalido, x));
});

test('import: N = ultimo esercizio usato, intestazione facoltativa, classe in maiuscolo', () => {
  const { db } = dbProva();
  const a = L.analizzaImportazione(db, VECCHIA);
  assert.strictEqual(a.errore, null);
  assert.strictEqual(a.n, 4);
  assert.strictEqual(a.classe, '3B');
  assert.strictEqual(a.trovati.length, 3);
  const senzaTesta = L.analizzaImportazione(db, VECCHIA.split('\n').slice(1).join('\n'));
  assert.strictEqual(senzaTesta.n, 4);
  // colonna 10 tutta con "-": non conta
  const larga = L.analizzaImportazione(db, 'Rossi\tMario\t3B\t6\t6\t-\t-\t-\t-\t-\t-\t-\nBianchi\tAnna\t3B\t7\t7\t-\t-\t-\t-\t-\t-\t-');
  assert.strictEqual(larga.n, 2);
});

test('import: voto ricalcolato e media dei completi', () => {
  const { db } = dbProva();
  const a = L.analizzaImportazione(db, VECCHIA);
  assert.strictEqual(a.votiCompleti, 1);          // solo Rossi ha tutti e 4 gli esercizi
  assert.strictEqual(a.mediaVoti, 10);            // 0,9 * 40 / 4 + 1
  assert.strictEqual(a.incompleti, 1);            // Bianchi: es3 e es4 vuoti
  assert.deepStrictEqual(Array.from(a.senzaPunteggi), ['Verdi Luca']);
});

test('import: non trovati, duplicati, righe scartate, valori non validi', () => {
  const { db } = dbProva();
  const a = L.analizzaImportazione(db, 'Rossi\tMario\t3B\t5\t0\nRossi\tMario\t3B\t9\t9\nSconosciuto\tMax\t3B\t5\t5\nsolo\n\nBianchi\tAnna\t3B\t5\tx');
  assert.strictEqual(a.errore, null);
  assert.deepStrictEqual(Array.from(a.nonTrovati), ['Sconosciuto Max']);
  assert.deepStrictEqual(Array.from(a.duplicati), ['Rossi Mario']);
  assert.deepStrictEqual(Array.from(a.scartate), [4]);
  assert.strictEqual(a.invalidi.length, 2);
  assert.strictEqual(a.trovati.length, 2);
  assert.strictEqual(a.trovati[0].punti[1], null);  // lo 0 non è valido: mancante
});

test('import: errori (più classi, nessuno riconosciuto, troppi esercizi, vuoto)', () => {
  const { db } = dbProva();
  assert.ok(L.analizzaImportazione(db, 'Rossi\tMario\t3B\t5\nNeri\tGiulia\t4A\t5').errore.includes('più classi'));
  assert.ok(L.analizzaImportazione(db, 'Pinco\tPallo\t3B\t5').errore.includes('Nessuno studente'));
  assert.ok(L.analizzaImportazione(db, 'Rossi\tMario\t3B\t' + new Array(35).fill('5').join('\t')).errore.includes('Troppi'));
  assert.ok(L.analizzaImportazione(db, '').errore);
  assert.ok(L.analizzaImportazione(db, 'Rossi\tMario\t3B\t-\t-').errore.includes('Nessun punteggio'));
});

test('import: crea la verifica, tutti Normale, assenti per chi non ha punteggi o manca', () => {
  const { db } = dbProva();
  const { ver } = importa(db, 'Rossi\tMario\t3B\t8\t8\t8\nVerdi\tLuca\t3B\t-\t-\t-');
  assert.strictEqual(ver.classe, '3B');
  assert.deepStrictEqual(JSON.parse(JSON.stringify(ver.esercizi)), { t_norm: 3 });
  const per = n => db.studenti.find(s => s.cognome === n);
  const rossi = ver.righe[per('Rossi').id];
  assert.strictEqual(rossi.tipo, 't_norm');
  assert.strictEqual(rossi.assente, false);
  assert.deepStrictEqual(Array.from(rossi.punti), [8, 8, 8]);
  assert.strictEqual(ver.righe[per('Verdi').id].assente, true);      // senza punteggi
  assert.strictEqual(ver.righe[per('Bianchi').id].assente, true);    // non nell'elenco (DSA, ma resta Normale)
  assert.strictEqual(ver.righe[per('Bianchi').id].tipo, 't_norm');
  assert.strictEqual(ver.righe[per('Neri').id], undefined);          // altra classe
  const s = L.statoStudente(db, ver, per('Rossi'));
  assert.strictEqual(s.completo, true);
  assert.strictEqual(L.formatta2(s.voto), '8,20');
});

test('import: tipo Normale mancante → tipo predefinito', () => {
  const { db } = dbProva();
  db.tipi = db.tipi.filter(t => t.id !== 't_norm');
  db.tipoDefault = 't_rec';
  const { ver } = importa(db, 'Rossi\tMario\t3B\t8');
  assert.deepStrictEqual(JSON.parse(JSON.stringify(ver.esercizi)), { t_rec: 1 });
});

test('import: l\'analisi non modifica il database', () => {
  const { db } = dbProva();
  const prima = JSON.stringify(db);
  L.analizzaImportazione(db, VECCHIA);
  assert.strictEqual(JSON.stringify(db), prima);
});

test('import: sopravvive a migraDb (salvataggio/ripristino)', () => {
  const { db } = dbProva();
  importa(db, VECCHIA);
  const m = L.migraDb(JSON.parse(JSON.stringify(db)));
  assert.strictEqual(m.verifiche.length, db.verifiche.length);
  const v = m.verifiche[m.verifiche.length - 1];
  assert.strictEqual(Object.keys(v.righe).length, 3);
});

test('altre verifiche: stessa classe, ordine per data, esclusa quella corrente', () => {
  const { db, ver } = dbProva();
  importa(db, VECCHIA, { data: '2026-10-10' });
  importa(db, VECCHIA, { data: '2026-09-01', argomento: 'Prima' });
  db.verifiche.push({ id: 'altra', classe: '4A', data: '2026-01-01', argomento: '', esercizi: { t_norm: 2 }, righe: {} });
  const altre = L.altreVerifiche(db, ver);
  assert.strictEqual(altre.length, 2);
  assert.strictEqual(altre[0].argomento, 'Prima');
  assert.ok(!altre.includes(ver));
});

test('media complessiva: provvisoria finché la verifica in corso non è completa', () => {
  const { db, ver } = dbProva();
  importa(db, 'Rossi\tMario\t3B\t10\t10\t10\t10');            // voto 10
  const rossi = db.studenti.find(s => s.cognome === 'Rossi');
  const altre = L.altreVerifiche(db, ver);
  // verifica in corso: nessun punteggio → solo la vecchia, ma provvisoria
  let m = L.mediaComplessiva(db, ver, rossi, altre);
  assert.strictEqual(m.media, 10);
  assert.strictEqual(m.quanti, 1);
  assert.strictEqual(m.provvisoria, true);
  // primo punteggio: voto provvisorio (mancanti = 1): (5+1+1+1)=8 → 0,9*8/4+1 = 2,8; media = (10+2,8)/2
  L.rigaDi(db, ver, rossi).punti[0] = 5;
  m = L.mediaComplessiva(db, ver, rossi, altre);
  assert.strictEqual(m.quanti, 2);
  assert.strictEqual(L.formatta2(m.media), '6,40');
  assert.strictEqual(m.provvisoria, true);
  // completa: 4 esercizi da 6 → totale 24 → 0,9*6+1 = 6,4; media = (10+6,4)/2 = 8,2
  L.rigaDi(db, ver, rossi).punti = [6, 6, 6, 6];
  m = L.mediaComplessiva(db, ver, rossi, altre);
  assert.strictEqual(L.formatta2(m.media), '8,20');
  assert.strictEqual(m.provvisoria, false);
});

test('media complessiva: assenti esclusi, nessuna riga = nessun effetto collaterale', () => {
  const { db, ver } = dbProva();
  const { ver: vecchia } = importa(db, 'Rossi\tMario\t3B\t4\t4');
  const verdi = db.studenti.find(s => s.cognome === 'Verdi');
  const altre = L.altreVerifiche(db, ver);
  // Verdi è assente nella vecchia, nella corrente non ha punteggi
  let m = L.mediaComplessiva(db, ver, verdi, altre);
  assert.strictEqual(m.media, null);
  // studente nuovo senza riga nella vecchia: nessuna riga creata
  const nuovo = { id: 'nuovoSt', cognome: 'Gialli', nome: 'Eva', classe: '3B', dsa: false };
  db.studenti.push(nuovo);
  m = L.mediaComplessiva(db, ver, nuovo, altre);
  assert.strictEqual(vecchia.righe.nuovoSt, undefined);
  assert.strictEqual(m.quanti, 0);
});

test('media complessiva: una verifica non iniziata non rende provvisoria la media', () => {
  const { db, ver } = dbProva();
  const rossi = db.studenti.find(s => s.cognome === 'Rossi');
  importa(db, 'Rossi\tMario\t3B\t7\t7');
  // seconda verifica creata ma mai iniziata
  db.verifiche.push({ id: 'vuota', classe: '3B', data: '2026-11-01', argomento: '', esercizi: { t_norm: 3 }, righe: { [rossi.id]: { tipo: 't_norm', assente: false, punti: [] } } });
  ver.righe[rossi.id] = { tipo: 't_norm', assente: false, punti: [8, 8, 8, 8] };
  const m = L.mediaComplessiva(db, ver, rossi, L.altreVerifiche(db, ver));
  assert.strictEqual(m.quanti, 2);
  assert.strictEqual(m.provvisoria, false);
});

test('esporta riepilogo: voti definitivi per verifica e media, in ordine di data', () => {
  const { db, ver } = dbProva();
  importa(db, 'Rossi\tMario\t3B\t10\t10\nBianchi\tAnna\t3B\t5\t-', { data: '2026-09-01', argomento: 'Prima' });
  const rossi = db.studenti.find(s => s.cognome === 'Rossi');
  ver.righe[rossi.id] = { tipo: 't_norm', assente: false, punti: [5, 5, 5, 5] };   // 0,9*5+1 = 5,5
  const righe = L.esportaRiepilogo(db, ver).split('\n').map(r => r.split('\t'));
  assert.deepStrictEqual(righe[0], ['Cognome', 'Nome', 'Classe', '01/09/2026 Prima', '01/12/2026 Equazioni', 'Media', 'Media (quarti)']);
  const r = righe.find(x => x[0] === 'Rossi');
  assert.deepStrictEqual(r.slice(3), ['10,00', '5,50', '7,75', '8-']);
  const b = righe.find(x => x[0] === 'Bianchi');          // 1 esercizio vuoto nella vecchia → non definitivo → vuoto
  assert.deepStrictEqual(b.slice(3), ['', '', '', '']);
});

test('colori: classeCellaVoto con classe extra', () => {
  assert.strictEqual(L.classeCellaVoto(6.3, true, 'media'), ' class="cella-p s6 provv media"');
  assert.strictEqual(L.classeCellaVoto(null, false, 'media'), ' class="media"');
  assert.strictEqual(L.classeCellaVoto(null, false), '');
});

test('dataBreve e mediaDi', () => {
  assert.strictEqual(L.dataBreve('2026-12-03'), '03/12');
  assert.strictEqual(L.mediaDi([2, null, 4]), 3);
  assert.strictEqual(L.mediaDi([null]), null);
});

test('import: classe in anagrafica non in maiuscolo (backup vecchio) → righe create comunque', () => {
  const db = L.nuovoDb();
  db.studenti.push({ id: 'a1', cognome: 'Rossi', nome: 'Mario', classe: '3b', dsa: false },
    { id: 'a2', cognome: 'Verdi', nome: 'Luca', classe: '3b', dsa: false });
  const a = L.analizzaImportazione(db, 'Rossi\tMario\t3B\t8\t7');
  assert.strictEqual(a.errore, null);
  assert.strictEqual(a.classe, '3b');
  assert.strictEqual(a.nonElencati, 1);
  const ver = L.creaVerificaImportata(db, a, { data: '2026-10-01', argomento: '' });
  assert.strictEqual(JSON.stringify(ver.righe.a1.punti), '[8,7]');
  assert.strictEqual(ver.righe.a2.assente, true);
});

/* ---------- 1.7.0: media nella scheda Correzione ---------- */
test('testoMediaStudente: nessuna altra verifica → niente riga', () => {
  const { db, ver } = dbProva();
  const rossi = db.studenti.find(s => s.cognome === 'Rossi');
  L.rigaDi(db, ver, rossi).punti = [8, 8, 8, 8];
  assert.strictEqual(L.testoMediaStudente(db, ver, rossi, L.altreVerifiche(db, ver)), null);
});

test('testoMediaStudente: media con le altre verifiche, grigia finché incompleta', () => {
  const { db, ver } = dbProva();
  importa(db, 'Rossi\tMario\t3B\t10\t10\t10\t10');
  const rossi = db.studenti.find(s => s.cognome === 'Rossi');
  const altre = L.altreVerifiche(db, ver);
  let t = L.testoMediaStudente(db, ver, rossi, altre);        // verifica in corso non iniziata: solo la vecchia
  assert.deepStrictEqual(JSON.parse(JSON.stringify(t)), { testo: 'media 10,00 (10)', provv: true });
  L.rigaDi(db, ver, rossi).punti = [6, 6, 6, 6];               // voto 6,40 → media 8,20
  t = L.testoMediaStudente(db, ver, rossi, altre);
  assert.deepStrictEqual(JSON.parse(JSON.stringify(t)), { testo: 'media 8,20 (8+)', provv: false });
});

test('testoMediaStudente: assenti o senza voti altrove → niente riga', () => {
  const { db, ver } = dbProva();
  importa(db, 'Rossi\tMario\t3B\t10\t10');
  const altre = L.altreVerifiche(db, ver);
  const verdi = db.studenti.find(s => s.cognome === 'Verdi');   // assente nella vecchia
  L.rigaDi(db, ver, verdi).punti = [5, 5, 5, 5];
  assert.strictEqual(L.testoMediaStudente(db, ver, verdi, altre), null);
  const rossi = db.studenti.find(s => s.cognome === 'Rossi');
  L.rigaDi(db, ver, rossi).assente = true;
  assert.strictEqual(L.testoMediaStudente(db, ver, rossi, altre), null);
});

/* ---------- Griglie PDF (1.8.0) ---------- */
function dbCorretto() {
  const { db, ver } = dbProva();
  const [bianchi, rossi] = L.studentiDiClasse(db, '3B');
  L.rigaDi(db, ver, bianchi).punti = [7, 7, 6];
  L.rigaDi(db, ver, rossi).punti = [8, 5];
  return { db, ver };
}
const scheda = n => ({ nome: 'Prova ' + n, classe: '3B', data: '01/12/2026', titolo: 'T (1) \\ fine', punti: [6, 7], totale: 13, voto: 6.85 });

test('griglie: solo studenti completi, gli altri elencati, mai il tipo di verifica', () => {
  const { db, ver } = dbCorretto();
  const d = L.datiGriglie(db, ver);
  assert.strictEqual(d.schede.length, 1);
  assert.strictEqual(d.schede[0].nome, 'Bianchi Anna');
  assert.strictEqual(d.schede[0].totale, 20);
  assert.strictEqual(d.schede[0].titolo, 'Equazioni');
  assert.strictEqual(d.incompleti.length, 2);
  assert.ok(!JSON.stringify(d.schede).includes('DSA'));
});

test('griglie: assenti esclusi e titolo personalizzato', () => {
  const { db, ver } = dbCorretto();
  L.rigaDi(db, ver, L.studentiDiClasse(db, '3B')[2]).assente = true;
  ver.titoloStampa = 'Verifica n. 2';
  const d = L.datiGriglie(db, ver);
  assert.strictEqual(d.assenti.length, 1);
  assert.strictEqual(d.schede[0].titolo, 'Verifica n. 2');
});

test('griglie: formati del voto e nome file', () => {
  assert.strictEqual(L.testoVotoStampa(6.7, 'quarti'), '7-');
  assert.strictEqual(L.testoVotoStampa(6.7, 'decimale'), '6,70');
  assert.strictEqual(L.testoVotoStampa(6.7, 'entrambi'), '7-');
  assert.strictEqual(L.nomeFilePdf({ classe: '3 B/x', data: '2026-12-01' }), '2026_12_01_3_B_x_Griglie.pdf');
  assert.strictEqual(L.nomeFilePdf({ classe: '3B', data: '2026-11-24' }, 'Cartellina'), '2026_11_24_3B_Cartellina.pdf');
});

test('griglie: opzioni di stampa normalizzate e compatibili con vecchi backup', () => {
  const vecchio = JSON.parse(JSON.stringify(L.nuovoDb()));
  delete vecchio.stampa;
  assert.strictEqual(L.migraDb(vecchio).stampa.formato, 'a4');
  const o = L.normalizzaStampa({ voto: 'x', formato: 'a5', firma: 'si', intestazione: 3 });
  assert.deepStrictEqual([o.voto, o.formato, o.firma, o.intestazione], ['quarti', 'a5', false, '3']);
  const { db, ver } = dbProva();
  ver.titoloStampa = 'Titolo';
  assert.strictEqual(L.migraDb(JSON.parse(JSON.stringify(db))).verifiche[0].titoloStampa, 'Titolo');
});

test('griglia incollata: colonne, celle vuote, celle su più righe, testo semplice', () => {
  const a = L.parseGriglia('Punti\tDescrittori\n1\tfinto uno\n2 - 3\tfinto due\n\tfinto tre\n4\t"riga a\nriga ""b"""\n');
  assert.strictEqual(a.errore, null);
  assert.deepStrictEqual(JSON.parse(JSON.stringify(a.fasce)), [{ punti: '1', voci: ['finto uno'] },
    { punti: '2-3', voci: ['finto due', 'finto tre'] }, { punti: '4', voci: ['riga a', 'riga "b"'] }]);
  const b = L.parseGriglia('7–8\nfinto, con virgola\naltro\n9-10\nultimo');
  assert.deepStrictEqual(Array.from(b.fasce, f => f.punti + ':' + f.voci.length), ['7-8:2', '9-10:1']);
  assert.deepStrictEqual(JSON.parse(JSON.stringify(L.parseGriglia(L.testoGriglia(a.fasce)).fasce)), JSON.parse(JSON.stringify(a.fasce)));
});

test('griglia incollata: errori', () => {
  assert.ok(L.parseGriglia('').errore);
  assert.ok(L.parseGriglia('6\n7\nx').errore.includes('6'));
  assert.deepStrictEqual(Array.from(L.parseGriglia('1\ta\nboh\tb').scartate), [2]);
  assert.ok(L.parseGriglia('1\n' + 'parola '.repeat(2000)).errore.includes('A5'));
});

test('griglia: salvata nel backup, normalizzata e stampata nel PDF', () => {
  const db = L.nuovoDb();
  assert.strictEqual(db.griglia.length, 0);
  db.griglia = [{ punti: '6', voci: ['descrittore finto', ''] }, { punti: '', voci: ['x'] }, null];
  const letta = L.migraDb(JSON.parse(JSON.stringify(db))).griglia;
  assert.deepStrictEqual(JSON.parse(JSON.stringify(letta)), [{ punti: '6', voci: ['descrittore finto'] }]);
  const pdf = L.documentoPdf(L.pagineGriglie([scheda(1)], Object.assign(L.nuovaStampa(), { griglia: letta })));
  assert.ok(pdf.includes('(descrittore finto)'));
});

test('taglio: 25 schede = 1-14, 2-15, … e 13 da sola', () => {
  const n = k => Array.from({ length: k }, (_, i) => i + 1);
  const o = Array.from(L.ordinePerTaglio(n(25)));
  assert.deepStrictEqual(o.slice(0, 4), [1, 14, 2, 15]);
  assert.deepStrictEqual(o.slice(-3), [12, 25, 13]);
  assert.strictEqual(o.length, 25);
  const sinistre = o.filter((_, i) => i % 2 === 0), destre = o.filter((_, i) => i % 2 === 1);
  assert.deepStrictEqual(sinistre.concat(destre), n(25));
  assert.deepStrictEqual(Array.from(L.ordinePerTaglio(n(4))), [1, 3, 2, 4]);
  assert.deepStrictEqual(Array.from(L.ordinePerTaglio(n(1))), [1]);
  assert.deepStrictEqual(Array.from(L.ordinePerTaglio([])), []);
});

test('taglio: attivo di base (anche su dati 1.8.0), disattivabile, ignorato in A5', () => {
  assert.strictEqual(L.nuovaStampa().taglio, true);
  assert.strictEqual(L.normalizzaStampa({ formato: 'a4' }).taglio, true);
  assert.strictEqual(L.normalizzaStampa({ taglio: false }).taglio, false);
  const quattro = [1, 2, 3, 4].map(scheda);
  const nomi = opz => Array.from(L.pagineGriglie(quattro, Object.assign(L.nuovaStampa(), opz)),
    p => (p.op.join(' ').match(/\(Prova \d\)/g) || []).join(''));
  assert.deepStrictEqual(nomi({}), ['(Prova 1)(Prova 3)', '(Prova 2)(Prova 4)']);
  assert.deepStrictEqual(nomi({ taglio: false }), ['(Prova 1)(Prova 2)', '(Prova 3)(Prova 4)']);
  assert.deepStrictEqual(nomi({ formato: 'a5' }), ['(Prova 1)', '(Prova 2)', '(Prova 3)', '(Prova 4)']);
});

test('backup: database completo con la data del salvataggio, senza modificare l\'originale', () => {
  const { db } = dbProva();
  db.griglia = [{ punti: '6', voci: ['finto'] }];
  db.stampa.intestazione = 'Prova';
  const letto = L.migraDb(JSON.parse(L.testoBackup(db, '2026-12-08T10:00:00.000Z')));
  assert.strictEqual(letto.ultimoBackup, '2026-12-08T10:00:00.000Z');
  assert.strictEqual(db.ultimoBackup, null);
  assert.deepStrictEqual([letto.studenti.length, letto.verifiche.length, letto.griglia.length, letto.stampa.intestazione], [4, 1, 1, 'Prova']);
  assert.match(L.nomeBackup(), /^correttore_backup_\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}\.json$/);
});

test('pdf: caratteri, a capo e troncamento', () => {
  assert.strictEqual(L.winAnsi('č’½è'), 'c\u0092½è');
  assert.strictEqual(L.winAnsi('√'), '?');
  const righe = L.aCapo('a'.repeat(200), 'F1', 10, 100);
  assert.ok(righe.length > 1 && Array.from(righe).every(r => L.larghezza(r, 'F1', 10) <= 100));
  const corte = L.limitaRighe(righe, 2, 'F1', 10, 100);
  assert.strictEqual(corte.length, 2);
  assert.ok(corte[1].endsWith('…'));
});

test('pdf: due griglie per foglio A4 o una per pagina A5', () => {
  const tre = [scheda(1), scheda(2), scheda(3)];
  const a4 = L.pagineGriglie(tre, L.nuovaStampa());
  assert.strictEqual(a4.length, 2);
  assert.strictEqual(Math.round(a4[0].w), 842);
  const a5 = L.pagineGriglie(tre, Object.assign(L.nuovaStampa(), { formato: 'a5' }));
  assert.strictEqual(a5.length, 3);
  assert.strictEqual(Math.round(a5[0].w), 420);
});

test('pdf: contenuto entro la pagina anche con 30 esercizi e testi lunghi', () => {
  const s = Object.assign(scheda(1), { punti: Array(30).fill(10), titolo: 'lungo '.repeat(80), nome: 'Nome '.repeat(40) });
  const griglia = Array.from({ length: 6 }, (_, i) => ({ punti: String(i + 1), voci: Array(3).fill('descrittore di prova abbastanza lungo') }));
  assert.ok(L.grigliaStaNellaPagina(griglia, 30));
  const [p] = L.pagineGriglie([s], { griglia, intestazione: 'x '.repeat(200), voto: 'entrambi', firma: true, formato: 'a5' });
  const ys = Array.from(p.op).map(o => / (-?[\d.]+) Td /.exec(o)).filter(Boolean).map(m => Number(m[1]));
  assert.ok(Math.min(...ys) >= 24, 'testo troppo in basso: ' + Math.min(...ys));
});

test('pdf: struttura, xref ed escape', () => {
  const pdf = L.documentoPdf(L.pagineGriglie([scheda(1), scheda(2), scheda(3)], L.nuovaStampa()));
  assert.ok(pdf.startsWith('%PDF-1.4') && pdf.endsWith('%%EOF\n'));
  assert.ok(pdf.includes('T \\(1\\) \\\\ fine'));
  assert.ok(Array.from(pdf).every(c => c.charCodeAt(0) < 256));
  const inizio = Number(/startxref\n(\d+)/.exec(pdf)[1]);
  assert.strictEqual(pdf.slice(inizio, inizio + 4), 'xref');
  [...pdf.slice(inizio).matchAll(/(\d{10}) 00000 n/g)].forEach((m, i) => {
    assert.ok(pdf.startsWith((i + 1) + ' 0 obj', Number(m[1])), 'offset oggetto ' + (i + 1));
  });
});

test('pdf: classe lunga troncata, non si sovrappone alla data', () => {
  const s = Object.assign(scheda(1), { classe: 'W'.repeat(60) });
  const [p] = L.pagineGriglie([s], Object.assign(L.nuovaStampa(), { formato: 'a5' }));
  const op = Array.from(p.op).find(o => o.includes('(WWW'));
  const testo = /\((.*)\) Tj/.exec(op)[1];
  const inizio = Number(/ ([\d.]+) [\d.]+ Td/.exec(op)[1]), corpo = Number(/\/F2 ([\d.]+) Tf/.exec(op)[1]);
  const opData = Array.from(p.op).find(o => o.includes('(Data:'));
  const inizioData = Number(/ ([\d.]+) [\d.]+ Td/.exec(opData)[1]);
  assert.ok(testo.endsWith('\u0085') && inizio + L.larghezza(testo, 'F2', corpo) < inizioData, 'classe fino a ' + (inizio + L.larghezza(testo, 'F2', corpo)) + ', data da ' + inizioData);
});

test('griglia stampata: riga del voto con il calcolo, senza formula né legenda, e righe osservazioni', () => {
  const testo = opz => L.documentoPdf(L.pagineGriglie([scheda(1)], Object.assign(L.nuovaStampa(), { formato: 'a5' }, opz)));
  const q = testo({});
  assert.ok(q.includes('Voto = 1 + 9 · 13 / 20 = 6,85, arrotondato a quarti: 7-'), 'formula con i numeri');
  assert.ok(!q.includes('Formula') && !q.includes('Max = 10') && !q.includes('Voto a quarti') && !q.includes('Tot / Max') && q.includes('(Totale)'), 'niente formula né legenda, intestazione Totale');
  assert.ok(!q.includes('annotazioni:'));
  const d = testo({ voto: 'decimale', osservazioni: true });
  assert.ok(!d.includes('arrotondato') && !d.includes('Voto a quarti') && d.includes('(Eventuali annotazioni:)'), 'decimale senza quarti, con osservazioni');
  assert.ok(!testo({ voto: 'entrambi' }).includes('\\(6,85\\)') && testo({ voto: 'entrambi' }).includes('arrotondato a quarti: 7-'), 'entrambi: nella cella solo il voto');
  assert.ok(L.documentoPdf(L.pagineGriglie([Object.assign(scheda(1), { punti: [10], totale: 10, voto: 10 })], L.nuovaStampa())).includes('Voto = 1 + 9 · 10 / 10 = 10,00'));
});

test('griglia stampata: tabella a una riga fino a 10 esercizi, a fasce con riepilogo oltre; osservazioni attive tolgono spazio', () => {
  const sch = n => Object.assign(scheda(1), { punti: Array(n).fill(7), totale: 7 * n, voto: 7 });
  const celle = n => (L.pagineGriglie([sch(n)], Object.assign(L.nuovaStampa(), { formato: 'a5' }))[0].op.join('\n').match(/\(Totale\)/g) || []).length;
  assert.strictEqual(celle(10), 1);
  assert.strictEqual(celle(11), 1);
  assert.strictEqual(L.normalizzaStampa({ osservazioni: true }).osservazioni, true);
  assert.strictEqual(L.normalizzaStampa({}).osservazioni, false);
  const g = Array.from({ length: 6 }, (_, i) => ({ punti: String(i + 1), voci: Array(5).fill('descrittore di prova abbastanza lungo da andare a capo nella colonna stretta della griglia') }));
  assert.ok(L.grigliaStaNellaPagina(g, 10, {}));
  assert.ok(!L.grigliaStaNellaPagina(g, 30, { osservazioni: true }));
});

test('griglia stampata: le griglie accettate dalla 1.10 (fino a 10 esercizi, senza osservazioni) stanno ancora', () => {
  // criterio 1.10: descrittori a corpo 6 entro 595.28 - 24 - 142 - 35 - 65 = 329.28 pt
  const voce = 'descrittore di prova con parecchie parole che vanno a capo nella colonna dei descrittori';
  for (let k = 1; k <= 80; k++) {
    const g = Array.from({ length: 6 }, (_, i) => ({ punti: String(i + 1), voci: Array(Math.ceil((k - i) / 6)).fill(voce) })).filter(f => f.voci.length);
    if (L.altezzaDescrittori(g, 419.53 - 48, 6) <= 595.28 - 24 - 142 - 35 - 65) {
      [1, 5, 10].forEach(n => assert.ok(L.grigliaStaNellaPagina(g, n, {}), 'griglia con ' + k + ' voci, ' + n + ' esercizi'));
    }
  }
});

test('griglia da backup: fasce con punti non validi scartate', () => {
  const db = L.nuovoDb();
  db.griglia = [{ punti: 'WWWWWWWW', voci: ['finto'] }, { punti: '7-8', voci: ['finto'] }];
  assert.deepStrictEqual(Array.from(L.migraDb(JSON.parse(JSON.stringify(db))).griglia, f => f.punti), ['7-8']);
});

test('griglia stampata: la firma del docente sta a destra, dentro il margine', () => {
  const [p] = L.pagineGriglie([scheda(1)], Object.assign(L.nuovaStampa(), { formato: 'a5', firma: true }));
  const op = Array.from(p.op).find(o => o.includes('(Firma del docente)'));
  const x = Number(/ ([\d.]+) [\d.]+ Td/.exec(op)[1]);
  const fineEtichetta = x + L.larghezza('Firma del docente', 'F1', 9);
  assert.ok(x > 419.53 / 2 - 60 && fineEtichetta < 419.53 - 24 - 140, 'etichetta a ' + x);
  const linee = Array.from(p.op).filter(o => / l S$/.test(o) && / m /.test(o));
  const ultima = linee[linee.length - 1], fine = Number(/ ([\d.]+) [\d.]+ l S$/.exec(ultima)[1]);
  assert.ok(Math.abs(fine - (419.53 - 24)) < 0.1, 'riga fino a ' + fine);
});

const JPEG_PROVA = 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDABsSFBcUERsXFhceHBsgKEIrKCUlKFE6PTBCYFVlZF9VXVtqeJmBanGQc1tdhbWGkJ6jq62rZ4C8ybqmx5moq6T/2wBDARweHigjKE4rK06kbl1upKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKSkpKT/wAARCAAIACgDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwDpqKKKACiiigAooooA/9k=';

test('cartellina: impostazioni normalizzate, immagine solo se JPEG valido', () => {
  const ok = L.normalizzaCartellina({ immagine: JPEG_PROVA, dirigente: '  Dir  Finto ', insegnante: 'Ins', as: '2026/27', titolo: '' });
  assert.strictEqual(ok.immagine, JPEG_PROVA);
  assert.strictEqual(ok.dirigente, 'Dir Finto');
  assert.strictEqual(ok.titolo, 'PROVA SCRITTA di MATEMATICA');
  assert.strictEqual(L.normalizzaCartellina({ materia: 'fisica' }).titolo, 'PROVA SCRITTA di FISICA');
  assert.strictEqual(L.normalizzaCartellina({ titolo: 'TEST di TEORIA di MATEMATICA', materia: 'x' }).titolo, 'TEST di TEORIA di MATEMATICA');
  assert.strictEqual(JSON.stringify(L.infoJpeg(Buffer.from(JPEG_PROVA.split(',')[1], 'base64').toString('latin1'))), '{"w":40,"h":8,"comp":3}');
  ['data:image/png;base64,AAAA', 'data:image/jpeg;base64,AAAA', 'javascript:alert(1)', 5, null].forEach(x => assert.strictEqual(L.normalizzaCartellina({ immagine: x }).immagine, ''));
  assert.strictEqual(L.normalizzaCartellina({ immagine: JPEG_PROVA + 'A'.repeat(800000) }).immagine, '');
  assert.deepStrictEqual(Object.keys(L.migraDb(JSON.parse(JSON.stringify(L.nuovoDb()))).cartellina).sort(), ['as', 'dirigente', 'immagine', 'insegnante', 'titolo']);
});

test('cartellina: solo la data sotto il voto per chi ha una data diversa, qualunque tipo (1.25.2)', () => {
  const { db, ver } = dbProva();
  const st = L.studentiDiClasse(db, '3B');
  ver.esercizi.t_rec = 4; ver.esercizi.t_recdsa = 4;
  ver.dateTipi = { t_rec: '2099-01-09' };
  [['t_rec', 0], ['t_recdsa', 1]].forEach(([tipo, i]) => Object.assign(L.rigaDi(db, ver, st[i]), { tipo, punti: [8, 8, 8, 8] }));
  Object.assign(L.rigaDi(db, ver, st[2]), { tipo: 't_rec' });
  const d = L.datiCartellina(db, ver);
  assert.deepStrictEqual(Array.from(d.studenti, s => s.segno), ['09/01', '', '']);
  const pdf = L.documentoPdf(L.pagineCartellina(d, null), null);
  assert.ok(pdf.includes('(09/01)') && !pdf.includes('REC') && !pdf.includes('DSA'));
});

test('cartellina: periodo e data di consegna della verifica', () => {
  const v = L.normalizzaVerifica({ id: 'v1', classe: '3B', periodo: '2° Pentamestre', consegna: '2026-12-15', righe: {}, esercizi: {} });
  assert.strictEqual(v.periodo, '2° Pentamestre');
  assert.strictEqual(v.consegna, '2026-12-15');
  const w = L.normalizzaVerifica({ id: 'v2', classe: '3B', periodo: 'x', consegna: '15/12/2026', righe: {}, esercizi: {} });
  assert.strictEqual(w.periodo, '');
  assert.strictEqual(w.consegna, '');
});

test('cartellina: elenco della classe con voto solo ai completi, PDF A3 con immagine e fogli da 30', () => {
  const { db, ver } = dbProva();
  const st = L.studentiDiClasse(db, '3B');
  const r1 = L.rigaDi(db, ver, st[0]); r1.punti = [8, 8, 8, 8];
  L.rigaDi(db, ver, st[1]).assente = true;
  db.cartellina = L.normalizzaCartellina({ immagine: JPEG_PROVA, dirigente: 'Dir Finto', insegnante: 'Ins Finto', as: '2026/27' });
  ver.periodo = '1° Trimestre';
  const d = L.datiCartellina(db, ver);
  assert.strictEqual(d.studenti.length, 3);
  assert.strictEqual(JSON.stringify(d.studenti.map(s => s.voto != null)), '[true,false,false]');
  assert.strictEqual(d.periodo, '1° Trimestre');
  assert.strictEqual(d.consegna, '');
  const img = L.immaginePerPdf(db.cartellina);
  const pagine = L.pagineCartellina(d, img);
  assert.strictEqual(pagine.length, 1);
  assert.ok(pagine[0].w > 1190 && pagine[0].h < 842);
  const pdf = L.documentoPdf(pagine, img);
  assert.ok(pdf.includes('/DCTDecode') && pdf.includes('/Im1 Do') && pdf.includes('(Il Dirigente)') && pdf.includes('(ARGOMENTO:)') && pdf.includes('(PROVA SCRITTA di MATEMATICA)'));
  assert.ok(pdf.includes('(Dir Finto)') && pdf.includes('Trimestre'));
  const senza = L.documentoPdf(L.pagineCartellina(d, null), null);
  assert.ok(!senza.includes('/XObject') && !senza.includes('/Im1'));
  const tanti = Object.assign({}, d, { studenti: Array.from({ length: 31 }, (_, i) => ({ nome: 'Finto Studente ' + i, voto: 6 })) });
  assert.strictEqual(L.pagineCartellina(tanti, img).length, 2);
  assert.strictEqual(L.pagineCartellina(Object.assign({}, d, { studenti: [] }), img).length, 1);
  const lungo = Object.assign({}, d, { studenti: [{ nome: 'Cognome '.repeat(30), voto: 7.5 }], argomento: 'Argomento molto lungo '.repeat(20), dirigente: 'X'.repeat(200) });
  assert.ok(L.documentoPdf(L.pagineCartellina(lungo, img), img).includes('%EOF'));
});

test('cartellina: base64 di lunghezza sbagliata nel backup scarta l\'immagine, non tutto il backup', () => {
  const db = JSON.parse(JSON.stringify(L.nuovoDb()));
  ['data:image/jpeg;base64,/9j/A', 'data:image/jpeg;base64,/9j/4AA=', JPEG_PROVA.slice(0, -1) + 'AA'].forEach(x => {
    db.cartellina = { immagine: x, insegnante: 'Ins' };
    const m = L.migraDb(db);
    assert.strictEqual(m.cartellina.immagine, '');
    assert.strictEqual(m.cartellina.insegnante, 'Ins');
  });
});

test('cartellina: JPEG a 12 bit rifiutato (il PDF lo dichiarerebbe a 8 bit)', () => {
  const bin = Buffer.from(JPEG_PROVA.split(',')[1], 'base64');
  const sof = bin.indexOf(Buffer.from([0xFF, 0xC0]));
  bin[sof + 4] = 12;
  assert.strictEqual(L.infoJpeg(bin.toString('latin1')), null);
  assert.strictEqual(L.normalizzaCartellina({ immagine: 'data:image/jpeg;base64,' + bin.toString('base64') }).immagine, '');
});

test('cartellina: data di consegna non stringa nel backup ignorata', () => {
  const v = L.normalizzaVerifica({ id: 'v1', classe: '3B', consegna: ['2026-12-15'], righe: {}, esercizi: {} });
  assert.strictEqual(v.consegna, '');
});

test('cartellina: titolo lunghissimo non invade il campo "del"', () => {
  const { db, ver } = dbProva();
  db.cartellina = L.normalizzaCartellina({ titolo: 'PROVA SCRITTA di MATEMATICA E COMPLEMENTI DI MATEMATICA APPLICATA ALLE SCIENZE E ALLA TECNICA' });
  const p = L.pagineCartellina(L.datiCartellina(db, ver), null)[0];
  const op = p.op.find(o => o.includes('(PROVA SCRITTA'));
  const [, corpo, xx, testo] = /\/F1 ([\d.]+) Tf ([\d.]+) [\d.]+ Td \((.*)\) Tj/.exec(op);
  const x = 1190.55 / 2 + 32, w = 1190.55 / 2 - 64;
  assert.ok(+xx + L.larghezza(testo, 'F1', +corpo) <= x + w * 0.46, 'fine ' + (+xx + L.larghezza(testo, 'F1', +corpo)));
  assert.ok(testo.endsWith('\x85'));
});

test('cartellina: periodo proposto dalla data (fino a dicembre 1° Trimestre, da gennaio 2° Pentamestre) e cambiabile', () => {
  ['2026-09-01', '2026-10-15', '2026-12-31'].forEach(d => assert.strictEqual(L.periodoAutomatico(d), '1° Trimestre', d));
  ['2027-01-01', '2027-03-10', '2027-06-09', '2026-08-31'].forEach(d => assert.strictEqual(L.periodoAutomatico(d), '2° Pentamestre', d));
  assert.strictEqual(L.periodoAutomatico(''), '');
  assert.strictEqual(L.periodoAutomatico('boh'), '');
  assert.strictEqual(L.periodoDellaVerifica({ data: '2026-12-09', periodo: '' }), '1° Trimestre');
  assert.strictEqual(L.periodoDellaVerifica({ data: '2026-12-09', periodo: '2° Pentamestre' }), '2° Pentamestre');
  assert.strictEqual(L.periodoDellaVerifica({ data: '2026-12-09', periodo: 'nessuno' }), '');
  assert.strictEqual(L.normalizzaPeriodo('1° trimestre'), '1° Trimestre');
  assert.strictEqual(L.normalizzaPeriodo('nessuno'), 'nessuno');
  assert.strictEqual(L.normalizzaPeriodo('altro'), '');
  assert.strictEqual(L.normalizzaPeriodo(['1° Trimestre']), '');
});

test('cartellina: dirigente e insegnante in corsivo (Helvetica-Oblique), il resto no', () => {
  const { db, ver } = dbProva();
  db.cartellina = L.normalizzaCartellina({ dirigente: 'Dir Finto', insegnante: 'Ins Finto' });
  const d = L.datiCartellina(db, ver);
  assert.strictEqual(d.periodo, '1° Trimestre');
  const pagina = L.pagineCartellina(d, null)[0];
  const op = nome => Array.from(pagina.op).find(o => o.includes('(' + nome + ')'));
  assert.ok(/\/F3 [\d.]+ Tf/.test(op('Dir Finto')) && /\/F3 [\d.]+ Tf/.test(op('Ins Finto')));
  assert.ok(!/\/F3 /.test(op('Il Dirigente')));
  const pdf = L.documentoPdf([pagina], null);
  assert.ok(pdf.includes('/BaseFont /Helvetica-Oblique') && pdf.includes('/F3 '));
  assert.ok(L.documentoPdf(L.pagineGriglie([scheda(1)], L.nuovaStampa()), null).includes('%%EOF'));
});

test('cartellina: titolo della prova modificabile per verifica, predefinito se vuoto', () => {
  const { db, ver } = dbProva();
  assert.strictEqual(L.datiCartellina(db, ver).titolo, 'PROVA SCRITTA di MATEMATICA');
  ver.provaCartellina = '  VERIFICA SCRITTA di EDUCAZIONE CIVICA ';
  assert.strictEqual(L.datiCartellina(db, ver).titolo, 'VERIFICA SCRITTA di EDUCAZIONE CIVICA');
  const pdf = L.documentoPdf(L.pagineCartellina(L.datiCartellina(db, ver), null), null);
  assert.ok(pdf.includes('(VERIFICA SCRITTA di EDUCAZIONE CIVICA)') && !pdf.includes('(PROVA SCRITTA di MATEMATICA)'));
  assert.strictEqual(L.normalizzaVerifica({ id: 'v', classe: '3B', provaCartellina: ['x'], righe: {}, esercizi: {} }).provaCartellina, 'x');
  assert.strictEqual(L.normalizzaVerifica({ id: 'v', classe: '3B', provaCartellina: 'a'.repeat(200), righe: {}, esercizi: {} }).provaCartellina.length, 80);
});

test('cartellina: i valori dei campi sono centrati sulla riga; nelle griglie A5 restano a sinistra', () => {
  const { db, ver } = dbProva();
  db.cartellina = L.normalizzaCartellina({ as: '2026/27' });
  const p = L.pagineCartellina(L.datiCartellina(db, ver), null)[0];
  const x = 1190.55 / 2 + 32, w = 1190.55 / 2 - 64;
  const pos = nome => { const o = p.op.find(q => q.includes('(' + nome + ')')); const m = /\/F2 ([\d.]+) Tf ([\d.]+) [\d.]+ Td/.exec(o); return { corpo: +m[1], x: +m[2] }; };
  const inizio = x + L.larghezza('Anno Scolastico', 'F1', 11) + 4, fine = x + w * 0.38;
  const a = pos('2026/27');
  assert.ok(Math.abs(a.x + L.larghezza('2026/27', 'F2', a.corpo) / 2 - (inizio + fine) / 2) < 0.1, 'centro ' + a.x);
  const ic = x + w * 0.78 + L.larghezza('Classe', 'F1', 11) + 4, c = pos('3B');
  assert.ok(Math.abs(c.x + L.larghezza('3B', 'F2', c.corpo) / 2 - (ic + x + w) / 2) < 0.1, 'classe centrata');
  const g = L.pagineGriglie([scheda(1)], Object.assign(L.nuovaStampa(), { formato: 'a5' }))[0];
  const o = g.op.find(q => q.includes('(' + scheda(1).classe + ')'));
  const xs = +/ ([\d.]+) [\d.]+ Td/.exec(o)[1];
  assert.ok(Math.abs(xs - (28 + L.larghezza('Classe:', 'F1', 11) + 4 + 2 + 0)) < 60 && xs < 419.53 / 2, 'griglia A5 invariata a sinistra');
});


/* ===================== Chip (1.13.0) ===================== */
/* Gli array creati nella sandbox hanno un altro prototipo: si confronta la loro forma JSON. */
const deepEq = (a, b) => assert.deepStrictEqual(JSON.parse(JSON.stringify(a)), b);
/* db con 4 studenti della 3B, una verifica con 3 esercizi (Normale) e 2 (DSA), e due chip. */
function dbChip() {
  const { db, ver } = dbProva();
  const [rossi, bianchi, verdi] = ['Rossi', 'Bianchi', 'Verdi'].map(c => db.studenti.find(s => s.cognome === c));
  ver.esercizi = { t_norm: 3, t_dsa: 3 };
  const punti = (st, arr) => { L.rigaDi(db, ver, st).punti = arr; };
  punti(rossi, [6, 7, 8]); punti(bianchi, [5, 6, 4]); punti(verdi, [9, 4, 10]);
  db.opzioni.chip = true;
  const segno = L.creaChip(db, 'segno'), incompleto = L.creaChip(db, 'incompleto');
  return { db, ver, rossi, bianchi, verdi, segno, incompleto };
}

test('chip: un db vecchio (senza opzioni né catalogo) si apre con i chip spenti e senza chip', () => {
  const vecchio = { schema: 1, studenti: [], tipi: [{ id: 't_norm', nome: 'Normale' }], verifiche: [{ id: 'v1', classe: '3B', esercizi: { t_norm: 2 }, righe: { s1: { tipo: 't_norm', assente: false, punti: [6, 7] } } }] };
  const db = L.migraDb(vecchio);
  assert.strictEqual(db.opzioni.chip, false);
  deepEq(Array.from(db.chip), []);
  deepEq(Object.keys(db.verifiche[0].righe.s1).sort(), ['assente', 'punti', 'tipo']); // nessun campo "chip" aggiunto
  assert.strictEqual(L.chipAttivi(db), false);
});

test('chip: catalogo normalizzato (nomi unici senza maiuscole, id validi, nome tagliato)', () => {
  const c = L.normalizzaCatalogoChip([
    { id: 'c1', nome: '  Segno  ' }, { id: 'c2', nome: 'segno' }, { id: '__proto__', nome: 'x' }, { id: 'c3', nome: '' },
    { id: 'c1', nome: 'doppio id' }, { id: 'c4', nome: 'a'.repeat(80) }, 'testo', null, { id: 'c5', nome: 12 }]);
  deepEq(c.map(x => x.id), ['c1', 'c4', 'c5']);
  assert.strictEqual(c[0].nome, 'Segno');
  assert.strictEqual(c[1].nome.length, L.MAX_NOME_CHIP);
  deepEq(Array.from(L.normalizzaCatalogoChip('no')), []);
});

test('chip: creaChip non duplica i nomi e rispetta il limite', () => {
  const { db, segno } = dbChip();
  assert.strictEqual(L.creaChip(db, ' SEGNO '), segno);
  assert.strictEqual(L.creaChip(db, '   '), null);
  assert.strictEqual(db.chip.length, 2);
  for (let i = 0; db.chip.length < L.MAX_CHIP; i++) L.creaChip(db, 'chip ' + i);
  assert.strictEqual(L.creaChip(db, 'uno di troppo'), null);
});

test('chip: assegna e toglie su una cella; pulisce le strutture vuote; chip inesistente rifiutato', () => {
  const { db, ver, rossi, segno, incompleto } = dbChip();
  assert.strictEqual(L.alternaChipCella(db, ver, rossi, 1, segno.id), true);
  assert.strictEqual(L.alternaChipCella(db, ver, rossi, 1, incompleto.id), true);
  deepEq(Array.from(L.chipDellaCella(ver, rossi.id, 1)), [segno.id, incompleto.id]);
  deepEq(Array.from(L.chipDellaCella(ver, rossi.id, 0)), []);
  assert.strictEqual(L.cellaHaChip(ver, rossi.id, 1, segno.id), true);
  assert.strictEqual(L.alternaChipCella(db, ver, rossi, 1, segno.id), false);
  assert.strictEqual(L.alternaChipCella(db, ver, rossi, 1, incompleto.id), false);
  assert.strictEqual(ver.righe[rossi.id].chip, undefined, 'senza chip la riga torna com\'era');
  assert.strictEqual(L.alternaChipCella(db, ver, rossi, 1, 'c_non_esiste'), null);
  deepEq(Array.from(ver.righe[rossi.id].punti), [6, 7, 8], 'i punteggi non si toccano mai');
});

test('chip: massimo di chip su una cella', () => {
  const { db, ver, rossi } = dbChip();
  const tutti = []; for (let i = 0; i < L.MAX_CHIP_CELLA + 1; i++) tutti.push(L.creaChip(db, 'chip ' + i));
  tutti.slice(0, L.MAX_CHIP_CELLA).forEach(c => assert.strictEqual(L.alternaChipCella(db, ver, rossi, 0, c.id), true));
  assert.strictEqual(L.alternaChipCella(db, ver, rossi, 0, tutti[L.MAX_CHIP_CELLA].id), null);
  assert.strictEqual(L.chipDellaCella(ver, rossi.id, 0).length, L.MAX_CHIP_CELLA);
});

test('chip: normalizzaVerifica conserva i chip validi e scarta indici e id ostili', () => {
  const v = L.normalizzaVerifica({ id: 'v', classe: '3B', esercizi: {}, righe: { s1: { tipo: 't_norm', punti: [6], chip: { 0: ['c1', 'c1', '__proto__', 5], 1: [], 99: ['c1'], x: ['c1'], 2: 'c1' } }, s2: { tipo: 't_norm', punti: [], chip: { 0: [] } } } });
  deepEq(JSON.parse(JSON.stringify(v.righe.s1.chip)), { 0: ['c1'] });
  assert.strictEqual(v.righe.s2.chip, undefined);
  assert.strictEqual(L.normalizzaChipRiga('x'), null);
});

test('chip: backup e ripristino conservano i chip anche con i chip spenti; gli orfani spariscono', () => {
  const { db, ver, rossi, segno } = dbChip();
  L.alternaChipCella(db, ver, rossi, 2, segno.id);
  db.opzioni.chip = false; db.opzioni.noteChip = true;
  const letto = L.migraDb(JSON.parse(L.testoBackup(db, '2026-12-10T10:00:00.000Z')));
  assert.strictEqual(letto.opzioni.chip, false);
  assert.strictEqual(letto.opzioni.noteChip, true);
  deepEq(letto.chip.map(c => c.nome), ['segno', 'incompleto']);
  deepEq(Array.from(L.chipDellaCella(letto.verifiche[0], rossi.id, 2)), [segno.id]);
  const orfano = JSON.parse(L.testoBackup(db, 'x'));
  orfano.chip = [];
  assert.strictEqual(L.chipDellaCella(L.migraDb(orfano).verifiche[0], rossi.id, 2).length, 0);
  assert.strictEqual(L.migraDb(orfano).verifiche[0].righe[rossi.id].chip, undefined);
});

test('chip: il filtro per chip nasconde le altre righe; con i chip spenti viene azzerato al caricamento', () => {
  const { db, ver, rossi, bianchi, segno } = dbChip();
  L.alternaChipCella(db, ver, rossi, 1, segno.id);
  L.alternaChipCella(db, ver, bianchi, 1, segno.id);
  L.filtroDi(ver).chip = segno.id;
  const visibili = L.righeCorrezione(db, ver).filter(r => L.rigaVisibile(ver, r)).map(r => r.key);
  deepEq(visibili.sort(), [rossi.id + '|1', bianchi.id + '|1'].sort());
  assert.strictEqual(L.filtroAttivo(ver), true);
  assert.strictEqual(L.costruisciVista(db, ver, 'esercizio', 'punteggio', 1).flatMap(g => g.keys).length, 2);
  db.opzioni.chip = false;
  const letto = L.migraDb(JSON.parse(L.testoBackup(db, 'x')));
  assert.strictEqual(L.filtroDi(letto.verifiche[0]).chip, undefined);
  assert.strictEqual(L.righeCorrezione(letto, letto.verifiche[0]).filter(r => L.rigaVisibile(letto.verifiche[0], r)).length, L.righeCorrezione(letto, letto.verifiche[0]).length);
  assert.strictEqual(L.normalizzaFiltro({ chip: '__proto__' }).chip, undefined);
  assert.strictEqual(L.normalizzaFiltro({}).chip, undefined);
});

test('chip: confronto con gli altri studenti (stesso esercizio, assenti e altri esercizi esclusi), dal voto più alto', () => {
  const { db, ver, rossi, bianchi, verdi, segno } = dbChip();
  [rossi, bianchi, verdi].forEach(st => L.alternaChipCella(db, ver, st, 1, segno.id));
  L.alternaChipCella(db, ver, rossi, 0, segno.id);
  const c = L.confrontoChip(db, ver, 1, segno.id, verdi.id);
  deepEq(c.map(x => x.st.cognome + ':' + x.punto), ['Rossi:7', 'Bianchi:6']);
  L.rigaDi(db, ver, bianchi).assente = true;
  deepEq(L.confrontoChip(db, ver, 1, segno.id, verdi.id).map(x => x.st.cognome), ['Rossi']);
  deepEq(L.confrontoChip(db, ver, 2, segno.id, verdi.id), []);
});

test('chip: relazione sugli errori (conteggi, percentuali, media, totale)', () => {
  const { db, ver, rossi, bianchi, verdi, segno, incompleto } = dbChip();
  L.alternaChipCella(db, ver, rossi, 1, segno.id);       // es.2: 7
  L.alternaChipCella(db, ver, bianchi, 1, segno.id);     // es.2: 6
  L.alternaChipCella(db, ver, verdi, 1, incompleto.id);  // es.2: 4
  L.alternaChipCella(db, ver, bianchi, 2, incompleto.id);// es.3: 4
  const rep = L.reportChip(db, ver);
  const es2 = rep.esercizi.find(e => e.k === 1);
  assert.strictEqual(es2.studenti, 3);
  deepEq(es2.chip.map(x => [x.chip.nome, x.n, x.media]), [['segno', 2, 6.5], ['incompleto', 1, 4]]);
  deepEq(rep.totale.chip.map(x => [x.chip.nome, x.n]), [['incompleto', 2], ['segno', 2]]);
  const tsv = L.esportaReportChip(db, ver).split('\n');
  assert.strictEqual(tsv[0], 'Esercizio\tChip\tStudenti\t% studenti\tPunteggio medio');
  assert.ok(tsv.includes('2\tsegno\t2\t67%\t6,50'), tsv.join('|'));
  assert.ok(tsv.includes('Tutti\tincompleto\t2\t22%\t4,00'), tsv.join('|'));
  assert.strictEqual(L.esportaReportChip(L.migraDb(JSON.parse(L.testoBackup(L.nuovoDb(), 'x'))), { esercizi: {}, righe: {}, classe: 'x', filtro: {} }).split('\n').length, 1);
});

test('chip: rinomina (niente nomi vuoti o doppi) ed eliminazione ovunque, filtri compresi', () => {
  const { db, ver, rossi, bianchi, segno, incompleto } = dbChip();
  L.alternaChipCella(db, ver, rossi, 0, segno.id);
  L.alternaChipCella(db, ver, bianchi, 2, segno.id);
  L.alternaChipCella(db, ver, bianchi, 2, incompleto.id);
  L.filtroDi(ver).chip = segno.id;
  assert.strictEqual(L.rinominaChip(db, segno.id, 'incompleto'), false);
  assert.strictEqual(L.rinominaChip(db, segno.id, '  '), false);
  assert.strictEqual(L.rinominaChip(db, segno.id, 'Errore di segno'), true);
  assert.strictEqual(L.usoChip(db, segno.id), 2);
  assert.strictEqual(L.usoChip(db, segno.id, ver), 2);
  assert.strictEqual(L.eliminaChip(db, segno.id), 2);
  deepEq(db.chip.map(c => c.nome), ['incompleto']);
  assert.strictEqual(ver.righe[rossi.id].chip, undefined);
  deepEq(Array.from(L.chipDellaCella(ver, bianchi.id, 2)), [incompleto.id]);
  assert.strictEqual(ver.filtro.chip, undefined);
});

test('chip: i più usati vengono per primi', () => {
  const { db, ver, rossi, bianchi, segno, incompleto } = dbChip();
  deepEq(L.chipPiuUsati(db, ver).map(c => c.nome), ['incompleto', 'segno']);   // pari merito: ordine alfabetico
  L.alternaChipCella(db, ver, rossi, 0, segno.id); L.alternaChipCella(db, ver, bianchi, 0, segno.id);
  L.alternaChipCella(db, ver, rossi, 1, incompleto.id);
  deepEq(L.chipPiuUsati(db, ver).map(c => c.nome), ['segno', 'incompleto']);
});

test('chip: note sulla griglia stampata solo con chip attivi e opzione accesa', () => {
  const { db, ver, bianchi, rossi, segno, incompleto } = dbChip();
  L.alternaChipCella(db, ver, bianchi, 0, segno.id);
  L.alternaChipCella(db, ver, bianchi, 0, incompleto.id);
  L.alternaChipCella(db, ver, bianchi, 2, incompleto.id);
  assert.strictEqual(L.testoNoteChip(db, ver, bianchi, 3), 'Es. 1: segno, incompleto · Es. 3: incompleto');
  assert.strictEqual(L.testoNoteChip(db, ver, rossi, 3), '');
  const completi = L.datiGriglie(db, ver);
  assert.ok(completi.schede.every(x => x.note === undefined), 'opzione spenta: nessuna nota');
  db.opzioni.noteChip = true;
  const con = L.datiGriglie(db, ver).schede.find(x => x.nome === 'Bianchi Anna');
  assert.strictEqual(con.note, 'Es. 1: segno, incompleto · Es. 3: incompleto');
  assert.strictEqual(L.datiGriglie(db, ver).schede.find(x => x.nome === 'Rossi Mario').note, undefined);
  db.opzioni.chip = false;
  assert.ok(L.datiGriglie(db, ver).schede.every(x => x.note === undefined), 'chip spenti: nessuna nota');
  assert.strictEqual(L.opzioniStampa(db).noteChip, false);
  db.opzioni.chip = true;
  assert.strictEqual(L.opzioniStampa(db).noteChip, true);
});

test('chip: il PDF stampa le note solo quando richiesto e lo spazio riservato non cambia i fogli senza note', () => {
  const opz = Object.assign(L.nuovaStampa(), { griglia: [{ punti: '6', voci: ['sufficiente'] }], formato: 'a5' });
  const s = Object.assign(scheda(1), { note: 'Es. 1: segno, incompleto · Es. 2: procedimento incompleto' });
  const senza = L.documentoPdf(L.pagineGriglie([s], Object.assign({}, opz, { noteChip: false })));
  assert.ok(!senza.includes('segno') && !senza.includes('annotazioni:'));
  const con = L.documentoPdf(L.pagineGriglie([s], Object.assign({}, opz, { noteChip: true })));
  assert.ok(con.includes('(Eventuali annotazioni:)') && con.includes('Es. 1: segno, incompleto'));
  const senzaNote = L.documentoPdf(L.pagineGriglie([scheda(1)], Object.assign({}, opz, { noteChip: true })));
  assert.ok(!senzaNote.includes('annotazioni:'), 'studente senza chip: nessuna area note se le righe sono spente');
  const conRighe = L.documentoPdf(L.pagineGriglie([s], Object.assign({}, opz, { noteChip: true, osservazioni: true })));
  assert.ok(conRighe.includes('Es. 1: segno') && (conRighe.match(/ l S/g) || []).length > (con.match(/ l S/g) || []).length, 'con le righe vuote restano le righe');
  const lunga = Object.assign(scheda(1), { note: Array.from({ length: 40 }, (_, i) => 'Es. ' + (i + 1) + ': errore di segno').join(' · ') });
  const tagliata = L.documentoPdf(L.pagineGriglie([lunga], Object.assign({}, opz, { noteChip: true })));
  assert.ok(tagliata.includes('…') || tagliata.includes('\x85'), 'note troppo lunghe: tagliate con i puntini');
  const g = [{ punti: '6', voci: ['uno', 'due', 'tre'] }];
  assert.ok(L.corpoGriglia(g, 7, { noteChip: true }) <= L.corpoGriglia(g, 7, {}), 'riservare le note non ingrandisce il testo');
  assert.strictEqual(L.corpoGriglia(g, 7, { osservazioni: false, noteChip: false }), L.corpoGriglia(g, 7, undefined));
});

test('chip: un filtro su un chip non più nel catalogo viene azzerato al caricamento (non nasconde tutte le righe)', () => {
  const { db, ver, rossi, segno } = dbChip();
  L.alternaChipCella(db, ver, rossi, 1, segno.id);
  L.filtroDi(ver).chip = segno.id;
  const b = JSON.parse(L.testoBackup(db, 'x'));
  b.chip = b.chip.filter(c => c.id !== segno.id);       // backup modificato a mano: chip tolto dal catalogo
  const letto = L.migraDb(b);
  assert.strictEqual(letto.opzioni.chip, true);
  assert.strictEqual(L.filtroDi(letto.verifiche[0]).chip, undefined);
  assert.strictEqual(L.filtroAttivo(letto.verifiche[0]), false);
  const b2 = JSON.parse(L.testoBackup(db, 'x'));        // chip ancora nel catalogo: il filtro resta
  assert.strictEqual(L.filtroDi(L.migraDb(b2).verifiche[0]).chip, segno.id);
});

test('chip: chiavi di esercizio non canoniche ("05", "007") scartate, così uso e celle coincidono', () => {
  const r = L.normalizzaChipRiga({ '05': ['c1'], '007': ['c1'], '5': ['c2'], '0': ['c3'], '29': ['c4'], '30': ['c5'] });
  deepEq(JSON.parse(JSON.stringify(r)), { 0: ['c3'], 5: ['c2'], 29: ['c4'] });
});

/* ---------- Tipologie di esercizio e ambito dei chip (1.14.0) ---------- */
test('tipologie: lista dei chip senza doppioni (maiuscole e spazi), testo con virgole, limiti', () => {
  deepEq(L.normalizzaTipologieChip(' Derivate , derivate,Limiti,, '), ['Derivate', 'Limiti']);
  deepEq(L.normalizzaTipologieChip(['a', 'A', ' b  c ', 5, null, {}]), ['a', 'b c']);
  assert.strictEqual(L.normalizzaTipologieChip(Array.from({ length: 20 }, (_, i) => 't' + i)).length, L.MAX_TIPOLOGIE_CHIP);
  assert.strictEqual(L.normalizzaTipologieChip(['x'.repeat(100)])[0].length, L.MAX_NOME_TIPOLOGIA);
  deepEq(L.normalizzaTipologieChip(undefined), []);
  deepEq(L.normalizzaTipologieChip({ a: 1 }), []);
});

test('tipologie: per esercizio, chiavi non canoniche e valori non testo scartati', () => {
  const t = L.normalizzaTipologieVerifica({ '0': ' derivate ', '05': 'x', '2': 'problema', '30': 'y', '3': 5, '4': '   ', '__proto__': 'z' });
  deepEq(t, { 0: 'derivate', 2: 'problema' });
  assert.strictEqual(L.normalizzaTipologieVerifica({}), null);
  assert.strictEqual(L.normalizzaTipologieVerifica([]), null);
  assert.strictEqual(L.normalizzaTipologieVerifica('x'), null);
});

test('tipologie: imposta e toglie la tipologia di un esercizio (senza lasciare oggetti vuoti)', () => {
  const ver = { esercizi: { t_norm: 3 }, righe: {} };
  assert.strictEqual(L.tipologiaEsercizio(ver, 0), '');
  assert.strictEqual(L.impostaTipologiaEsercizio(ver, 0, '  derivate '), 'derivate');
  assert.strictEqual(L.tipologiaEsercizio(ver, 0), 'derivate');
  L.impostaTipologiaEsercizio(ver, 2, 'problema');
  L.impostaTipologiaEsercizio(ver, 0, '');
  deepEq(ver.tipologie, { 2: 'problema' });
  L.impostaTipologiaEsercizio(ver, 2, '   ');
  assert.strictEqual(ver.tipologie, undefined);
});

test('tipologie: un chip senza tipologie vale per tutte, uno con tipologie solo per quelle (senza maiuscole)', () => {
  assert.strictEqual(L.chipPertinente({ nome: 'a' }, ''), true);
  assert.strictEqual(L.chipPertinente({ nome: 'a' }, 'derivate'), true);
  assert.strictEqual(L.chipPertinente({ nome: 'a', tipologie: [] }, 'derivate'), true);
  const comp = { nome: 'composta', tipologie: ['Derivate'] };
  assert.strictEqual(L.chipPertinente(comp, 'derivate'), true);
  assert.strictEqual(L.chipPertinente(comp, ' DERIVATE '), true);
  assert.strictEqual(L.chipPertinente(comp, 'problema'), false);
  assert.strictEqual(L.chipPertinente(comp, ''), false);   // esercizio senza tipologia: solo i chip per tutte
});

test('tipologie: creaChip e impostaTipologieChip; i chip senza tipologie restano {id, nome}', () => {
  const db = L.nuovoDb();
  const g = L.creaChip(db, 'incompleto');
  const c = L.creaChip(db, 'composta', ['derivate', 'Derivate']);
  deepEq(db.chip.map(x => Object.keys(x).sort()), [['id', 'nome'], ['id', 'nome', 'tipologie']]);
  deepEq(c.tipologie, ['derivate']);
  assert.strictEqual(L.creaChip(db, 'COMPOSTA', ['limiti']), c);   // già esistente: non cambia
  deepEq(c.tipologie, ['derivate']);
  assert.strictEqual(L.impostaTipologieChip(db, c.id, 'derivate, limiti'), true);
  deepEq(c.tipologie, ['derivate', 'limiti']);
  assert.strictEqual(L.impostaTipologieChip(db, c.id, ''), true);
  assert.strictEqual(c.tipologie, undefined);
  assert.strictEqual(L.impostaTipologieChip(db, 'nonesiste', 'x'), false);
  assert.ok(g && !g.tipologie);
});

test('tipologie: backup e ripristino conservano tipologie ed ambiti; dati ostili ripuliti', () => {
  const db = L.nuovoDb();
  db.opzioni.chip = true;
  const ver = { id: 'v1', classe: '3B', data: '2026-12-01', argomento: 'x', esercizi: { t_norm: 3 }, righe: {} };
  db.verifiche.push(ver);
  L.impostaTipologiaEsercizio(ver, 0, 'derivate');
  L.impostaTipologiaEsercizio(ver, 2, 'problema');
  const c = L.creaChip(db, 'composta', ['derivate']);
  const letto = L.migraDb(JSON.parse(L.testoBackup(db, 'x')));
  deepEq(letto.verifiche[0].tipologie, { 0: 'derivate', 2: 'problema' });
  deepEq(letto.chip[0].tipologie, ['derivate']);
  const ostile = JSON.parse(L.testoBackup(db, 'x'));
  ostile.verifiche[0].tipologie = { '0': ['a'], '1': 'ok', '99': 'fuori' };
  ostile.chip[0].tipologie = [1, { a: 1 }, '__proto__'];
  const l2 = L.migraDb(ostile);
  deepEq(l2.verifiche[0].tipologie, { 1: 'ok' });
  assert.ok(l2.chip[0].tipologie.every(t => typeof t === 'string'));
  ostile.verifiche[0].tipologie = 'testo';
  assert.strictEqual(L.migraDb(ostile).verifiche[0].tipologie, undefined);
  /* un backup della versione precedente (senza tipologie) si carica come prima */
  const vecchio = JSON.parse(L.testoBackup(db, 'x'));
  delete vecchio.verifiche[0].tipologie;
  delete vecchio.chip[0].tipologie;
  const l3 = L.migraDb(vecchio);
  assert.strictEqual(l3.verifiche[0].tipologie, undefined);
  assert.strictEqual(l3.chip[0].tipologie, undefined);
  assert.ok(c);
});

test('tipologie: suggerimenti (senza doppioni, in ordine) e relazione con la tipologia di ogni esercizio', () => {
  const { db, ver, rossi } = dbChip();
  deepEq(L.tipologieUsate(db), []);
  L.impostaTipologiaEsercizio(ver, 0, 'Derivate');
  L.impostaTipologiaEsercizio(ver, 1, 'derivate');
  L.impostaTipologiaEsercizio(ver, 2, 'problema');
  L.creaChip(db, 'limite notevole', ['Limiti']);
  deepEq(L.tipologieUsate(db), ['Derivate', 'Limiti', 'problema']);
  const c = L.creaChip(db, 'composta', ['derivate']);
  L.alternaChipCella(db, ver, rossi, 0, c.id);
  const rep = L.reportChip(db, ver);
  assert.strictEqual(rep.esercizi.find(e => e.k === 0).tipologia, 'Derivate');
  const tsv = L.esportaReportChip(db, ver).split('\n');
  assert.strictEqual(tsv[0], 'Esercizio\tChip\tStudenti\t% studenti\tPunteggio medio\tTipologia');
  assert.ok(tsv.some(r => r.startsWith('1\tcomposta\t1') && r.endsWith('\tDerivate')), tsv.join('|'));
  assert.ok(tsv.some(r => r.startsWith('Tutti\tcomposta') && r.endsWith('\t')), tsv.join('|'));
});

test('tipologie: niente virgole nei nomi, così il chip resta collegato dopo una modifica in Impostazioni', () => {
  const { db, ver } = dbChip();
  const tip = L.impostaTipologiaEsercizio(ver, 0, 'limiti, derivate');
  assert.strictEqual(tip, 'limiti derivate');
  const c = L.creaChip(db, 'limite errato', [L.tipologiaEsercizio(ver, 0)]);
  assert.strictEqual(L.chipPertinente(c, L.tipologiaEsercizio(ver, 0)), true);
  /* il campo di Impostazioni mostra le tipologie unite da virgola e le rilegge separandole */
  L.impostaTipologieChip(db, c.id, c.tipologie.join(', '));
  deepEq(c.tipologie, ['limiti derivate']);
  assert.strictEqual(L.chipPertinente(c, L.tipologiaEsercizio(ver, 0)), true);
  deepEq(L.normalizzaTipologieChip(['a,b']), ['a b']);
  deepEq(L.normalizzaTipologieVerifica({ 1: 'x,y' }), { 1: 'x y' });
});

/* ---------- Prova orale (1.15.0): SOLO testi finti, la griglia vera non sta mai nel repository ---------- */
const GRIGLIA_FINTA = [
  'RIFIUTO | 1 | Rifiuto finto',
  '# ALFA | primo indicatore finto',
  '4 | alfa quattro', '3,5 | alfa tre e mezzo', '2 | alfa due', '1 | alfa uno',
  '# BETA | secondo indicatore finto',
  '3 | beta tre', '2.5 | beta due e mezzo', '1 | beta uno', '0,5 | beta mezzo',
  '# GAMMA | terzo indicatore finto',
  '3 | gamma tre', '2 | gamma due', '0.5 | gamma mezzo',
].join('\n');

function dbOrale() {
  const { db } = dbProva();
  const g = L.parseGrigliaOrale(GRIGLIA_FINTA);
  db.grigliaOrale = g.griglia;
  const ver = { id: 'vo', classe: '3B', data: '2026-12-10', argomento: 'Orale finto', prova: 'orale', esercizi: {}, righe: {} };
  db.verifiche.push(ver);
  return { db, ver, g };
}

test('orale: parse della griglia finta (virgola e punto, rifiuto, ordine decrescente)', () => {
  const r = L.parseGrigliaOrale(GRIGLIA_FINTA);
  assert.strictEqual(r.errore, null);
  assert.strictEqual(r.scartate.length, 0);
  assert.strictEqual(r.griglia.indicatori.length, 3);
  assert.strictEqual(r.griglia.rifiuto.punti, 1);
  deepEq(Array.from(r.griglia.indicatori[0].voci.map(v => v.punti)), [4, 3.5, 2, 1]);
  assert.strictEqual(r.griglia.indicatori[1].voci[3].punti, 0.5);
});

test('orale: testoGrigliaOrale e parse sono inversi', () => {
  const g = L.parseGrigliaOrale(GRIGLIA_FINTA).griglia;
  const g2 = L.parseGrigliaOrale(L.testoGrigliaOrale(g)).griglia;
  deepEq(JSON.parse(JSON.stringify(g2)), JSON.parse(JSON.stringify(g)));
});

test('orale: testi con "|" (griglia incollata con tabulazioni) sopravvivono a testo → reimportazione', () => {
  const g = L.normalizzaGrigliaOrale({ rifiuto: { punti: 1, testo: 'no | mai' }, indicatori: [
    { nome: 'A|B', voci: [{ punti: 4, testo: 'uno | due' }, { punti: 2, testo: 'tre' }] },
    { nome: 'C', descrizione: 'cosa | valuta', voci: [{ punti: 3, testo: 'quattro' }] }] });
  assert.ok(g, 'griglia valida');
  const g2 = L.parseGrigliaOrale(L.testoGrigliaOrale(g)).griglia;
  deepEq(JSON.parse(JSON.stringify(g2)), JSON.parse(JSON.stringify(g)));
  assert.strictEqual(g2.indicatori[0].nome, 'A|B');
  assert.strictEqual(g2.indicatori[0].voci[0].testo, 'uno | due');
});

test('orale: griglia rifiutata se somma dei massimi > 10, senza descrittori, righe orfane', () => {
  assert.ok(L.parseGrigliaOrale('# A\n6 | x\n# B\n5 | y').errore);
  assert.ok(L.parseGrigliaOrale('# A\n# B\n5 | y').errore);
  assert.ok(L.parseGrigliaOrale('').errore);
  const r = L.parseGrigliaOrale('4 | orfana\n# A\n3 | x\nxx | y');
  assert.strictEqual(r.scartate.length, 2);
  assert.ok(L.parseGrigliaOrale('# A\n3 | x\n3 | ').scartate.length === 1);
});

test('orale: voto = somma, provvisorio con i minimi, completo con tutti gli indicatori', () => {
  const { db, ver } = dbOrale();
  const st = L.studentiDiClasse(db, '3B')[0];
  let s = L.statoStudenteOrale(db, ver, st);
  assert.strictEqual(s.votoParziale, null);
  assert.strictEqual(s.completo, false);
  assert.ok(L.impostaPuntoOrale(db, ver, st, 0, 3.5));
  s = L.statoStudenteOrale(db, ver, st);
  assert.strictEqual(s.completo, false);
  assert.strictEqual(s.votoParziale, 3.5 + 0.5 + 0.5);
  assert.ok(L.impostaPuntoOrale(db, ver, st, 1, 2.5));
  assert.ok(L.impostaPuntoOrale(db, ver, st, 2, 2));
  s = L.statoStudenteOrale(db, ver, st);
  assert.strictEqual(s.completo, true);
  assert.strictEqual(s.voto, 8);
  assert.strictEqual(L.statoStudente(db, ver, st).voto, 8, 'statoStudente delega all\'orale');
});

test('orale: punteggio non in griglia rifiutato, riclic non necessario: null toglie', () => {
  const { db, ver } = dbOrale();
  const st = L.studentiDiClasse(db, '3B')[0];
  assert.strictEqual(L.impostaPuntoOrale(db, ver, st, 0, 3.75), false);
  assert.strictEqual(L.impostaPuntoOrale(db, ver, st, 9, 1), false);
  assert.ok(L.impostaPuntoOrale(db, ver, st, 0, 4));
  assert.ok(L.impostaPuntoOrale(db, ver, st, 0, null));
  assert.strictEqual(L.rigaDi(db, ver, st).orale, undefined, 'riga pulita quando torna vuota');
});

test('orale: rifiuto vale i punti del rifiuto ed è completo', () => {
  const { db, ver } = dbOrale();
  const st = L.studentiDiClasse(db, '3B')[1];
  assert.ok(L.impostaRifiutoOrale(db, ver, st, true));
  const s = L.statoStudente(db, ver, st);
  assert.strictEqual(s.voto, 1);
  assert.strictEqual(s.completo, true);
  assert.strictEqual(s.rifiuto, true);
  L.impostaRifiutoOrale(db, ver, st, false);
  assert.strictEqual(L.statoStudente(db, ver, st).votoParziale, null);
});

test('orale: niente rifiuto se la griglia non lo prevede; senza griglia nessun voto', () => {
  const { db, ver } = dbOrale();
  const st = L.studentiDiClasse(db, '3B')[0];
  db.grigliaOrale.rifiuto = null;
  assert.strictEqual(L.impostaRifiutoOrale(db, ver, st, true), false);
  db.grigliaOrale = null;
  assert.strictEqual(L.impostaPuntoOrale(db, ver, st, 0, 4), false);
  assert.strictEqual(L.statoStudente(db, ver, st).votoParziale, null);
});

test('orale: assente non ha voto; avanzamento conta i completi', () => {
  const { db, ver } = dbOrale();
  const sts = L.studentiDiClasse(db, '3B');
  L.rigaDi(db, ver, sts[0]).assente = true;
  assert.strictEqual(L.statoStudente(db, ver, sts[0]).votoParziale, null);
  L.impostaRifiutoOrale(db, ver, sts[1], true);
  const a = L.avanzamentoOrale(db, ver);
  assert.strictEqual(a.totale, 3);
  assert.strictEqual(a.fatti, 1);
});

test('orale: entra nella media complessiva insieme agli scritti (media semplice)', () => {
  const { db, ver, g } = dbOrale();
  const scritto = db.verifiche[0];
  const st = L.studentiDiClasse(db, '3B').find(x => x.cognome === 'Rossi');
  const r = L.rigaDi(db, scritto, st);
  r.punti = [4, 4, 4, 4];
  const vs = L.statoStudente(db, scritto, st);
  L.impostaPuntoOrale(db, ver, st, 0, 4); L.impostaPuntoOrale(db, ver, st, 1, 3); L.impostaPuntoOrale(db, ver, st, 2, 3);
  const m = L.mediaComplessiva(db, scritto, st, L.altreVerifiche(db, scritto));
  assert.ok(vs.voto !== null);
  assert.ok(Math.abs(m.media - (vs.voto + 10) / 2) < 0.01, 'media = (scritto + 10) / 2, trovato ' + m.media);
});

test('orale: esportazioni largo e lungo (solo interrogati)', () => {
  const { db, ver } = dbOrale();
  const st = L.studentiDiClasse(db, '3B')[0];
  L.impostaPuntoOrale(db, ver, st, 0, 4); L.impostaPuntoOrale(db, ver, st, 1, 3); L.impostaPuntoOrale(db, ver, st, 2, 3);
  const largo = L.esportaLargo(db, ver).split('\n');
  assert.strictEqual(largo.length, 2);
  assert.ok(largo[0].startsWith('Cognome\tNome\tClasse\tALFA\tBETA\tGAMMA\tRifiuto\tTotale\tVoto'));
  assert.ok(largo[1].includes('\t4\t3\t3\t\t10\t'), largo[1]);
  const lungo = L.esportaLungo(db, ver).split('\n');
  assert.strictEqual(lungo.length, 4);
  assert.ok(L.esportaRiepilogo(db, ver).length > 0);
});

test('orale: backup/migrazione conserva griglia e valutazioni, scarta i valori ostili', () => {
  const { db, ver } = dbOrale();
  const st = L.studentiDiClasse(db, '3B')[0];
  L.impostaPuntoOrale(db, ver, st, 0, 4);
  const copia = L.migraDb(JSON.parse(JSON.stringify(db)));
  assert.strictEqual(copia.grigliaOrale.indicatori.length, 3);
  const v2 = copia.verifiche.find(v => v.id === 'vo');
  assert.strictEqual(v2.prova, 'orale');
  assert.strictEqual(L.statoStudente(copia, v2, L.studentiDiClasse(copia, '3B')[0]).votoParziale, 4 + 0.5 + 0.5);
  assert.strictEqual(L.normalizzaGrigliaOrale({ indicatori: [{ nome: 'x', voci: [{ punti: 'a', testo: 'b' }] }] }), null);
  assert.strictEqual(L.normalizzaGrigliaOrale({ indicatori: [{ nome: 'x', voci: [{ punti: 11, testo: 'b' }] }] }), null);
  assert.strictEqual(L.normalizzaOraleRiga({ p: ['a', null] }), null);
  deepEq(JSON.parse(JSON.stringify(L.normalizzaOraleRiga({ rifiuto: true, p: [4, null, null] }))), { rifiuto: true, p: [4] });
});

test('scritto: una verifica senza prova resta scritta (nessun campo prova nel JSON)', () => {
  const { db } = dbProva();
  const copia = L.migraDb(JSON.parse(JSON.stringify(db)));
  assert.strictEqual(copia.verifiche[0].prova, undefined);
  assert.strictEqual(L.eOrale(copia.verifiche[0]), false);
});

test('ui: sezioni e riepilogo normalizzati (chiavi ostili scartate, valori solo booleani)', () => {
  const u = L.normalizzaUi({ sezioni: { 'ver:3B': true, 'x': true, '__proto__': true, 'exp:a': 'si', 'imp:cl:4A': false }, riepilogo: { c_3B: 'v1', '__proto__': 'v1', c_4A: 5 } });
  assert.strictEqual(u.sezioni['ver:3B'], true);
  assert.strictEqual(u.sezioni['imp:cl:4A'], false);
  assert.strictEqual(u.sezioni['x'], undefined);
  assert.strictEqual(Object.keys(u.sezioni).includes('__proto__'), false);
  assert.strictEqual(u.sezioni['exp:a'], undefined);
  assert.strictEqual(u.riepilogo.c_3B, 'v1');
  assert.strictEqual(u.riepilogo.c_4A, undefined);
});

test('correzione: raggruppamento per tipologia esiste tra i gruppi', () => {
  assert.ok(Array.from(L.GRUPPI).some(g => g[0] === 'tipologia'));
});

test('media altre verifiche: esclude la verifica in correzione, assenti e verifiche non iniziate', () => {
  const { db, ver } = dbProva();
  const per = c => L.studentiDiClasse(db, '3B').find(s => s.cognome === c);
  const rossi = per('Rossi'), bianchi = per('Bianchi'), verdi = per('Verdi');
  const v2 = { id: 'v2', classe: '3B', data: '2026-11-01', argomento: 'Prima', esercizi: { t_norm: 1, t_dsa: 1, t_rec: 1 }, righe: {} };
  const v3 = { id: 'v3', classe: '3B', data: '2026-11-15', argomento: 'Seconda', esercizi: { t_norm: 1, t_dsa: 1, t_rec: 1 }, righe: {} };
  db.verifiche.push(v2, v3);
  L.rigaDi(db, v2, rossi).punti = [10]; L.rigaDi(db, v3, rossi).punti = [10];
  L.rigaDi(db, v2, bianchi).punti = [5];
  L.rigaDi(db, v2, verdi).assente = true;
  L.rigaDi(db, ver, rossi).punti = [1, 1, 1, 1];
  const mr = L.mediaAltre(db, ver, rossi), mb = L.mediaAltre(db, ver, bianchi);
  assert.ok(mr > 9 && mb < 6, mr + ' ' + mb);
  assert.strictEqual(L.mediaAltre(db, ver, verdi), null);
  assert.strictEqual(L.mediaAltre(db, ver, L.studentiDiClasse(db, '4A')[0]), null);
});

test('confrontaMedia: crescente/decrescente, senza media sempre in fondo', () => {
  assert.ok(L.confrontaMedia(4, 7, 1) < 0 && L.confrontaMedia(4, 7, -1) > 0);
  assert.ok(L.confrontaMedia(null, 7, 1) > 0 && L.confrontaMedia(null, 7, -1) > 0);
  assert.ok(L.confrontaMedia(7, null, 1) < 0 && L.confrontaMedia(7, null, -1) < 0);
  assert.strictEqual(L.confrontaMedia(null, null, 1), 0);
});

test('correzione: ordinamento per media più bassa, i senza media in fondo', () => {
  const { db, ver } = dbProva();
  const per = c => L.studentiDiClasse(db, '3B').find(s => s.cognome === c);
  const rossi = per('Rossi'), bianchi = per('Bianchi'), verdi = per('Verdi');
  const v2 = { id: 'v2', classe: '3B', data: '2026-11-01', argomento: 'Prima', esercizi: { t_norm: 1, t_dsa: 1, t_rec: 1 }, righe: {} };
  db.verifiche.push(v2);
  L.rigaDi(db, v2, rossi).punti = [10];
  L.rigaDi(db, v2, verdi).punti = [3];
  const nomi = dir => L.costruisciVista(db, ver, 'studente', 'prec', dir).map(g => g.label.split(' ')[0]);
  deepEq(nomi(1), ['Verdi', 'Rossi', 'Bianchi']);
  deepEq(nomi(-1), ['Rossi', 'Verdi', 'Bianchi']);
});

test('date per tipo: normalizzazione, data di ripiego e chiavi ostili', () => {
  const d = L.normalizzaDateTipi({ t_rec: '2026-12-20', t_dsa: 'ieri', '__proto__': '2026-01-01', 'x y': '2026-01-01', t_norm: '2026-13-45' });
  deepEq(JSON.parse(JSON.stringify(d)), { t_rec: '2026-12-20' });
  assert.strictEqual(L.normalizzaDateTipi({}), null);
  assert.strictEqual(L.normalizzaDateTipi('x'), null);
  const ver = { data: '2026-12-10', dateTipi: d };
  assert.strictEqual(L.dataPerTipo(ver, 't_rec'), '2026-12-20');
  assert.strictEqual(L.dataPerTipo(ver, 't_norm'), '2026-12-10');
  assert.strictEqual(L.dataPerTipo({ data: '2026-12-10' }, 't_rec'), '2026-12-10');
  assert.strictEqual(L.dataPerTipo(ver, 'toString'), '2026-12-10');
});

test('date per tipo: esportazioni usano la data del tipo di ogni studente; backup le conserva', () => {
  const { db, ver } = dbProva();
  const st = L.studentiDiClasse(db, '3B')[0];
  L.rigaDi(db, ver, st).tipo = 't_rec';
  ver.dateTipi = { t_rec: '2026-12-20' };
  const lungo = L.esportaLungo(db, ver).split('\n');
  assert.ok(lungo.some(r => r.includes('20/12/2026')) && lungo.some(r => r.includes(L.formattaData(ver.data))), lungo.slice(0, 3).join('|'));
  assert.ok(L.esportaLargo(db, ver).split('\n')[0].includes('\tData\t'));
  const copia = L.migraDb(JSON.parse(JSON.stringify(db)));
  deepEq(JSON.parse(JSON.stringify(copia.verifiche[0].dateTipi)), { t_rec: '2026-12-20' });
  const senza = dbProva();
  assert.ok(!L.esportaLargo(senza.db, senza.ver).split('\n')[0].includes('Data'));
});

test('promemoria backup: contano anche i soli orali (1.34.0)', () => {
  const { db, ver } = dbOrale();
  assert.strictEqual(L.serveBackup(db, new Date()), false);
  L.impostaPuntoOrale(db, ver, L.studentiDiClasse(db, '3B')[0], 0, 4);
  assert.strictEqual(L.serveBackup(db, new Date()), true);
});

test('orale: data corretta a mano (1.34.1)', () => {
  const { db, ver } = dbOrale();
  const st = L.studentiDiClasse(db, '3B')[0];
  assert.strictEqual(L.impostaDataOrale(db, ver, st, '2027-01-12'), false, 'senza punteggi non c\'è data');
  L.impostaPuntoOrale(db, ver, st, 0, 4);
  assert.strictEqual(L.impostaDataOrale(db, ver, st, ''), false);
  assert.strictEqual(L.impostaDataOrale(db, ver, st, '0002-01-12'), false);
  assert.strictEqual(L.impostaDataOrale(db, ver, st, '2027-01-12'), true);
  assert.strictEqual(L.migraDb(JSON.parse(JSON.stringify(db))).verifiche.find(v => v.id === 'vo').righe[st.id].orale.data, '2027-01-12');
});

function dbTest() {
  const { db } = dbProva();
  const ver = { id: 'vt', classe: '3B', data: '2026-12-15', argomento: 'Test finto', prova: 'test', esercizi: { t_norm: 4 }, righe: {},
    test: { valeCome: 'orale', chiave: { t_norm: [{ t: 'vf', n: 2, ok: 'V', p: 1 }, { t: 'sm', n: 3, ok: 'C', p: 2 }, { t: 'vf', n: 2, ok: 'F', p: 1 }, { t: 'sm', n: 5, ok: 'E', p: 1 }] } } };
  db.verifiche.push(ver);
  return { db, ver, st: L.studentiDiClasse(db, '3B').find(x => L.statoStudenteTest(db, ver, x).n === 4) };
}

test('test a risposte chiuse: correzione, voto, risposte non valide (1.35.0)', () => {
  const { db, ver, st } = dbTest();
  assert.strictEqual(L.statoStudenteTest(db, ver, st).votoParziale, null);
  assert.strictEqual(L.impostaRisposta(db, ver, st, 0, 'A'), false, 'A non è una risposta di un vero/falso');
  assert.strictEqual(L.impostaRisposta(db, ver, st, 1, 'D'), false, 'solo A-C');
  assert.strictEqual(L.impostaRisposta(db, ver, st, 4, 'V'), false, 'domanda inesistente');
  L.impostaRisposta(db, ver, st, 1, 'C'); L.impostaRisposta(db, ver, st, 0, 'V');
  let s = L.statoStudenteTest(db, ver, st);
  assert.strictEqual(s.completo, false); assert.strictEqual(s.totale, 3); assert.strictEqual(s.votoParziale, 6);
  L.impostaRisposta(db, ver, st, 2, '-'); L.impostaRisposta(db, ver, st, 3, 'A');
  s = L.statoStudenteTest(db, ver, st);
  assert.strictEqual(s.completo, true); assert.strictEqual(s.voto, 6); assert.strictEqual(s.giuste, 2);
  assert.strictEqual(L.avanzamentoTest(db, ver).fatti, 1);
  ver.test.chiave.t_norm[3].ok = 'A';   // chiave corretta: il voto si ricalcola
  assert.strictEqual(L.statoStudenteTest(db, ver, st).voto, 8);
  L.impostaRisposta(db, ver, st, 0, 'F'); L.impostaRisposta(db, ver, st, 1, 'A'); L.impostaRisposta(db, ver, st, 3, '-');
  assert.strictEqual(L.statoStudenteTest(db, ver, st).voto, 1, 'mai sotto 1');
});

test('test a risposte chiuse: salvataggio, impronta, niente punteggi 1-10 (1.35.0)', () => {
  const { db, ver, st } = dbTest();
  L.statoStudenteTest(db, ver, st);
  const vuota = L.impronta(db);
  L.impostaRisposta(db, ver, st, 2, 'F');
  assert.notStrictEqual(L.impronta(db), vuota);
  const copia = L.migraDb(JSON.parse(JSON.stringify(db)));
  const v = copia.verifiche.find(x => x.id === 'vt');
  deepEq(JSON.parse(JSON.stringify(v.test)), JSON.parse(JSON.stringify(ver.test)));
  deepEq(JSON.parse(JSON.stringify(v.righe[st.id].risposte)), [null, null, 'F']);
  assert.strictEqual(L.impronta(copia), L.impronta(db));
  assert.strictEqual(L.righeCorrezione(db, ver).length, 0);
  assert.ok(L.esportaLargo(db, ver).split('\n')[0].includes('Vale come'));
  assert.strictEqual(L.serveBackup(db, new Date()), true);
});

test('test: chiave in una riga e copia per un altro tipo (1.36.0)', () => {
  const def = { opz: 5, pvf: 1, psm: 2 };
  const r = L.leggiRigaChiave('vvf ace-FV?', [], def);
  assert.strictEqual(r.errore, undefined);
  assert.strictEqual(r.lista.map(d => d.t).join(' '), 'vf vf vf sm sm sm vf vf sm');
  assert.strictEqual(r.lista.map(d => d.p).join(''), '111222112');
  assert.strictEqual(L.rigaChiave(r.lista), 'VVFAC EFV?');
  assert.ok(/«X».*domanda 2/.test(L.leggiRigaChiave('VX', [], def).errore));
  assert.ok(L.leggiRigaChiave('V'.repeat(31), [], def).errore);
  r.lista[3].p = 3; r.lista[3].n = 4;
  const bis = L.leggiRigaChiave('VVFBCE', r.lista, def).lista;
  assert.strictEqual(bis[3].p, 3, 'i punti cambiati restano'); assert.strictEqual(bis[3].n, 4);
  // revisione: una lettera inserita o tolta in mezzo non sposta i punti delle altre domande
  const pt = t => L.leggiRigaChiave(t, r.lista, def).lista.map(d => d.p).join('');
  assert.strictEqual(pt('FVVFACEFV?'), '1111322112'); assert.strictEqual(pt('VFACEFV?'), '11322112');
  assert.strictEqual(L.leggiRigaChiave('A', [], { opz: 5, pvf: 1, psm: 0 }).lista[0].p, 0, 'punti non validi: non diventano 1');
  const oltre = L.leggiRigaChiave('DE', [], { opz: 4, pvf: 1, psm: 2 }).lista;
  assert.strictEqual(oltre[0].ric, undefined); assert.strictEqual(oltre[1].ric, true, 'E dove le risposte sono A–D');
  const copia = L.copiaChiave(r.lista);
  assert.strictEqual(copia[5].n, 4); assert.strictEqual(copia[5].ok, '', 'la E non c\'è più'); assert.strictEqual(copia[5].ric, true);
  assert.strictEqual(copia[0].ric, undefined); assert.strictEqual(r.lista[5].n, 5, 'l\'originale non cambia');
});

test('sedute orali: studenti scelti, ripetizioni, avanzamento sui soli scelti', () => {
  const { db, ver } = dbOrale();
  const sts = L.studentiDiClasse(db, '3B');
  assert.strictEqual(L.interrogandiDi(db, ver).length, sts.length, 'senza elenco = tutta la classe');
  ver.interrogandi = [sts[0].id];
  assert.strictEqual(L.interrogandiDi(db, ver).length, 1);
  assert.strictEqual(L.avanzamentoOrale(db, ver).totale, 1);
  L.impostaPuntoOrale(db, ver, sts[0], 0, 4); L.impostaPuntoOrale(db, ver, sts[0], 1, 3); L.impostaPuntoOrale(db, ver, sts[0], 2, 3);
  assert.strictEqual(L.avanzamentoOrale(db, ver).fatti, 1);
  delete ver.righe[sts[0].id].orale.data;   // come nei dati prima della 1.34.0: vale la data della verifica
  /* seconda seduta con lo stesso studente: due prove nella media */
  const v2 = { id: 'vo2', classe: '3B', data: '2026-12-12', argomento: 'Altra', prova: 'orale', esercizi: {}, righe: {}, interrogandi: [sts[0].id] };
  db.verifiche.push(v2);
  L.impostaPuntoOrale(db, v2, sts[0], 0, 2); L.impostaPuntoOrale(db, v2, sts[0], 1, 1); L.impostaPuntoOrale(db, v2, sts[0], 2, 0.5);
  const c = L.conteggioInterrogazioni(db, '3B', v2).get(sts[0].id);
  assert.strictEqual(c.n, 1); assert.strictEqual(c.ultima, '2026-12-10');
  ver.righe[sts[0].id].orale.data = '2026-12-11';
  assert.strictEqual(L.conteggioInterrogazioni(db, '3B', v2).get(sts[0].id).ultima, '2026-12-11', 'giorno dell\'interrogazione dello studente');
  const m = L.mediaComplessiva(db, v2, sts[0], L.altreVerifiche(db, v2));
  assert.ok(Math.abs(m.media - (10 + 3.5) / 2) < 0.01 || m.quanti >= 2, JSON.stringify(m));
});

test('sedute orali: backup conserva l\'elenco e scarta valori ostili', () => {
  const { db, ver } = dbOrale();
  ver.interrogandi = ['a', 'a', 5, 'x'.repeat(80), 'b'];
  const copia = L.migraDb(JSON.parse(JSON.stringify(db)));
  deepEq(JSON.parse(JSON.stringify(copia.verifiche.find(v => v.id === 'vo').interrogandi)), ['a', 'b']);
  const senza = dbOrale();
  assert.strictEqual(L.migraDb(JSON.parse(JSON.stringify(senza.db))).verifiche.find(v => v.id === 'vo').interrogandi, undefined);
});

test('impronta: ignora vista, filtri, righe vuote e date di servizio', () => {
  const { db, ver } = dbProva();
  const a = L.impronta(db);
  db.ui.tab = 'esporta'; db.ultimoBackup = new Date().toISOString(); db.ultimaModifica = db.ultimoBackup;
  ver.filtro = { tipi: ['t_dsa'], studenti: [], esercizi: [], soloDaCorreggere: true };
  L.rigaDi(db, ver, db.studenti[0]);
  assert.strictEqual(L.impronta(db), a);
  L.rigaDi(db, ver, db.studenti[0]).punti[1] = 7;
  assert.notStrictEqual(L.impronta(db), a);
  L.rigaDi(db, ver, db.studenti[0]).punti[1] = null;
  assert.strictEqual(L.impronta(db), a, 'punteggio tolto = dati di prima');
  assert.strictEqual(L.impronta(L.migraDb(JSON.parse(JSON.stringify(db)))), a);
});

test('conferma di ripristino: avvisi su file vecchio e dati non inviati', () => {
  const locale = dbProva().db;
  const file = L.migraDb(JSON.parse(JSON.stringify(locale)));
  file.ultimoBackup = '2026-12-10T10:00:00.000Z';
  assert.ok(/stessi dati/.test(L.testoConfermaRipristino(locale, file)));
  L.rigaDi(locale, locale.verifiche[0], locale.studenti[0]).punti[0] = 8;
  locale.ultimaModifica = '2026-12-11T10:00:00.000Z';
  let t = L.testoConfermaRipristino(locale, file);
  assert.ok(/PIÙ VECCHIO/.test(t) && /li perderai/.test(t), t);
  locale.scambio = L.impronta(locale);
  file.ultimoBackup = '2026-12-12T10:00:00.000Z';
  t = L.testoConfermaRipristino(locale, file);
  assert.ok(!/⚠️/.test(t), t);
  t = L.testoConfermaRipristino(L.nuovoDb(), file);
  assert.ok(!/⚠️/.test(t), 'dispositivo vuoto: nessun avviso');
});

test('conferma di ripristino: avvisa anche se qui ci sono solo intestazione o impostazioni', () => {
  const file = dbProva().db;
  file.ultimoBackup = '2026-12-12T10:00:00.000Z';
  const locale = L.nuovoDb();
  locale.cartellina = L.normalizzaCartellina({ immagine: JPEG_PROVA, dirigente: 'Dir Finto' });
  assert.ok(/li perderai/.test(L.testoConfermaRipristino(locale, file)), 'intestazione caricata qui e mai inviata');
  locale.cartellina = L.nuovaCartellina();
  locale.tipi.push({ id: 't_x', nome: 'Orale breve' });
  assert.ok(/li perderai/.test(L.testoConfermaRipristino(locale, file)), 'tipo aggiunto qui');
  const vuoto = L.nuovoDb();
  vuoto.ui.tab = 'impostazioni';
  assert.ok(!/⚠️/.test(L.testoConfermaRipristino(vuoto, file)), 'app appena installata: nessun avviso');
});

test('fascia della griglia per un punteggio, anche con il trattino lungo di un backup (1.20.0)', () => {
  const g = L.normalizzaGriglia([{ punti: '7–8', voci: ['finto a'] }, { punti: '5 - 6', voci: ['finto b'] }, { punti: '9-10', voci: ['finto c'] }]);
  assert.strictEqual(L.fasciaPerPunto(g, 8).voci[0], 'finto a');
  assert.strictEqual(L.fasciaPerPunto(g, 5).voci[0], 'finto b');
  assert.strictEqual(L.fasciaPerPunto(g, 10).voci[0], 'finto c');
  assert.strictEqual(L.fasciaPerPunto(g, 3), null);
});

test('nota: si salva, si toglie, limite di lunghezza; dati senza note invariati (1.22.0)', () => {
  const { db, ver } = dbProva();
  const st = db.studenti[0];
  L.rigaDi(db, ver, st).punti = [8, 7, 6, 5];
  const prima = JSON.stringify(L.migraDb(JSON.parse(JSON.stringify(db))));
  assert.ok(!/"nota"/.test(prima), 'nessun campo aggiunto ai dati esistenti');
  assert.deepStrictEqual(Array.from(L.migraDb(JSON.parse(prima)).verifiche[0].righe[st.id].punti), [8, 7, 6, 5]);
  const senza = L.impronta(db);
  L.impostaNota(db, ver, st, 'Buon lavoro ' + 'x'.repeat(300));
  assert.strictEqual(L.notaDi(ver, st.id).length, L.MAX_NOTA);
  assert.notStrictEqual(L.impronta(db), senza, 'la nota conta come modifica');
  assert.strictEqual(L.notaDi(L.migraDb(JSON.parse(JSON.stringify(db))).verifiche[0], st.id), L.notaDi(ver, st.id));
  L.impostaNota(db, ver, st, '   ');
  assert.strictEqual(L.notaDi(ver, st.id), '');
  assert.strictEqual(L.impronta(db), senza);
});

test('nota: anche senza punteggi non viene considerata riga vuota (1.22.0)', () => {
  const { db, ver } = dbProva();
  const senza = L.impronta(db);
  L.impostaNota(db, ver, db.studenti[0], 'solo nota');
  assert.notStrictEqual(L.impronta(db), senza);
});

test('nota nella griglia: scheda, ordine con i chip, al massimo 3 righe (1.22.0)', () => {
  const { db, ver } = dbProva();
  const st = db.studenti[0];
  L.rigaDi(db, ver, st).punti = [8, 7, 6, 5];
  assert.ok(!('nota' in L.datiGriglie(db, ver).schede[0]));
  L.impostaNota(db, ver, st, 'rivedere\nle   frazioni');
  const s = L.datiGriglie(db, ver).schede[0];
  assert.strictEqual(s.nota, 'rivedere le frazioni');
  s.note = 'Es. 1: segno';
  const due = L.righeOsservazioni(s, { noteChip: true }, 370);
  assert.deepStrictEqual(Array.from(due.righe), ['rivedere le frazioni', 'Es. 1: segno']);
  assert.strictEqual(due.tagliate, false);
  assert.deepStrictEqual(Array.from(L.righeOsservazioni(s, {}, 370).righe), ['rivedere le frazioni']);
  s.note = 'parola '.repeat(200);
  const tante = L.righeOsservazioni(s, { noteChip: true }, 370);
  assert.strictEqual(tante.righe.length, 3);
  assert.strictEqual(tante.tagliate, true);
  assert.strictEqual(L.opzioniScheda(s, {}).nota, true);
});

test('blocco: si salva solo quando attivo (1.23.0)', () => {
  const { db, ver } = dbProva();
  assert.ok(!('bloccata' in L.migraDb(JSON.parse(JSON.stringify(db))).verifiche[0]));
  ver.bloccata = true;
  assert.strictEqual(L.eBloccata(L.migraDb(JSON.parse(JSON.stringify(db))).verifiche[0]), true);
  ver.bloccata = 'sì';
  assert.ok(!('bloccata' in L.migraDb(JSON.parse(JSON.stringify(db))).verifiche[0]));
});

test('riepilogo: deviazione standard e sufficienti', () => {
  assert.strictEqual(L.dispersione([4, 8]), 2);
  assert.strictEqual(L.dispersione([7, null]), null);
  assert.strictEqual(L.dispersione([6, 6, null]), 0);
  assert.deepStrictEqual(JSON.parse(JSON.stringify(L.sufficienti([5.88, 5.8, 9, null]))), { si: 2, n: 3 });
});

test('periodi: dalla data o dalla scelta della cartellina; media, esportazione', () => {
  const v = (data, periodo) => ({ classe: '1Z', data, periodo });
  assert.strictEqual(L.periodoMedia(v('2026-12-20')), L.PERIODI[0]);
  assert.strictEqual(L.periodoMedia(v('2027-01-08')), L.PERIODI[1]);
  assert.strictEqual(L.periodoMedia(v('2026-12-20', L.PERIODI[1])), L.PERIODI[1]);
  assert.strictEqual(L.periodoMedia(v('2027-01-08', 'nessuno')), L.PERIODI[1]);
  assert.strictEqual(L.stessoPeriodo(L.PERIODI[1], [v('2026-10-01'), v('2027-02-01'), v('')]).length, 2);
  assert.strictEqual(L.dueperiodi({ verifiche: [v('2026-10-01'), v('')] }, '1Z'), false);
  assert.strictEqual(L.dueperiodi({ verifiche: [v('2026-10-01'), v('2027-02-01')] }, '1Z'), true);
  const db = Object.assign(L.nuovoDb(), { studenti: [{ id: 's1', cognome: 'Alfa', nome: 'Finto', classe: '1Z', dsa: false }],
    verifiche: [['a', '2026-10-01', 4], ['b', '2027-02-01', 8]].map(([id, data, p]) => ({ id, classe: '1Z', data, argomento: '',
      esercizi: { t_norm: 1 }, righe: { s1: { tipo: 't_norm', assente: false, punti: [p] } } })) });
  const [testa, riga] = L.esportaRiepilogo(db, db.verifiche[1]).split('\n').map(r => r.split('\t'));
  assert.deepStrictEqual(testa.slice(5, 7).concat(testa.slice(7)), ['Media', 'Media (quarti)', 'Media 1° Trimestre', 'Media 1° Trimestre (quarti)', 'Media 2° Pentamestre', 'Media 2° Pentamestre (quarti)']);
  assert.deepStrictEqual([riga[5], riga[7], riga[9]], ['6,40', '4,60', '8,20']);
  assert.ok(L.testoMediaStudente(db, db.verifiche[1], db.studenti[0], [db.verifiche[0]]) === null);
});

/* ---------- Griglie con nome e confronto (1.28.0) ---------- */
const ind = (nome, voci) => ({ nome, descrizione: '', voci: voci.map(([punti, testo]) => ({ punti, testo })) });
const grOra = (...indicatori) => ({ rifiuto: null, indicatori });
const dbGriglie = () => {
  const db = L.nuovoDb();
  db.studenti = [{ id: 's1', cognome: 'Alfa', nome: 'Finto', classe: '1Z', dsa: false }];
  db.verifiche = [{ id: 'v1', classe: '1Z', data: '2026-12-01', argomento: '', esercizi: {}, prova: 'orale', righe: { s1: { tipo: 't_norm', assente: false, punti: [], orale: { rifiuto: false, p: [4, 2] } } } }];
  db.grigliaOrale = grOra(ind('Contenuti', [[4, 'a'], [3, 'b'], [2, 'c']]), ind('Lessico', [[2, 'a'], [1, 'b']]));
  return db;
};

test('griglie con nome: un db nuovo ha i nomi predefiniti e nessuna altra griglia', () => {
  const db = L.nuovoDb();
  assert.deepStrictEqual(JSON.parse(JSON.stringify(db.grigliaNomi)), { scritto: 'Griglia 1', orale: 'Griglia 1' });
  assert.deepStrictEqual(JSON.parse(JSON.stringify(db.grigliaAltre)), { scritto: [], orale: [] });
  assert.strictEqual(L.grigliaDiConfronto(db, 'orale'), null);
});

test('griglie con nome: aggiungere, nome automatico, limite, rimuovere azzera il confronto', () => {
  const db = L.nuovoDb();
  const a = L.aggiungiAltraGriglia(db, 'scritto', '', [{ punti: '6', voci: ['x'] }]);
  assert.strictEqual(a.nome, 'Griglia 2');
  const b = L.aggiungiAltraGriglia(db, 'scritto', '  Prova   nuova ', [{ punti: '6', voci: ['x'] }]);
  assert.strictEqual(b.nome, 'Prova nuova');
  assert.strictEqual(L.nomeNuovaGriglia(db, 'scritto'), 'Griglia 3');
  db.ui.confronto.scritto = b.id;
  assert.strictEqual(L.grigliaDiConfronto(db, 'scritto').nome, 'Prova nuova');
  assert.ok(L.rimuoviAltraGriglia(db, 'scritto', b.id));
  assert.strictEqual(db.ui.confronto.scritto, null);
  while (db.grigliaAltre.scritto.length < L.MAX_ALTRE_GRIGLIE) L.aggiungiAltraGriglia(db, 'scritto', '', [{ punti: '6', voci: ['x'] }]);
  assert.strictEqual(L.aggiungiAltraGriglia(db, 'scritto', '', [{ punti: '6', voci: ['x'] }]), null);
  assert.strictEqual(L.rimuoviAltraGriglia(db, 'scritto', 'inesistente'), false);
});

test('griglie con nome: rendi predefinita scambia contenuto e nome; con predefinita vuota la sposta', () => {
  const db = L.nuovoDb();
  db.griglia = [{ punti: '6', voci: ['vecchia'] }]; db.grigliaNomi.scritto = 'Attuale';
  const g = L.aggiungiAltraGriglia(db, 'scritto', 'Nuova', [{ punti: '7', voci: ['nuova'] }]);
  assert.ok(L.rendiPredefinita(db, 'scritto', g.id));
  assert.strictEqual(db.grigliaNomi.scritto, 'Nuova');
  assert.strictEqual(db.griglia[0].voci[0], 'nuova');
  assert.deepStrictEqual([db.grigliaAltre.scritto[0].nome, db.grigliaAltre.scritto[0].contenuto[0].voci[0]], ['Attuale', 'vecchia']);
  db.griglia = [];
  assert.ok(L.rendiPredefinita(db, 'scritto', g.id));
  assert.strictEqual(db.grigliaAltre.scritto.length, 0);
  assert.strictEqual(L.rendiPredefinita(db, 'scritto', 'inesistente'), false);
});

test('griglie con nome: backup e ripristino tengono nomi, altre griglie e scelta; dati ostili scartati', () => {
  const db = dbGriglie();
  db.grigliaNomi.orale = 'Attuale';
  const g = L.aggiungiAltraGriglia(db, 'orale', 'Prova', L.normalizzaGrigliaOrale(grOra(ind('Contenuti', [[6, 'a'], [3, 'b']]))));
  db.ui.confronto.orale = g.id;
  const copia = L.migraDb(JSON.parse(JSON.stringify(db)));
  assert.strictEqual(copia.grigliaNomi.orale, 'Attuale');
  assert.strictEqual(copia.grigliaAltre.orale[0].nome, 'Prova');
  assert.strictEqual(copia.ui.confronto.orale, g.id);
  const ostile = JSON.parse(JSON.stringify(db));
  ostile.grigliaAltre = { orale: [{ id: '__proto__', nome: 'x', contenuto: db.grigliaOrale }, { id: 'ok', nome: 'y', contenuto: { indicatori: [] } },
    { id: 'ok2', nome: 'z'.repeat(100), contenuto: db.grigliaOrale }, { id: 'ok2', nome: 'doppia', contenuto: db.grigliaOrale }], scritto: 'no' };
  ostile.ui.confronto = { orale: 'inesistente', scritto: 5 };
  const c2 = L.migraDb(ostile);
  assert.deepStrictEqual(Array.from(c2.grigliaAltre.orale.map(x => x.id)), ['ok2']);
  assert.strictEqual(c2.grigliaAltre.orale[0].nome.length, 40);
  assert.deepStrictEqual(JSON.parse(JSON.stringify(c2.ui.confronto)), { scritto: null, orale: null });
});

test('confronto orale: stesso nome, livello più vicino alla stessa percentuale; il voto ufficiale non cambia', () => {
  const db = dbGriglie();
  const alt = L.normalizzaGrigliaOrale(grOra(ind('lessico', [[3, 'x'], [2, 'y'], [1, 'z']]), ind('Contenuti ', [[5, 'x'], [3, 'y'], [1, 'z']])));
  const ver = db.verifiche[0], st = db.studenti[0];
  const uff = L.statoStudenteOrale(db, ver, st);
  assert.strictEqual(uff.votoParziale, 6);
  const c = L.statoStudenteOrale(db, ver, st, alt);
  /* Contenuti 4/4 → 5/5; Lessico 2/2 → 3/3. L'ordine è quello della griglia di confronto. */
  assert.deepStrictEqual(Array.from(c.punti), [3, 5]);
  assert.strictEqual(c.votoParziale, 8);
  assert.strictEqual(c.completo, true);
  assert.strictEqual(L.statoStudenteOrale(db, ver, st).votoParziale, 6);
  assert.deepStrictEqual(Array.from(L.corrispondenzaIndicatori(db.grigliaOrale, alt)), [1, 0]);
});

test('confronto orale: a metà strada vince il livello più basso; indicatore senza corrispondente resta vuoto', () => {
  const db = dbGriglie();
  db.verifiche[0].righe.s1.orale.p = [3, null];
  const alt = L.normalizzaGrigliaOrale(grOra(ind('Contenuti', [[4, 'a'], [3, 'b'], [2, 'c'], [1, 'd']]), ind('Altro', [[2, 'a'], [1, 'b']]), ind('Altro2', [[1, 'a']])));
  const c = L.statoStudenteOrale(db, db.verifiche[0], db.studenti[0], alt);
  assert.deepStrictEqual(Array.from(c.punti), [3, null, null]);   // 3/4 → 3/4; «Altro» e «Altro2» non ci sono nella griglia ufficiale
  assert.strictEqual(c.completo, false);
  assert.strictEqual(c.votoParziale, 5);                    // 3 + minimi di «Altro» (1) e «Altro2» (1)
  const bassa = L.normalizzaGrigliaOrale(grOra(ind('Contenuti', [[4, 'a'], [2, 'b']])));
  assert.deepStrictEqual(Array.from(L.mappaPuntiOrale(db.grigliaOrale, bassa, [3, null])), [2]);  // 3/4 di 4 = 3: tra 4 e 2 vince il più basso
});

test('confronto orale: stesso numero di indicatori con nomi diversi → per posizione; rifiuto con la sua griglia', () => {
  const db = dbGriglie();
  const alt = L.normalizzaGrigliaOrale({ rifiuto: { punti: 3, testo: 'Rifiuto B' }, indicatori: [ind('Uno', [[4, 'a'], [2, 'b']]), ind('Due', [[2, 'a'], [1, 'b']])] });
  const c = L.statoStudenteOrale(db, db.verifiche[0], db.studenti[0], alt);
  assert.deepStrictEqual(Array.from(c.punti), [4, 2]);
  db.grigliaOrale.rifiuto = { punti: 1, testo: 'Rifiuto A' };
  db.verifiche[0].righe.s1.orale = { rifiuto: true, p: [] };
  assert.strictEqual(L.statoStudenteOrale(db, db.verifiche[0], db.studenti[0]).votoParziale, 1);
  assert.strictEqual(L.statoStudenteOrale(db, db.verifiche[0], db.studenti[0], alt).votoParziale, 3);
  const senza = L.normalizzaGrigliaOrale(grOra(ind('Contenuti', [[4, 'a']])));
  assert.strictEqual(L.statoStudenteOrale(db, db.verifiche[0], db.studenti[0], senza).votoParziale, null);
});


test('confronto orale: stessi punti → stessa voce; indicatore solo rinominato abbinato; massimi diversi → percentuale', () => {
  const off = L.normalizzaGrigliaOrale(grOra(ind('Contenuti', [[4, 'a'], [3, 'b'], [2, 'c']]), ind('Lessico', [[2, 'a'], [1, 'b']])));
  const stessi = L.normalizzaGrigliaOrale(grOra(ind('Conoscenze', [[4, 'A'], [3, 'B'], [2, 'C']]), ind('Lessico', [[2, 'A'], [1, 'B']])));
  assert.deepStrictEqual(Array.from(L.corrispondenzaIndicatori(off, stessi)), [0, 1]);   // «Conoscenze» solo rinominato
  assert.deepStrictEqual(Array.from(L.mappaPuntiOrale(off, stessi, [3, 1])), [3, 1]);
  const altroMax = L.normalizzaGrigliaOrale(grOra(ind('Contenuti', [[5, 'A'], [3, 'B'], [1, 'C']]), ind('Lessico', [[2, 'A'], [1, 'B']])));
  assert.deepStrictEqual(Array.from(L.mappaPuntiOrale(off, altroMax, [4, 2])), [5, 2]);   // 4/4 → 5/5
  assert.strictEqual(L.voceCorrispondente(off.indicatori[0], stessi.indicatori[0], 3).testo, 'B');
});

/* ---------- Chip predefiniti (1.29.0, ridotti a 6 nella 1.29.1) ---------- */
test('chip predefiniti: 6 voci valide, nomi nei limiti, senza doppioni, tutte per tutte le tipologie', () => {
  const P = L.CHIP_PREDEFINITI;
  deepEq(P.map(x => x[0]), ['Errore concettuale', 'Errore di calcolo', 'Errore di segno', 'Procedimento incompleto', 'Risultato senza procedimento', 'Non svolto']);
  P.forEach(([nome, tip]) => { assert.ok(nome.length > 0 && nome.length <= L.MAX_NOME_CHIP, nome); deepEq(tip, []); });
  assert.strictEqual(new Set(P.map(x => x[0].toLowerCase())).size, P.length);
});

test('chip predefiniti: si aggiungono, un secondo giro non crea doppioni, i chip tuoi restano', () => {
  const db = L.nuovoDb();
  const mio = L.creaChip(db, 'errore di segno', ['derivate']);   // stesso nome di un predefinito, in minuscolo
  const r = L.aggiungiChipPredefiniti(db);
  assert.strictEqual(r.aggiunti, 5);
  assert.strictEqual(r.presenti, 1);
  deepEq(mio.tipologie, ['derivate']);   // non toccato
  assert.strictEqual(db.chip.length, 6);
  assert.strictEqual(db.chip.find(c => c.nome === 'Errore concettuale').tipologie, undefined);
  const r2 = L.aggiungiChipPredefiniti(db);
  assert.strictEqual(r2.aggiunti, 0);
  assert.strictEqual(r2.presenti, 6);
  assert.strictEqual(db.chip.length, 6);
});

test('chip predefiniti: con il catalogo quasi pieno entrano solo quelli che ci stanno', () => {
  const db = L.nuovoDb();
  for (let i = 0; i < L.MAX_CHIP - 2; i++) L.creaChip(db, 'mio ' + i);
  const r = L.aggiungiChipPredefiniti(db);
  assert.strictEqual(r.aggiunti, 2);
  assert.strictEqual(r.pieno, 4);
  assert.strictEqual(db.chip.length, L.MAX_CHIP);
});

/* ---------- Assente nell'orale programmato (1.30.0) ---------- */
test('orale assente: impostaAssenteOrale toglie il voto, tiene i punteggi, esce da medie, conteggi ed esportazioni', () => {
  const { db, ver } = dbOrale();
  const sts = L.studentiDiClasse(db, '3B');
  L.impostaPuntoOrale(db, ver, sts[0], 0, db.grigliaOrale.indicatori[0].voci[0].punti);
  const prima = L.statoStudente(db, ver, sts[0]);
  assert.ok(prima.votoParziale != null);
  assert.strictEqual(L.impostaAssenteOrale(db, ver, sts[0], true), true);
  const s = L.statoStudente(db, ver, sts[0]);
  assert.strictEqual(s.votoParziale, null);
  assert.strictEqual(s.completo, false);
  assert.strictEqual(L.rigaDi(db, ver, sts[0]).orale.p[0], db.grigliaOrale.indicatori[0].voci[0].punti);   // punteggi conservati
  assert.strictEqual(L.avanzamentoOrale(db, ver).assenti, 1);
  assert.ok(!L.esportaLargoOrale(db, ver).includes(sts[0].cognome));
  assert.ok(!L.esportaLungoOrale(db, ver).includes(sts[0].cognome));
  assert.strictEqual(L.conteggioInterrogazioni(db, '3B').has(sts[0].id), false);
  L.impostaAssenteOrale(db, ver, sts[0], false);   // tolta l'assenza il voto ricompare
  assert.deepStrictEqual(L.statoStudente(db, ver, sts[0]).votoParziale, prima.votoParziale);
  assert.strictEqual(L.avanzamentoOrale(db, ver).assenti, 0);
});

test('orale assente: solo per le prove orali; backup e ripristino conservano l\'assenza', () => {
  const { db, ver } = dbOrale();
  const sts = L.studentiDiClasse(db, '3B');
  assert.strictEqual(L.impostaAssenteOrale(db, db.verifiche[0], sts[0], true), false);   // il primo è uno scritto
  assert.ok(!L.rigaDi(db, db.verifiche[0], sts[0]).assente);
  L.impostaAssenteOrale(db, ver, sts[1], true);
  const l = L.migraDb(JSON.parse(L.testoBackup(db, 'x')));
  const v2 = l.verifiche.find(v => v.id === ver.id);
  assert.strictEqual(v2.righe[sts[1].id].assente, true);
  assert.strictEqual(L.avanzamentoOrale(l, v2).assenti, 1);
});

console.log(ok + ' test superati' + (process.exitCode ? ' (con errori)' : ''));
