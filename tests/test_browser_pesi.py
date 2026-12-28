# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
1.31.0 — etichette studenti, pesi degli esercizi e formula del voto nell'interfaccia.
Uso:  python3 tests/test_browser_pesi.py [cartella_app]
"""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aiuti import con_apertura_automatica

APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
CHROME = '/usr/bin/google-chrome'
ok = 0

def verifica(cond, msg):
    global ok
    if not cond:
        raise AssertionError(msg)
    ok += 1

def server():
    class Silenzioso(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Silenzioso, directory=APP))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s

def main():
    s = server()
    errori = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = con_apertura_automatica(b.new_page(viewport={'width': 800, 'height': 1280}, has_touch=True))
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.on('dialog', lambda d: d.accept())
        pg.goto(f'http://127.0.0.1:{s.server_address[1]}/index.html')
        pg.click('nav [data-tab=impostazioni]')
        verifica('dsa' not in pg.inner_text('body').lower(), 'nessuna voce fissa nelle impostazioni')

        # Etichetta con tipo associato, poi elenco incollato
        pg.fill('#nuova-etichetta', 'Ridotta')
        pg.click('[data-az=aggiungi-etichetta]')
        pg.select_option('[data-campo=tipo-etichetta]', 't_rec')
        pg.fill('#imp-elenco', 'Alfa\tAldo\t1Z\tRidotta\nBeta\tBice\t1Z')
        pg.click('[data-az=importa]')
        verifica(pg.evaluate("db.studenti[0].etichette.length") == 1, 'etichetta assegnata')
        verifica(pg.locator('.elenco-st[data-st] input[type=checkbox]').count() == 0, 'niente caselle nell\'elenco')
        pg.locator('[data-az=etichette-st]').nth(1).click()
        pg.check('.modale input[type=checkbox]')
        pg.click('.modale [data-az=chiudi]')
        verifica(pg.evaluate("db.studenti[1].etichette.length") == 1, 'assegnata dal pulsante')
        pg.locator('[data-az=etichette-st]').nth(1).click()
        pg.uncheck('.modale input[type=checkbox]')
        pg.click('.modale [data-az=chiudi]')

        # Formula: anteprima, errore, salvataggio
        pg.fill('#formula', 'somma +')
        verifica('non valida' in pg.inner_text('#formula-anteprima'), 'errore in anteprima')
        pg.click('[data-az=formula-salva]')
        verifica(pg.evaluate("db.formula") == '0,9 * somma / pesi + 1', 'formula errata non salvata')
        pg.click('[data-opz=pesi]')

        # Verifica con pesi: Normale 2 esercizi, Recupero 1
        pg.click('nav [data-tab=verifiche]')
        pg.click('[data-az=nuova]')
        for _ in range(2): pg.click('[data-step="1"][data-t=t_norm]')
        pg.click('[data-step="1"][data-t=t_rec]')
        verifica(pg.locator('input[data-peso]').count() == 3, 'un peso per esercizio')
        pg.fill('input[data-pt=t_norm][data-peso="0"]', '3')
        pg.click('[data-step="1"][data-t=t_rec]')
        verifica(pg.input_value('input[data-pt=t_norm][data-peso="0"]') == '3', 'il peso resta cambiando il numero')
        pg.fill('input[data-pt=t_norm][data-peso="1"]', 'abc')
        pg.click('.modale [data-az=salva]')
        verifica(pg.locator('.modale').count() == 1, 'peso non valido rifiutato')
        pg.fill('input[data-pt=t_norm][data-peso="1"]', '1')
        pg.click('.modale [data-az=salva]')
        verifica(pg.evaluate("JSON.stringify(db.verifiche[0].pesi)") == '{"t_norm":[3,1]}', 'pesi salvati')
        pg.click('[data-az=apri]')
        verifica(pg.locator('.peso').first.inner_text() == '×3', 'peso visibile in correzione')
        for k, v in ((0, 10), (1, 6)):
            pg.evaluate(f"premiPunteggio(db.studenti[0].id + '|{k}', {v})")
        v = pg.evaluate("statoStudente(db, db.verifiche[0], db.studenti[1]).n")
        verifica(v == 2, 'senza etichetta: tipo normale')
        pg.evaluate("premiPunteggio(db.studenti[1].id + '|0', 10); premiPunteggio(db.studenti[1].id + '|1', 6)")
        voto = pg.evaluate("statoStudente(db, db.verifiche[0], db.studenti[1]).voto")
        verifica(abs(voto - 9.1) < 1e-9, f'voto pesato {voto}')

        # Nuova formula: la verifica esistente non cambia finché non si sceglie
        pg.click('nav [data-tab=impostazioni]')
        pg.fill('#formula', 'media')
        pg.click('[data-az=formula-salva]')
        verifica(abs(pg.evaluate("statoStudente(db, db.verifiche[0], db.studenti[1]).voto") - 9.1) < 1e-9, 'voto invariato')
        pg.click('[data-az=formula-tutte]')
        verifica(pg.evaluate("statoStudente(db, db.verifiche[0], db.studenti[1]).voto") == 9, 'applicata su richiesta')

        # PDF delle griglie con pesi e formula personalizzata
        pdf = pg.evaluate("""() => { const d = datiGriglie(db, db.verifiche[0]);
            return documentoPdf(pagineGriglie(d.schede, opzioniStampa(db))); }""")
        verifica('(Peso)' in pdf and 'Voto = 9' in pdf, 'pesi e formula sulla griglia')

        # Pesi spenti: i campi spariscono, i pesi salvati restano
        pg.click('[data-opz=pesi]')
        pg.click('nav [data-tab=verifiche]')
        pg.click('[data-az=modifica]')
        verifica(pg.locator('input[data-peso]').count() == 0, 'campi nascosti')
        pg.click('.modale [data-az=salva]')
        verifica(pg.evaluate("!!db.verifiche[0].pesi"), 'pesi conservati')
        verifica(not errori, f'errori JS: {errori}')
        b.close()
    s.shutdown()
    print(f'pesi, formula, etichette: {ok} test superati')

main()
