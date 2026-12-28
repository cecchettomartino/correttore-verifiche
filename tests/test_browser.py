# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
Test dell'interfaccia in Chrome headless, con viewport da tablet verticale.
Uso:  python3 tests/test_browser.py [cartella_app] [cartella_screenshot]
Richiede: playwright (Python) e Google Chrome in /usr/bin/google-chrome
(adattare CHROME se diverso). Avvia un server http locale sulla cartella dell'app.
"""
import functools, http.server, json, os, sys, tempfile, threading
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aiuti import con_apertura_automatica

APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SHOT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(APP, 'tests', 'screenshot'))
CHROME = '/usr/bin/google-chrome'
os.makedirs(SHOT, exist_ok=True)

ELENCO = "Cognome\tNome\tClasse\tDSA\nRossi\tMario\t3B\t\nBianchi\tAnna\t3B\tsì\nVerdi\tLuca\t3B\t\nNeri\tGiulia\t3B\tx\nFerrari\tPaolo\t4A\t"

def server():
    class Silenzioso(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Silenzioso, directory=APP)
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s

ok = 0
def verifica(cond, msg):
    global ok
    if not cond:
        raise AssertionError(msg)
    ok += 1

def main():
    s = server()
    url = f'http://127.0.0.1:{s.server_address[1]}/index.html'
    errori = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 800, 'height': 1280}, device_scale_factor=1, has_touch=True)
        pg = con_apertura_automatica(pg)
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.on('dialog', lambda d: d.accept())
        pg.goto(url)
        verifica('v1.' in pg.title() or 'v' in pg.inner_text('#versione'), 'versione nel titolo')
        pg.screenshot(path=f'{SHOT}/01_vuoto.png')
        pg.evaluate("""() => { db.tipi.splice(1, 0, { id: 't_dsa', nome: 'DSA' });
            db.etichette = [{ id: 'e1', nome: 'DSA', tipoId: 't_dsa' }]; salva(); render(); }""")

        # Importa studenti
        pg.click('nav [data-tab=impostazioni]')
        pg.fill('#imp-elenco', ELENCO)
        pg.click('[data-az=importa]')
        verifica(pg.locator('.elenco-st[data-st]').count() == 5, 'importati 5 studenti')
        pg.screenshot(path=f'{SHOT}/02_impostazioni.png', full_page=True)

        # Nuova verifica: Normale 4, DSA 3
        pg.click('nav [data-tab=verifiche]')
        pg.click('[data-az=nuova]')
        pg.select_option('#ed-classe', '3B')
        pg.fill('#ed-arg', 'Equazioni di secondo grado')
        for _ in range(4): pg.click('[data-step="1"][data-t=t_norm]')
        for _ in range(3): pg.click('[data-step="1"][data-t=t_dsa]')
        pg.screenshot(path=f'{SHOT}/03_editor.png')
        pg.click('.modale [data-az=salva]')
        verifica(pg.locator('.verifica').count() == 1, 'verifica creata')
        pg.click('[data-az=apri]')

        # Correzione per studente: 3 normali x4 + 2 DSA x3 = 14 righe... (Bianchi e Neri DSA)
        righe = pg.locator('.riga')
        verifica(righe.count() == 4 * 2 + 3 * 2 + 0 or righe.count() == 14, f'righe correzione {righe.count()}')
        # tocca punteggi sulla prima riga e successive (avanza automatico)
        pg.locator('.riga').nth(0).locator('button[data-v="7"]').click()
        verifica(pg.locator('.riga').nth(0).get_attribute('class').find('s7') >= 0, 'riga colorata 7')
        verifica('focus' in pg.locator('.riga').nth(1).get_attribute('class'), 'focus avanzato alla riga 2')
        for i, v in enumerate([3, 9], start=1):
            pg.locator('.riga').nth(i).locator(f'button[data-v="{v}"]').click()
        # ritocco = cancella
        pg.locator('.riga').nth(2).locator('button[data-v="9"]').click()
        verifica(' on' not in pg.locator('.riga').nth(2).inner_html(), 'ritocco cancella il punteggio')
        pg.click('[data-az=annulla]')
        verifica('s9' in pg.locator('.riga').nth(2).get_attribute('class'), 'annulla ripristina il 9')
        pg.locator('.riga').nth(3).locator('button[data-v="5"]').click()
        testa = pg.locator('.gruppo-testa').nth(0).inner_text()
        verifica('Tot 19' in testa and 'Voto 6,70' in testa and '(7-)' in testa, f'voto nel gruppo: {testa}')
        verifica('Corretti 4/14' in pg.inner_text('#av-testo'), 'avanzamento')
        # Voto provvisorio in tempo reale (esercizi mancanti = 1)
        testa_neri = pg.locator('.gruppo-testa', has_text='Neri Giulia')
        verifica('Voto provv. 3,10 (3)' in testa_neri.inner_text(), f'voto provvisorio: {testa_neri.inner_text()}')
        verifica('Tot 7 ·' in testa_neri.inner_text(), 'totale provvisorio con i mancanti a 1')
        verifica('provv' in testa_neri.locator('.voto').get_attribute('class'), 'stile provvisorio')
        pg.locator('.riga').nth(4).locator('button[data-v="7"]').click()
        verifica('Voto provv. 4,90 (5)' in testa_neri.inner_text(), f'voto aggiornato al tocco: {testa_neri.inner_text()}')
        pg.click('[data-az=annulla]')
        verifica('Voto provv. 3,10 (3)' in testa_neri.inner_text(), 'voto aggiornato dopo annulla')
        # Ripeti
        verifica(pg.locator('#btn-ripeti').is_enabled(), 'ripeti attivo dopo annulla')
        pg.click('[data-az=ripeti]')
        verifica('Voto provv. 4,90 (5)' in testa_neri.inner_text(), 'ripeti rimette il 7')
        verifica('s7' in pg.locator('.riga').nth(4).get_attribute('class'), 'riga di nuovo colorata 7')
        verifica(not pg.locator('#btn-ripeti').is_enabled(), 'ripeti disattivo a pila vuota')
        pg.click('[data-az=annulla]')
        verifica(pg.locator('#btn-ripeti').is_enabled(), 'ripeti di nuovo attivo')
        pg.locator('.riga').nth(5).locator('button[data-v="2"]').click()
        verifica(not pg.locator('#btn-ripeti').is_enabled(), 'un nuovo punteggio svuota ripeti')
        pg.click('[data-az=annulla]')
        verifica('Voto provv. 3,10 (3)' in testa_neri.inner_text(), 'stato ripristinato')
        pg.evaluate('window.scrollTo(0,0)')
        pg.screenshot(path=f'{SHOT}/04_correzione_studente.png')

        # Persistenza dopo ricarica
        pg.reload()
        verifica(pg.locator('.riga.s7').count() == 1, 'dati ritrovati dopo ricarica')

        # Raggruppa per esercizio
        pg.select_option('select[data-imp=gruppo]', 'esercizio')
        verifica(pg.locator('.gruppo-testa').count() == 4, 'quattro gruppi esercizio')
        voti_righe = pg.locator('.voto-riga').all_inner_texts()
        verifica(any('voto 6,70 (7-)' == v for v in voti_righe), f'voto completo nelle righe: {voti_righe}')
        verifica(any('voto provv. 3,10 (3)' == v for v in voti_righe), 'voto provvisorio nelle righe')
        colori = pg.evaluate('''() => [...document.querySelectorAll('.voto-riga')].filter(e => e.textContent)
            .map(e => [e.classList.contains('provv'), getComputedStyle(e).color])''')
        c_def = {c for p, c in colori if not p}; c_prov = {c for p, c in colori if p}
        verifica(c_def and c_prov and not (c_def & c_prov), f'colore voto definitivo diverso dal provvisorio: {colori}')
        prima = pg.locator('.riga', has_text='Neri').nth(1).locator('.voto-riga').inner_text()
        pg.locator('.riga', has_text='Neri').nth(0).locator('button[data-v="10"]').click()
        dopo = pg.locator('.riga', has_text='Neri').nth(1).locator('.voto-riga').inner_text()
        verifica(prima != dopo and dopo.startswith('voto '), f'voto aggiornato anche nelle altre righe dello studente: {prima} -> {dopo}')
        pg.click('[data-az=annulla]')
        pg.screenshot(path=f'{SHOT}/05_correzione_esercizio.png')

        # Raggruppa per punteggio, poi landscape
        pg.select_option('select[data-imp=gruppo]', 'punteggio')
        verifica(pg.locator('.gruppo-testa').first.inner_text().lstrip('▾▸ \n').startswith('Da correggere'), 'gruppo da correggere')
        pg.set_viewport_size({'width': 1280, 'height': 800})
        pg.screenshot(path=f'{SHOT}/06_orizzontale_punteggio.png')
        pg.set_viewport_size({'width': 800, 'height': 1280})

        # Partecipanti: Verdi assente, Rossi recupero (0 esercizi -> avviso)
        pg.select_option('select[data-imp=gruppo]', 'studente')
        pg.click('[data-az=partecipanti]')
        pg.screenshot(path=f'{SHOT}/07_studenti.png')
        riga_verdi = pg.locator('.modale .elenco-st', has_text='Verdi')
        riga_verdi.locator('input[data-campo=assente]').check()
        pg.click('.modale [data-az=chiudi]')
        verifica(pg.locator('.riga').count() == 10, f'assente escluso: {pg.locator(".riga").count()}')

        # Filtri: solo DSA, nascondi completati, ripristino, persistenza
        pg.locator('input[data-filtro-tipo=t_norm]').uncheck()
        verifica(pg.locator('.riga').count() == 6, f'solo DSA: {pg.locator(".riga").count()}')
        verifica('in vista 4/6' in pg.inner_text('#av-testo'), f'avanzamento in vista: {pg.inner_text("#av-testo")}')
        pg.click('[data-az=nascondi-completati]')
        verifica(pg.locator('.riga').count() == 3, 'completati nascosti')
        verifica(pg.locator('[data-az=mostra-st]', has_text='Bianchi').count() == 1, 'chip studente nascosto')
        pg.screenshot(path=f'{SHOT}/10_filtri.png')
        pg.reload()
        verifica(pg.locator('.riga').count() == 3, 'filtri conservati dopo ricarica')
        pg.click('[data-az=mostra-st]')
        verifica(pg.locator('.riga').count() == 6, 'studente di nuovo visibile')
        pg.locator('input[data-filtro-tipo=t_norm]').check()
        verifica(pg.locator('.riga').count() == 10, 'tutti i tipi di nuovo visibili')
        pg.locator('.gruppo-testa', has_text='Rossi Mario').locator('[data-az=nascondi-gruppo]').click()
        verifica(pg.locator('.riga').count() == 6, 'studente nascosto dall\'intestazione')
        pg.click('[data-az=mostra-tutti]')
        verifica(pg.locator('.riga').count() == 10, 'mostra tutti')
        pg.select_option('select[data-imp=gruppo]', 'esercizio')
        pg.locator('.gruppo-testa', has_text='Esercizio 4').locator('[data-az=nascondi-gruppo]').click()
        verifica(pg.locator('.riga').count() == 9, 'esercizio nascosto')
        verifica(not pg.locator('input[data-filtro-es="3"]').is_checked(), 'spunta Es. 4 tolta')
        pg.click('[data-az=mostra-tutti]')
        verifica(pg.locator('input[data-filtro-es="3"]').is_checked(), 'mostra tutti anche con soli esercizi nascosti')
        verifica(pg.locator('.riga').count() == 10, 'esercizio di nuovo visibile')
        # Unico tipo presente nascosto dall'intestazione: il chip deve restare per poterlo mostrare
        pg.click('[data-az=partecipanti]')
        pg.locator('.modale .elenco-st', has_text='Rossi').locator('input[data-campo=assente]').check()
        pg.click('.modale [data-az=chiudi]')
        pg.select_option('select[data-imp=gruppo]', 'tipo')
        pg.locator('.gruppo-testa').first.locator('[data-az=nascondi-gruppo]').click()
        verifica(pg.locator('.riga').count() == 0, 'unico tipo nascosto')
        verifica(pg.locator('input[data-filtro-tipo]').count() == 1, 'chip del tipo nascosto ancora presente')
        pg.locator('input[data-filtro-tipo]').click()  # il chip poi sparisce: un solo tipo, non nascosto
        verifica(pg.locator('.riga').count() == 6, 'unico tipo di nuovo visibile')
        pg.click('[data-az=partecipanti]')
        pg.locator('.modale .elenco-st', has_text='Rossi').locator('input[data-campo=assente]').uncheck()
        pg.click('.modale [data-az=chiudi]')
        verifica(pg.locator('.riga').count() == 10, 'Rossi di nuovo presente')
        pg.select_option('select[data-imp=gruppo]', 'studente')
        # Gruppi per studente: togliere un esercizio per tutti e nascondere le righe già corrette
        pg.locator('input[data-filtro-es="0"]').uncheck()
        verifica(pg.locator('.riga').count() == 7, f'Es. 1 nascosto per tutti: {pg.locator(".riga").count()}')
        verifica(pg.locator('.gruppo-testa', has_text='Bianchi Anna').locator('.cont').inner_text() == '3/3', 'contatore studente sul totale')
        pg.locator('input[data-filtro-es="0"]').check()
        pg.locator('input[data-filtro-solo]').check()
        verifica(pg.locator('.riga').count() == 6, f'solo righe da correggere: {pg.locator(".riga").count()}')
        verifica(pg.locator('.gruppo-testa', has_text='Bianchi').count() == 0, 'studente completo sparito')
        verifica(pg.locator('.gruppo-testa', has_text='Neri Giulia').locator('.cont').inner_text() == '1/3', 'contatore Neri sul totale')
        pg.locator('.riga').nth(0).locator('button[data-v="6"]').click()
        verifica(pg.locator('.riga').count() == 6, 'la riga corretta resta finché non si riordina')
        verifica('evidenzia' in pg.get_attribute('#btn-riordina', 'class'), 'riordina evidenziato')
        pg.click('[data-az=riordina]')
        verifica(pg.locator('.riga').count() == 5, 'dopo riordina la riga corretta sparisce')
        pg.reload()
        verifica(pg.locator('.riga').count() == 5, 'filtro righe corrette conservato')
        verifica(pg.locator('.riga.s6').count() == 0, 'nessuna riga corretta visibile')
        pg.locator('input[data-filtro-solo]').uncheck()
        verifica(pg.locator('.riga').count() == 10, 'tutte le righe di nuovo visibili')
        riga_neri2 = pg.locator('.riga', has=pg.locator('.princ', has_text='Es. 2')).nth(1)
        riga_neri2.locator('button[data-v="6"]').click()
        verifica(' on' not in riga_neri2.inner_html(), 'punteggio di prova tolto')

        # Riepilogo e ordinamento
        pg.click('nav [data-tab=riepilogo]')
        verifica(pg.locator('table.tab tbody tr').count() == 4, 'riepilogo 4 studenti')
        riga_neri = pg.locator('table.tab tbody tr', has_text='Neri')
        verifica(riga_neri.locator('td.ipotetico').count() == 2, 'esercizi mancanti come 1 in grigio')
        verifica(riga_neri.locator('td.provv').first.inner_text() == '7', 'totale provvisorio nel riepilogo (5+1+1)')
        verifica('3,10' in riga_neri.locator('td.provv').nth(1).inner_text(), 'voto provvisorio nel riepilogo')
        verifica('s3' in riga_neri.locator('td.provv').nth(1).get_attribute('class'), 'voto provvisorio colorato (fascia 3)')
        riga_bianchi = pg.locator('table.tab tbody tr', has_text='Bianchi')
        celle_voto = riga_bianchi.locator('td.cella-p.s6')
        verifica(celle_voto.count() >= 2, '6,70 (7-) nella fascia del 6')
        verifica(pg.locator('table.tab tbody tr', has_text='Rossi').locator('td.ipotetico').count() == 0, 'nessun 1 grigio se non iniziato')
        pg.click('th[data-col=voto]')
        pg.screenshot(path=f'{SHOT}/08_riepilogo.png')

        # Esporta
        pg.click('nav [data-tab=esporta]')
        largo = pg.input_value('#exp-largo')
        verifica(largo.split('\n')[0].startswith('Cognome\tNome\tClasse\tTipo\tEs1'), 'export largo')
        verifica('\tassente\t' in largo, 'assente nel largo')
        pg.screenshot(path=f'{SHOT}/09_esporta.png')

        # Backup scaricabile
        pg.click('nav [data-tab=impostazioni]')
        # 1.23.3: con la scelta della cartella disponibile «Scarica» non c'è; senza, è l'unico pulsante
        verifica(pg.locator('[data-az=backup]').count() == 0 and pg.locator('[data-az=backup-in]').count() == 1, 'un solo pulsante di salvataggio')
        pg.evaluate('() => { window.__picker = window.showSaveFilePicker; window.showSaveFilePicker = undefined; }')
        pg.click('nav [data-tab=riepilogo]'); pg.click('nav [data-tab=impostazioni]')
        with pg.expect_download() as dl:
            pg.click('[data-az=backup]')
        verifica(dl.value.suggested_filename.startswith('correttore_backup_'), 'nome file backup')

        # 1.10.0 — Salva backup in… (finestra di scelta simulata)
        ultimo = "JSON.parse(localStorage.getItem('correttore.db')).ultimoBackup"
        prima_bk = pg.evaluate(ultimo)
        pg.evaluate("() => { window.showSaveFilePicker = () => Promise.reject(new DOMException('x', 'AbortError')); }")
        pg.click('nav [data-tab=riepilogo]'); pg.click('nav [data-tab=impostazioni]')
        pg.click('[data-az=backup-in]')
        pg.wait_for_timeout(200)
        verifica(pg.evaluate(ultimo) == prima_bk, 'scelta annullata: data backup invariata')
        pg.evaluate('''() => { window.showSaveFilePicker = async () => ({ name: 'x.json', createWritable: async () => ({
            write: async () => { throw new Error('disco') }, close: async () => {}, abort: async () => {} }) }); }''')
        pg.click('[data-az=backup-in]')
        pg.wait_for_timeout(200)
        verifica('non riuscito' in pg.inner_text('#toast') and pg.evaluate(ultimo) == prima_bk, 'scrittura fallita segnalata')
        verifica(pg.locator('[data-az=backup]').count() == 1, 'dopo il fallimento compare Scarica')
        pg.evaluate('''() => { window.showSaveFilePicker = async o => ({ name: o.suggestedName, createWritable: async () => ({
            write: async t => { window.__bk = t }, close: async () => {}, abort: async () => {} }) }); }''')
        pg.wait_for_timeout(100)
        pg.click('[data-az=backup-in]')
        pg.wait_for_timeout(200)
        scritto = json.loads(pg.evaluate('window.__bk'))
        verifica(len(scritto['studenti']) == 5 and scritto['ultimoBackup'] == pg.evaluate(ultimo) != prima_bk, 'backup scritto nel file scelto')
        # doppio tocco: una sola finestra di scelta, nessun errore
        pg.evaluate('''() => { window.__aperte = 0; window.showSaveFilePicker = async o => { window.__aperte++;
            if (window.__aperte > 1) throw new DOMException('gia aperta', 'NotAllowedError');
            await new Promise(r => setTimeout(r, 300));
            return { name: o.suggestedName, createWritable: async () => ({ write: async () => {}, close: async () => {}, abort: async () => {} }) }; }; }''')
        pg.click('[data-az=backup-in]'); pg.click('[data-az=backup-in]')
        pg.wait_for_timeout(500)
        verifica(pg.evaluate('window.__aperte') == 1 and 'Backup salvato' in pg.inner_text('#toast'), 'doppio tocco: una sola finestra di salvataggio')

        # Annulla dopo una modifica con gruppi per punteggio: "Riordina" va evidenziato
        pg.click('nav [data-tab=correzione]')
        pg.select_option('select[data-imp=gruppo]', 'punteggio')
        pg.locator('.riga').nth(0).locator('button[data-v="4"]').click()
        pg.click('[data-az=riordina]')
        verifica('evidenzia' not in pg.get_attribute('#btn-riordina', 'class'), 'riordina non evidenziato dopo riordino')
        pg.click('[data-az=annulla]')
        verifica('evidenzia' in pg.get_attribute('#btn-riordina', 'class'), 'annulla segnala la vista da riordinare')
        pg.select_option('select[data-imp=gruppo]', 'studente')

        # Nuova verifica: il pulsante Annulla non deve toccare la verifica precedente
        pg.locator('.riga').nth(0).locator('button[data-v="8"]').click()
        pg.click('nav [data-tab=verifiche]')
        pg.click('[data-az=nuova]')
        pg.select_option('#ed-classe', '3B')
        pg.click('[data-step="1"][data-t=t_norm]')
        pg.click('[data-step="1"][data-t=t_dsa]')
        pg.click('.modale [data-az=salva]')
        pg.click('nav [data-tab=correzione]')
        verifica(pg.is_disabled('#btn-annulla'), 'annulla vuoto sulla nuova verifica')

        # Cambio verifica direttamente dalla scheda Correzione
        opzioni_ver = pg.locator('select[data-imp=verifica] option')
        verifica(opzioni_ver.count() == 2, 'due verifiche nel selettore')
        valore = pg.locator('select[data-imp=verifica] option', has_text='Equazioni').get_attribute('value')
        pg.select_option('select[data-imp=verifica]', valore)
        verifica('Equazioni' in pg.inner_text('#verifica-corrente'), 'verifica cambiata')
        verifica(pg.locator('.riga').count() == 10, 'righe della verifica scelta')
        verifica(pg.is_disabled('#btn-annulla'), 'annulla svuotato al cambio verifica')

        # 1.6.0 — Importa una verifica già corretta e Riepilogo con le altre verifiche
        pg.click('nav [data-tab=verifiche]')
        n_ver = pg.locator('.verifica').count()
        pg.click('[data-az=importa-verifica]')
        pg.fill('#imp-data', '2026-10-10')
        pg.fill('#imp-arg', 'Vecchia <img src=x onerror="window.__xss2=1">')
        verifica(pg.locator('[data-az=conferma]').is_hidden(), 'Importa nascosto prima del controllo')
        pg.fill('#imp-testo', 'Cognome\tNome\tClasse\tEs1\tEs2\tEs3\tEs4\nRossi\tMario\t3B\t10\t10\t10\t10\nBianchi\tAnna\t3B\t5\t5\t-\t-\n'
                              'Neri\tGiulia\t3B\t-\t-\t-\t-\nSconosciuto\tMax\t3B\t5\t5\t5\t5')
        pg.click('[data-az=controlla]')
        rapporto = pg.inner_text('#imp-rapporto')
        verifica('3B' in rapporto and '4 esercizi' in rapporto, 'rapporto: classe ed esercizi')
        verifica('Sconosciuto Max' in rapporto, 'rapporto: studente non trovato')
        verifica('assenti' in rapporto and 'Neri Giulia' in rapporto, 'rapporto: senza punteggi segnato assente')
        verifica('provvisorio' in rapporto, 'rapporto: voto provvisorio per esercizi vuoti')
        verifica(pg.locator('[data-az=conferma]').is_visible(), 'Importa visibile dopo il controllo')
        pg.fill('#imp-testo', 'Rossi\tMario\t3B\t10\t10\t10\t10\nBianchi\tAnna\t3B\t5\t5\t-\t-\nNeri\tGiulia\t3B\t-\t-\t-\t-')
        verifica(pg.locator('[data-az=conferma]').is_hidden(), 'modificando il testo serve ricontrollare')
        pg.screenshot(path=f'{SHOT}/10_importa.png')
        pg.click('[data-az=controlla]')
        pg.click('[data-az=conferma]')
        verifica(pg.locator('.verifica').count() == n_ver + 1, 'verifica importata in elenco')
        verifica(pg.evaluate('window.__xss2') is None, 'nessun XSS dall\'argomento importato')

        pg.click('nav [data-tab=riepilogo]')
        verifica(pg.locator('table.tab th.altra').count() == n_ver, 'una colonna per ogni altra verifica della classe')
        riga_rossi = pg.locator('table.tab tbody tr', has_text='Rossi')
        verifica('10,00' in riga_rossi.inner_text(), 'voto 10 della verifica importata')
        verifica(riga_rossi.locator('td.media').count() == 1, 'colonna media presente')
        verifica('provv' in riga_rossi.locator('td.media').get_attribute('class'), 'media grigia: verifica in corso non completa')
        riga_bianchi = pg.locator('table.tab tbody tr', has_text='Bianchi')
        verifica('3,70' in riga_bianchi.inner_text(), 'voto provvisorio della verifica importata (esercizi vuoti = 1)')
        verifica('ass.' in pg.locator('table.tab tbody tr', has_text='Neri').inner_text(), 'senza punteggi = assente')
        verifica(pg.eval_on_selector('table.tab td.nome', 'e => getComputedStyle(e).position') == 'sticky', 'colonna nome fissa')
        verifica(pg.eval_on_selector('table.tab td.media', 'e => getComputedStyle(e).position') == 'sticky', 'colonna media fissa')
        pg.click('th[data-col=media]')
        verifica(pg.locator('table.tab th[data-col=media] .freccia').count() == 1, 'ordinamento per media')
        pg.screenshot(path=f'{SHOT}/11_riepilogo_altre.png')
        # la media segue i punteggi: completo tutta la verifica in corso di Rossi e la media diventa definitiva
        pg.click('nav [data-tab=correzione]')
        for _ in range(12):
            r = pg.locator('.riga').filter(has_not=pg.locator('.on')).first
            if r.count() == 0: break
            r.locator('button[data-v="10"]').click()
        pg.click('nav [data-tab=riepilogo]')
        verifica('provv' not in pg.locator('table.tab tbody tr', has_text='Rossi').locator('td.media').get_attribute('class'),
                 'media definitiva quando la verifica è completa')
        # esportazione di tutte le verifiche
        pg.click('nav [data-tab=esporta]')
        tutte = pg.input_value('#exp-riepilogo')
        verifica(tutte.split('\n')[0].startswith('Cognome\tNome\tClasse\t10/10/2026 Vecchia') and tutte.split('\n')[0].endswith('Media\tMedia (quarti)'),
                 'export di tutte le verifiche')
        # 1.8.0 — Griglie PDF
        verifica(pg.locator('#card-griglie').count() == 1, 'riquadro griglie presente')
        verifica(pg.is_disabled('[data-az=pdf-scarica]'), 'senza griglia il PDF è disattivato')
        pg.click('#card-griglie [data-az=vai-impostazioni]')
        pg.fill('#imp-griglia', 'boh')
        pg.click('[data-az=importa-griglia]')
        verifica('non modificata' in pg.inner_text('#griglia-stato'), 'griglia non valida rifiutata')
        pg.fill('#imp-griglia', 'Punti\tDescrittori\n1-5\tdescrittore finto <img src=x onerror="window.__xss4=1">\n6-10\taltro finto')
        pg.click('[data-az=importa-griglia]')
        verifica('Griglia caricata' in pg.inner_text('#griglia-stato'), 'griglia importata')
        verifica(pg.evaluate('window.__xss4') is None, 'nessun XSS dalla griglia')
        pg.screenshot(path=f'{SHOT}/16_griglia_impostazioni.png', full_page=True)
        pg.click('nav [data-tab=esporta]')
        pg.fill('[data-stampa=intestazione]', 'Matematica')
        pg.fill('[data-stampa=titolo]', 'Prova di stampa')
        pg.select_option('[data-stampa=voto]', 'entrambi')
        verifica(pg.is_checked('[data-stampa=taglio]'), 'ordine per il taglio attivo di base')
        pg.uncheck('[data-stampa=taglio]')
        verifica(not pg.is_checked('[data-stampa=osservazioni]'), 'osservazioni spente di base')
        pg.check('[data-stampa=osservazioni]')
        with pg.expect_download() as dl:
            pg.click('[data-az=pdf-scarica]')
        verifica(dl.value.suggested_filename.endswith('_3B_Griglie.pdf'), 'nome del PDF')
        pdf_out = f'{SHOT}/griglie.pdf'
        dl.value.save_as(pdf_out)
        with open(pdf_out, 'rb') as fh: dati = fh.read()
        verifica(dati.startswith(b'%PDF-1.4') and b'(Prova di stampa)' in dati and b'(Matematica)' in dati and b'(altro finto)' in dati and b'(Eventuali annotazioni:)' in dati and b'Voto = 1 + 9' in dati, 'PDF con titolo e intestazione')
        pg.click('nav [data-tab=riepilogo]')
        pg.click('nav [data-tab=esporta]')
        verifica(pg.input_value('[data-stampa=titolo]') == 'Prova di stampa' and pg.input_value('[data-stampa=voto]') == 'entrambi', 'opzioni di stampa salvate')
        verifica(not pg.is_checked('[data-stampa=taglio]'), 'taglio disattivato resta salvato')
        pg.check('[data-stampa=taglio]')
        pg.screenshot(path=f'{SHOT}/15_griglie.png')
        # 1.12.0 — Cartellina A3
        verifica(pg.locator('#card-cartellina').count() == 1 and 'Nessuna intestazione' in pg.inner_text('#card-cartellina'), 'cartellina: avviso senza intestazione')
        with pg.expect_download() as dl:
            pg.click('[data-az=cart-scarica]')
        verifica(dl.value.suggested_filename.endswith('_3B_Cartellina.pdf'), 'cartellina: nome del PDF')
        pg.click('#card-cartellina [data-az=vai-impostazioni]')
        pg.set_input_files('#file-intestazione', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'intestazione_finta.png'))
        pg.wait_for_selector('#card-cartellina-imp img')
        verifica(pg.evaluate("document.querySelector('#card-cartellina-imp img').src.startsWith('data:image/jpeg;base64,')"), 'cartellina: immagine convertita in JPEG')
        pg.set_input_files('#file-intestazione', {'name': 'x.png', 'mimeType': 'image/png', 'buffer': b'non un\'immagine'})
        pg.wait_for_timeout(300)
        verifica(pg.locator('#card-cartellina-imp img').count() == 1, 'cartellina: file non valido ignorato, immagine precedente intatta')
        pg.fill('[data-cart=dirigente]', 'Dirigente Finto <img src=x onerror="window.__xss5=1">')
        pg.press('[data-cart=dirigente]', 'Tab')
        pg.fill('[data-cart=insegnante]', 'Insegnante Finto')
        pg.press('[data-cart=insegnante]', 'Tab')
        pg.fill('[data-cart=as]', '2026/27')
        pg.press('[data-cart=as]', 'Tab')
        pg.reload()
        pg.click('nav [data-tab=impostazioni]')
        verifica(pg.input_value('[data-cart=insegnante]') == 'Insegnante Finto' and pg.locator('#card-cartellina-imp img').count() == 1, 'cartellina: impostazioni salvate dopo ricaricamento')
        verifica(pg.evaluate('window.__xss5') is None, 'cartellina: nessun XSS dai nomi')
        pg.screenshot(path=f'{SHOT}/17_cartellina_impostazioni.png', full_page=True)
        pg.click('nav [data-tab=esporta]')
        verifica(pg.get_attribute('[data-cart=provaCartellina]', 'placeholder') == 'PROVA SCRITTA di MATEMATICA', 'cartellina: titolo predefinito proposto')
        pg.fill('[data-cart=provaCartellina]', 'TEST di TEORIA di MATEMATICA')
        pg.press('[data-cart=provaCartellina]', 'Tab')
        verifica('Automatico: 1° Trimestre' in pg.inner_text('[data-cart=periodo]'), 'cartellina: periodo proposto dalla data')
        pg.select_option('[data-cart=periodo]', '2° Pentamestre')
        pg.fill('[data-cart=consegna]', '2026-12-15')
        pg.press('[data-cart=consegna]', 'Tab')
        with pg.expect_download() as dl:
            pg.click('[data-az=cart-scarica]')
        pdf_out = f'{SHOT}/cartellina.pdf'
        dl.value.save_as(pdf_out)
        with open(pdf_out, 'rb') as fh: dati = fh.read()
        verifica(dati.startswith(b'%PDF-1.4') and b'/DCTDecode' in dati and b'(Insegnante Finto)' in dati and b'(15/12/2026)' in dati and b'(Rossi Mario)' in dati and b'(TEST di TEORIA di MATEMATICA)' in dati, 'cartellina: PDF con immagine, nomi, data, studenti e titolo scelto')
        pg.click('[data-az=cart-nessuna-consegna]')
        verifica(pg.input_value('[data-cart=consegna]') == '' and pg.input_value('[data-cart=periodo]') == '2° Pentamestre', 'cartellina: data svuotata, periodo mantenuto')
        pg.screenshot(path=f'{SHOT}/18_cartellina_esporta.png')
        # spazio del browser pieno: la nuova intestazione non deve restare solo in memoria (bloccherebbe ogni salvataggio successivo)
        pg.click('nav [data-tab=impostazioni]')
        pg.click('[data-az=cart-rimuovi-immagine]')
        pg.evaluate("""() => { window.__setItem = Storage.prototype.setItem;
            Storage.prototype.setItem = function (k, v) { if (String(v).includes('data:image/jpeg')) throw new Error('quota piena'); return window.__setItem.call(this, k, v); }; }""")
        pg.set_input_files('#file-intestazione', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'intestazione_finta.png'))
        pg.wait_for_timeout(500)
        pg.fill('[data-cart=insegnante]', 'Insegnante Dopo')
        pg.press('[data-cart=insegnante]', 'Tab')
        salvato = pg.evaluate("JSON.parse(localStorage.getItem('correttore.db')).cartellina")
        verifica(pg.evaluate('db.cartellina.immagine') == '' and pg.locator('#card-cartellina-imp img').count() == 0 and salvato['insegnante'] == 'Insegnante Dopo',
                 "cartellina: con lo spazio pieno l'immagine non resta in memoria e i salvataggi successivi riescono")
        pg.evaluate("() => { Storage.prototype.setItem = window.__setItem; }")
        pg.set_input_files('#file-intestazione', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'intestazione_finta.png'))
        pg.wait_for_selector('#card-cartellina-imp img')
        pg.fill('[data-cart=insegnante]', 'Insegnante Finto')
        pg.press('[data-cart=insegnante]', 'Tab')
        pg.click('nav [data-tab=esporta]')
        # persistenza
        pg.reload()
        pg.click('nav [data-tab=verifiche]')
        verifica(pg.locator('.verifica').count() == n_ver + 1, 'verifica importata dopo ricaricamento')
        pg.set_viewport_size({'width': 1280, 'height': 800})
        pg.click('nav [data-tab=riepilogo]')
        pg.screenshot(path=f'{SHOT}/12_riepilogo_orizzontale.png')
        pg.set_viewport_size({'width': 800, 'height': 1280})

        # 1.7.0 — Media complessiva anche nella scheda Correzione
        pg.click('nav [data-tab=correzione]')
        pg.select_option('select[data-imp=gruppo]', 'studente')
        media_r = pg.locator('.gruppo-testa', has_text='Rossi Mario').locator('.media')
        # 1.26.0: la verifica assegnata a mano al 2° pentamestre non conta i voti del 1° trimestre
        verifica(media_r.count() == 0 or 'media 10,00' not in media_r.inner_text(), 'media limitata al periodo della verifica')
        pg.evaluate("db.verifiche.forEach(v => delete v.periodo); stato.vista = null; render()")
        verifica('media 10,00' in media_r.inner_text(), 'media nell\'intestazione dello studente')
        verifica('provv' not in (media_r.get_attribute('class') or ''), 'media non grigia con tutto completo')
        media_b = pg.locator('.gruppo-testa', has_text='Bianchi Anna').locator('.media')
        verifica('media' in media_b.inner_text() and 'provv' in media_b.get_attribute('class'), 'media grigia: altra verifica incompleta')
        verifica(pg.locator('.gruppo-testa', has_text='Verdi').count() == 0 or pg.locator('.gruppo-testa', has_text='Verdi').locator('.media').inner_text() == '',
                 'assente senza media')
        pg.screenshot(path=f'{SHOT}/13_correzione_media.png')
        pg.select_option('select[data-imp=gruppo]', 'esercizio')
        verifica('media' in pg.locator('.riga', has_text='Rossi').first.locator('.voto-riga').inner_text(), 'media sotto il nome nelle righe')
        pg.screenshot(path=f'{SHOT}/14_correzione_media_righe.png')
        # la media si aggiorna al tocco: tolgo un punteggio a Rossi (10 → cancellato) e la media diventa provvisoria
        riga = pg.locator('.riga', has_text='Rossi').first
        testo_prima = riga.locator('.voto-riga').inner_text()
        riga.locator('button[data-v="10"]').click()
        verifica(riga.locator('.voto-riga').inner_text() != testo_prima, 'media e voto cambiano al tocco')
        verifica('provv' in riga.locator('.voto-riga .m').get_attribute('class'), 'media grigia dopo aver tolto un punteggio')
        pg.select_option('select[data-imp=gruppo]', 'studente')

        # 1.19.0 — Invia all'altro dispositivo (condivisione simulata) e avvisi al ripristino
        pg.evaluate("() => { navigator.canShare = () => true; navigator.share = d => { window.__inviato = d.files[0]; return Promise.resolve(); }; }")
        pg.click('nav [data-tab=correzione]'); pg.click('nav [data-tab=impostazioni]')
        pg.click('[data-az=invia-backup]')
        pg.wait_for_timeout(300)
        inviato = pg.evaluate("window.__inviato.text()")
        verifica(pg.evaluate("window.__inviato.name").endswith('.txt') and len(json.loads(inviato)['studenti']) > 0, 'backup inviato come .txt')
        ft = os.path.join(tempfile.mkdtemp(), 'inviato.txt')
        with open(ft, 'w') as fh: fh.write(inviato)
        pg.evaluate("() => { window.__confirm = window.confirm; window.confirm = m => { window.__msg = m; return false; }; }")
        with pg.expect_file_chooser() as fc:
            pg.click('[data-az=ripristina]')
        fc.value.set_files(ft)
        pg.wait_for_timeout(300)
        verifica('stessi dati' in pg.evaluate('window.__msg'), 'stesso file: stessi dati')
        pg.evaluate("() => { window.confirm = window.__confirm; }")
        # Salva backup in…: un tocco durante la scrittura del file non deve risultare già salvato
        esito = pg.evaluate("""async () => {
          const vero = window.showSaveFilePicker;
          window.showSaveFilePicker = async () => ({ name: 'b.json', createWritable: async () => ({
            write: async () => { await new Promise(r => setTimeout(r, 50)); db.studenti[0].cognome += ' (toccato)'; },
            close: async () => {}, abort: async () => {} }) });
          await salvaBackupIn();
          window.showSaveFilePicker = vero;
          const r = db.scambio !== impronta(db);
          db.studenti[0].cognome = db.studenti[0].cognome.replace(' (toccato)', ''); salva(); render();
          return r;
        }""")
        verifica(esito, 'modifica durante Salva backup in…: risulta non salvata')

        # Ripristino da file ostile: rifiutato, nessuno script eseguito, dati intatti
        pg.click('nav [data-tab=impostazioni]')
        n_prima = pg.locator('.elenco-st[data-st]').count()
        ostile = {'schema': 1, 'tipi': [{'id': 't_norm', 'nome': 'Normale'}], 'verifiche': [],
                  'studenti': [{'id': 'x"><img src=x onerror="window.__xss=1">', 'cognome': 'A', 'nome': 'B', 'classe': '3B'}]}
        f = os.path.join(tempfile.mkdtemp(), 'ostile.json')
        with open(f, 'w') as fh: json.dump(ostile, fh)
        with pg.expect_file_chooser() as fc:
            pg.click('[data-az=ripristina]')
        fc.value.set_files(f)
        pg.wait_for_timeout(300)
        verifica('non valido' in pg.inner_text('#toast'), 'backup ostile rifiutato')
        verifica(pg.evaluate('window.__xss') is None, 'nessun XSS dal backup')
        verifica(pg.locator('.elenco-st[data-st]').count() == n_prima, 'dati intatti dopo backup ostile')

        # Backup malformato ma riparabile (righe non oggetto): ripristinato senza bloccare l'app
        malformato = {'schema': 1, 'tipi': [{'id': 't_norm', 'nome': 'Normale'}],
                      'studenti': [{'id': 's1', 'cognome': 'Blu', 'nome': 'Ada', 'classe': '5C'}],
                      'verifiche': [{'id': 'v1', 'classe': '5C', 'data': '2026-11-30', 'esercizi': {'t_norm': 2}, 'righe': {'s1': 5}}],
                      'ui': {'tab': 'impostazioni', 'verificaId': 'v1'}}
        with open(f, 'w') as fh: json.dump(malformato, fh)
        with pg.expect_file_chooser() as fc:
            pg.click('[data-az=ripristina]')
        fc.value.set_files(f)
        pg.wait_for_timeout(300)
        verifica(pg.locator('.elenco-st[data-st]').count() == 1, 'backup malformato ripristinato')
        pg.click('nav [data-tab=correzione]')
        verifica(pg.locator('.riga').count() == 2, 'correzione funzionante dopo ripristino malformato')

        # Data non valida in un'altra verifica (backup modificato): l'intestazione del Riepilogo non esegue script
        data_ostile = {'schema': 1, 'tipi': [{'id': 't_norm', 'nome': 'Normale'}],
                       'studenti': [{'id': 's1', 'cognome': 'Blu', 'nome': 'Ada', 'classe': '5C'}],
                       'verifiche': [{'id': 'v1', 'classe': '5C', 'data': '2026-11-30', 'esercizi': {'t_norm': 1}, 'righe': {}},
                                     {'id': 'v2', 'classe': '5C', 'data': '<img src=x onerror="window.__xss3=1">',
                                      'esercizi': {'t_norm': 1}, 'righe': {'s1': {'tipo': 't_norm', 'assente': False, 'punti': [6]}}}],
                       'ui': {'tab': 'riepilogo', 'verificaId': 'v1'}}
        pg.evaluate("j => localStorage.setItem('correttore.db', j)", json.dumps(data_ostile))
        pg.reload()
        pg.click('nav [data-tab=riepilogo]')
        pg.wait_for_timeout(200)
        verifica(pg.locator('table.tab th.altra').count() == 1, 'riepilogo con data ostile visualizzato')
        verifica(pg.evaluate('window.__xss3') is None, 'nessun XSS dalla data di un\'altra verifica')

        # Dati salvati illeggibili (o con id ostili): nessuno script, copia conservata
        pg.evaluate("j => localStorage.setItem('correttore.db', j)", json.dumps(ostile))
        pg.reload()
        verifica(pg.evaluate('window.__xss') is None, 'nessun XSS dai dati salvati')
        verifica(pg.evaluate("localStorage.getItem('correttore.db.illeggibile')") == json.dumps(ostile), 'dati illeggibili conservati')
        verifica('illeggibile' in pg.inner_text('#contenuto'), 'avviso dati illeggibili')

        # CSP: un fetch verso l'esterno deve essere bloccato
        bloccato = pg.evaluate("fetch('https://example.com').then(()=>false).catch(()=>true)")
        verifica(bloccato, 'CSP blocca le connessioni')
        b.close()
    s.shutdown()
    verifica(not errori, f'errori JS: {errori}')
    print(f'{ok} controlli browser superati')

main()
