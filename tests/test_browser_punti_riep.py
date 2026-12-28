# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
Punteggi dal Riepilogo (1.24.0): pop-up da 1 a 10, aggiornamento, ordine fermo, Annulla, blocco. Solo dati finti.
Uso:  python3 tests/test_browser_punti_riep.py [cartella_app] [cartella_screenshot]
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
    d['ui'].update({'tab': 'riepilogo', 'verificaId': 'v2'})
    s, errori = server(), []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 420, 'height': 800})
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.on('dialog', lambda x: x.accept())
        pg.add_init_script('if(!localStorage.getItem("correttore.db")) localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(d)))
        pg.goto(f'http://127.0.0.1:{s.server_address[1]}/index.html')
        pg.evaluate("document.querySelectorAll('.sez-testa[aria-expanded=false]').forEach(x=>x.click())")
        ver = lambda: json.loads(pg.evaluate("localStorage.getItem('correttore.db')"))['verifiche']
        punti = lambda v, st: next(x for x in ver() if x['id'] == v)['righe'][st]['punti']
        tab = lambda: pg.locator('table.tab[data-ver]').first
        ordine = lambda: tab().locator('tbody tr[data-st]').evaluate_all('r => r.map(x => x.dataset.st)')
        vid = tab().get_attribute('data-ver')
        verifica(tab().locator('tbody tr.assente td[data-p]').count() == 0, 'assente non toccabile')
        tab().locator('th[data-col=voto]').click()
        prima_ord, cella = ordine(), tab().locator('tbody tr:not(.assente) td[data-p]').first
        key = cella.get_attribute('data-p'); st, k = key.split('|'); k = int(k)
        prima = (punti(vid, st) + [None] * 9)[k]
        nuovo = 2 if prima != 2 else 9
        riga = lambda: tab().locator(f'tbody tr[data-st="{st}"]').inner_text()
        testo = riga()
        cella.click()
        verifica(pg.locator('.punti-riep button').count() == 10, 'dieci punteggi')
        pg.screenshot(path=os.path.join(SHOT, 'punti-popup.png'))
        pg.click(f'.punti-riep button[data-v="{nuovo}"]')
        verifica(pg.locator('.velo').count() == 0 and punti(vid, st)[k] == nuovo, 'punteggio salvato e pop-up chiuso')
        verifica(riga() != testo and ordine() == prima_ord, 'riga aggiornata senza spostarsi')
        pg.screenshot(path=os.path.join(SHOT, 'punti-barra.png'))
        pg.click('#barra-annulla button')
        verifica((punti(vid, st) + [None] * 9)[k] == prima and riga() == testo, 'annulla rimette il valore')
        tab().locator(f'td[data-p="{key}"]').click(); pg.click(f'.punti-riep button[data-v="{nuovo}"]')
        tab().locator(f'td[data-p="{key}"]').click(); pg.click('.velo [data-az=vuoto]')
        verifica(punti(vid, st)[k] is None, 'cancella')
        # piede per esercizio: solo i punteggi assegnati, assenti esclusi
        righe = next(x for x in ver() if x['id'] == vid)['righe']
        for j in range(2):
            v = [r['punti'][j] for r in righe.values() if not r.get('assente') and len(r['punti']) > j and r['punti'][j] is not None]
            piede = [tab().locator('tfoot tr').nth(i).locator('td').nth(j + 1).inner_text() for i in range(3)]
            media = ('%.2f' % (sum(v) / len(v))).replace('.', ',') if v else '·'
            suff = '%d/%d' % (sum(x >= 6 for x in v), len(v)) if v else '·'
            verifica(piede[0] == media and piede[2] == suff and (piede[1] == '·') == (len(v) < 2), 'piede esercizio %d: %s %s' % (j + 1, piede, v))
        # blocco: il pop-up non si apre
        pg.evaluate(f"db.verifiche.find(v => v.id === '{vid}').bloccata = true; render()")
        tab().locator(f'td[data-p="{key}"]').click()
        verifica(pg.locator('.velo').count() == 0 and 'bloccata' in pg.inner_text('#toast'), 'bloccata: niente pop-up')
        pg.evaluate("vaiA('verifiche')")
        verifica(pg.locator('#barra-annulla').count() == 0, 'la barra sparisce cambiando scheda')
        # pop-up: due righe da cinque (la regola .punti-riep era coperta da .pulsanti)
        pg.set_viewport_size({'width': 360, 'height': 740})
        pg.evaluate("db.studenti.find(s => s.id === 's1').cognome = 'Alfaalfa-Finto Lunghissimo Doppio'; vaiA('riepilogo')")
        pg.evaluate("document.querySelectorAll('.sez-testa[aria-expanded=false]').forEach(x=>x.click())")
        pg.select_option('select[data-riep]', 'v1')
        verifica(tab().get_attribute('data-ver') == 'v1' and pg.evaluate('db.ui.verificaId') == 'v2', 'Riepilogo su v1, in correzione v2')
        tab().locator('td[data-p="s1|0"]').evaluate("c => c.closest('.tab-scroll').scrollLeft = 0")
        pg.screenshot(path=os.path.join(SHOT, 'punti-stretto.png'))
        tab().locator('td[data-p="s1|0"]').click()
        y = pg.locator('.punti-riep button').evaluate_all('b => b.map(x => x.getBoundingClientRect().top)')
        verifica(y[0] == y[4] and y[5] > y[0], 'pop-up su due righe da cinque')
        pg.click('.punti-riep button[data-v="3"]')
        verifica(punti('v1', 's1')[0] == 3, 'v1 modificata dal Riepilogo')
        # barra leggibile e dentro lo schermo stretto
        col = pg.locator('#barra-annulla button').evaluate('b => [getComputedStyle(b).color, getComputedStyle(b).backgroundColor]')
        verifica(col[0] != col[1], 'testo di Annulla visibile (non bianco su bianco): %s' % col)
        r = pg.locator('#barra-annulla').bounding_box(); rb = pg.locator('#barra-annulla button').bounding_box()
        verifica(r['x'] >= 0 and r['x'] + r['width'] <= 360 and rb['x'] + rb['width'] <= 360, 'barra dentro lo schermo stretto')
        pg.screenshot(path=os.path.join(SHOT, 'punti-barra-stretta.png'))
        # una verifica che non è in correzione non entra nella pila della Correzione
        verifica(pg.evaluate("stato.annulla.every(o => o.verId === 'v2')"), 'pila della Correzione solo con v2')
        pg.click('#barra-annulla button')
        verifica(punti('v1', 's1')[0] == 9, 'la barra annulla anche su v1')
        tab().locator('td[data-p="s1|0"]').click(); pg.click('.punti-riep button[data-v="3"]')
        pg.evaluate("vaiA('correzione'); db.verifiche.find(v => v.id === 'v2').bloccata = false; for (let i = 0; i < 300 && stato.annulla.length; i++) annullaUltima()")
        verifica(punti('v1', 's1')[0] == 3, 'Annulla della Correzione (v2) non tocca di nascosto v1')
        b.close()
    s.shutdown()
    verifica(not errori, 'errori in pagina: %s' % errori)
    print('punti dal riepilogo: %d test superati' % ok)

if __name__ == '__main__': main()
