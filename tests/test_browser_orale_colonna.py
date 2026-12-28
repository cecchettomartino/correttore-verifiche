# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
1.34.0: colonna «Orale» unica con le date, e avviso di backup in alto. Solo dati finti.
Uso:  python3 tests/test_browser_orale_colonna.py [cartella_app] [cartella_screenshot]
"""
import json, os, sys, datetime
sys.path.insert(0, os.path.dirname(__file__))
from test_browser_blocco import APP, SHOT, CHROME, dati, server
from playwright.sync_api import sync_playwright

ok = 0
def verifica(cond, msg):
    global ok
    if not cond: raise AssertionError(msg)
    ok += 1

def main():
    d = dati()
    d['studenti'] = [{'id': i, 'cognome': c, 'nome': 'X', 'classe': '1Z'} for i, c in
                     (('s1', 'Alfa'), ('s2', 'Beta'), ('s3', 'Gamma'))] + [{'id': 'sx', 'cognome': 'Delta', 'nome': 'X', 'classe': '2Z'}]
    d['grigliaOrale'] = {'indicatori': [{'nome': n, 'descrizione': '', 'voci': [{'punti': p, 'testo': 't'} for p in (1, 3, 5)]}
                                        for n in ('Uno', 'Due')], 'rifiuto': None}
    orale = lambda p, data=None: {'tipo': 't_norm', 'assente': False, 'punti': [], 'orale': dict({'rifiuto': False, 'p': p}, **({'data': data} if data else {}))}
    d['verifiche'] = [
        {'id': 'o1', 'classe': '1Z', 'data': '2026-10-05', 'argomento': '', 'prova': 'orale', 'esercizi': {},
         'righe': {'s1': orale([5, 3], '2026-10-20'), 's2': orale([3, 3])}},
        {'id': 'o2', 'classe': '1Z', 'data': '2026-11-02', 'argomento': '', 'prova': 'orale', 'esercizi': {},
         'righe': {'s2': orale([5, 5], '2026-11-09'), 'sx': orale([5, 5], '2026-11-15')}},   # sx: ha cambiato classe
        {'id': 'v1', 'classe': '1Z', 'data': '2026-12-01', 'argomento': 'Uno', 'esercizi': {'t_norm': 1},
         'righe': {'s1': {'tipo': 't_norm', 'assente': False, 'punti': [6]}}},
    ]
    d['ui'] = {'tab': 'riepilogo', 'verificaId': 'v1', 'riepilogo': {'c_1Z': 'tutte'}}
    s, errori = server(), []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 412, 'height': 900})
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.add_init_script('if(!localStorage.getItem("correttore.db")) localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(d)))
        url = f'http://127.0.0.1:{s.server_address[1]}/index.html'
        pg.goto(url)
        apri = lambda: pg.evaluate("document.querySelectorAll('.sez-testa[aria-expanded=false]').forEach(x=>x.click())")
        apri()
        tab = pg.locator('table.tab').first
        testa = lambda: [' '.join(t.split()) for t in tab.locator('thead th').all_inner_texts()]
        cella = lambda i: ' '.join(tab.locator('tbody tr[data-st="%s"] td.orale-col' % i).inner_text().split())
        verifica(sum('Orale' in t for t in testa()) == 1, 'una sola colonna orale: %s' % testa())
        verifica(cella('s1').endswith('20/10') and cella('s3') == '·', 'data dello studente: %s / %s' % (cella('s1'), cella('s3')))
        verifica(cella('s2').index('05/10') < cella('s2').index('09/11'), 'due voti dal più vecchio: ' + cella('s2'))
        nomi = lambda: tab.locator('tbody tr td.nome').all_inner_texts()
        tab.locator('th[data-col="or0"]').click(position={'x': 8, 'y': 8})
        verifica(nomi() == ['Beta X', 'Alfa X', 'Gamma X'], 'ordine di interrogazione: %s' % nomi())
        chiusa = len(testa())
        tab.locator('[data-mostra="orc:1Z"]').click()
        verifica(len(testa()) == chiusa + 3 and any('09/11' in t for t in testa()), 'una colonna per giorno: %s' % testa())
        pg.screenshot(path=os.path.join(SHOT, 'orali.png'))

        # orale in primo piano: la data dell'interrogazione sta sotto il voto
        pg.evaluate("db.ui.riepilogo.c_1Z = 'o1'; render()")
        riga = lambda i: ' '.join(tab.locator('tbody tr[data-st="%s"]' % i).inner_text().split())
        verifica('20/10' in riga('s1') and '05/10' in riga('s2'), 'data nella verifica mostrata: %s / %s' % (riga('s1'), riga('s2')))
        pg.evaluate("db.ui.riepilogo.c_1Z = 'tutte'; render()")

        # avviso di backup: dati mai salvati, ma nessuna modifica rispetto al nulla
        avviso = pg.locator('#promemoria')
        verifica(avviso.is_visible(), 'mai salvato: l avviso compare')
        avviso.locator('.chiudi').click()
        verifica(not avviso.is_visible(), 'si chiude')
        # in Correzione la barra degli strumenti resta sotto la testata, avviso compreso
        dist = "document.querySelector('.strumenti').getBoundingClientRect().top - document.querySelector('header.testata').getBoundingClientRect().bottom"
        lungo = "document.querySelector('.app').style.minHeight = '3000px'; document.querySelector('#contenuto').style.minHeight = '3000px'; window.scrollTo(0, 900)"
        pg.evaluate("vaiA('correzione')"); pg.evaluate(lungo)
        senza = pg.evaluate(dist)
        pg.evaluate("stato.promChiuso = null; aggiornaPromemoria()"); pg.evaluate(lungo)
        verifica(avviso.is_visible() and abs(pg.evaluate(dist) - senza) < 1, 'l avviso non copre gli strumenti: %s / %s' % (pg.evaluate(dist), senza))
        pg.evaluate("vaiA('riepilogo')")
        avviso.locator('.chiudi').click()
        pg.evaluate("db.ui.promModifiche = 3; stato.promChiuso = null; db.ui.promGiorni = 0; db.ui.modifiche = 0; salva()")
        verifica(not avviso.is_visible(), 'sotto soglia')
        pg.evaluate("for (let i = 0; i < 3; i++) { db.studenti[0].nome = 'n' + i; salva(); }")
        verifica(not avviso.is_visible(), 'mentre si lavora non compare e non sposta nulla')
        pg.evaluate("vaiA('riepilogo')")
        verifica(avviso.is_visible() and '3 modifiche' in avviso.inner_text(), 'al cambio scheda, dopo 3 modifiche')
        pg.screenshot(path=os.path.join(SHOT, 'avviso.png'))
        pg.evaluate("window.showSaveFilePicker = undefined")
        with pg.expect_download():
            avviso.locator('.salva').click()
        verifica(not avviso.is_visible() and pg.evaluate('db.ui.modifiche') == 0, 'salvato: l avviso sparisce')
        oggi = datetime.date.today().isoformat()
        nuova = pg.evaluate("(() => { const v = db.verifiche.find(x => x.id === 'o2'), st = db.studenti[2]; impostaPuntoOrale(db, v, st, 0, 5); return v.righe.s3.orale.data; })()")
        verifica(nuova[:4] == oggi[:4] and len(nuova) == 10, 'la data si salva al primo punteggio: ' + nuova)
        verifica(pg.evaluate("migraDb(JSON.parse(JSON.stringify(db))).verifiche.find(x => x.id === 'o2').righe.s3.orale.data") == nuova, 'il backup la conserva')
        pg.evaluate("db.ui.promModifiche = 1; db.ui.modifiche = 1; db.studenti[0].nome = 'z'; salva(); vaiA('impostazioni')")
        verifica(avviso.is_visible(), 'avviso visibile prima di cancellare')
        pg.evaluate("window.confirm = () => true; stato.promChiuso = 500; cancellaTutto()")
        verifica(not avviso.is_visible() and pg.evaluate('stato.promChiuso') is None, 'cancellati i dati, l avviso sparisce e riparte da zero')
        b.close()
    s.shutdown()
    verifica(not errori, errori)
    print('orale in colonna: %d test superati' % ok)

main()
