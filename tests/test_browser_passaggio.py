# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
Passaggio diretto Correzione ↔ Riepilogo (1.24.1). Solo dati finti.
Uso:  python3 tests/test_browser_passaggio.py [cartella_app] [cartella_screenshot]
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from test_browser_blocco import SHOT, CHROME, dati, server
from playwright.sync_api import sync_playwright

ok = 0
def verifica(cond, msg):
    global ok
    if not cond: raise AssertionError(msg)
    ok += 1

def main():
    d = dati()
    d['ui'].update({'tab': 'correzione', 'verificaId': 'v2'})
    s, errori = server(), []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 420, 'height': 420})
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.add_init_script('if(!localStorage.getItem("correttore.db")) localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(d)))
        pg.goto(f'http://127.0.0.1:{s.server_address[1]}/index.html')
        stato = lambda: pg.evaluate("({tab: db.ui.tab, ver: db.ui.verificaId, y: window.scrollY, n: stato.annulla.length})")
        pg.locator('.pulsanti button[data-v="7"]').first.click()
        pg.screenshot(path=os.path.join(SHOT, "passa-testa.png"))
        pg.evaluate("window.scrollTo(0, 150)")
        y = stato()['y']
        pg.screenshot(path=os.path.join(SHOT, 'passa-correzione.png'))
        pg.click('#btn-passa')
        verifica(stato()['tab'] == 'riepilogo' and pg.locator('table.tab[data-ver="v2"]').is_visible(), 'Riepilogo della stessa verifica, sezione aperta')
        pg.evaluate("document.querySelector('[data-az=al-correggi][data-ver=v2]').click()")
        x = stato()
        verifica(x['tab'] == 'correzione' and x['ver'] == 'v2' and abs(x['y'] - y) < 3 and x['n'] == 1, 'ritorno: stesso punto e Annulla conservato %s %s' % (x, y))
        pg.click('#btn-passa')
        pg.select_option('table.tab[data-ver] >> xpath=ancestor::div[contains(@class,"sez-corpo")] >> select[data-riep]', 'v1')
        pg.screenshot(path=os.path.join(SHOT, 'passa-riepilogo.png'))
        pg.evaluate("document.querySelector('[data-az=al-correggi][data-ver=v1]').click()")
        x = stato()
        verifica(x['ver'] == 'v1' and x['tab'] == 'correzione' and x['n'] == 0 and x['y'] == 0, 'altra verifica: si apre dall\'inizio %s' % x)
        pg.click('#btn-passa'); pg.evaluate('window.scrollTo(0, 0)')
        pg.screenshot(path=os.path.join(SHOT, 'passa-testata.png'))
        pg.evaluate("vaiA('verifiche')")
        verifica(pg.locator('#btn-passa').is_hidden(), 'pulsante nascosto altrove')
        b.close()
    s.shutdown()
    verifica(not errori, 'errori in pagina: %s' % errori)
    print('passaggio: %d test superati' % ok)

if __name__ == '__main__': main()
