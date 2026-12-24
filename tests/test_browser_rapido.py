"""
Test dell'inserimento rapido (1.32.0) in Chrome headless.
Uso:  python3 tests/test_browser_rapido.py [cartella_app] [cartella_screenshot]
Solo dati FINTI.
"""
import os, sys
from playwright.sync_api import sync_playwright
from test_browser_griglia import APP, SHOT, CHROME, dati, server, punti, verifica
import test_browser_griglia as comune

def main():
    s = server()
    d = dati()
    d['ui'].update(tab='correzione', gruppo='esercizio')
    d['verifiche'][0]['righe'] = {}
    errori = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_context(viewport={'width': 800, 'height': 1280}, has_touch=True).new_page()
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.goto(f'http://127.0.0.1:{s.server_address[1]}/index.html')
        pg.evaluate("d => localStorage.setItem(CHIAVE_DB, JSON.stringify(d))", d)
        pg.reload()
        rap = lambda st, k, v: f'.velo [data-krap="{st}|{k}"] button[data-v="{v}"]'

        # Gruppi per esercizio: la finestra è dello studente
        pg.tap('.riga[data-key="s1|1"] .info')
        verifica(pg.inner_text('.velo h2') == 'Rossi Mario' and pg.locator('.velo [data-krap]').count() == 2, 'tutti gli esercizi dello studente')
        verifica(pg.is_disabled('.velo [data-m=annulla]'), 'niente da annullare')
        pg.tap(rap('s1', 0, 10)); pg.tap(rap('s1', 1, 1))
        verifica(punti(pg, 's1', 0) == 10 and punti(pg, 's1', 1) == 1, 'punteggi salvati')
        verifica('Tot 11' in pg.inner_text('.rap-sommario'), 'voto aggiornato nella finestra')
        pg.screenshot(path=f'{SHOT}/r1_studente.png')
        pg.tap(rap('s1', 1, 1))
        verifica(punti(pg, 's1', 1) is None, 'stesso numero cancella')
        pg.tap('.velo [data-m=annulla]')
        verifica(punti(pg, 's1', 1) == 1, 'annulla nella finestra')
        pg.tap('.velo [data-m=prima]')
        verifica(pg.inner_text('.velo h2') != 'Rossi Mario', 'studente precedente')
        pg.tap('.velo [data-m=chiudi]')
        verifica(pg.locator('.velo').count() == 0, 'chiusa')
        verifica(pg.locator('.riga[data-key="s1|0"] button.on').inner_text() == '10', 'elenco aggiornato')

        # Gruppi per studente: la finestra è dell'esercizio
        pg.select_option('[data-imp=gruppo]', 'studente')
        pg.tap('.riga[data-key="s2|1"] .info')
        verifica(pg.inner_text('.velo h2') == 'Esercizio 2' and pg.locator('.velo [data-krap]').count() == 3, 'tutta la classe')
        pg.tap(rap('s3', 1, 7))
        verifica(punti(pg, 's3', 1) == 7 and 'Corretti 2/3' in pg.inner_text('.rap-sommario'), 'punteggio per la classe')
        pg.screenshot(path=f'{SHOT}/r2_esercizio.png')
        pg.tap('.velo [data-m=prima]')
        verifica(pg.inner_text('.velo h2') == 'Esercizio 1' and pg.is_disabled('.velo [data-m=prima]'), 'esercizio precedente')
        pg.tap('.velo [data-m=chiudi]')

        # Assenti esclusi e verifica bloccata
        pg.evaluate("() => { db.verifiche[0].righe.s2 = {tipo: 't_norm', assente: true, punti: []}; db.verifiche[0].bloccata = true; stato.vista = null; salva(); render(); }")
        pg.tap('.riga[data-key="s1|0"] .info')
        verifica(pg.locator('.velo [data-krap]').count() == 2, 'assente escluso')
        pg.tap(rap('s3', 0, 5))
        verifica(punti(pg, 's3', 0) is None, 'bloccata: niente modifiche')
        pg.tap('.velo [data-m=chiudi]')

        # Telefono
        pg.set_viewport_size({'width': 360, 'height': 740})
        pg.tap('.riga[data-key="s1|0"] .info')
        verifica(pg.evaluate("() => { const m = document.querySelector('.velo .modale'); return m.scrollWidth <= m.clientWidth; }"), 'niente scorrimento orizzontale')
        pg.screenshot(path=f'{SHOT}/r3_telefono.png')
        b.close()
    s.shutdown()
    verifica(not errori, 'errori JS: ' + str(errori))
    print(f'{comune.ok} test superati')

if __name__ == '__main__':
    main()
