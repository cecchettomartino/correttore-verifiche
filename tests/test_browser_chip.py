# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
Test dell'interfaccia dei chip (1.13.0) in Chrome headless.
Uso:  python3 tests/test_browser_chip.py [cartella_app] [cartella_screenshot]
Richiede playwright (Python) e Google Chrome in /usr/bin/google-chrome (adattare CHROME).
Parte da dati di prova (nessun dato reale) con i chip SPENTI, li accende, li usa, li spegne e li riaccende.
"""
import functools, http.server, json, os, sys, tempfile, threading
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aiuti import con_apertura_automatica

APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SHOT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(APP, 'tests', 'screenshot'))
CHROME = '/usr/bin/google-chrome'
os.makedirs(SHOT, exist_ok=True)

def dati():
    stud = [('s1', 'Rossi', 'Mario', False), ('s2', 'Bianchi', 'Anna', False), ('s3', 'Verdi', 'Luca', False), ('s4', 'Neri', 'Giulia', False)]
    return {
        'schema': 1,
        'studenti': [{'id': i, 'cognome': c, 'nome': n, 'classe': '3B', 'dsa': d} for i, c, n, d in stud],
        'tipi': [{'id': 't_norm', 'nome': 'Normale'}, {'id': 't_dsa', 'nome': 'DSA'}],
        'tipoDefault': 't_norm', 'tipoDefaultDsa': 't_dsa',
        'verifiche': [{'id': 'v1', 'classe': '3B', 'data': '2026-12-01', 'argomento': 'Derivate', 'esercizi': {'t_norm': 3},
                       'righe': {'s1': {'tipo': 't_norm', 'assente': False, 'punti': [6, 7, 8]},
                                 's2': {'tipo': 't_norm', 'assente': False, 'punti': [5, 6, 4]},
                                 's3': {'tipo': 't_norm', 'assente': False, 'punti': [9, 4, 10]},
                                 's4': {'tipo': 't_norm', 'assente': False, 'punti': [None, None, None]}}}],
        'griglia': [{'punti': '1', 'voci': ['non svolto']}, {'punti': '6', 'voci': ['sufficiente']}, {'punti': '9-10', 'voci': ['ottimo']}],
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
        pg = b.new_page(viewport={'width': 800, 'height': 1280}, has_touch=True, accept_downloads=True)
        pg = con_apertura_automatica(pg)
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.on('dialog', lambda d: d.accept())
        pg.add_init_script('if(!localStorage.getItem("correttore.db")) localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(dati())))
        db = lambda: json.loads(pg.evaluate('localStorage.getItem("correttore.db")'))
        pg.goto(url)

        # 1. Chip spenti di base: la Correzione non cambia
        verifica(pg.locator('.chips-riga').count() == 0 and pg.locator('[data-filtro-chip]').count() == 0, 'chip spenti: nessuna riga chip né filtro')
        pg.click('nav [data-tab=impostazioni]')
        verifica(pg.locator('#card-chip').count() == 1 and not pg.is_checked('[data-opz=chip]'), 'impostazione chip presente e spenta')

        # 2. Accensione e creazione dei chip dalle impostazioni
        pg.click('[data-opz=chip]')
        verifica(pg.is_checked('[data-opz=chip]') and pg.locator('#nuovo-chip').count() == 1, 'chip accesi')
        pg.fill('#nuovo-chip', 'segno'); pg.click('[data-az=aggiungi-chip]')
        pg.fill('#nuovo-chip', 'incompleto'); pg.click('[data-az=aggiungi-chip]')
        pg.fill('#nuovo-chip', 'SEGNO'); pg.click('[data-az=aggiungi-chip]')
        verifica(pg.locator('#card-chip [data-chipid]').count() == 2, 'nomi doppi non duplicati')
        pg.screenshot(path=f'{SHOT}/chip_01_impostazioni.png', full_page=True)

        # 3. Correzione: riga chip, un tocco assegna, il punteggio non cambia
        pg.click('nav [data-tab=correzione]')
        riga = lambda k: pg.locator(f'.riga[data-key="{k}"]')
        verifica(riga('s1|1').locator('.chips-riga').count() == 1 and riga('s1|1').locator('.chips-riga [data-chip]').count() == 2, 'chip rapidi nella riga')
        riga('s1|1').locator('[data-chip]', has_text='segno').click()
        riga('s2|1').locator('[data-chip]', has_text='segno').click()
        riga('s3|1').locator('[data-chip]', has_text='incompleto').click()
        nomi = lambda k: riga(k).locator('.chips-riga [data-chip]').all_inner_texts()
        ordine_prima = nomi('s4|0')
        riga('s4|0').locator('[data-chip]', has_text='incompleto').click()   # "incompleto" ora è il più usato, ma l'ordine non cambia
        verifica(nomi('s4|0') == ordine_prima, f'i chip non si spostano dopo un tocco ({ordine_prima} -> {nomi("s4|0")})')
        riga('s4|0').locator('[data-chip]', has_text='incompleto').click()   # tolto di nuovo
        verifica(nomi('s1|1') == nomi('s2|2'), 'stesso ordine dei chip in tutte le righe')
        verifica('on' in (riga('s1|1').locator('[data-chip]', has_text='segno').get_attribute('class') or ''), 'chip assegnato evidenziato')
        verifica(riga('s1|1').locator('.pulsanti button.on').inner_text() == '7', 'il punteggio resta 7')
        verifica(db()['verifiche'][0]['righe']['s1']['chip']['1'] == [db()['chip'][0]['id']], 'chip salvato per studente ed esercizio')
        riga('s1|1').locator('.pulsanti button[data-v="9"]').click()
        verifica(riga('s1|1').locator('.chips-riga .on').count() == 1, 'cambiando punteggio il chip resta')
        riga('s1|1').locator('.pulsanti button[data-v="7"]').click()

        # 4. Finestra: nuovo chip al volo (con Invio) e confronto con gli altri
        riga('s1|1').locator('[data-az=chip-apri]').click()
        verifica(pg.locator('.modale').inner_text().count('Rossi') >= 1 and 'Es. 2' in pg.inner_text('.modale h2'), 'finestra del chip')
        verifica('Bianchi' in pg.inner_text('.modale .conf') and '6' in pg.inner_text('.modale .conf'), 'confronto: Bianchi ha lo stesso chip e 6')
        verifica('Verdi' not in pg.inner_text('.modale .conf'), 'confronto: Verdi ha un altro chip')
        pg.fill('#chip-nuovo', 'errore di concetto'); pg.press('#chip-nuovo', 'Enter')
        verifica(pg.locator('.modale .chips-riga .on').count() == 2, 'nuovo chip creato e assegnato')
        pg.screenshot(path=f'{SHOT}/chip_02_modale.png')
        pg.click('[data-m=chiudi]')
        verifica(pg.locator('.modale').count() == 0, 'finestra chiusa')
        verifica(riga('s1|1').locator('.chips-riga .on').count() == 2 and len(db()['chip']) == 3, 'riga aggiornata e catalogo a 3 chip')
        verifica(riga('s4|0').locator('[data-chip]').count() == 3, 'il nuovo chip compare anche nelle altre righe')
        pg.screenshot(path=f'{SHOT}/chip_03_correzione.png', full_page=True)

        # 5. Filtro per chip + ordina per punteggio: confronto a colpo d'occhio
        pg.select_option('[data-imp=gruppo]', 'esercizio')
        pg.select_option('[data-imp=ordine]', 'punteggio')
        pg.select_option('[data-filtro-chip]', label='segno')
        chiavi = pg.eval_on_selector_all('.riga', 'els => els.map(e => e.dataset.key)')
        verifica(chiavi == ['s2|1', 's1|1'] or sorted(chiavi) == ['s1|1', 's2|1'], f'filtro chip: solo le righe con "segno" ({chiavi})')
        riga('s2|1').locator('[data-chip]', has_text='segno').click()   # tolgo il chip con il filtro attivo
        verifica(pg.locator('#btn-riordina.evidenzia').count() == 1, 'con il filtro attivo "Riordina" si evidenzia')
        verifica(riga('s2|1').count() == 1, 'la riga non sparisce sotto il dito finché non riordini')
        pg.click('#btn-riordina')
        verifica(pg.locator('.riga').count() == 1, 'dopo Riordina resta solo chi ha il chip')
        pg.select_option('[data-filtro-chip]', value='')
        pg.select_option('[data-imp=gruppo]', 'studente'); pg.select_option('[data-imp=ordine]', 'cognome')
        riga('s2|1').locator('[data-chip]', has_text='segno').click()

        # 6. Esporta: relazione errori e note in stampa
        pg.click('nav [data-tab=esporta]')
        verifica(pg.locator('#card-report-chip').count() == 1, 'relazione sugli errori presente')
        testo = pg.input_value('#exp-chip')
        verifica(testo.split('\n')[0] == 'Esercizio\tChip\tStudenti\t% studenti\tPunteggio medio' and '2\tsegno\t2\t' in testo, 'relazione: intestazione e riga di "segno" sull\'esercizio 2')
        verifica(pg.locator('[data-stampa=noteChip]').count() == 1 and not pg.is_checked('[data-stampa=noteChip]'), 'opzione note da chip spenta di base')
        pg.select_option('#pdf-studente', value='s1')
        with pg.expect_download() as d1:
            pg.click('[data-az=pdf-scarica]')
        senza = open(d1.value.path(), 'rb').read().decode('latin1')
        verifica('annotazioni:' not in senza and 'errore di concetto' not in senza, 'PDF senza note con l\'opzione spenta')
        pg.click('[data-stampa=noteChip]')
        with pg.expect_download() as d2:
            pg.click('[data-az=pdf-scarica]')
        con = open(d2.value.path(), 'rb').read().decode('latin1')
        verifica('(Eventuali annotazioni:)' in con and 'Es. 2: segno, errore di concetto' in con, 'PDF con i chip come note')
        pg.select_option('#pdf-studente', value='s3')
        with pg.expect_download() as d3:
            pg.click('[data-az=pdf-scarica]')
        verifica('Es. 2: incompleto' in open(d3.value.path(), 'rb').read().decode('latin1'), 'PDF di un altro studente con il suo chip')
        pg.screenshot(path=f'{SHOT}/chip_04_esporta.png', full_page=True)

        # 7. Rinomina e persistenza dopo ricarica
        pg.click('nav [data-tab=impostazioni]')
        pg.fill('#card-chip [data-chipid] input[data-campo-chip=nome]', 'errore di segno'); pg.press('#card-chip [data-chipid] input[data-campo-chip=nome]', 'Tab')
        pg.reload()
        verifica(db()['chip'][0]['nome'] == 'errore di segno', 'rinomina salvata dopo ricarica')

        # 8. Spegnimento: la schermata torna quella di prima, i dati restano
        pg.click('nav [data-tab=correzione]')
        pg.select_option('[data-filtro-chip]', label='incompleto')
        punti_prima = db()['verifiche'][0]['righe']['s1']['punti']
        pg.click('nav [data-tab=impostazioni]')
        pg.click('[data-opz=chip]')
        pg.click('nav [data-tab=correzione]')
        verifica(pg.locator('.chips-riga').count() == 0 and pg.locator('[data-filtro-chip]').count() == 0, 'chip spenti: tornano le righe di prima')
        verifica(pg.locator('.riga').count() == 12, 'chip spenti: il filtro per chip non nasconde nessuna riga (12 righe)')
        dopo = db()
        verifica(dopo['verifiche'][0]['righe']['s1']['punti'] == punti_prima, 'punteggi invariati')
        verifica(len(dopo['chip']) == 3 and 'chip' in dopo['verifiche'][0]['righe']['s1'], 'chip e assegnazioni ancora nei dati')
        pg.click('nav [data-tab=esporta]')
        verifica(pg.locator('#card-report-chip').count() == 0 and pg.locator('[data-stampa=noteChip]').count() == 0, 'chip spenti: niente relazione né opzione note')
        pg.select_option('#pdf-studente', value='s1')
        with pg.expect_download() as d4:
            pg.click('[data-az=pdf-scarica]')
        verifica('Es. 2:' not in open(d4.value.path(), 'rb').read().decode('latin1'), 'chip spenti: il PDF non stampa note anche se l\'opzione era accesa')

        # 9. Riaccensione: ritrovo tutto
        pg.click('nav [data-tab=impostazioni]'); pg.click('[data-opz=chip]'); pg.click('nav [data-tab=correzione]')
        verifica(riga('s1|1').locator('.chips-riga .on').count() == 2, 'riaccesi: ritrovo i chip assegnati')

        # 10. Telefono (colonna stretta): nessuno scorrimento orizzontale
        tel = b.new_page(viewport={'width': 390, 'height': 844}, has_touch=True)
        tel = con_apertura_automatica(tel)
        tel.add_init_script('localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(pg.evaluate('JSON.parse(localStorage.getItem("correttore.db"))'))))
        tel.goto(url)
        tel.screenshot(path=f'{SHOT}/chip_05_telefono.png')
        verifica(tel.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'), 'telefono: nessuno scorrimento orizzontale')
        b.close()
    s.shutdown()
    verifica(not errori, f'errori JS: {errori}')
    print(f'{ok} controlli browser sui chip superati')

main()
