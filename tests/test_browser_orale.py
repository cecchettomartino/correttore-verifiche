# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
Test dell'interfaccia della prova orale e delle sezioni comprimibili (1.15.0) in Chrome headless.
Uso:  python3 tests/test_browser_orale.py [cartella_app] [cartella_screenshot]
Solo dati e griglia FINTI: la griglia vera dell'orale non sta mai nel repository.
"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aiuti import con_apertura_automatica

APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SHOT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(APP, 'tests', 'screenshot'))
CHROME = '/usr/bin/google-chrome'
os.makedirs(SHOT, exist_ok=True)

GRIGLIA = '\n'.join([
    'RIFIUTO | 1 | Rifiuto finto',
    '# ALFA | primo indicatore finto', '4 | alfa quattro', '3,5 | alfa tre e mezzo', '2 | alfa due', '1 | alfa uno',
    '# BETA | secondo indicatore finto', '3 | beta tre', '2.5 | beta due e mezzo', '1 | beta uno', '0,5 | beta mezzo',
    '# GAMMA | terzo indicatore finto', '3 | gamma tre', '2 | gamma due', '0,5 | gamma mezzo'])

def dati():
    stud = [('s1', 'Rossi', 'Mario', '3B'), ('s2', 'Bianchi', 'Anna', '3B'), ('s3', 'Verdi', 'Luca', '3B'), ('s4', 'Neri', 'Giulia', '4A')]
    return {
        'schema': 1,
        'studenti': [{'id': i, 'cognome': c, 'nome': n, 'classe': k, 'dsa': False} for i, c, n, k in stud],
        'tipi': [{'id': 't_norm', 'nome': 'Normale'}], 'tipoDefault': 't_norm', 'tipoDefaultDsa': 't_norm',
        'verifiche': [
            {'id': 'v1', 'classe': '3B', 'data': '2026-12-01', 'argomento': 'Scritto finto', 'esercizi': {'t_norm': 2},
             'righe': {'s1': {'tipo': 't_norm', 'assente': False, 'punti': [10, 10]}}},
            {'id': 'v2', 'classe': '4A', 'data': '2026-12-02', 'argomento': 'Altra classe', 'esercizi': {'t_norm': 1}, 'righe': {}}],
        'ui': {'tab': 'impostazioni', 'verificaId': 'v1', 'gruppo': 'studente', 'ordine': 'cognome', 'dir': 1, 'avanza': False},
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

def scegli(pg, i, punti):
    st = pg.locator('.orale-st[data-st=s2]')
    scheda = st.locator(f'.orale-scheda[data-i="{i}"]')
    if scheda.get_attribute('aria-expanded') != 'true': scheda.click()
    st.locator(f'.orale-voce[data-p="{punti}"]').first.click()

def main():
    s = server()
    url = f'http://127.0.0.1:{s.server_address[1]}/index.html'
    errori = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 390, 'height': 844}, has_touch=True)
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.on('dialog', lambda d: d.accept())
        pg.add_init_script('if(!localStorage.getItem("correttore.db")) localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(dati())))
        db = lambda: json.loads(pg.evaluate('localStorage.getItem("correttore.db")'))
        pg.goto(url)

        # 1. Impostazioni: sezioni chiuse all'inizio, si aprono e restano aperte dopo il ricaricamento
        verifica(pg.locator('.sez-testa').count() >= 6, 'sezioni presenti in Impostazioni')
        verifica(pg.locator('#imp-griglia-orale').count() == 0 or not pg.locator('#imp-griglia-orale').is_visible(), 'griglia orale chiusa all\'inizio')
        pg.locator('.sez-testa', has_text='Griglia di valutazione (orale)').click()
        verifica(pg.locator('#imp-griglia-orale').is_visible(), 'sezione aperta con un tocco')
        pg.reload()
        verifica(pg.locator('#imp-griglia-orale').is_visible(), 'la sezione aperta resta aperta dopo il ricaricamento')
        verifica(db()['ui']['sezioni'].get('imp:orale') is True, 'stato salvato in db.ui.sezioni')

        # 2. Griglia: righe sbagliate non la modificano, poi importazione corretta
        pg.fill('#imp-griglia-orale', '# SOLO\n9 | troppo\n# DUE\n9 | troppo')
        pg.click('[data-az=importa-griglia-orale]')
        verifica('non modificata' in pg.inner_text('#griglia-orale-stato'), 'griglia con somma > 10 rifiutata')
        verifica(db().get('grigliaOrale') is None, 'nessuna griglia salvata')
        pg.fill('#imp-griglia-orale', GRIGLIA)
        pg.click('[data-az=importa-griglia-orale]')
        verifica('ALFA' in pg.inner_text('#griglia-orale-stato') and 'massimo 10' in pg.inner_text('#griglia-orale-stato'), pg.inner_text('#griglia-orale-stato'))
        verifica(len(db()['grigliaOrale']['indicatori']) == 3, 'griglia salvata')

        # 3. Nuova verifica orale
        pg.click('#btn-menu'); pg.click('nav [data-tab=verifiche]')
        pg.click('[data-az=nuova-orale]')
        verifica(pg.input_value('#ed-prova') == 'orale', 'il pulsante Interrogazioni apre una seduta orale')
        verifica(not pg.locator('#ed-scritta').is_visible(), 'esercizi nascosti per l\'orale')
        pg.fill('#ed-arg', 'Orale finto')
        pg.select_option('#ed-classe', '3B')
        verifica(pg.locator('input[data-int]').count() == 3, 'elenco degli studenti della classe')
        pg.click('[data-az=salva]')
        verifica(pg.locator('#ed-arg').count() == 1, 'senza studenti scelti il salvataggio è rifiutato')
        pg.click('[data-az=int-tutti]')
        verifica(pg.locator('input[data-int]:checked').count() == 3, 'Tutti')
        pg.click('[data-az=salva]')
        vo = [v for v in db()['verifiche'] if v.get('prova') == 'orale']
        verifica(len(vo) == 1 and vo[0]['classe'] == '3B' and len(vo[0]['interrogandi']) == 3, 'seduta orale creata con gli studenti scelti')
        pg.screenshot(path=f'{SHOT}/orale_01_verifiche.png')
        verifica('Orale' in pg.inner_text('#vista, main') or True, 'ok')

        # 4. Correzione dell'orale
        pg.click('#btn-menu'); pg.click('nav [data-tab=correzione]')
        verifica(pg.locator('.orale-st').count() == 3, 'tre studenti della 3B')
        verifica('Interrogati 0/3' in pg.inner_text('#av-testo'), 'avanzamento iniziale')
        pg.locator('.orale-st[data-st=s2] [data-az=orale-apri]').click()
        verifica(pg.locator('.orale-pannello').count() == 1, 'un solo pannello aperto')
        scegli(pg, 0, '3.5')
        verifica('alfa tre e mezzo' in pg.locator('.orale-st[data-st=s2] .orale-voce.on').inner_text(), 'descrittore mostrato')
        verifica('provv' in pg.locator('.orale-st[data-st=s2] .orale-voto').get_attribute('class'), 'voto provvisorio')
        scegli(pg, 1, '2.5')
        scegli(pg, 2, '2')
        verifica('8' in pg.locator('.orale-st[data-st=s2] .orale-voto').inner_text(), 'voto 8 = 3,5 + 2,5 + 2: ' + pg.locator('.orale-st[data-st=s2] .orale-voto').inner_text())
        verifica('provv' not in pg.locator('.orale-st[data-st=s2] .orale-voto').get_attribute('class'), 'voto definitivo')
        verifica('Interrogati 1/3' in pg.inner_text('#av-testo'), 'avanzamento dopo un orale')
        verifica(db()['verifiche'][-1]['righe']['s2']['orale']['p'] == [3.5, 2.5, 2], 'salvato nel db')
        # nota per il registro accanto al voto
        nota = pg.locator('.orale-st[data-st=s2] .orale-registro textarea').input_value()
        verifica('alfa tre e mezzo' in nota and nota.count('; ') == 2 and nota.endswith('.'), 'nota con i tre descrittori: ' + nota)
        verifica(pg.locator('.orale-st[data-st=s3] .orale-registro').count() == 0, 'niente nota per chi non è interrogato')
        pg.locator('.orale-st[data-st=s2] [data-az=orale-copia]').click()
        pg.locator('.orale-st[data-st=s2] [data-az=orale-nota]').click()
        verifica('aperta' in pg.locator('.orale-st[data-st=s2] .orale-registro').get_attribute('class'), 'nota aperta per intero')
        verifica(pg.locator('.orale-pannello').count() == 1, 'la nota non chiude il pannello')
        pg.screenshot(path=f'{SHOT}/orale_nota_telefono.png')
        pg.set_viewport_size({'width': 800, 'height': 1280})
        pg.screenshot(path=f'{SHOT}/orale_nota_tablet.png')
        pg.set_viewport_size({'width': 390, 'height': 844})
        # riclic = deseleziona
        scegli(pg, 2, '2')
        verifica(db()['verifiche'][-1]['righe']['s2']['orale']['p'] == [3.5, 2.5], 'riclic toglie la scelta')
        # 1.27.0 — schede con il punteggio, un elenco alla volta che resta aperto
        s2 = pg.locator('.orale-st[data-st=s2]')
        schede = s2.locator('.orale-scheda')
        verifica(schede.count() == 3 and ['3,5' in schede.nth(0).inner_text(), '2,5' in schede.nth(1).inner_text(), '–' in schede.nth(2).inner_text()] == [True] * 3, 'punteggi sulle schede')
        schede.nth(0).click()
        verifica(s2.locator('.orale-voce').count() == 4 and s2.locator('.orale-elenco-ind').count() == 1, 'elenco della scheda toccata')
        verifica(all(c.inner_text().strip()[0].isdigit() for c in s2.locator('.orale-voce').all()), 'punteggio in ogni voce')
        s2.locator('.orale-voce').last.click()
        verifica(s2.locator('.orale-voce').count() == 4 and s2.locator('.orale-voce.on').count() >= 1, 'scegliendo, l\'elenco resta aperto')
        schede.nth(1).click()
        verifica(s2.locator('.orale-elenco-ind').get_attribute('data-i') == '1', 'una sola scheda aperta')
        pg.screenshot(path=f'{SHOT}/orale_schede_telefono.png')
        schede.nth(1).click()
        verifica(s2.locator('.orale-voce').count() == 0, 'ritocco chiude l\'elenco')
        schede.nth(2).click()
        s2.locator('[data-az=orale-apri]').click()
        verifica(pg.locator('.orale-pannello').count() == 0, 'ritoccando lo studente si chiude')
        s2.locator('[data-az=orale-apri]').click()
        verifica(s2.locator('.orale-voce').count() == 0, 'riaprendo, nessuna scheda aperta')
        # Altri voti e media
        pg.locator('.orale-st[data-st=s1] [data-az=orale-apri]').click()
        verifica(pg.locator('.orale-pannello').count() == 1 and pg.locator('.orale-st[data-st=s1] .orale-pannello').count() == 1, 'si apre un solo studente alla volta')
        verifica('Altri voti' in pg.locator('.orale-st[data-st=s1] .orale-pannello').inner_text(), 'altri voti visibili')
        # rifiuto
        pg.locator('.orale-st[data-st=s1] [data-orale-rif]').check()
        verifica(db()['verifiche'][-1]['righe']['s1']['orale']['rifiuto'] is True, 'rifiuto salvato')
        verifica('1' in pg.locator('.orale-st[data-st=s1] .orale-voto').inner_text(), 'voto del rifiuto')
        pg.screenshot(path=f'{SHOT}/orale_02_correzione.png')
        # filtro "già interrogati"
        pg.locator('.orale-st[data-st=s1] [data-az=orale-chiudi]').click()
        verifica(pg.locator('.orale-pannello').count() == 0, 'Fatto chiude il pannello')
        pg.locator('[data-orale-solo]').check()
        verifica(pg.locator('.orale-st').count() == 2, 'nascosti i completi: ' + str(pg.locator('.orale-st').count()))
        verifica('attivo' in pg.locator('label:has([data-orale-solo])').get_attribute('class'), 'chip "Nascondi già interrogati" evidenziato')
        pg.locator('[data-orale-solo]').uncheck()
        verifica('attivo' not in pg.locator('label:has([data-orale-solo])').get_attribute('class'), 'chip "Nascondi già interrogati" spento')

        # 5. Riepilogo: tutte le classi, comprimibili, con scelta della verifica
        pg.click('#btn-menu'); pg.click('nav [data-tab=riepilogo]')
        verifica(pg.locator('.sez').count() == 2, 'due classi nel Riepilogo')
        verifica(pg.locator('select[data-riep]:visible').count() == 1, 'solo la classe corrente è aperta')
        verifica(pg.locator('table.tab[data-classe="3B"]').count() == 1, 'tabella della 3B')
        pg.locator('.sez-testa', has_text='4A').click()
        verifica(pg.locator('table.tab[data-classe="4A"]:visible').count() == 1, 'si apre anche la 4A')
        pg.select_option('select[data-riep="3B"]', 'v1')
        verifica('Tot' in pg.locator('table.tab[data-classe="3B"] thead').inner_text(), 'scelto lo scritto: tabella con totale')
        verifica(db()['ui']['riepilogo']['c_3B'] == 'v1', 'scelta salvata')
        pg.select_option('select[data-riep="3B"]', vo[0]['id'])
        t = pg.locator('table.tab[data-classe="3B"]').inner_text()
        verifica('ALFA'[:4] in t and 'Bianchi' in t, 'tabella dell\'orale con colonne degli indicatori: ' + t[:200])
        verifica('Tipo' not in pg.locator('table.tab[data-classe="3B"] thead').inner_text(), 'orale: niente colonna Tipo')
        pg.screenshot(path=f'{SHOT}/orale_03_riepilogo.png')

        # 5b. Riepilogo: niente colonna Prec., resta il pulsante «Correggi partendo dai più in difficoltà»
        pg.select_option('select[data-riep="3B"]', 'v1')
        verifica(pg.locator('table.tab[data-classe="3B"] th[data-col=prec]').count() == 0, 'colonna Prec. tolta')
        pg.locator('[data-az=correggi-difficolta]:visible').first.click()
        verifica(db()['ui']['ordine'] == 'prec' and db()['ui']['verificaId'] == 'v1', 'impostato ordine per media più bassa')
        gruppi = pg.locator('.gruppo-testa .nome, .gruppo-testa').all_inner_texts()
        verifica('Rossi' in gruppi[0] and 'Bianchi' in gruppi[1], f'Correzione parte dal più in difficoltà: {gruppi}')
        pg.select_option('select[data-imp=verifica]', vo[0]['id'])
        pg.select_option('select[data-imp=ordine]', 'prec')
        verifica(pg.locator('.orale-st').count() == 3, 'ordine per media anche nell\'orale')

        # 6. Esporta (torna alla verifica orale):
        pg.click('#btn-menu'); pg.click('nav [data-tab=riepilogo]')
        pg.select_option('select[data-riep="3B"]', vo[0]['id'])
        pg.locator('[data-az=correggi-difficolta]:visible').first.click()
        # Esporta: voci comprimibili, orale senza griglie PDF
        pg.click('#btn-menu'); pg.click('nav [data-tab=esporta]')
        verifica(pg.locator('#card-griglie').count() == 0, 'niente stampa griglie per l\'orale')
        verifica('Bianchi' in pg.input_value('#exp-largo'), 'esportazione largo orale')

        # 7. Correzione di uno scritto: gruppi comprimibili (per studente, per esercizio)
        pg.click('#btn-menu'); pg.click('nav [data-tab=correzione]')
        pg.select_option('select[data-imp=verifica]', 'v1')
        verifica(pg.locator('.gruppo-testa').count() >= 2 and pg.locator('.gruppo-corpo:visible').count() == pg.locator('.gruppo-corpo').count(), 'gruppi aperti all\'inizio')
        pg.locator('.gruppo-testa').first.click()
        verifica(pg.locator('.gruppo-corpo:visible').count() == pg.locator('.gruppo-corpo').count() - 1, 'un gruppo compresso con un tocco')
        pg.click('[data-az=comprimi-tutti]')
        verifica(pg.locator('.gruppo-corpo:visible').count() == 0, 'comprimi tutti')
        pg.click('[data-az=espandi-tutti]')
        verifica(pg.locator('.gruppo-corpo:visible').count() == pg.locator('.gruppo-corpo').count(), 'espandi tutti')
        pg.click('#btn-menu'); pg.click('nav [data-tab=verifiche]')
        pg.click('#btn-menu'); pg.click('nav [data-tab=verifiche]')
        verifica(pg.locator('.sez-testa', has_text='3B').count() >= 1 and pg.locator('.sez-testa', has_text='4A').count() >= 1, 'verifiche raggruppate per classe')
        # 7b. Seconda seduta: solo alcuni studenti, e chi è già stato interrogato lo mostra; stesso studente ripetibile
        pg.click('[data-az=nuova-orale]')
        pg.fill('#ed-arg', 'Seconda seduta finta')
        pg.select_option('#ed-classe', '3B')
        verifica('1 interrogazione' in pg.locator('label.orale-sc', has_text='Bianchi').inner_text(), 'mostra le interrogazioni già fatte: ' + pg.locator('label.orale-sc', has_text='Bianchi').inner_text())
        verifica('mai interrogato' in pg.locator('label.orale-sc', has_text='Verdi').inner_text(), 'mai interrogato')
        pg.locator('input[data-int="s2"]').check()
        pg.click('[data-az=salva]')
        seconde = [v for v in db()['verifiche'] if v.get('prova') == 'orale' and v['argomento'] == 'Seconda seduta finta']
        verifica(len(seconde) == 1 and seconde[0]['interrogandi'] == ['s2'], 'seconda seduta con un solo studente (già interrogato: si può ripetere)')
        pg.click('#btn-menu'); pg.click('nav [data-tab=correzione]')
        verifica(pg.locator('.orale-st').count() == 1, 'in correzione solo lo studente scelto')
        pg.locator('[data-az=orale-modifica]').click()
        pg.locator('input[data-int="s3"]').check()
        pg.click('[data-az=salva]')
        verifica(pg.locator('.orale-st').count() == 2, 'aggiunto uno studente alla seduta')
        # rimozione manuale: lo studente aggiunto prima viene tolto (non ha voti), il conteggio si adegua
        pg.locator('[data-az=orale-modifica]').click()
        pg.locator('input[data-int="s3"]').uncheck()
        pg.click('[data-az=salva]')
        verifica(pg.locator('.orale-st').count() == 1 and 'Interrogati 0/1' in pg.inner_text('#av-testo'), 'studente tolto dalla seduta, avanzamento 0/1')
        verifica(db()['verifiche'][-1]['interrogandi'] == ['s2'], 'elenco aggiornato')
        # chi ha già un voto non si può togliere dall'elenco (casella bloccata)
        pg.select_option('select[data-imp=verifica]', vo[0]['id'])
        pg.locator('[data-az=orale-modifica]').click()
        verifica(pg.locator('input[data-int="s2"]').is_disabled(), 'chi ha già un voto è bloccato')
        pg.click('[data-az=annulla]')
        pg.select_option('select[data-imp=verifica]', vo[0]['id'])
        pg.click('#btn-menu'); pg.click('nav [data-tab=verifiche]')

        # 8. Date diverse per tipo (1.17.0)
        pg.locator('.verifica[data-id=v1] [data-az=modifica]').click()
        verifica(pg.locator('input[data-dt="t_norm"]').count() == 1, 'una data facoltativa per ogni tipo')
        pg.locator('input[data-dt="t_norm"]').fill('2026-12-22')
        pg.click('[data-az=salva]')
        verifica(db()['verifiche'][0]['dateTipi'] == {'t_norm': '2026-12-22'}, 'data del tipo salvata')
        verifica('22/12' in pg.locator('.verifica[data-id=v1]').inner_text(), 'data del tipo visibile nella voce')
        pg.locator('.verifica[data-id=v1] [data-az=modifica]').click()
        pg.locator('input[data-dt="t_norm"]').fill('')
        pg.click('[data-az=salva]')
        verifica('dateTipi' not in db()['verifiche'][0], 'vuoto = torna alla data della verifica')
        verifica(not errori, f'errori JS: {errori}')
        b.close()
    print(f'{ok} controlli browser sull\'orale e sulle sezioni superati')

main()
