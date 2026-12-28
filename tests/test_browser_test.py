# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
1.35.0: test a risposte chiuse (creazione, inserimento risposte, colonna «Test» nel Riepilogo). Solo dati finti.
Uso:  python3 tests/test_browser_test.py [cartella_app] [cartella_screenshot]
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
    d['studenti'] = [{'id': i, 'cognome': c, 'nome': 'X', 'classe': '1Z'} for i, c in (('s1', 'Alfa'), ('s2', 'Beta'), ('s3', 'Gamma'))]
    d['verifiche'] = [{'id': 'v1', 'classe': '1Z', 'data': '2026-10-01', 'argomento': 'Uno', 'esercizi': {'t_norm': 1},
                       'righe': {'s1': {'tipo': 't_norm', 'assente': False, 'punti': [6]}}}]
    d['ui'] = {'tab': 'verifiche'}
    s, errori = server(), []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 412, 'height': 900})
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.on('dialog', lambda x: x.accept())
        pg.add_init_script('if(!localStorage.getItem("correttore.db")) localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(d)))
        pg.goto(f'http://127.0.0.1:{s.server_address[1]}/index.html')
        leggi = lambda: json.loads(pg.evaluate("localStorage.getItem('correttore.db')"))
        foto = lambda n: pg.screenshot(path=os.path.join(SHOT, n))

        # creazione
        pg.click('[data-az="nuova"]')
        pg.select_option('#ed-prova', 'test')
        verifica(pg.locator('#ed-test').is_visible() and not pg.locator('#ed-scritta').is_visible(), 'editor del test')
        pg.fill('#ed-data', '2026-11-20')
        pg.fill('#ed-arg', 'Teoria')
        pg.click('.modale [data-az="salva"]') if pg.locator('.modale').count() else pg.click('[data-az="salva"]')
        verifica(len(leggi()['verifiche']) == 1, 'senza domande non si salva')
        pg.select_option('select[data-q="vale"]', 'orale')
        piu = pg.locator('[data-az="q-piu"][data-t="t_norm"]')
        piu.click(); piu.click()
        pg.select_option('select[data-q="forma"][data-k="1"]', '4')
        pg.click('[data-az="q-ok"][data-k="0"][data-v="V"]')
        pg.click('[data-az="salva"]')
        verifica(len(leggi()['verifiche']) == 1, 'manca una risposta giusta: non si salva')
        pg.click('[data-az="q-ok"][data-k="1"][data-v="C"]')
        foto('test_editor.png')
        pg.click('[data-az="salva"]')
        v = leggi()['verifiche'][-1]
        verifica(v['prova'] == 'test' and v['test']['valeCome'] == 'orale' and v['esercizi'] == {'t_norm': 2}, 'salvata: %s' % v)

        # risposte
        pg.click('.verifica[data-id="%s"] [data-az="apri"]' % v['id'])
        pg.click('.orale-st[data-st="s1"] [data-az="test-apri"]')
        aperto = pg.locator('.orale-st.aperto')
        aperto.locator('[data-k="0"][data-v="V"]').click()
        aperto.locator('[data-k="1"][data-v="A"]').click()
        verifica('5,00' in aperto.locator('.orale-voto').inner_text(), 'voto con una giusta su due')
        foto('test_risposte.png')
        aperto.locator('[data-k="1"][data-v="C"]').click()
        verifica('10,00' in aperto.locator('.orale-voto').inner_text(), 'voto pieno')
        pg.click('[data-az="test-successivo"]')
        verifica(pg.locator('.orale-st.aperto').get_attribute('data-st') == 's2', 'successivo')
        pg.locator('.orale-st.aperto [data-k="0"][data-v="F"]').click()
        pg.locator('.orale-st.aperto [data-k="0"][data-v="F"]').click()
        verifica('s2' not in leggi()['verifiche'][-1]['righe'] or not leggi()['verifiche'][-1]['righe']['s2'].get('risposte'), 'la stessa risposta si toglie')
        pg.reload()
        verifica(leggi()['verifiche'][-1]['righe']['s1']['risposte'] == ['V', 'C'], 'risposte salvate')

        # riepilogo: colonna Test con lo scritto in primo piano
        def riep(scelta):
            pg.evaluate("db.ui.riepilogo={c_1Z:'%s'}; vaiA('riepilogo'); document.querySelectorAll('.sez-testa[aria-expanded=false]').forEach(x=>x.click())" % scelta)
            return pg.locator('table.tab').first
        for scelta in ('v1', 'tutte'):
            tab = riep(scelta)
            testa = [' '.join(t.split()) for t in tab.locator('thead th').all_inner_texts()]
            verifica(sum(t.startswith('Test') for t in testa) == 1 and not any('Orale' in t for t in testa), 'colonna Test: %s' % testa)
            cella = ' '.join(tab.locator('tbody tr[data-st="s1"] td.orale-col').inner_text().split())
            verifica(cella.endswith('20/11 · O'), 'data e O: %s' % cella)
        tab.locator('[data-mostra="tsc:1Z"]').click()
        tab = pg.locator('table.tab').first
        verifica('2/2 · O' in tab.locator('tbody tr[data-st="s1"]').inner_text(), 'colonna del giorno')
        foto('test_riepilogo.png')
        # test in primo piano
        tab = riep(v['id'])
        verifica('✓' in tab.locator('tbody tr[data-st="s1"]').inner_text() and tab.locator('td[data-p]').count() == 0, 'test in primo piano, sola lettura')
        verifica('1/1' in tab.locator('tfoot').inner_text(), 'quanti hanno risposto giusto')

        # modifica della chiave, esporta, blocco
        pg.evaluate("apriVerifica('%s')" % v['id'])
        pg.click('[data-az="test-modifica"]')
        pg.click('[data-az="q-ok"][data-k="1"][data-v="D"]')
        pg.click('[data-az="salva"]')
        verifica('5,00' in pg.locator('.orale-st[data-st="s1"] .orale-voto').inner_text(), 'voto ricalcolato')
        pg.evaluate("vaiA('esporta'); document.querySelectorAll('.sez-testa[aria-expanded=false]').forEach(x=>x.click())")
        verifica('Vale come' in pg.input_value('#exp-largo'), 'esporta')
        pg.evaluate("vaiA('correzione')")
        pg.click('[data-az="blocco"]')
        pg.click('.orale-st[data-st="s3"] [data-az="test-apri"]')
        pg.locator('.orale-st.aperto [data-k="0"][data-v="V"]').click()
        verifica(not leggi()['verifiche'][-1]['righe'].get('s3', {}).get('risposte'), 'bloccata: niente modifiche')
        pg.evaluate("vaiA('impostazioni'); vaiA('verifiche')")

        # revisione 1.35.0: ordinando per la colonna Test chi non ha il voto resta in fondo, nei due versi
        for scelta in ('v1', 'tutte'):
            riep(scelta)
            for verso in ('crescente', 'decrescente'):
                pg.locator('table.tab').first.locator('th[data-col="ts0"]').click(position={'x': 4, 'y': 4})
                primo = pg.locator('table.tab').first.locator('tbody tr').first.get_attribute('data-st')
                verifica(primo == 's1', 'ordine %s in %s: primo %s' % (verso, scelta, primo))
        # nel test non c'è un ordine «dai più in difficoltà»
        riep(v['id'])
        verifica(pg.locator('[data-az="correggi-difficolta"]').count() == 0, 'niente «più in difficoltà» per il test')
        riep('v1')
        verifica(pg.locator('[data-az="correggi-difficolta"]').count() == 1, 'per lo scritto resta')

        # provato «Test» e poi tornati a «Scritta»: i campi delle domande non si mescolano con il numero di esercizi
        pg.evaluate("vaiA('verifiche')")
        pg.click('[data-az="nuova"]')
        pg.select_option('#ed-prova', 'test')
        piu = pg.locator('[data-az="q-piu"][data-t="t_norm"]')
        piu.click()
        pg.select_option('#ed-prova', 'scritta')
        verifica(pg.evaluate("document.querySelectorAll('#ed-test input[data-t]').length") == 0, 'nessun campo in comune')
        for _ in range(3): pg.click('[data-step="1"][data-t="t_norm"]')
        verifica(pg.input_value('#ed-scritta input[data-t="t_norm"]') == '3', 'il ＋ degli esercizi funziona')
        # punti letti mentre si scrivono (iPad: toccando un pulsante il campo può non perdere il fuoco)
        pg.select_option('#ed-prova', 'test')
        pg.evaluate("""() => { const i = document.querySelector('input[data-q="punti"]'); i.value = '2,5'; i.dispatchEvent(new Event('input', { bubbles: true }));
            document.querySelector('[data-az="q-ok"][data-v="F"]').click(); }""")
        verifica(pg.input_value('input[data-q="punti"]') == '2,5', 'punti conservati')
        pg.click('[data-az="annulla"]')

        # backup ostile: niente HTML dai campi del test; a 320 px la pagina non esce di lato
        ostile = json.dumps(leggi())
        o = json.loads(ostile)
        x = '"><img src=x onerror="window.colpito=1">'
        o['tipi'][0]['nome'] = x
        t = o['verifiche'][-1]
        t['bloccata'] = False
        t['argomento'] = x
        t['test'] = {'valeCome': x, 'chiave': {'t_norm': [{'t': x, 'n': x, 'ok': x, 'p': x}, {'t': 'sm', 'n': 5, 'ok': 'E', 'p': 100}] + [{'t': 'sm', 'n': 5, 'ok': 'A', 'p': 1}] * 60, '__proto__': [], x: []}}
        t['esercizi'] = {'t_norm': 99}
        t['righe'] = {'s1': {'tipo': 'constructor', 'punti': [], 'risposte': [x, 'E', {'a': 1}, 'Z', 'B'] + ['-'] * 60}, 's2': {'tipo': 't_norm', 'assente': True, 'punti': [], 'risposte': ['V']}}
        pg.evaluate("t => { db = migraDb(JSON.parse(t)); salva(); }", json.dumps(o))
        for w in (320, 360, 412):
            pg.set_viewport_size({'width': w, 'height': 800})
            for passo in ("vaiA('verifiche')", "apriVerifica('%s'); document.querySelector('.orale-st [data-az=\"test-apri\"]').click()" % t['id'],
                          "apriEditorVerifica(verificaCorrente())", "vaiA('esporta')", "vaiA('impostazioni')"):
                pg.evaluate("() => { document.querySelectorAll('.velo').forEach(x => x.remove()); %s; }" % passo)
                largo = pg.evaluate("Math.max(document.documentElement.scrollWidth - innerWidth, ...[...document.querySelectorAll('.modale, .orale-pannello')].map(m => m.scrollWidth - m.clientWidth))")
                verifica(largo <= 0, '%d px, esce di %d px: %s' % (w, largo, passo))
                if w == 320 and 'apri' in passo: foto('test_320_%s.png' % ('editor' if 'Editor' in passo else 'risposte'))
            pg.evaluate("document.querySelectorAll('.velo').forEach(x => x.remove())")
            for scelta in ('v1', 'tutte', t['id']):
                riep(scelta)
                verifica(pg.evaluate("document.documentElement.scrollWidth - innerWidth") <= 0, '%d px, riepilogo %s' % (w, scelta))
        verifica(not pg.evaluate("window.colpito || 0") and pg.locator('img[src="x"]').count() == 0, 'nessun HTML dal backup')
        s1 = leggi()['verifiche'][-1]['righe']['s1']
        verifica(s1['risposte'][:5] == [None, 'E', None, None, 'B'] and len(s1['risposte']) == 30, 'risposte ripulite')

        verifica(not errori, errori)
        b.close()
    s.shutdown()
    print('test a risposte chiuse: %d test superati' % ok)

main()
