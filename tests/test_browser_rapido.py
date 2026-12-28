# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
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

        # Tablet in verticale: 30 studenti tutti a vista, e strisciata
        pg.set_viewport_size({'width': 800, 'height': 1232})
        pg.evaluate("""() => { db.verifiche[0].bloccata = false; db.verifiche[0].righe = {};
            for (let i = 0; i < 27; i++) db.studenti.push({ id: 'x' + i, cognome: 'Prova' + (10 + i), nome: 'Studente', classe: '3B', etichette: [] });
            stato.vista = null; salva(); render(); }""")
        pg.tap('.riga[data-key="s1|0"] .info')
        verifica(pg.locator('.velo [data-krap]').count() == 30, '30 righe')
        verifica(pg.evaluate("() => { const r = document.querySelector('.rap-righe'); return r.scrollHeight <= r.clientHeight; }"), 'classe intera senza scorrere')
        m = pg.locator('.velo .modale').bounding_box()
        verifica(m['width'] == 800 and m['height'] == 1232, 'a tutto schermo')
        q = pg.locator(rap('s1', 0, 5)).bounding_box()
        verifica(q['width'] >= 44 and q['height'] >= 26, 'numeri toccabili')
        pg.screenshot(path=f'{SHOT}/r4_tablet.png')
        cdp = pg.context.new_cdp_session(pg)
        def striscia(x0, x1):
            y = q['y'] + 10
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x0, 'y': y}]})
            for i in range(1, 6):
                cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x0 + (x1 - x0) * i / 5, 'y': y}]})
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
            pg.wait_for_timeout(300)
        striscia(600, 250)
        verifica(pg.inner_text('.velo h2') == 'Esercizio 2', 'strisciata a sinistra: successivo')
        striscia(250, 600)
        verifica(pg.inner_text('.velo h2') == 'Esercizio 1', 'strisciata a destra: precedente')
        verifica(pg.evaluate("() => Object.values(db.verifiche[0].righe).every(r => !r.punti.some(x => x))"), 'strisciando non si assegna')
        pg.tap('.velo [data-m=chiudi]')

        pg.tap('#btn-menu'); pg.tap('nav [data-tab=correzione]')
        pg.select_option('[data-imp=gruppo]', 'esercizio')
        pg.tap('.riga[data-key="s1|0"] .info')
        m = pg.locator('.velo .modale').bounding_box()
        verifica(m['width'] < 800 and m['height'] < 600 and m['y'] > 100, 'studente: finestra centrata e piccola')
        pg.screenshot(path=f'{SHOT}/r5_studente_tablet.png')
        pg.tap('.velo [data-m=chiudi]')
        pg.select_option('[data-imp=gruppo]', 'studente')

        pg.select_option('[data-imp=gruppo]', 'esercizio')
        pg.tap('.riga[data-key="s1|0"] .info')
        pg.tap('.velo [data-krap="s1|1"] .info')
        verifica(pg.inner_text('.velo h2') == 'Esercizio 2' and pg.locator('.velo [data-krap]').count() == 30, "dall'esercizio alla classe")
        pg.tap('.velo [data-krap="s3|1"] .info')
        verifica(pg.inner_text('.velo h2') == 'Verdi Luca' and pg.locator('.velo [data-krap]').count() == 2, 'dallo studente della lista ai suoi esercizi')
        verifica(pg.locator('.velo.classe').count() == 0, 'di nuovo centrata')
        pg.tap('.velo [data-m=chiudi]')
        pg.select_option('[data-imp=gruppo]', 'studente')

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
