# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
Test delle griglie con nome e del confronto in Correzione (1.28.0) in Chrome headless.
Uso:  python3 tests/test_browser_griglie_versioni.py [cartella_app] [cartella_screenshot]
Solo dati e griglie FINTI.
"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aiuti import con_apertura_automatica

APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SHOT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(APP, 'tests', 'screenshot'))
CHROME = '/usr/bin/google-chrome'
os.makedirs(SHOT, exist_ok=True)

SCRITTO_A = '6\tdescrittore A sei\n8-10\tdescrittore A alto'
SCRITTO_B = '6\tdescrittore B sei\n8-10\tdescrittore B alto'
ORALE_A = '\n'.join(['# ALFA | primo', '4 | alfa quattro', '2 | alfa due', '# BETA | secondo', '2 | beta due', '1 | beta uno'])
ORALE_B = '\n'.join(['# ALFA | primo', '5 | alfa B cinque', '3 | alfa B tre', '1 | alfa B uno', '# BETA | secondo', '3 | beta B tre', '1 | beta B uno'])

def dati():
    stud = [('s1', 'Rossi', 'Mario', '3B'), ('s2', 'Bianchi', 'Anna', '3B')]
    return {
        'schema': 1,
        'studenti': [{'id': i, 'cognome': c, 'nome': n, 'classe': k, 'dsa': False} for i, c, n, k in stud],
        'tipi': [{'id': 't_norm', 'nome': 'Normale'}], 'tipoDefault': 't_norm', 'tipoDefaultDsa': 't_norm',
        'verifiche': [
            {'id': 'v1', 'classe': '3B', 'data': '2026-12-01', 'argomento': 'Scritto finto', 'esercizi': {'t_norm': 2}, 'righe': {}},
            {'id': 'v2', 'classe': '3B', 'data': '2026-12-02', 'argomento': 'Orale finto', 'esercizi': {}, 'prova': 'orale', 'righe': {}}],
        'ui': {'tab': 'impostazioni', 'verificaId': 'v1', 'gruppo': 'studente', 'ordine': 'cognome', 'dir': 1, 'avanza': False},
    }

def server():
    class S(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=APP))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s

ok = 0
def verifica(cond, msg):
    global ok
    if not cond: raise AssertionError(msg)
    ok += 1

