# Correttore Verifiche

Versione corrente: **1.5.0**

App per inserire da tablet i punteggi delle verifiche di matematica, esercizio per esercizio, con pulsanti 1–10.
È un'app web installabile (PWA): funziona anche offline e **i dati restano solo nel browser del tablet**.

---

## 1. Struttura dei dati

Tutto è salvato nella memoria locale di Chrome del tablet (localStorage), mai su un server.

| Dato | Chi lo inserisce | Note |
|---|---|---|
| Studenti (cognome, nome, classe, DSA) | tu, incollando da Google Fogli | il DSA è fisso per lo studente |
| Tipi di verifica | tu (Impostazioni) | predefiniti: Normale, DSA, Recupero, Recupero DSA |
| Verifiche (classe, data, argomento, n. esercizi per tipo) | tu (Verifiche → Nuova) | |
| Tipo e assenza di ogni studente nella verifica | automatico (Normale o DSA) + modificabile in 👥 Studenti | vale solo per quella verifica |
| Punteggi 1–10 | tu, in Correzione | |
| Totale, voto, voto a quarti | **automatico** | voto = 0,9 × totale ÷ n. esercizi + 1; finché mancano esercizi è **provvisorio** (i mancanti contano 1) |

Formato dell'elenco da incollare (colonne separate da tabulazione, come quando copi celle da Google Fogli):

```
Cognome   Nome    Classe   DSA
Rossi     Mario   3B
Bianchi   Anna    3B       sì
```
La riga di intestazione è facoltativa. Per il DSA valgono "sì", "x", "1" (vuoto = no).

## 2. Pubblicazione e installazione

### 2a. Pubblicare su GitHub Pages (una volta sola, da PC o da telefono)
1. Su GitHub: **New repository** → nome `correttore-verifiche` → **Public** → *Create repository*.
2. Nella pagina del repository: **Add file → Upload files** e carica questi 6 file (non serve la cartella `tests`):
   `index.html`, `sw.js`, `manifest.webmanifest`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` → **Commit changes**.
3. **Settings → Pages** → *Source*: "Deploy from a branch" → *Branch*: `main`, cartella `/ (root)` → **Save**.
4. Dopo 1–2 minuti l'app è su `https://<tuo-utente>.github.io/correttore-verifiche/` (l'indirizzo compare in cima alla pagina *Pages*).

> Nel repository pubblico c'è solo il codice: nessun dato degli studenti viene mai caricato lì.
> I tuoi repository privati restano invisibili a chi visita il profilo.

### 2b. Installare sul tablet Android
1. Apri l'indirizzo con **Chrome**.
2. Menu **⋮ → Installa app** (oppure "Aggiungi a schermata Home" → Installa).
3. Apri l'app dall'icona: parte a schermo intero e funziona anche offline.

### 2c. Prova di sicurezza consigliata (2 minuti)
1. Inserisci uno studente di prova e qualche punteggio.
2. Attiva la **modalità aereo**, chiudi l'app, riaprila: i dati ci sono → sono salvati nel tablet.
3. Facoltativo: in Chrome, lucchetto accanto all'indirizzo → *Impostazioni sito* → vedi lo spazio usato e puoi cancellarlo.

