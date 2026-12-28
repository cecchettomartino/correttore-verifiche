# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
Test dell'assente nell'orale programmato (1.30.0) in Chrome headless.
Uso:  python3 tests/test_browser_orale_assente.py [cartella_app] [cartella_screenshot]
Solo dati FINTI.
"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright

APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SHOT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(APP, 'tests', 'screenshot'))
CHROME = '/usr/bin/google-chrome'
os.makedirs(SHOT, exist_ok=True)

def voci(*l): return [{'punti': p, 'testo': t} for p, t in l]

def dati(bloccata=False):
    stud = [('s1', 'Rossi', 'Mario'), ('s2', 'Bianchi', 'Anna'), ('s3', 'Verdi', 'Luca')]
    v = {'id': 'v1', 'classe': '3B', 'data': '2026-12-21', 'argomento': 'Orale finto', 'prova': 'orale', 'esercizi': {},
         'interrogandi': ['s1', 's2', 's3'],
         'righe': {'s1': {'tipo': 't_norm', 'assente': False, 'punti': [], 'orale': {'rifiuto': False, 'p': [4, 3]}}}}
    if bloccata: v['bloccata'] = True
    return {
        'schema': 1,
        'studenti': [{'id': i, 'cognome': c, 'nome': n, 'classe': '3B', 'dsa': False} for i, c, n in stud],
        'tipi': [{'id': 't_norm', 'nome': 'Normale'}], 'tipoDefault': 't_norm', 'tipoDefaultDsa': 't_norm',
        'grigliaOrale': {'rifiuto': None, 'indicatori': [
            {'nome': 'ALFA', 'descrizione': 'finto', 'voci': voci((4, 'alfa quattro'), (1, 'alfa uno'))},
            {'nome': 'BETA', 'descrizione': 'finto', 'voci': voci((3, 'beta tre'), (1, 'beta uno'))}]},
        'verifiche': [v],
        'ui': {'tab': 'correzione', 'verificaId': 'v1', 'gruppo': 'studente', 'ordine': 'cognome', 'dir': 1, 'avanza': False},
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
        def pagina(d, w=800):
            pg = b.new_page(viewport={'width': w, 'height': 1000}, has_touch=True)
            pg.on('pageerror', lambda e: errori.append(str(e)))
            pg.on('dialog', lambda x: x.accept())
            pg.add_init_script('if(!localStorage.getItem("correttore.db")) localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(d)))
            pg.goto(url)
            return pg
        pg = pagina(dati())
        db = lambda: json.loads(pg.evaluate('localStorage.getItem("correttore.db")'))
        riga = lambda i: pg.locator(f'.orale-st[data-st={i}]')
        av = lambda: pg.inner_text('#av-testo')

        verifica(av() == 'Interrogati 1/3', f'avanzamento iniziale (Rossi già interrogato): {av()}')
        # 1. «A» sulla riga: assente subito, senza aprire il pannello
        riga('s3').locator('[data-az=orale-assente]').click()
        verifica(db()['verifiche'][0]['righe']['s3']['assente'] is True, 'assenza salvata')
        verifica('assente' in riga('s3').inner_text(), 'la riga mostra «assente»')
        verifica(riga('s3').locator('.orale-voto').inner_text() == 'assente', 'al posto di «da interrogare»')
        verifica(riga('s3').locator('[data-az=orale-assente]').get_attribute('aria-pressed') == 'true', 'pulsante premuto')
        verifica(av() == 'Interrogati 1/3 · assenti 1', f'avanzamento con assenti: {av()}')
        pg.screenshot(path=f'{SHOT}/ass_01_riga.png')

        # 2. Pannello dello studente assente: nessun indicatore, solo «Non è assente»
        riga('s3').locator('[data-az=orale-apri]').click()
        verifica(riga('s3').locator('.orale-scheda, .orale-voce').count() == 0, 'nessun indicatore per un assente')
        verifica(riga('s3').locator('[data-az=orale-assente]').count() == 2, 'pulsante A e «Non è assente»')
        riga('s3').locator('.orale-pannello [data-az=orale-assente]').click()
        verifica(db()['verifiche'][0]['righe']['s3']['assente'] is False, 'assenza tolta dal pannello')
        verifica(riga('s3').locator('.orale-voto').inner_text() == 'da interrogare', 'torna «da interrogare»')

        # 3. Chi ha già punteggi: da assente non ha voto; tolta l'assenza i punteggi ricompaiono
        verifica('7' in riga('s1').locator('.orale-voto').inner_text(), 'Rossi ha voto 7: ' + riga('s1').locator('.orale-voto').inner_text())
        riga('s1').locator('.orale-riga [data-az=orale-assente]').click()
        verifica(riga('s1').locator('.orale-voto').inner_text() == 'assente', 'assente: niente voto')
        verifica(riga('s1').locator('.orale-registro').count() == 0, 'assente: niente nota per il registro')
        verifica(db()['verifiche'][0]['righe']['s1']['orale']['p'] == [4, 3], 'punteggi conservati nei dati')
        riga('s1').locator('.orale-riga [data-az=orale-assente]').click()
        verifica('7' in riga('s1').locator('.orale-voto').inner_text(), 'tolta l\'assenza il voto ricompare')

        # 4. «Nascondi interrogati e assenti»
        riga('s2').locator('.orale-riga [data-az=orale-assente]').click()
        pg.locator('label:has([data-orale-solo]) input').check()
        verifica(pg.locator('.orale-st').count() == 1 and riga('s3').count() == 1, 'restano solo i non ancora interrogati e non assenti')
        pg.locator('label:has([data-orale-solo]) input').uncheck()
        verifica(pg.locator('.orale-st').count() == 3, 'filtro spento: tutti')

        # 5. L'assente non entra nelle esportazioni
        pg.click('#btn-menu'); pg.click('nav [data-tab=esporta]')
        testo = pg.evaluate('document.querySelector("textarea") ? document.querySelector("textarea").value : ""')
        verifica('Rossi' in testo and 'Bianchi' not in testo, 'assente fuori dall\'esportazione: ' + testo[:80])

        # 6. Verifica bloccata: «A» non cambia nulla
        pg2 = pagina(dati(bloccata=True))
        pg2.locator('.orale-st[data-st=s2] .orale-riga [data-az=orale-assente]').click()
        d2 = json.loads(pg2.evaluate('localStorage.getItem("correttore.db")'))
        verifica(not d2['verifiche'][0]['righe'].get('s2', {}).get('assente'), 'bloccata: assenza non modificabile')

        # 7. Telefono: niente scorrimento orizzontale
        pg3 = pagina(dati(), 390)
        pg3.screenshot(path=f'{SHOT}/ass_02_telefono.png')
        verifica(pg3.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'), 'telefono: nessuno scorrimento orizzontale')
        b.close()
    s.shutdown()
    verifica(not errori, f'errori JS: {errori}')
    print(f'assente orale: {ok} controlli superati')

main()
