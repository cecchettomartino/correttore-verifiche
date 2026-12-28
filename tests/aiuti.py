# © 2026 Martino Cecchetto. Tutti i diritti riservati.
# Ideato e sviluppato dall'autore, realizzato con l'ausilio di strumenti di IA.
"""Aiuti comuni ai test del browser (1.15.0): le sezioni di Esporta, Impostazioni e Riepilogo partono chiuse."""

def apri_tutto(pg):
    """Apre tutte le sezioni comprimibili (anche annidate). Lo stato aperto resta salvato nel db."""
    for _ in range(6):
        n = pg.evaluate("""() => { const b = [...document.querySelectorAll('.sez-testa[aria-expanded=false]')];
            b.forEach(x => x.click()); return b.length; }""")
        if not n:
            break

def con_apertura_automatica(pg):
    """Dopo ogni click/fill apre le sezioni chiuse, così i test non devono saperlo."""
    orig_click, orig_fill = pg.click, pg.fill
    def click(sel, *a, **k):
        if 'sez-testa' in str(sel) or 'data-sez' in str(sel):
            return orig_click(sel, *a, **k)
        apri_tutto(pg)
        if str(sel).startswith('nav '):   # dalla 1.20.0 le schede stanno nel menu ☰
            orig_click('#btn-menu')
        r = orig_click(sel, *a, **k)
        apri_tutto(pg)
        return r
    def fill(sel, *a, **k):
        apri_tutto(pg)
        return orig_fill(sel, *a, **k)
    pg.click, pg.fill = click, fill
    return pg
