# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
Test della nota per studente (1.22.0): campo in Correzione, salvataggio, PDF. Solo dati finti.
Uso:  python3 tests/test_browser_note.py [cartella_app] [cartella_screenshot]
"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright

APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SHOT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(APP, 'tests', 'screenshot'))
CHROME = '/usr/bin/google-chrome'
os.makedirs(SHOT, exist_ok=True)

def dati():
    return {'schema': 1,
        'studenti': [{'id': 's1', 'cognome': 'Finto', 'nome': 'Uno', 'classe': '1Z', 'dsa': False},
                     {'id': 's2', 'cognome': 'Finto', 'nome': 'Due', 'classe': '1Z', 'dsa': False}],
        'tipi': [{'id': 't_norm', 'nome': 'Normale'}], 'tipoDefault': 't_norm', 'tipoDefaultDsa': 't_norm',
        'verifiche': [{'id': 'v1', 'classe': '1Z', 'data': '2026-12-01', 'argomento': 'Finta', 'esercizi': {'t_norm': 2},
                       'righe': {'s1': {'tipo': 't_norm', 'assente': False, 'punti': [8, 9]}}}],
        'griglia': [{'punti': '1-10', 'voci': ['descrittore finto']}],
        'ui': {'tab': 'correzione', 'verificaId': 'v1', 'gruppo': 'studente', 'ordine': 'cognome', 'dir': 1, 'avanza': False}}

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
    errori = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 390, 'height': 844}, has_touch=True)
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.add_init_script('if(!localStorage.getItem("correttore.db")) localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(dati())))
        riga = lambda sid: json.loads(pg.evaluate('localStorage.getItem("correttore.db")'))['verifiche'][0]['righe'].get(sid, {})
        pg.goto(f'http://127.0.0.1:{s.server_address[1]}/index.html')
        uno = '.nota-st[data-nota-st="s1"]'
        verifica(pg.locator('.nota-st').count() == 2 and pg.locator('textarea[data-nota]').count() == 0, 'pulsante per ogni studente, campo nascosto')
        pg.click(uno + ' [data-az="nota-apri"]')
        verifica(pg.evaluate("document.activeElement.dataset.nota") == 's1', 'campo aperto e attivo')
        pg.keyboard.type('Rivedi le frazioni 123')
        verifica(pg.inner_text(uno + ' .conta-nota') == '22/200', 'contatore')
        pg.wait_for_timeout(800)
        verifica(riga('s1')['nota'] == 'Rivedi le frazioni 123' and riga('s1')['punti'] == [8, 9], 'salvata, punteggi intatti')
        pg.screenshot(path=os.path.join(SHOT, 'nota.png'))
        pg.fill(uno + ' textarea', 'seconda versione')
        pg.reload()   # subito, senza aspettare la pausa di salvataggio
        verifica(pg.input_value(uno + ' textarea') == 'seconda versione', 'resta dopo la chiusura, campo aperto')
        pg.click('.riga[data-key="s2|0"] button[data-v="7"]')
        verifica(pg.input_value(uno + ' textarea') == 'seconda versione', 'un punteggio non tocca la nota')
        pdf = pg.evaluate("""() => {
            const v = db.verifiche[0];
            return documentoPdf(pagineGriglie(datiGriglie(db, v).schede, Object.assign({griglia: db.griglia}, opzioniStampa(db)))); }""")
        verifica('Eventuali annotazioni:' in pdf and 'seconda versione' in pdf, 'nel PDF anche con le righe spente')
        pg.click(uno + ' [data-az="nota-chiudi"]')
        verifica(pg.locator(uno + ' textarea').count() == 0 and 'seconda versione' in pg.inner_text(uno), 'chiusa, con anteprima')
        verifica(riga('s1')['nota'] == 'seconda versione', 'chiudere non cancella')
        pg.click(uno + ' [data-az="nota-apri"]')
        verifica(pg.input_value(uno + ' textarea') == 'seconda versione', 'si riapre con il testo')
        due = '.nota-st[data-nota-st="s2"]'
        pg.click(due + ' [data-az="nota-apri"]'); pg.click(due + ' [data-az="nota-chiudi"]')
        verifica(pg.locator(due + ' textarea').count() == 0 and pg.inner_text(due).strip() == '📝 Nota', 'vuota: torna il pulsante')
        pg.fill(uno + ' textarea', '')
        pg.wait_for_timeout(800)
        verifica('nota' not in riga('s1'), 'svuotata: campo tolto dai dati')
        b.close()
    s.shutdown()
    verifica(not errori, 'errori JS: %s' % errori)
    print(f'note: {ok} test superati')

main()
