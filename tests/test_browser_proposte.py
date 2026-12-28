# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
1.33.0: Riepilogo «Tutte, compatte» e proposta di voto. Solo dati finti.
Uso:  python3 tests/test_browser_proposte.py [cartella_app] [cartella_screenshot]
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from test_browser_blocco import APP, SHOT, CHROME, dati, server
from playwright.sync_api import sync_playwright

ok = 0
def verifica(cond, msg):
    global ok
    if not cond: raise AssertionError(msg)
    ok += 1

def apri_con(b, url, d, errori, larghezza=412):
    pg = b.new_page(viewport={'width': larghezza, 'height': 800})
    pg.on('pageerror', lambda e: errori.append(str(e)))
    pg.add_init_script('localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(d)))
    pg.goto(url)
    pg.evaluate("document.querySelectorAll('.sez-testa[aria-expanded=false]').forEach(x=>x.click())")
    return pg

def senza_data(b, url, d, errori):
    """Verifica senza data in primo piano: la proposta è di un periodo preciso (l'ultimo), non della media dell'anno."""
    d = json.loads(json.dumps(d))
    d['verifiche'].append({'id': 'v4', 'classe': '1Z', 'data': '', 'argomento': 'Quattro', 'esercizi': {'t_norm': 2},
                           'righe': {'s1': {'tipo': 't_norm', 'assente': False, 'punti': [10, 10]}}})
    pg = apri_con(b, url, d, errori)
    pg.select_option('select[data-riep="1Z"]', 'v4')
    verifica('2° Pent.' in pg.locator('[data-az="proponi"]').inner_text(), 'periodo scritto sul pulsante')
    pg.click('[data-az="proponi"]')
    p = pg.evaluate('db.proposte')
    verifica(p == {'s1': {'2° Pentamestre': 10}}, 'senza data: media e chiave dello stesso periodo: %s' % p)
    pg.close()

def schermo_stretto(b, url, d, errori):
    """Tra il nome e le due colonne fisse a destra resta lo spazio per almeno una colonna di voto."""
    d = json.loads(json.dumps(d))
    d['studenti'][0].update(cognome='Alfabetagamma', nome='Finto Secondo')
    for larghezza in (320, 360):
        pg = apri_con(b, url, d, errori, larghezza)
        for vista in ('v1', 'tutte'):
            pg.select_option('select[data-riep="1Z"]', vista)
            q = pg.evaluate("""() => { const r = c => document.querySelector('table.tab tbody ' + c).getBoundingClientRect();
                const sotto = getComputedStyle(document.querySelector('table.tab td.media')).position === 'sticky' ? r('td.media') : r('td.prop');
                return { spazio: sotto.left - r('td.nome').right, colonna: r('td.altra').width }; }""")
            verifica(q['spazio'] >= q['colonna'], 'spazio per i voti a %d px, %s: %s' % (larghezza, vista, q))
        pg.close()

def main():
    d = dati()
    d['studenti'] = [{'id': i, 'cognome': c, 'nome': 'X', 'classe': '1Z'} for i, c in
                     (('s1', 'Alfa'), ('s2', 'Beta'), ('s3', 'Gamma'), ('s4', 'Delta'))]
    riga = lambda p, **k: dict({'tipo': 't_norm', 'assente': False, 'punti': p}, **k)
    # voto = 0,9 * media dei punti + 1
    d['verifiche'] = [
        {'id': 'v1', 'classe': '1Z', 'data': '2026-10-10', 'argomento': 'Uno', 'esercizi': {'t_norm': 2},
         'righe': {'s1': riga([6, 6]), 's2': riga([7, 6]), 's3': riga([8, None])}},
        {'id': 'v2', 'classe': '1Z', 'data': '2026-11-10', 'argomento': 'Due', 'esercizi': {'t_norm': 2},
         'righe': {'s1': riga([6, 7]), 's2': riga([6, 6]), 's3': riga([8, 8])}},
        {'id': 'v3', 'classe': '1Z', 'data': '2027-01-15', 'argomento': 'Tre', 'esercizi': {'t_norm': 2},
         'righe': {'s1': riga([10, 10])}},
    ]
    d['ui'] = {'tab': 'riepilogo', 'verificaId': 'v2'}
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
        cella = lambda i: tab.locator('tbody tr[data-st="%s"] td.prop' % i)
        salvate = lambda: pg.evaluate('JSON.parse(localStorage.getItem("correttore.db")).proposte || {}')
        testa = lambda: [' '.join(t.split()) for t in tab.locator('thead th').all_inner_texts()]
        verifica(testa()[-1].lower().startswith('voto') and 'E1' in testa(), 'vista normale con la colonna proposta: %s' % testa())
        pg.select_option('select[data-riep="1Z"]', 'tutte')
        verifica('E1' not in testa() and 'Tot' not in testa(), 'nessuna verifica in primo piano: %s' % testa())
        verifica(tab.locator('td[data-p]').count() == 0 and pg.locator('[data-az="al-correggi"]').count() == 0, 'solo visione')
        verifica(pg.locator('button[data-periodo].attivo').inner_text() == '2° Pent.', 'parte dall ultimo periodo')
        pg.click('button[data-periodo="1° Trimestre"]')
        verifica(testa()[-2] == 'Media' and len(testa()) == 5, 'due verifiche del trimestre, media, proposta: %s' % testa())
        tab.locator('[data-mostra="det:v1"]').click()
        verifica(tab.locator('tbody tr[data-st="s1"] td.det').all_inner_texts() == ['6', '6'], 'punteggi apribili')
        tab.locator('tbody tr[data-st="s1"] td.det').first.click()
        verifica(pg.locator('.velo').count() == 0, 'punteggi non modificabili')
        cella('s2').click()
        pg.click('.velo button[data-v="5"]')
        verifica(salvate() == {'s2': {'1° Trimestre': 5}} and '≠' in cella('s2').inner_text(), 'voto a mano, segnato se diverso: %s' % salvate())
        pg.click('[data-az="proponi"]')
        testo = pg.locator('.velo').inner_text()
        verifica('Saltati' in testo and 'Gamma' in testo, 'incompleto saltato: %s' % testo)
        pg.click('.velo [data-az="chiudi"]')
        # Alfa: (6,40 + 6,85) / 2 = 6,625 -> 7; Beta resta 5; Delta senza voti
        verifica(salvate() == {'s2': {'1° Trimestre': 5}, 's1': {'1° Trimestre': 7}}, 'riempie solo i vuoti: %s' % salvate())
        pg.screenshot(path=os.path.join(SHOT, 'compatta.png'))
        pg.reload(); apri()
        verifica(salvate()['s1']['1° Trimestre'] == 7 and pg.input_value('select[data-riep="1Z"]') == 'tutte', 'resta dopo il ricaricamento')
        pg.click('button[data-periodo="2° Pentamestre"]')
        verifica(cella('s1').inner_text() == '＋', 'periodi separati')
        pg.click('[data-az="proponi"]')
        verifica(salvate()['s1'] == {'1° Trimestre': 7, '2° Pentamestre': 10}, 'proposta del 2° periodo: %s' % salvate())
        pg.click('#barra-annulla button')
        verifica(salvate()['s1'] == {'1° Trimestre': 7}, 'annulla: %s' % salvate())
        # annulla non tocca un voto cambiato a mano dopo l'inserimento
        pg.click('[data-az="proponi"]')
        cella('s1').click(); pg.click('.velo button[data-v="9"]')
        pg.click('#barra-annulla button')
        verifica(salvate()['s1'] == {'1° Trimestre': 7, '2° Pentamestre': 9}, 'annulla lascia il voto a mano: %s' % salvate())
        cella('s1').click(); pg.click('.velo [data-az="vuoto"]')
        casi = pg.evaluate('[6.5, 6.49, 6.495, 0.2, 10].map(arrotondaProposta)')
        verifica(casi == [7, 6, 7, 1, 10], 'arrotondamento: %s' % casi)
        export = pg.evaluate("esportaRiepilogo(db, db.verifiche[0]).split('\\n')")
        verifica(export[0].endswith('Proposta 1° Trimestre') and export[2].endswith('\t5'), 'esportazione: %s' % export)
        giro = pg.evaluate("migraDb(JSON.parse(JSON.stringify(db))).proposte")
        verifica(giro == salvate(), 'il backup conserva le proposte: %s' % giro)
        ostile = pg.evaluate("""migraDb(Object.assign(JSON.parse(JSON.stringify(db)), {proposte: {s2: {'1° Trimestre': 11, x: 3}, zz: {'1° Trimestre': 6}}})).proposte""")
        verifica(ostile == {}, 'valori non validi scartati: %s' % ostile)
        uguale = pg.evaluate("(() => { const a = nuovoDb(), b = JSON.parse(JSON.stringify(a)); delete b.proposte; return impronta(a) === impronta(b); })()")
        verifica(uguale, 'impronta invariata senza proposte')
        senza_data(b, url, d, errori)
        schermo_stretto(b, url, d, errori)
        b.close()
    s.shutdown()
    verifica(not errori, errori)
    print('proposte: %d test superati' % ok)

main()
