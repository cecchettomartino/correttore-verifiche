# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""
Riepilogo 1.26.0: media per periodo e colonne a cascata. Solo dati finti.
Uso:  python3 tests/test_browser_periodi.py [cartella_app] [cartella_screenshot]
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from test_browser_blocco import APP, SHOT, CHROME, dati, server
from playwright.sync_api import sync_playwright

ok = 0
def verifica(cond, msg):
    global ok
    if not cond: raise AssertionError(msg)
    ok += 1

def main():
    d = dati()
    d['verifiche'].append({'id': 'v3', 'classe': '1Z', 'data': '2027-01-15', 'argomento': 'Derivate', 'esercizi': {'t_norm': 2},
                           'righe': {'s1': {'tipo': 't_norm', 'assente': False, 'punti': [6, 6]}}})
    d['ui'].update(tab='riepilogo', verificaId='v3')
    s, errori = server(), []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 800, 'height': 900})
        pg.on('pageerror', lambda e: errori.append(str(e)))
        pg.add_init_script('if(!localStorage.getItem("correttore.db")) localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(d)))
        url = f'http://127.0.0.1:{s.server_address[1]}/index.html'
        pg.goto(url)
        pg.evaluate("document.querySelectorAll('.sez-testa[aria-expanded=false]').forEach(x=>x.click())")
        tab = pg.locator('table.tab').first
        testa = lambda: [' '.join(t.split()) for t in tab.locator('thead th').all_inner_texts()]
        allineate = lambda: all(r.evaluate('r => Array.from(r.cells).reduce((a, c) => a + c.colSpan, 0)') == len(testa()) for r in tab.locator('tr').all())
        alfa = tab.locator('tbody tr[data-st="s1"]')
        verifica(testa()[-3:-1] == ['▸ 1° Trim.', 'Media 2° Pent.'], 'primo periodo compatto: %s' % testa())
        verifica(alfa.locator('td.media b').inner_text() == '6+' or '6,4' in alfa.locator('td.media').inner_text(), 'media del solo 2° periodo')
        verifica(allineate(), 'celle allineate (chiuso)')
        chiusa = len(testa())
        pg.screenshot(path=os.path.join(SHOT, 'per-chiuso.png'))
        tab.locator('tbody td.per').first.click()
        verifica(len(testa()) == chiusa + 2, 'toccando il voto si aprono le verifiche del 1° periodo: %s' % testa())
        verifica(allineate(), 'celle allineate (periodo aperto)')
        tab.locator('[data-mostra="det:v1"]').click()
        verifica(len(testa()) == chiusa + 4 and allineate(), 'si aprono i punteggi della verifica: %s' % testa())
        verifica(alfa.locator('td.det').all_inner_texts() == ['9', '9'], 'punteggi giusti')
        pg.screenshot(path=os.path.join(SHOT, 'per-aperto.png'))
        alfa.locator('td.det').first.click()
        verifica(pg.locator('.velo').count() == 0, 'punteggi delle altre verifiche in sola lettura')
        pg.click('[data-mostra="anno:1Z"]')
        verifica('Anno' in testa() and allineate(), 'media annua a richiesta')
        tab.locator('th[data-col="anno"]').click()
        pg.click('[data-mostra="perh:1Z"]')
        verifica(not any('1° Trim' in t for t in testa()) and allineate(), 'primo periodo nascosto: %s' % testa())
        pg.reload()
        pg.evaluate("document.querySelectorAll('.sez-testa[aria-expanded=false]').forEach(x=>x.click())")
        verifica('Anno' in testa() and not any('1° Trim' in t for t in testa()), 'scelte ricordate dopo il ricaricamento')
        pg.click('[data-mostra="perh:1Z"]')
        tab.locator('th.per [data-mostra="per:1Z"]').click()
        verifica(testa()[-3].startswith('▸ 1°'), 'si richiude: %s' % testa())
        # verifica del 1° periodo mostrata: si compatta il 2°
        pg.select_option('select[data-riep="1Z"]', 'v2')
        verifica(testa()[-3:-1] == ['▸ 2° Pent.', 'Media 1° Trim.'], 'simmetrico: %s' % testa())
        pg.click('[data-az="al-correggi"]')
        verifica(pg.locator('.gruppo-testa .media', has_text='media 1° Trim.').count() > 0, 'etichetta del periodo in Correzione')
        orale_e_senza_data(b, s, errori)
        b.close()
    s.shutdown()
    verifica(not errori, 'errori in pagina: %s' % errori)
    print('periodi: %d test superati' % ok)

def orale_e_senza_data(b, s, errori):
    """Orale nel 1° periodo con i punteggi aperti, verifica senza data, assente nella verifica mostrata."""
    d = dati()
    d['grigliaOrale'] = {'indicatori': [{'nome': 'Conoscenze', 'voci': [{'punti': 5, 'testo': 'ottime'}, {'punti': 2, 'testo': 'scarse'}]},
                                        {'nome': 'Esposizione', 'voci': [{'punti': 5, 'testo': 'chiara'}, {'punti': 2, 'testo': 'confusa'}]}]}
    d['verifiche'] += [
        {'id': 'v3', 'classe': '1Z', 'data': '2027-01-15', 'argomento': 'Derivate', 'esercizi': {'t_norm': 2},
         'righe': {'s1': {'tipo': 't_norm', 'assente': False, 'punti': [6, 6]}, 's2': {'tipo': 't_norm', 'assente': True, 'punti': []}}},
        {'id': 'v4', 'classe': '1Z', 'data': '2026-12-01', 'argomento': '', 'prova': 'orale', 'esercizi': {},
         'righe': {'s1': {'tipo': 't_norm', 'assente': False, 'punti': [], 'orale': {'rifiuto': False, 'p': [5, 5]}},
                   's3': {'tipo': 't_norm', 'assente': False, 'punti': [], 'orale': {'rifiuto': False, 'p': [5, 2]}}}},
        {'id': 'v5', 'classe': '1Z', 'data': '', 'argomento': 'Senzadata', 'esercizi': {'t_norm': 2},
         'righe': {'s1': {'tipo': 't_norm', 'assente': False, 'punti': [10, 10]}}}]
    d['ui'].update(tab='riepilogo', verificaId='v3', sezioni={'riep:1Z': True, 'per:1Z': True, 'det:v4': True})
    pg = b.new_page(viewport={'width': 800, 'height': 900})
    pg.on('pageerror', lambda e: errori.append(str(e)))
    pg.add_init_script('localStorage.setItem("correttore.db", %s)' % json.dumps(json.dumps(d)))
    pg.goto(f'http://127.0.0.1:{s.server_address[1]}/index.html')
    tab = pg.locator('table.tab').first
    n = tab.locator('thead th').count()
    verifica(all(r.evaluate('r => Array.from(r.cells).reduce((a, c) => a + c.colSpan, 0)') == n for r in tab.locator('tr').all()),
             'celle allineate con orale aperto, senza data e assente')
    verifica(tab.locator('thead th[title*="Senzadata"]').count() == 1, 'la verifica senza data compare una volta sola')
    piede = tab.locator('tfoot tr')
    det = [i for i, c in enumerate(tab.locator('thead th').all()) if 'det' in (c.get_attribute('class') or '').split()]
    verifica(len(det) == 2, 'due indicatori aperti: %s' % det)
    media = piede.nth(0).locator('td').nth(det[0])
    verifica(media.inner_text() == '5,00' and 'cella-p' not in (media.get_attribute('class') or ''),
             'media dei punti d\'indicatore senza colore di voto: %s' % media.get_attribute('class'))
    verifica(piede.nth(2).locator('td').nth(det[1]).inner_text() == '·', 'niente «sufficienti» sui punti d\'indicatore')
    # media del 2° periodo di Alfa: Derivate e la verifica senza data; nel 1° (chiuso o aperto) anche quella senza data
    m = pg.evaluate("""() => { const v = db.verifiche.find(x => x.id === 'v3'), st = db.studenti[0], a = altreVerifiche(db, v);
      return [mediaComplessiva(db, v, st, stessoPeriodo('2° Pentamestre', a)).quanti, mediaDiClasse(db, '1Z', st, stessoPeriodo('1° Trimestre', a)).quanti]; }""")
    verifica(m == [2, 4], 'conteggi delle medie per periodo: %s' % m)
    pg.close()

if __name__ == '__main__': main()