### 2d. Aggiornare l'app
Carichi su GitHub i file nuovi (stessi nomi, sovrascrivendo). Sul tablet la nuova versione compare **alla seconda apertura** (la prima scarica l'aggiornamento in sottofondo). La versione è visibile accanto al titolo. I dati non vengono toccati.

## 3. Come funziona

1. **Impostazioni** → incolla l'elenco studenti → *Importa*. Controlla i tipi di verifica.
2. **Verifiche** → *＋ Nuova verifica*: classe, data, argomento, numero di esercizi per ogni tipo (0 = tipo non usato).
3. **Correggi** → in **👥 Studenti** segna gli assenti e cambia tipo a chi fa il recupero (o il recupero DSA).
4. **Correzione**: tocca il punteggio. Ritoccare lo stesso numero lo cancella; **↶ Annulla** torna indietro di un passo e **↷ Ripeti** rifà quanto annullato (un nuovo punteggio svuota i passi da ripetere); con **Avanza** attivo la selezione passa da sola alla riga successiva.
   - *Gruppi*: studente, esercizio, tipo, punteggio o nessuno. *Ordina*: cognome, esercizio, punteggio, tipo; **A→Z / Z→A** inverte.
   - In alto puoi **cambiare verifica** dal menu, senza tornare alla scheda Verifiche.
   - **Mostra**: togli la spunta a un tipo (es. Normale e Recupero) per correggere solo gli altri (es. i DSA).
   - **Esercizi**: togli la spunta a un numero per nascondere quell'esercizio per tutti gli studenti (utile con i gruppi per studente, quando un esercizio è finito per tutta la classe).
   - **Nascondi righe già corrette**: sotto ogni studente restano solo gli esercizi senza punteggio. La riga che correggi resta al suo posto finché non tocchi **↻ Riordina** (evidenziato), così non sparisce sotto il dito.
   - Il contatore accanto a ogni studente conta sempre tutti i suoi esercizi, anche quelli nascosti.
   - **🙈 Nascondi completati** nasconde gli studenti già corretti del tutto (con i gruppi per esercizio, gli esercizi completati). Il pulsante 🙈 su un'intestazione nasconde quello studente, esercizio o tipo. I nascosti compaiono in una riga di etichette: toccane una per farla ricomparire, oppure *Mostra tutti*. I filtri sono salvati per ogni verifica e non cambiano riepilogo né esportazione.
   - L'ordine resta fermo mentre correggi (le righe non "saltano"). Quando raggruppi o ordini per punteggio, **↻ Riordina** si evidenzia: toccalo per aggiornare.
   - Il **voto si aggiorna a ogni tocco**: nell'intestazione dello studente (gruppi per studente) o sotto il nome in ogni riga (altri gruppi). Finché mancano esercizi è scritto "provv." in grigio e conta i mancanti come 1.
5. **Riepilogo**: tabella per studente con esercizi colorati, totale, voto (2 decimali) e voto a quarti; gli esercizi non ancora corretti compaiono come **1 in grigio chiaro** e contano anche nel **totale**; totale e voto restano in grigio corsivo finché sono provvisori. Le celle di voto e voto a quarti sono colorate per fascia: ogni voto prende il colore del suo intero, fino al "meno" del successivo (5 … 6- giallo, 6 … 7- verde chiarissimo, e così via; sotto il 5 rossi). La media considera solo i voti completi. Tocca un'intestazione per ordinare.
6. **Esporta** (il voto viene esportato solo quando lo studente è corretto del tutto): formato largo (una riga per studente) o lungo (una riga per esercizio) → *Copia* → incolla nella cella A1 di un foglio Google.

Colori: rosso da 1 a 4 (più chiaro salendo), giallo il 5, verde da 6 a 10 (più intenso salendo).

## 4. Manutenzione, backup e dati personali

- **Backup**: Impostazioni → *Scarica backup* salva un file `correttore_backup_AAAA-MM-GG.json` in Download. L'app ti ricorda di farlo se sono passati 14 giorni.
- **Ripristino**: Impostazioni → *Ripristina da file* (sostituisce tutti i dati attuali).
- I dati si perdono se svuoti i dati di Chrome o disinstalli l'app: in quel caso si recuperano **solo** dal backup.
- **Nuovo anno**: fai un backup, poi *Elimina classe* per le classi vecchie (o *Cancella tutti i dati*) e importa i nuovi elenchi.
- Dati personali: solo sul tablet e nei file di backup che scarichi tu. Conserva i backup in un posto sicuro (es. il tuo Drive istituzionale) e cancellali quando non servono più.

## 5. Roadmap (idee, non pianificate)
- Statistiche per esercizio (media, distribuzione) nel Riepilogo.
- Copia della struttura di una verifica su un'altra classe.

## 6. Changelog
- **1.5.0** — 03/12/2026 — Riepilogo: voti (anche provvisori e media) colorati con le stesse gradazioni dei punteggi, per fasce dal voto intero al "meno" del successivo.
- **1.4.1** — 03/12/2026 — Il totale (Riepilogo e intestazioni in Correzione) conta già 1 punto per ogni esercizio non corretto, coerente con il voto provvisorio. L'esportazione resta sui punti reali.
- **1.4.0** — 02/12/2026 — In Correzione: spunte per mostrare/nascondere ogni esercizio e interruttore "Nascondi righe già corrette". Basta riaprire l'app due volte; i dati restano.
- **1.3.0** — 02/12/2026 — In Correzione: cambio verifica dal menu in alto, filtro per tipo di verifica, possibilità di nascondere studenti/esercizi/tipi (anche tutti i completati) con ripristino. Basta riaprire l'app due volte; i dati restano.
- **1.2.0** — 02/12/2026 — Pulsante ↷ Ripeti accanto ad Annulla. Basta riaprire l'app due volte per ricevere l'aggiornamento; i dati restano.
- **1.1.0** — 02/12/2026 — Voto provvisorio in tempo reale (esercizi mancanti = 1): in Correzione si aggiorna a ogni tocco, nel Riepilogo i mancanti compaiono come 1 grigio. Basta riaprire l'app due volte per ricevere l'aggiornamento; i dati restano.
- **1.0.0** — 01/12/2026 — Prima versione: anagrafica da Google Fogli, tipi liberi, verifiche multiple, correzione a pulsanti con raggruppamenti e ordinamenti, riepilogo, esportazione TSV larga/lunga, backup/ripristino, installazione offline.
