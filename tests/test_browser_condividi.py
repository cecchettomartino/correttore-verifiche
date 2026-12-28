# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
Test di «Condividi → Correttore» (1.21.0): POST dello share target, service worker, conferma di ripristino.
Uso:  python3 tests/test_browser_condividi.py [cartella_app]
Il service worker si registra solo in https: nel test lo si registra a mano su 127.0.0.1. Solo dati finti.
"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright

APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
CHROME = '/usr/bin/google-chrome'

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

BACKUP = {'schema': 1, 'studenti': [{'id': 's1', 'cognome': 'Finto', 'nome': 'Uno', 'classe': '1Z', 'dsa': False}],
          'tipi': [{'id': 't_norm', 'nome': 'Normale'}], 'verifiche': [], 'ultimoBackup': '2026-12-01T10:00:00.000Z'}

# Come fa Android: un form multipart inviato da fuori dell'app (qui da una pagina senza CSP).
INVIA = """([testo, conFile]) => {
  const f = document.createElement('form'); f.method = 'post'; f.action = './condividi'; f.enctype = 'multipart/form-data';
  if (conFile) { const i = document.createElement('input'); i.type = 'file'; i.name = 'backup';
    const d = new DataTransfer(); d.items.add(new File([testo], 'b.txt', {type: 'text/plain'})); i.files = d.files; f.appendChild(i); }
  document.body.appendChild(f); setTimeout(() => f.submit(), 0);
}"""

def main():
    s = server()
    base = f'http://127.0.0.1:{s.server_address[1]}/'
    errori, domande, risposta = [], [], {'ok': True}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 390, 'height': 844})
        pg.on('pageerror', lambda e: errori.append(str(e)))
        def dialogo(d):
            domande.append(d.message)
            d.accept() if risposta['ok'] else d.dismiss()
        pg.on('dialog', dialogo)
        # Lo share target di Android apre l'app installata (display-mode standalone), che Chrome headless non emula:
        # si simula, salvo che il test chieda la scheda del browser (chiave test.scheda).
        pg.add_init_script("""(() => { const mm = window.matchMedia.bind(window);
          window.matchMedia = q => /display-mode/.test(q) && !localStorage.getItem('test.scheda')
            ? { matches: /standalone/.test(q), media: q, addEventListener() {}, removeEventListener() {} } : mm(q); })()""")
        pg.goto(base + 'index.html')
        pg.evaluate("async () => { await navigator.serviceWorker.register('sw.js'); await navigator.serviceWorker.ready; }")
        pg.reload()
        studenti = lambda: len(json.loads(pg.evaluate('localStorage.getItem("correttore.db") || "{}"')).get('studenti', []))
        def condividi(testo, con_file=True):
            pg.goto(base + 'manifest.webmanifest')
            pg.set_content('<body></body>')
            with pg.expect_navigation(url='**/?condiviso=1'):
                pg.evaluate(INVIA, [testo, con_file])
            pg.wait_for_function("!location.search")
            pg.wait_for_timeout(500)
        pulita = lambda: not pg.evaluate("caches.has('condivisione-correttore')")

        risposta['ok'] = False
        condividi(json.dumps(BACKUP))
        verifica(len(domande) == 1 and '1 studenti' in domande[0], 'chiede conferma con il contenuto')
        verifica(studenti() == 0, 'annullando non cambia nulla')
        verifica(pulita(), 'copia temporanea cancellata anche se annulli')
        risposta['ok'] = True
        condividi(json.dumps(BACKUP))
        verifica(studenti() == 1, 'confermando ripristina')
        verifica(pulita(), 'copia temporanea cancellata')
        n = len(domande)
        pg.reload(); pg.wait_for_timeout(400)
        verifica(len(domande) == n, 'ricaricando non richiede di nuovo')
        condividi('non è un backup')
        verifica(studenti() == 1 and len(domande) == n and pulita(), 'file non valido: dati intatti')
        condividi('', con_file=False)
        verifica(studenti() == 1 and len(domande) == n, 'condivisione senza file: dati intatti')
        # POST da un altro sito (stessa app, altra origine): si apre in una scheda del browser, non nell'app installata
        pg.evaluate("localStorage.setItem('test.scheda', '1')")
        altro = base.replace('127.0.0.1', 'localhost')
        pg.goto(altro + 'manifest.webmanifest'); pg.set_content('<body></body>')
        with pg.expect_navigation(url='**/?condiviso=1'):
            pg.evaluate(INVIA.replace("'./condividi'", repr(base + 'condividi')), [json.dumps(dict(BACKUP, studenti=[])), True])
        pg.wait_for_function("!location.search"); pg.wait_for_timeout(500)
        verifica(len(domande) == n and studenti() == 1, 'POST da altro sito: nessuna richiesta di ripristino')
        verifica(pulita(), 'POST da altro sito: copia temporanea cancellata')
        pg.evaluate("localStorage.removeItem('test.scheda')")
        chiavi = pg.evaluate("async () => (await (await caches.open('correttore-v1.25.4')).keys()).map(r => r.url)")
        verifica(not any('condiviso' in u for u in chiavi), 'la cache dell\'app non salva indirizzi con parametri')
        b.close()
    s.shutdown()
    verifica(not errori, 'errori JS: %s' % errori)
    print(f'condividi: {ok} test superati')

main()
