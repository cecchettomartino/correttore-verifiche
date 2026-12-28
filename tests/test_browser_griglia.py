# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
Test del menu ☰ e della griglia consultabile in Correzione (1.20.0) in Chrome headless, con tocco vero (CDP).
Uso:  python3 tests/test_browser_griglia.py [cartella_app] [cartella_screenshot]
Solo dati e griglia FINTI.
"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright

APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SHOT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(APP, 'tests', 'screenshot'))
CHROME = '/usr/bin/google-chrome'
os.makedirs(SHOT, exist_ok=True)

def dati():
    stud = [('s1', 'Rossi', 'Mario', '3B'), ('s2', 'Bianchi', 'Anna', '3B'), ('s3', 'Verdi', 'Luca', '3B'), ('s4', 'Neri', 'Giulia', '4A')]
    return {
        'schema': 1,
        'studenti': [{'id': i, 'cognome': c, 'nome': n, 'classe': k, 'dsa': False} for i, c, n, k in stud],
        'tipi': [{'id': 't_norm', 'nome': 'Normale'}], 'tipoDefault': 't_norm', 'tipoDefaultDsa': 't_norm',
        'verifiche': [
            {'id': 'v1', 'classe': '3B', 'data': '2026-12-01', 'argomento': 'Scritto finto', 'esercizi': {'t_norm': 2},
             'righe': {'s1': {'tipo': 't_norm', 'assente': False, 'punti': [10, 10]}}},
            {'id': 'v2', 'classe': '4A', 'data': '2026-12-02', 'argomento': 'Altra classe', 'esercizi': {'t_norm': 1}, 'righe': {}}],
        'ui': {'tab': 'impostazioni', 'verificaId': 'v1', 'gruppo': 'studente', 'ordine': 'cognome', 'dir': 1, 'avanza': False},
    }

def server():
    class S(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=APP))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s

GRIGLIA = [
    {'punti': '1-2', 'voci': ['Esercizio non svolto o quasi (testo finto)']},
    {'punti': '3-4', 'voci': ['Procedimento molto incompleto (finto)', 'Errori concettuali gravi (finto)']},
    {'punti': '5', 'voci': ['Procedimento parziale (finto)', 'Alcuni errori di calcolo (finto)']},
    {'punti': '6', 'voci': ['Procedimento essenziale corretto (finto)', 'Qualche imprecisione (finto)']},
    {'punti': '7-8', 'voci': ['Procedimento corretto, lievi errori (finto)']},
    {'punti': '9', 'voci': ['Procedimento corretto e ordinato (finto)']},
]
ok = 0
def verifica(c, msg):
    global ok
    if not c:
        raise AssertionError(msg)
    ok += 1

def punti(pg, st, k):
    return pg.evaluate("([s,k]) => { const r = JSON.parse(localStorage.getItem(CHIAVE_DB)).verifiche[0].righe[s]; return r && r.punti[k] !== undefined ? r.punti[k] : null; }", [st, k])

def centro(pg, sel):
    b = pg.locator(sel).bounding_box()
    return {'x': b['x'] + b['width'] / 2, 'y': b['y'] + b['height'] / 2}