def main():
    s = server()
    url = f'http://127.0.0.1:{s.server_address[1]}/index.html'
    errori = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = con_apertura_automatica(b.new_page(viewport={'width': 800, 'height': 1200}, has_touch=True))
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.on('dialog', lambda d: d.accept())
        pg.add_init_script('if(!localStorage.getItem("correttore.db")) localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(dati())))
        db = lambda: json.loads(pg.evaluate('localStorage.getItem("correttore.db")'))
        pg.goto(url)

        # 1. Griglie predefinite: nome modificabile, importazione sulla predefinita
        verifica(pg.locator('[data-gr-sel=scritto] option').count() == 2, 'scritto: predefinita + «Nuova griglia»')
        verifica('Griglia 1' in pg.locator('[data-gr-sel=scritto] option').first.inner_text(), 'nome predefinito «Griglia 1»')
        pg.fill('#imp-nome-scritto', 'Vecchia')
        pg.fill('#imp-griglia', SCRITTO_A)
        pg.click('[data-az=importa-griglia]')
        verifica(db()['grigliaNomi']['scritto'] == 'Vecchia' and len(db()['griglia']) == 2, 'predefinita scritto salvata con il nome scelto')
        pg.fill('#imp-nome-orale', 'Orale vecchia')
        pg.fill('#imp-griglia-orale', ORALE_A)
        pg.click('[data-az=importa-griglia-orale]')
        verifica(db()['grigliaNomi']['orale'] == 'Orale vecchia' and db()['grigliaOrale'] is not None, 'predefinita orale salvata con il nome scelto')

        # 2. Nuove griglie di prova
        pg.select_option('[data-gr-sel=scritto]', 'nuova')
        verifica(pg.input_value('#imp-nome-scritto') == 'Griglia 1' or pg.input_value('#imp-nome-scritto') == 'Griglia 2', 'nome automatico proposto')
        verifica(pg.input_value('#imp-griglia') == '', 'testo vuoto per la nuova')
        pg.fill('#imp-nome-scritto', 'Nuova')
        pg.fill('#imp-griglia', SCRITTO_B)
        pg.click('[data-az=importa-griglia]')
        d = db()
        verifica([g['nome'] for g in d['grigliaAltre']['scritto']] == ['Nuova'], 'altra griglia scritto salvata')
        verifica(d['griglia'][0]['voci'] == ['descrittore A sei'], 'la predefinita non è cambiata')
        verifica(pg.input_value('#imp-nome-scritto') == 'Nuova' and 'B sei' in pg.input_value('#imp-griglia'), 'dopo il salvataggio resta selezionata la nuova')
        pg.select_option('[data-gr-sel=orale]', 'nuova')
        pg.fill('#imp-nome-orale', 'Orale nuova')
        pg.fill('#imp-griglia-orale', ORALE_B)
        pg.click('[data-az=importa-griglia-orale]')
        verifica([g['nome'] for g in db()['grigliaAltre']['orale']] == ['Orale nuova'], 'altra griglia orale salvata')
        pg.screenshot(path=f'{SHOT}/gv1_impostazioni.png')

        # 3. Scritto: confronto in Correzione, senza toccare i punteggi
        pg.click('nav [data-tab=correzione]') if pg.locator('nav [data-tab=correzione]').count() else pg.evaluate("() => { db.ui.tab = 'correzione'; db.ui.verificaId = 'v1'; salva(); render(); }")
        pg.evaluate("() => { db.ui.tab = 'correzione'; db.ui.verificaId = 'v1'; salva(); render(); }")
        verifica(pg.locator('[data-confronto=scritto]').count() == 1, 'selettore del confronto presente con altre griglie')
        verifica('Vecchia' in pg.locator('[data-confronto=scritto] option').first.inner_text(), 'la voce predefinita porta il suo nome')
        pg.click('.riga[data-key="s1|0"] .pulsanti button[data-v="6"]')
        verifica('descrittore A sei' in pg.inner_text('#striscia'), 'striscia con la griglia predefinita')
        pg.select_option('[data-confronto=scritto]', db()['grigliaAltre']['scritto'][0]['id'])
        verifica(db()['ui']['confronto']['scritto'] is not None, 'confronto salvato')
        verifica(db()['verifiche'][0]['righe']['s1']['punti'][0] == 6, 'i punteggi non cambiano')
        pg.click('.riga[data-key="s1|1"] .pulsanti button[data-v="8"]')
        t = pg.inner_text('#striscia')
        verifica('descrittore B alto' in t and 'Nuova' in t, 'striscia con la griglia di confronto e il suo nome')
        pg.select_option('[data-confronto=scritto]', '')
        verifica(db()['ui']['confronto']['scritto'] is None, 'tornando alla predefinita il confronto si spegne')

        # 4. Orale: stesse scelte, voto con l'altra griglia
        pg.evaluate("() => { db.ui.verificaId = 'v2'; salva(); render(); }")
        pg.click('.orale-st[data-st=s1] .orale-testa')
        for i, pt in ((0, '4'), (1, '2')):
            sc = pg.locator(f'.orale-st[data-st=s1] .orale-scheda[data-i="{i}"]')
            if sc.get_attribute('aria-expanded') != 'true': sc.click()
            pg.locator(f'.orale-st[data-st=s1] .orale-voce[data-p="{pt}"]').first.click()
        verifica('Voto 6' in pg.inner_text('.orale-st[data-st=s1] .orale-totale').replace('\u00a0', ' '), 'voto ufficiale 6 con la predefinita')
        verifica(pg.locator('.orale-confronto').count() == 0, 'senza confronto nessun riquadro')
        pg.select_option('[data-confronto=orale]', db()['grigliaOrale' if False else 'grigliaAltre']['orale'][0]['id'])
        box = pg.inner_text('.orale-st[data-st=s1] .orale-confronto')
        verifica('Orale nuova' in box and 'Voto 8' in box, 'riquadro di confronto: 5 + 3 = 8, ' + box)
        verifica('+2' in box and 'Orale vecchia' in box, 'differenza rispetto alla predefinita')
        verifica('Orale nuova' in pg.inner_text('.orale-st[data-st=s1] .orale-testa'), 'voto di confronto anche nella riga dello studente')
        verifica('Voto 6' in pg.inner_text('.orale-st[data-st=s1] .orale-totale').replace('\u00a0', ' '), 'il voto ufficiale resta 6')
        verifica(db()['verifiche'][1]['righe']['s1']['orale']['p'] == [4, 2], 'i punti salvati restano quelli della predefinita')
        pg.screenshot(path=f'{SHOT}/gv2_orale.png')
        pg.reload()
        verifica(pg.locator('.orale-confronto').count() == 1 or pg.locator('[data-confronto=orale]').input_value() != '', 'il confronto scelto resta dopo il ricaricamento')

        # 5. Rendi predefinita e rimuovi
        pg.evaluate("() => { db.ui.tab = 'impostazioni'; salva(); render(); }")
        pg.select_option('[data-gr-sel=orale]', db()['grigliaAltre']['orale'][0]['id'])
        pg.click('[data-az=griglia-predefinita][data-tipo=orale]')
        d = db()
        verifica(d['grigliaNomi']['orale'] == 'Orale nuova' and d['grigliaAltre']['orale'][0]['nome'] == 'Orale vecchia', 'predefinita scambiata')
        verifica(d['grigliaAltre']['orale'][0]['contenuto']['indicatori'][0]['voci'][0]['punti'] == 4, 'la vecchia resta tra le altre')
        pg.select_option('[data-gr-sel=scritto]', '')
        pg.click('[data-az=rimuovi-griglia]')
        d = db()
        verifica(d['grigliaNomi']['scritto'] == 'Nuova' and d['grigliaAltre']['scritto'] == [], 'rimuovendo la predefinita ne sale una delle altre')
        pg.select_option('[data-gr-sel=orale]', db()['grigliaAltre']['orale'][0]['id'])
        pg.click('[data-az=rimuovi-griglia-orale]')
        verifica(db()['grigliaAltre']['orale'] == [] and db()['grigliaOrale'] is not None, 'rimossa un\'altra griglia, la predefinita resta')
        verifica(not errori, 'nessun errore JavaScript: ' + '; '.join(errori))
        b.close()
    print(f'griglie con nome: {ok} test superati')

main()
