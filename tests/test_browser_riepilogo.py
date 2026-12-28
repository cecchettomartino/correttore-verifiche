# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
Riepilogo 1.23.1: tipo e assente accanto al nome, piede con dispersione e sufficienti,
date per tipo conservate se si annulla il cambio di classe. Solo dati finti.
Uso:  python3 tests/test_browser_riepilogo.py [cartella_app] [cartella_screenshot]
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

def main():
    d = dati()
    d['tipi'].append({'id': 't_r', 'nome': 'Ridotta'})
    d['studenti'].append({'id': 's4', 'cognome': 'Delta', 'nome': 'Finto', 'classe': '2Z', 'dsa': False})
    v = d['verifiche'][1]
    v['righe']['s3']['tipo'] = 't_r'
    v['dateTipi'] = {'t_r': '2026-11-16'}
    d['ui']['tab'] = 'riepilogo'
    s, errori = server(), []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 800, 'height': 700})
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.on('dialog', lambda x: x.dismiss())
        pg.add_init_script('if(!localStorage.getItem("correttore.db")) localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(d)))
        pg.goto(f'http://127.0.0.1:{s.server_address[1]}/index.html')
        pg.evaluate("document.querySelectorAll('.sez-testa[aria-expanded=false]').forEach(x=>x.click())")
        tab = pg.locator('table.tab').first
        testa = tab.locator('thead').inner_text()
        verifica('Tipo' not in testa, 'colonna Tipo tolta')
        verifica(tab.locator('tbody sup.tipo-ap').all_inner_texts() == ['Ridotta'], 'apice solo per il tipo diverso')
        verifica('assente' in tab.locator('tbody tr.assente td.nome').inner_text(), 'assente accanto al nome')
        n = tab.locator('thead th').count()
        verifica(all(r.evaluate('r => Array.from(r.cells).reduce((a, c) => a + c.colSpan, 0)') == n for r in tab.locator('tr').all()), 'celle allineate')
        piede = tab.locator('tfoot tr')
        verifica(piede.count() == 3 and 'Dev. standard' in piede.nth(1).inner_text() and '/' in piede.nth(2).inner_text(), 'piede a tre righe')
        tab.screenshot(path=os.path.join(SHOT, 'riep-1231.png'))
        # annullare il cambio di classe non deve toccare le date per tipo
        pg.click('#btn-menu'); pg.click('nav [data-tab="verifiche"]')
        pg.click('.verifica[data-id="v2"] [data-az="modifica"]')
        pg.select_option('#ed-classe', '2Z')
        pg.locator('input[data-dt="t_r"]').evaluate("e => e.value = ''")
        pg.click('.velo [data-az="salva"]')
        pg.wait_for_timeout(200)
        pg.evaluate("window.dispatchEvent(new Event('pagehide'))")
        x = json.loads(pg.evaluate("localStorage.getItem('correttore.db')"))["verifiche"][1]
        verifica(x['classe'] == '1Z' and x.get('dateTipi') == {'t_r': '2026-11-16'}, 'date per tipo conservate')
        b.close()
    s.shutdown()
    verifica(not errori, 'errori in pagina: %s' % errori)
    print('riepilogo: %d test superati' % ok)

if __name__ == '__main__': main()