def main():
    s = server()
    url = f'http://127.0.0.1:{s.server_address[1]}/index.html'
    errori = []
    d = dati()
    d['griglia'] = GRIGLIA
    d['ui']['tab'] = 'correzione'
    d['verifiche'][0]['righe'] = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        ctx = b.new_context(viewport={'width': 800, 'height': 1280}, has_touch=True, is_mobile=True)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.on('dialog', lambda x: x.accept())
        pg.goto(url)
        pg.evaluate("d => localStorage.setItem(CHIAVE_DB, JSON.stringify(d))", d)
        pg.reload()
        cdp = ctx.new_cdp_session(pg)
        tocco = lambda tipo, punto=None: cdp.send('Input.dispatchTouchEvent', {'type': tipo, 'touchPoints': [punto] if punto else []})
        btn = lambda st, k, v: f'.riga[data-key="{st}|{k}"] .pulsanti button[data-v="{v}"]'

        # Menu
        verifica(pg.is_hidden('#schede'), 'menu chiuso all\'avvio')
        pg.tap('#btn-menu')
        verifica(pg.is_visible('#schede') and pg.is_visible('#menu-griglia'), 'menu aperto, con la griglia')
        pg.screenshot(path=f'{SHOT}/g1_menu.png')
        pg.touchscreen.tap(30, 600)
        verifica(pg.is_hidden('#schede'), 'toccando fuori si chiude')
        # Il pulsante ☰ non alza l'intestazione: la barra degli strumenti (sticky sotto) resta tutta toccabile
        pg.evaluate("() => { document.body.style.minHeight = '4000px'; window.scrollTo(0, 400); }")
        sel = pg.locator('[data-imp=gruppo]').bounding_box()
        verifica(pg.evaluate("([x, y]) => !!document.elementFromPoint(x, y).closest('.strumenti')", [sel['x'] + 20, sel['y'] + 3]), 'strumenti non coperti dall\'intestazione')
        pg.evaluate("() => { document.body.style.minHeight = ''; window.scrollTo(0, 0); }")

        # Pressione lunga: mostra senza assegnare
        c = centro(pg, btn('s1', 0, 6))
        tocco('touchStart', c); pg.wait_for_timeout(700)
        verifica(pg.is_visible('#spia') and 'essenziale' in pg.inner_text('#spia'), 'riquadro con la fascia del 6')
        pg.screenshot(path=f'{SHOT}/g2_pressione.png')
        tocco('touchEnd'); pg.wait_for_timeout(500)
        verifica(pg.is_hidden('#spia'), 'al rilascio sparisce')
        verifica(punti(pg, 's1', 0) is None, 'la pressione lunga non assegna')
        # con il mouse (che genera sempre il click) non deve assegnare
        pg.mouse.move(c['x'], c['y']); pg.mouse.down(); pg.wait_for_timeout(700); pg.mouse.up(); pg.wait_for_timeout(500)
        verifica(punti(pg, 's1', 0) is None, 'il click dopo la pressione è ignorato')

        # Tocco normale: assegna e mostra la striscia
        pg.tap(btn('s1', 0, 6))
        verifica(punti(pg, 's1', 0) == 6, 'tocco normale assegna')
        verifica(pg.is_visible('#striscia') and 'essenziale' in pg.inner_text('#striscia'), 'striscia con la riga del 6')
        pg.screenshot(path=f'{SHOT}/g3_striscia.png')
        pg.tap('#striscia .apri')
        verifica(pg.locator('table.fasce tr').count() == 6, 'griglia intera')
        pg.screenshot(path=f'{SHOT}/g4_intera.png')
        pg.tap('.modale [data-m=chiudi]')
        verifica(pg.locator('.velo').count() == 0, 'griglia chiusa')
        pg.tap(btn('s1', 1, 8))
        verifica('fascia 7-8' in pg.inner_text('#striscia'), 'fascia a intervallo')
        pg.tap(btn('s1', 1, 10))
        verifica('non ha una fascia' in pg.inner_text('#striscia'), 'punteggio senza fascia')
        pg.tap(btn('s1', 1, 10))
        verifica(pg.is_hidden('#striscia'), 'togliendo il punteggio sparisce')
        pg.tap(btn('s1', 1, 9))
        pg.tap('[data-az=annulla]')
        verifica(pg.is_hidden('#striscia'), 'con Annulla sparisce')
        pg.tap(btn('s1', 1, 9))
        pg.tap('#striscia .chiudi')
        verifica(pg.is_hidden('#striscia'), 'chiusa con ✕')

        # Riga in fondo allo schermo: la striscia va in alto
        pg.set_viewport_size({'width': 800, 'height': 620})
        ultima = pg.locator('.riga').last
        ultima.evaluate("e => e.scrollIntoView({block: 'end'})")
        ultima.locator('button[data-v="5"]').tap()
        r, q = ultima.bounding_box(), pg.locator('#striscia').bounding_box()
        verifica(q['y'] + q['height'] <= r['y'] or q['y'] >= r['y'] + r['height'], 'la striscia non copre la riga segnata')
        a, q = pg.locator('#btn-annulla').bounding_box(), pg.locator('#striscia').bounding_box()
        verifica(q['y'] >= a['y'] + a['height'] or q['y'] + q['height'] <= a['y'], 'la striscia in alto non copre Annulla')
        pg.screenshot(path=f'{SHOT}/g6_in_alto.png')
        pg.set_viewport_size({'width': 800, 'height': 1280})

        # Cambio scheda
        pg.tap('#btn-menu'); pg.tap('nav [data-tab=riepilogo]')
        verifica(pg.is_hidden('#striscia') and pg.is_hidden('#schede'), 'fuori dalla Correzione niente striscia, menu chiuso')
        pg.tap('#btn-menu')
        verifica(pg.is_hidden('#menu-griglia'), 'la voce griglia c\'è solo in Correzione')
        pg.tap('nav [data-tab=correzione]')

        # Senza griglia tutto come prima: la pressione lunga non blocca il punteggio
        pg.evaluate("() => { db.griglia = []; salva(); render(); }")
        c = centro(pg, btn('s2', 0, 7))
        pg.mouse.move(c['x'], c['y']); pg.mouse.down(); pg.wait_for_timeout(700)
        verifica(pg.is_hidden('#spia'), 'senza griglia nessun riquadro')
        pg.mouse.up()
        verifica(punti(pg, 's2', 0) == 7 and pg.is_hidden('#striscia'), 'senza griglia il punteggio si assegna')

        # Telefono
        pg.set_viewport_size({'width': 360, 'height': 740})
        verifica(pg.evaluate('document.documentElement.scrollWidth') <= 360, 'nessuno scorrimento orizzontale')
        pg.screenshot(path=f'{SHOT}/g5_telefono.png')
        b.close()
    s.shutdown()
    verifica(not errori, 'errori JS: ' + json.dumps(errori))
    print(f'{ok} test superati')

if __name__ == '__main__':
    main()
