"""
Beta: importa una copia, salva su IndexedDB, non modifica mai i dati dell'app attuale. Solo dati finti.
Uso:  python3 tests/test_browser_beta.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from test_browser_blocco import CHROME, dati, server
from playwright.sync_api import sync_playwright

ok = 0
def verifica(cond, msg):
    global ok
    if not cond: raise AssertionError(msg)
    ok += 1

def main():
    d = dati()
    s, errori = server(), []
    base = f'http://127.0.0.1:{s.server_address[1]}'
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page()
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.on('dialog', lambda x: x.accept())
        pg.goto(base + '/index.html')
        pg.evaluate('t => localStorage.setItem("correttore.db", t)', json.dumps(d))
        pg.goto(base + '/beta/index.html')
        pg.wait_for_function('typeof db !== "undefined" && db !== null')
        n = len(d['studenti'])
        verifica(pg.evaluate('db.studenti.length') == n, 'importazione al primo avvio')
        originale = pg.evaluate('localStorage.getItem("correttore.db")')
        pg.evaluate('db.studenti[0].cognome = "Cambiato"; salva()')
        pg.wait_for_timeout(300)
        pg.reload(); pg.wait_for_function('db !== null')
        verifica(pg.evaluate('db.studenti[0].cognome') == 'Cambiato', 'la modifica resta dopo il ricaricamento')
        pg.click('[data-beta="importa"]'); pg.wait_for_timeout(300)
        verifica(pg.evaluate('db.studenti[0].cognome') != 'Cambiato', 'reimportazione')
        copie = pg.evaluate('Archivio.copie()')
        verifica(len(copie) == 1 and 'Cambiato' in copie[0]['testo'], 'copia di sicurezza prima di importare')
        pg.click('[data-beta="copie"]'); pg.click('[data-copia="0"]'); pg.wait_for_timeout(300)
        verifica(pg.evaluate('db.studenti[0].cognome') == 'Cambiato', 'ripristino della copia')
        for _ in range(5): pg.evaluate('Archivio.copia(JSON.stringify(db), "prova")')
        verifica(len(pg.evaluate('Archivio.copie()')) == 3, 'al massimo 3 copie')
        ritorno = pg.evaluate('testoBackup(db, new Date().toISOString())')
        verifica(pg.evaluate('localStorage.getItem("correttore.db")') == originale, 'originale mai modificato')
        pg.click('[data-beta="riporta"]')
        verifica(pg.locator('[data-az="salva-file"]').count() == 1, 'finestra di ritorno')
        pg.goto(base + '/index.html')
        verifica(pg.evaluate('t => migraDb(JSON.parse(t)).studenti[0].cognome', ritorno) == 'Cambiato', "l'app attuale legge il file della beta")
        pg.click('#btn-menu'); pg.click('#menu-beta'); pg.wait_for_url('**/beta/')
        verifica(True, 'pulsante verso la beta')
        b.close()
    s.shutdown()
    verifica(not errori, 'errori JS: ' + '; '.join(errori))
    print(f'OK: {ok} controlli superati')

if __name__ == '__main__':
    main()
