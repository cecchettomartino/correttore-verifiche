# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
Test di verifica bloccata e tabella degli studenti nelle interrogazioni (1.23.0). Solo dati finti.
Uso:  python3 tests/test_browser_blocco.py [cartella_app] [cartella_screenshot]
"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright

APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SHOT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(APP, 'tests', 'screenshot'))
CHROME = '/usr/bin/google-chrome'
os.makedirs(SHOT, exist_ok=True)

def dati():
    ver = lambda i, data, arg, righe: {'id': i, 'classe': '1Z', 'data': data, 'argomento': arg, 'esercizi': {'t_norm': 2}, 'righe': righe}
    riga = lambda *p, **k: dict({'tipo': 't_norm', 'assente': False, 'punti': list(p)}, **k)
    return {'schema': 1,
        'studenti': [{'id': 's%d' % i, 'cognome': c, 'nome': 'Finto', 'classe': '1Z', 'dsa': False} for i, c in enumerate(['Alfa', 'Beta', 'Gamma'], 1)],
        'tipi': [{'id': 't_norm', 'nome': 'Normale'}], 'tipoDefault': 't_norm', 'tipoDefaultDsa': 't_norm',
        'verifiche': [ver('v1', '2026-10-05', 'Frazioni', {'s1': riga(9, 9), 's2': riga(4, 5)}),
                      ver('v2', '2026-11-09', 'Equazioni', {'s1': riga(8, 7, nota='nota finta'), 's2': riga(assente=True), 's3': riga(6, chip={'0': ['c1']})})],
        'opzioni': {'chip': True}, 'chip': [{'id': 'c1', 'nome': 'segno'}],
        'ui': {'tab': 'correzione', 'verificaId': 'v2', 'gruppo': 'studente', 'ordine': 'cognome', 'dir': 1, 'avanza': False}}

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
    errori, risposta, domande = [], {'ok': True}, []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 390, 'height': 844}, has_touch=True)
        pg.on('pageerror', lambda e: errori.append(str(e)))
        def dialogo(d):
            domande.append(d.message)
            d.accept() if risposta['ok'] else d.dismiss()
        pg.on('dialog', dialogo)
        pg.add_init_script('if(!localStorage.getItem("correttore.db")) localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(dati())))
        db = lambda: json.loads(pg.evaluate('localStorage.getItem("correttore.db")'))
        pg.goto(f'http://127.0.0.1:{s.server_address[1]}/index.html')
        punti = lambda: db()['verifiche'][1]['righe']['s1']['punti']

        pg.click('.riga[data-key="s1|0"] button[data-v="3"]')
        verifica(punti() == [3, 7], 'sbloccata: si modifica')
        pg.click('[data-az="blocco"]')
        verifica(db()['verifiche'][1]['bloccata'] is True, 'bloccata e salvata')
        verifica(pg.locator('#btn-annulla').is_disabled(), 'annulla spento')
        pg.click('.riga[data-key="s1|0"] button[data-v="10"]')
        verifica(punti() == [3, 7], 'il punteggio non cambia')
        verifica(pg.locator('textarea[data-nota="s1"]').get_attribute('readonly') is not None, 'nota in sola lettura')
        verifica(pg.locator('.nota-st[data-nota-st="s3"] button').count() == 0, 'niente pulsante nota vuota')
        prima = db()['verifiche'][1]['righe']
        pg.click('.riga[data-key="s1|0"] [data-chip="c1"]')
        pg.click('.riga[data-key="s1|0"] [data-az="chip-apri"]')
        verifica(pg.locator('.velo [data-chip="c1"]').is_disabled(), 'chip fermi nella finestra')
        pg.click('.velo [data-m="chiudi"]')
        pg.click('[data-az="partecipanti"]')
        verifica(pg.locator('.velo select').first.is_disabled() and pg.locator('.velo input').first.is_disabled(), 'tipi e assenze fermi')
        pg.click('.velo [data-az="chiudi"]')
        verifica(db()['verifiche'][1]['righe'] == prima, 'nessuna riga modificata')
        pg.screenshot(path=os.path.join(SHOT, 'blocco.png'))
        pg.click('#btn-menu'); pg.click('nav [data-tab="verifiche"]')
        voce = '.verifica[data-id="v2"]'
        verifica('Consulta' in pg.inner_text(voce) and '🔒' in pg.inner_text(voce), 'lucchetto in elenco')
        pg.click(voce + ' [data-az="modifica"]')
        verifica(pg.locator('.velo').count() == 0, 'non si modifica né elimina')
        pg.click(voce + ' [data-az="apri"]')
        risposta['ok'] = False
        pg.click('[data-az="blocco"]')
        verifica(db()['verifiche'][1].get('bloccata') is True, 'sblocco annullato: resta bloccata')
        # eliminare un chip usato in una verifica bloccata: la conferma lo segnala
        pg.click('#btn-menu'); pg.click('nav [data-tab="impostazioni"]')
        pg.click('[data-sez-toggle="imp:chip"]')
        pg.click('[data-chipid="c1"] [data-az="elimina-chip"]')
        verifica('BLOCCATA' in domande[-1], 'avviso blocco eliminando un chip: ' + domande[-1])
        verifica(db()['verifiche'][1]['righe']['s3'].get('chip') == {'0': ['c1']}, 'chip non tolto se si annulla')
        pg.click('#btn-menu'); pg.click('nav [data-tab="correzione"]')
        risposta['ok'] = True
        pg.click('[data-az="blocco"]')
        verifica('bloccata' not in db()['verifiche'][1], 'sbloccata con conferma')

        # tabella delle interrogazioni
        pg.click('#btn-menu'); pg.click('nav [data-tab="verifiche"]')
        pg.click('[data-az="nuova-orale"]')
        righe = lambda: pg.locator('.tab-int tbody tr').all_inner_texts()
        nomi = lambda: [r.split()[0] for r in righe()]
        verifica(pg.locator('.tab-int thead th').count() == 4, 'studente, due prove, media')
        verifica(nomi() == ['Alfa', 'Beta', 'Gamma'], 'alfabetico')
        verifica('ass.' in righe()[1], 'assente indicato')
        media_alfa = pg.inner_text('.tab-int tbody tr:nth-child(1) td.media')
        verifica(',' in media_alfa and len(media_alfa.split()) == 2, 'media decimale e a quarti: ' + media_alfa)
        pg.check('input[data-int="s1"]')
        pg.click('[data-az="int-ordine"]')
        verifica(nomi() == ['Gamma', 'Beta', 'Alfa'], 'media più bassa prima: ' + str(nomi()))
        verifica(pg.is_checked('input[data-int="s1"]') and not pg.is_checked('input[data-int="s2"]'), 'spunte conservate')
        pg.screenshot(path=os.path.join(SHOT, 'tabella.png'))
        pg.click('[data-az="int-ordine"]')
        verifica(nomi() == ['Alfa', 'Beta', 'Gamma'], 'di nuovo alfabetico')
        pg.set_viewport_size({'width': 1280, 'height': 800})
        pg.screenshot(path=os.path.join(SHOT, 'tabella_larga.png'))
        pg.click('.velo [data-az="salva"]')
        verifica(db()['verifiche'][-1]['interrogandi'] == ['s1'], 'seduta creata')
        b.close()
    s.shutdown()
    verifica(not errori, 'errori JS: %s' % errori)
    print(f'blocco: {ok} test superati')

if __name__ == "__main__": main()
