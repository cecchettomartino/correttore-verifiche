"""
Test dell'interfaccia delle tipologie di esercizio e dell'ambito dei chip (1.14.0) in Chrome headless.
Uso:  python3 tests/test_browser_tipologie.py [cartella_app] [cartella_screenshot]
Richiede playwright (Python) e Google Chrome in /usr/bin/google-chrome (adattare CHROME). Solo dati di prova.
"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aiuti import con_apertura_automatica

APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SHOT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(APP, 'tests', 'screenshot'))
CHROME = '/usr/bin/google-chrome'
os.makedirs(SHOT, exist_ok=True)

def dati():
    stud = [('s1', 'Rossi', 'Mario'), ('s2', 'Bianchi', 'Anna')]
    return {
        'schema': 1,
        'studenti': [{'id': i, 'cognome': c, 'nome': n, 'classe': '3B', 'dsa': False} for i, c, n in stud],
        'tipi': [{'id': 't_norm', 'nome': 'Normale'}], 'tipoDefault': 't_norm', 'tipoDefaultDsa': 't_norm',
        'opzioni': {'chip': True, 'noteChip': False},
        'chip': [{'id': 'c_comp', 'nome': 'composta', 'tipologie': ['derivate']},
                 {'id': 'c_form', 'nome': 'formula', 'tipologie': ['problema']},
                 {'id': 'c_inc', 'nome': 'incompleto'}],
        'verifiche': [{'id': 'v1', 'classe': '3B', 'data': '2026-12-01', 'argomento': 'Derivate', 'esercizi': {'t_norm': 3},
                       'tipologie': {'0': 'Derivate', '2': 'problema'},
                       'righe': {'s1': {'tipo': 't_norm', 'assente': False, 'punti': [6, 7, 8]},
                                 's2': {'tipo': 't_norm', 'assente': False, 'punti': [5, 6, 4]}}}],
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
        pg = b.new_page(viewport={'width': 800, 'height': 1280}, has_touch=True)
        pg = con_apertura_automatica(pg)
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.on('dialog', lambda d: d.accept())
        pg.add_init_script('if(!localStorage.getItem("correttore.db")) localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(dati())))
        db = lambda: json.loads(pg.evaluate('localStorage.getItem("correttore.db")'))
        riga = lambda k: pg.locator(f'.riga[data-key="{k}"]')
        chip = lambda k: riga(k).locator('.chips-riga [data-chip]').all_inner_texts()
        pg.goto(url)

        # 1. Ogni esercizio mostra solo i chip della sua tipologia, prima i specifici, poi quelli per tutte
        verifica(chip('s1|0') == ['composta', 'incompleto'], f'Es. 1 (derivate): {chip("s1|0")}')
        verifica(chip('s1|1') == ['incompleto'], f'Es. 2 (senza tipologia): solo i chip per tutte, {chip("s1|1")}')
        verifica(chip('s1|2') == ['formula', 'incompleto'], f'Es. 3 (problema): {chip("s1|2")}')
        verifica('Derivate' in riga('s1|0').inner_text() and 'problema' in riga('s1|2').inner_text(), 'la tipologia compare accanto a «Es.»')
        pg.screenshot(path=f'{SHOT}/tip_01_correzione.png')

        # 2. Un chip già assegnato resta visibile anche se la tipologia dell'esercizio cambia
        riga('s1|0').locator('[data-chip]', has_text='composta').click()
        verifica(db()['verifiche'][0]['righe']['s1']['chip']['0'] == ['c_comp'], 'chip assegnato salvato')

        # 3. Finestra: tipologia modificabile, altri chip in un blocco a parte, nuovo chip limitato alla tipologia
        riga('s1|2').locator('[data-az=chip-apri]').click()
        verifica(pg.input_value('#chip-tip') == 'problema', 'la finestra mostra la tipologia')
        verifica('Chip di altre tipologie (1)' in pg.inner_text('.modale details.altri-chip summary'), 'un chip di un\'altra tipologia, a parte')
        verifica(pg.locator('.modale .chips-riga').first.locator('[data-chip]').all_inner_texts() == ['formula', 'incompleto'], 'principali: formula e incompleto')
        pg.fill('#chip-nuovo', 'unità di misura'); pg.press('#chip-nuovo', 'Enter')
        nuovo = [c for c in db()['chip'] if c['nome'] == 'unità di misura'][0]
        verifica(nuovo.get('tipologie') == ['problema'], f'nuovo chip limitato alla tipologia: {nuovo}')
        pg.uncheck('#chip-solo')
        pg.fill('#chip-nuovo', 'ordine di grandezza'); pg.press('#chip-nuovo', 'Enter')
        glob = [c for c in db()['chip'] if c['nome'] == 'ordine di grandezza'][0]
        verifica('tipologie' not in glob, f'con l\'interruttore spento il chip vale per tutte: {glob}')
        pg.fill('#chip-tip', 'limiti'); pg.press('#chip-tip', 'Tab')
        verifica(db()['verifiche'][0]['tipologie']['2'] == 'limiti', 'tipologia cambiata dalla finestra')
        principali = pg.locator('.modale .chips-riga').first.locator('[data-chip]').all_inner_texts()
        verifica(principali == ['unità di misura', 'incompleto', 'ordine di grandezza'], f'dopo il cambio: restano i chip assegnati e compaiono quelli per tutte: {principali}')
        pg.click('[data-m=chiudi]')
        verifica(sorted(chip('s2|2')) == ['incompleto', 'ordine di grandezza'], f'anche le altre righe si adeguano: {chip("s2|2")}')
        verifica('limiti' in riga('s2|2').inner_text(), 'tipologia aggiornata su tutte le righe dell\'esercizio')

        # 3 bis. Tipologia scritta nella finestra e poi tocco diretto su un chip o su Chiudi: il tocco non va perso
        riga('s2|1').locator('[data-az=chip-apri]').click()
        pg.locator('#chip-tip').fill('derivate')   # niente Tab: il campo perde il fuoco col tocco stesso
        pg.locator('.modale .chips-riga').first.locator('[data-chip]', has_text='incompleto').tap()
        verifica(db()['verifiche'][0]['righe']['s2'].get('chip', {}).get('1') == ['c_inc'], f'tocco sul chip dopo la tipologia: {db()["verifiche"][0]["righe"]["s2"].get("chip")}')
        verifica(db()['verifiche'][0]['tipologie'].get('1') == 'derivate', 'tipologia salvata col tocco')
        verifica('composta' in pg.locator('.modale .chips-riga').first.inner_text(), 'dopo il tocco la finestra si adegua alla tipologia')
        pg.locator('#chip-tip').fill('')
        pg.locator('[data-m=chiudi]').tap()
        verifica(pg.locator('.velo').count() == 0, 'tocco su Chiudi dopo la tipologia: la finestra si chiude')
        verifica('1' not in db()['verifiche'][0].get('tipologie', {}), 'tipologia tolta')

        # 4. Editor della verifica: righe delle tipologie che seguono il numero di esercizi, valori conservati
        pg.click('nav [data-tab=verifiche]')
        pg.locator('[data-az=modifica]').first.click()
        verifica(pg.locator('#ed-tip input[data-tk]').count() == 3, 'tre righe di tipologia')
        verifica(pg.input_value('#ed-tip input[data-tk="0"]') == 'Derivate', 'tipologia esistente mostrata')
        pg.click('.modale [data-step="1"]')
        verifica(pg.locator('#ed-tip input[data-tk]').count() == 4, 'con ＋ compare una riga in più')
        pg.fill('#ed-tip input[data-tk="3"]', 'integrali')
        pg.fill('#ed-tip input[data-tk="1"]', 'limiti')
        pg.click('.modale [data-step="-1"]'); pg.click('.modale [data-step="-1"]')
        verifica(pg.locator('#ed-tip input[data-tk]').count() == 2, 'con − le righe diminuiscono')
        verifica(pg.input_value('#ed-tip input[data-tk="1"]') == 'limiti', 'i valori già scritti restano')
        verifica(pg.locator('#dl-tip option').count() >= 3, 'suggerimenti delle tipologie già usate')
        pg.screenshot(path=f'{SHOT}/tip_02_editor.png')
        pg.click('.modale [data-az=salva]')
        t = db()['verifiche'][0].get('tipologie')
        verifica(t == {'0': 'Derivate', '1': 'limiti'}, f'salvate solo le tipologie degli esercizi rimasti: {t}')

        # 5. Impostazioni: ambito del chip modificabile; con i chip spenti l'editor non tocca le tipologie
        pg.click('nav [data-tab=impostazioni]')
        campo = pg.locator('#card-chip [data-chipid="c_comp"] input[data-campo-chip=tipologie]')
        verifica(campo.input_value() == 'derivate', 'ambito mostrato')
        campo.fill('derivate, limiti'); campo.press('Tab')
        verifica([c for c in db()['chip'] if c['id'] == 'c_comp'][0]['tipologie'] == ['derivate', 'limiti'], 'ambito salvato')
        campo.fill(''); campo.press('Tab')
        verifica('tipologie' not in [c for c in db()['chip'] if c['id'] == 'c_comp'][0], 'ambito vuoto = per tutte')
        # 5 bis. Chip predefiniti: si aggiungono una volta sola, con le tipologie
        prima = len(db()['chip'])
        pg.click('[data-az=chip-predefiniti]')
        dopo = db()['chip']
        verifica(len(dopo) == prima + 26, f'26 chip aggiunti (il 27° «Unità di misura» c\'era già, in minuscolo): {prima} -> {len(dopo)}')
        verifica([x for x in dopo if x['nome'] == 'Errore concettuale'][0].get('tipologie') is None, 'Errore concettuale vale per tutte')
        verifica([x for x in dopo if x['nome'] == 'Composta senza esserlo'][0]['tipologie'] == ['Derivate'], 'chip delle derivate')
        pg.click('[data-az=chip-predefiniti]')
        verifica(len(db()['chip']) == prima + 26, 'secondo tocco: nessun doppione')
        verifica('già tutti' in pg.inner_text('#toast, .toast'), 'avviso «già tutti»')
        pg.screenshot(path=f'{SHOT}/tip_03_impostazioni.png', full_page=True)
        pg.click('[data-opz=chip]')   # spegne i chip
        pg.click('nav [data-tab=verifiche]')
        pg.locator('[data-az=modifica]').first.click()
        verifica(pg.locator('#ed-tip').count() == 0, 'chip spenti: niente righe di tipologia')
        pg.click('.modale [data-az=salva]')
        verifica(db()['verifiche'][0].get('tipologie') == {'0': 'Derivate', '1': 'limiti'}, 'chip spenti: le tipologie salvate non vengono toccate')

        # 6. Telefono: nessuno scorrimento orizzontale nell'editor e nelle impostazioni
        tel = b.new_page(viewport={'width': 390, 'height': 844}, has_touch=True)
        tel = con_apertura_automatica(tel)
        tel.add_init_script('localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(dati())))
        tel.goto(url)
        tel.click('nav [data-tab=verifiche]')
        tel.locator('[data-az=modifica]').first.click()
        tel.screenshot(path=f'{SHOT}/tip_04_telefono_editor.png')
        verifica(tel.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'), 'telefono: editor senza scorrimento orizzontale')
        tel.click('.modale [data-az=annulla]')
        tel.click('nav [data-tab=impostazioni]')
        tel.screenshot(path=f'{SHOT}/tip_05_telefono_impostazioni.png', full_page=True)
        verifica(tel.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'), 'telefono: impostazioni senza scorrimento orizzontale')
        b.close()
    s.shutdown()
    verifica(not errori, f'errori JS: {errori}')
    print(f'{ok} controlli browser sulle tipologie superati')

main()
