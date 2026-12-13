# Correttore Verifiche

Versione corrente: **1.20.0**

App per inserire da tablet i punteggi delle verifiche di matematica, esercizio per esercizio, con pulsanti 1–10.
È un'app web installabile (PWA): funziona anche offline e **i dati restano solo nel browser del tablet**.

---

## 1. Struttura dei dati

Tutto è salvato nella memoria locale di Chrome del tablet (localStorage), mai su un server.

| Dato | Chi lo inserisce | Note |
|---|---|---|
| Studenti (cognome, nome, classe, DSA) | tu, incollando l'elenco | il DSA è fisso per lo studente |
| Tipi di verifica | tu (Impostazioni) | predefiniti: Normale, DSA, Recupero, Recupero DSA |
| Verifiche (classe, data, argomento, n. esercizi per tipo) | tu (Verifiche → Nuova) | |
| Tipo e assenza di ogni studente nella verifica | automatico (Normale o DSA) + modificabile in 👥 Studenti | vale solo per quella verifica |
| Griglia di valutazione (descrittori) | tu, incollandola in Impostazioni | non è nel codice: resta sul dispositivo e nei backup |
| Punteggi 1–10 | tu, in Correzione | |
| Chip sugli errori (facoltativi, 1.13.0) | tu, creandoli al volo in Correzione o in Impostazioni | etichette **senza punti**, per ricordare chi ha fatto quale errore; si vedono solo con i chip accesi, ma i dati restano salvati anche a chip spenti |
| Tipologia di ogni esercizio (facoltativa, 1.14.0) | tu, in *Modifica verifica* o nella finestra del chip | testo libero (es. «derivate», «problema»), una per esercizio di ogni verifica; serve solo a scegliere quali chip mostrare |
| Griglia dell'orale (indicatori e descrittori con punti, rifiuto) | tu, incollandola in Impostazioni → *Griglia di valutazione (orale)* (1.15.0) | formato: `RIFIUTO \| 1 \| testo`, `# NOME \| cosa valuta`, `4 \| descrittore`; resta sul dispositivo e nei backup, mai nel codice |
| Valutazione orale di ogni studente (1.15.0) | tu, in Correzione di una verifica *Orale* | un descrittore per indicatore; voto = somma dei punti (max 10); un voto per interrogazione |
| Totale, voto, voto a quarti | **automatico** | voto = 0,9 × totale ÷ n. esercizi + 1; finché mancano esercizi è **provvisorio** (i mancanti contano 1) |

Formato dell'elenco da incollare (colonne separate da tabulazione):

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

**Menu ☰ (1.20.0)**: in alto a destra; da lì si passa tra Verifiche, Correzione, Riepilogo, Esporta e Impostazioni.
**Consultare la griglia in Correzione**: tieni premuto un punteggio per leggerne la fascia (rilasciando non viene assegnato nulla); dopo un tocco normale la striscia mostra la riga del punteggio dato, e toccandola si apre la griglia intera.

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
   - **Media complessiva (1.7.0)**: sotto al voto provvisorio compare "media 6,40 (6½)", cioè la media di tutte le verifiche della classe con quella in corso contata col voto provvisorio. Sta nell'intestazione dello studente (gruppi per studente) o sotto il nome in ogni riga (altri gruppi), si aggiorna a ogni tocco ed è in grigio finché la verifica in corso, o un'altra già iniziata, non è completa. Non compare se lo studente è assente o non ha voti nelle altre verifiche.
   - Il **voto si aggiorna a ogni tocco**: nell'intestazione dello studente (gruppi per studente) o sotto il nome in ogni riga (altri gruppi). Finché mancano esercizi è scritto "provv." in grigio e conta i mancanti come 1.
   - **Chip sugli errori (1.13.0, facoltativo)**: *Impostazioni → Chip sugli errori → Attiva i chip* (di base sono spenti e l'app funziona esattamente come prima). Con i chip accesi, sotto i pulsanti di ogni esercizio compare una riga di etichette (es. «errore di segno»): tocca un chip per metterlo o toglierlo; **⋯ Altri e confronto** apre la finestra con tutti i chip, dove puoi **crearne uno nuovo al volo** (viene assegnato subito) e vedere, per ogni chip assegnato, **gli altri studenti che lo hanno nello stesso esercizio, con il loro punteggio** e la media, per dare punteggi coerenti. I chip **non hanno punti**: il punteggio resta quello che tocchi tu. In alto compare il filtro **Chip:** (con *Ordina: Punteggio* vedi affiancati tutti quelli con lo stesso errore e puoi ritoccare i punteggi lì; assegnando un chip a filtro attivo la riga resta finché non tocchi **↻ Riordina**). I 5 chip più usati sono sempre a portata di tocco; l'ordine si fissa a ogni ridisegno della schermata, quindi i pulsanti non si spostano mentre tocchi. In Impostazioni puoi rinominare o eliminare i chip (l'eliminazione li toglie da tutte le verifiche). **Tipologie (1.14.0)**: a ogni esercizio di una verifica puoi dare una tipologia (*Modifica verifica → Tipologia degli esercizi*, oppure dalla finestra del chip), e a ogni chip puoi dire per quali tipologie vale (*Impostazioni → Chip sugli errori*, campo sotto il nome, tipologie separate da virgola; vuoto = vale per tutte). Sotto ogni esercizio compaiono allora i chip della sua tipologia (prima) e quelli validi per tutte; un esercizio senza tipologia mostra solo i chip validi per tutte. I chip di altre tipologie restano raggiungibili in **⋯ Altri e confronto** (blocco *Chip di altre tipologie*) e un chip già assegnato resta sempre visibile. Il collegamento è per nome, senza distinguere maiuscole: la tipologia «derivate» di una verifica futura ritrova gli stessi chip. Creando un chip dalla finestra, di base vale solo per la tipologia dell'esercizio (interruttore per farlo valere per tutte). Nella relazione sugli errori compare la tipologia di ogni esercizio. I chip esistenti restano validi per tutte le tipologie. I chip non entrano in Annulla/Ripeti: per correggere un chip toccalo di nuovo. **Spegnendo i chip** la Correzione torna come prima e i chip già assegnati restano nei dati e nel backup; riaccendendoli li ritrovi.
5. **Riepilogo**: tabella per studente con esercizi colorati, totale, voto (2 decimali) e voto a quarti; gli esercizi non ancora corretti compaiono come **1 in grigio chiaro** e contano anche nel **totale**; totale e voto restano in grigio corsivo finché sono provvisori. Le celle di voto e voto a quarti sono colorate per fascia: ogni voto prende il colore del suo intero, fino al "meno" del successivo (5 … 6- giallo, 6 … 7- verde chiarissimo, e così via; sotto il 5 rossi). Tocca un'intestazione per ordinare.
   - **Altre verifiche (1.6.0)**: a destra del voto compare una colonna per ogni altra verifica della stessa classe (in ordine di data, con data e argomento), con voto e voto a quarti; "ass." se lo studente era assente. L'ultima colonna, **Media**, è la media semplice di tutti i voti dello studente: la verifica che stai correggendo conta col voto provvisorio (mancanti = 1), quindi la media si aggiorna a ogni punteggio ed è **in grigio finché quella verifica non è completa**. I recuperi contano come voti a sé. Le colonne **Studente** e **Media** restano ferme mentre scorri in orizzontale. Nel piede la media di classe per ogni colonna (per la verifica in corso solo gli studenti completi).
6. **Esporta** (con i chip accesi c'è anche la scheda **Relazione sugli errori**: per ogni esercizio, quanti studenti hanno ciascun chip e il punteggio medio di chi lo ha, copiabile come tabella) (il voto viene esportato solo quando lo studente è corretto del tutto): formato largo (una riga per studente), lungo (una riga per esercizio) o **Tutte le verifiche della classe** (una riga per studente: il voto di ogni verifica completa e la media) → *Copia* → incolla dove ti serve.
7. **Griglie da consegnare in PDF (1.8.0)**: prima, una volta sola, *Impostazioni → Griglia di valutazione*: incolla le colonne Punti e Descrittore (cella dei punti vuota = stessa fascia) → *Importa griglia*. Poi scheda *Esporta* → *Griglie da consegnare*. Per ogni studente corretto del tutto: titolo, cognome e nome, classe, data, descrittori di livello, punteggio di ogni esercizio, totale e voto. Assenti e incompleti sono esclusi ed elencati; il tipo di verifica (es. DSA) **non** viene stampato. Personalizzabili: titolo (di base l'argomento), intestazione, voto a quarti / decimale / entrambi, riga firma, foglio (A4 con 2 griglie affiancate, oppure una per pagina A5), tutti o un solo studente. **⬇ Scarica PDF** lo salva in Download; **📤 Condividi** (se Chrome lo permette) lo passa direttamente all'app di condivisione scelta. In stampa: A4 **orizzontale**, 1 pagina per foglio, solo fronte, poi taglia sulla linea tratteggiata. **Ordina per il taglio** (1.9.0, attivo di base, solo A4): con 25 griglie i fogli sono 1–14, 2–15, …, 13 da sola; dopo il taglio metti il blocco di sinistra sopra quello di destra e hai l'ordine alfabetico (tieni i fogli nell'ordine di stampa). Il conto è sulle griglie effettivamente stampate. **Griglia (1.11.0)**: campi con la riga sotto; la tabella dei punteggi si adatta agli esercizi di ogni studente (fino a 10: una riga con **Totale** (es. 26 / 40) e **Voto** accanto, solo il voto in grande; oltre, 10 per riga e riepilogo sotto); sotto una sola riga con il calcolo (Voto = 1 + 9 · 26 / 40 = 6,85, arrotondato a quarti: 7-); opzione **Righe per le osservazioni** (spenta di base). Con i chip accesi compare anche **Stampa i chip come note** (spenta di base): nell'area «Osservazioni» della griglia di ogni studente compaiono i suoi chip per esercizio (es. «Es. 2: errore di segno · Es. 4: incompleto», al massimo 3 righe, con i puntini se non ci stanno); si può usare insieme alle righe vuote per aggiungere note a mano. Con «entrambi» nella cella resta il voto a quarti e il decimale compare nella riga del calcolo. **Cartellina A3 (1.12.0)**: *Impostazioni → Cartellina A3*: carichi l'immagine dell'intestazione (viene ridotta a JPEG e tenuta solo sul tablet, anche nel backup), scrivi Dirigente, Insegnante, anno scolastico e il titolo predefinito della prova (in Esporta lo puoi cambiare per la singola verifica). Poi *Esporta → Cartellina A3*: il periodo è proposto dalla data della verifica (cambiabile, o vuoto) e, se vuoi, scegli la data di consegna (lasciala vuota per scriverla a penna), quindi scarica o condividi il PDF. Stampa su A3 orizzontale. Le opzioni restano salvate sul tablet.
8. **Importa una verifica già corretta (1.6.0)**: scheda *Verifiche* (o *Esporta*) → **⬇ Importa**. Scegli data e argomento, incolla le colonne **Cognome ⇥ Nome ⇥ Classe ⇥ es1 ⇥ … ⇥ esN** (N = ultimo esercizio; cella vuota o "-" = esercizio non corretto; ammessi interi da 1 a 10; riga di intestazione facoltativa; una classe alla volta; gli studenti devono già essere in anagrafica) e tocca **Controlla**: il rapporto elenca gli studenti non trovati (non importati), quelli senza punteggi (segnati assenti), i valori non validi e la media dei voti completi, da confrontare con quella che già conosci. Poi **Importa**. La verifica nasce di tipo **Normale** per tutti, con N esercizi; il voto è ricalcolato con la formula dell'app. Per chi ha fatto un altro tipo (DSA, recupero) cambia il tipo in *Correzione → 👥 Studenti* e imposta in *Modifica* il numero di esercizi di quel tipo. Gli studenti della classe non presenti nell'elenco sono segnati assenti.

Colori: rosso da 1 a 4 (più chiaro salendo), giallo il 5, verde da 6 a 10 (più intenso salendo).

## 4. Manutenzione, backup e dati personali

- **Backup**: un unico file `correttore_backup_AAAA-MM-GG.json` con tutti i dati e le impostazioni (anche griglia e opzioni di stampa). Impostazioni → *Salva backup in…* (1.10.0) fa scegliere cartella e nome, se Chrome lo permette; *Scarica backup* lo mette in Download. L'app ti ricorda di farlo se sono passati 14 giorni.
- **Ripristino**: Impostazioni → *Ripristina da file* (sostituisce tutti i dati attuali).
- I **chip** (catalogo e assegnazioni) fanno parte del backup. Un backup fatto con la 1.13.0 si apre anche con una versione precedente, che però ignora i chip: finché non hai bisogno di tornare indietro, tieni la 1.13.0.
- I dati si perdono se svuoti i dati di Chrome o disinstalli l'app: in quel caso si recuperano **solo** dal backup.
- **Nuovo anno**: fai un backup, poi *Elimina classe* per le classi vecchie (o *Cancella tutti i dati*) e importa i nuovi elenchi.
- Dati personali: solo sul tablet e nei file di backup che scarichi tu. Conserva i backup in un posto sicuro e cancellali quando non servono più.

## 5. Roadmap (idee, non pianificate)
- Statistiche per esercizio (media, distribuzione) nel Riepilogo.
- Copia della struttura di una verifica su un'altra classe.
- Annulla/Ripeti anche per i chip; chip raggruppati per categorie se il catalogo cresce.

## 6. Changelog
- **1.20.0** — 13/12/2026 — **Griglia sempre a portata di mano (solo scritto).** Tenendo premuto un punteggio compare la fascia della griglia, che sparisce al rilascio senza assegnare nulla. Dopo ogni punteggio una striscia mostra la riga corrispondente (✕ per chiuderla; toccandola si apre la griglia intera, raggiungibile anche dal menu). Le schede in basso sono ora nel menu **☰** in alto a destra. Serve aver caricato la griglia dello scritto nelle Impostazioni. Nessuna migrazione; aggiornare riaprendo l'app due volte.
- **1.19.0** — 12/12/2026 — **Passaggio tra dispositivi.** In Impostazioni → Backup il pulsante «📲 Invia all'altro dispositivo» apre la condivisione di Android (es. Quick Share) con il backup in un file `.txt`; sull'altro dispositivo si usa «Ripristina da file» (che ora accetta anche i `.txt`). La conferma di ripristino mostra la data del file e dell'ultima modifica e avvisa se il file è più vecchio o se ci sono dati non ancora salvati né inviati. Il ripristino **sostituisce** i dati, non li unisce. Il file contiene i dati in chiaro: meglio Quick Share (diretto, senza cloud) e cancellarlo dai Download dopo il ripristino. Aggiornare l'app su entrambi i dispositivi.
- **1.18.0** — 12/12/2026 — **Sedute di interrogazioni.** Pulsante «＋ Interrogazioni» in Verifiche: scegli classe, data, argomento e **gli studenti da interrogare** (accanto a ognuno: quante volte è già stato interrogato e l'ultima data; «Tutti»/«Nessuno»). In Correzione compaiono solo gli studenti scelti, con «＋ Studenti» per aggiungerne. Lo stesso studente può stare in più sedute e ogni interrogazione conta come una prova nella media. Le sedute create con la 1.15–1.17 restano valide (senza elenco = tutta la classe). Nessuna migrazione.
- **1.17.0** — 12/12/2026 — **Date diverse per tipo di verifica.** Nella modifica di una verifica scritta, per ogni tipo (es. recupero) si può indicare un'altra data; vuoto = data della verifica. Le esportazioni (formato lungo e largo) e le schede delle griglie usano la data del tipo di ciascuno studente; la data per tipo si vede nella voce della verifica. Nessuna migrazione.
- **1.16.0** — 12/12/2026 — **Iniziare dai più in difficoltà.** Nel Riepilogo, per le classi con più verifiche, nuova colonna *Prec.* (media delle altre verifiche, senza quella in correzione) ordinabile insieme a *Media* e *Voto*: chi non ha il valore resta sempre in fondo. Pulsante «▶ Correggi partendo dai più in difficoltà»: apre la Correzione con gli studenti dalla media più bassa in cima. Nuovo ordinamento «Media più bassa» anche in Correzione (scritto e orale). Nessuna migrazione.
- **1.15.0** — 12/12/2026 — **Prova orale e sezioni comprimibili.** Nuovo tipo di verifica *Orale* (scelto in *Nuova verifica*): per ogni studente si tocca un punteggio per indicatore, si legge il descrittore, il voto è la somma (provvisorio finché manca un indicatore; il rifiuto vale i punti previsti dalla griglia). Voto, altri voti e media si vedono subito; l'orale entra nella media semplice insieme agli scritti. Griglia dell'orale da incollare in Impostazioni (non è nel codice). Grafica: Verifiche raggruppate per classe; in Correzione gruppi comprimibili (anche ⊟/⊞ tutti) e nuovo raggruppamento per tipologia di esercizio; Riepilogo con tutte le classi, ognuna comprimibile e con la scelta della verifica da vedere; Esporta e Impostazioni a sezioni comprimibili (lo stato aperto/chiuso resta salvato). Nessuna migrazione: i dati esistenti restano validi.
- **1.14.1** — 11/12/2026 — Correzioni alle tipologie: nella finestra del chip, dopo aver scritto la tipologia, il tocco diretto su un chip o su *Chiudi* non va più perso (prima la finestra si ridisegnava sotto il dito); le tipologie non contengono più virgole (diventano spazi), così un chip creato per «limiti, derivate» resta collegato anche dopo aver modificato le sue tipologie in Impostazioni. Nessun cambiamento ai dati salvati.
- **1.14.0** — 11/12/2026 — **Tipologie di esercizio e chip per tipologia**: ogni esercizio di una verifica può avere una tipologia (es. «derivate», «problema») e ogni chip può valere solo per alcune tipologie, così sotto un esercizio compaiono solo i chip che c'entrano. Righe di tipologia nell'editor della verifica, campo «Vale per» in Impostazioni, tipologia modificabile dalla finestra del chip, tipologia nella relazione sugli errori. I chip e le verifiche già salvati restano validi (nessuna tipologia = chip per tutte); le tipologie si usano solo con i chip accesi. Basta riaprire l'app due volte.
- **1.13.0** — 10/12/2026 — **Chip sugli errori** (facoltativi, spenti di base): etichette create al volo sotto ogni esercizio, finestra di confronto con gli altri studenti che hanno lo stesso chip e i loro punteggi, filtro per chip in Correzione, relazione sugli errori in Esporta e opzione per stampare i chip come note nelle griglie PDF. Con i chip spenti l'app è identica alla 1.12.3 (verificato confrontando le schermate) e i dati salvati restano compatibili; i chip già assegnati restano nei dati anche se li spegni. Basta riaprire l'app due volte.
- **1.12.3** — 10/12/2026 — Testi e documentazione resi neutri: tolti da app, README e commenti i riferimenti alla provenienza dei dati incollati; il pulsante di condivisione PDF diventa semplicemente «Condividi». Nessun cambiamento ai dati salvati.
- **1.12.2** — 09/12/2026 — Cartellina A3: valori di Anno scolastico, Periodo, Classe, data della prova e di consegna centrati sulla riga; titolo della prova modificabile (predefinito «PROVA SCRITTA di MATEMATICA» in Impostazioni; in Esporta puoi cambiarlo per la singola verifica, es. «TEST di TEORIA di MATEMATICA» o «VERIFICA SCRITTA di EDUCAZIONE CIVICA»; vuoto = predefinito). Al posto del campo «materia» delle impostazioni c'è il titolo intero: chi aveva scritto una materia la ritrova nel titolo.
- **1.12.1** — 09/12/2026 — Cartellina A3: nomi di Dirigente e Insegnante in corsivo; periodo con le maiuscole (1° Trimestre / 2° Pentamestre) proposto in automatico dalla data della verifica (settembre–dicembre = 1° Trimestre, gennaio–agosto = 2° Pentamestre) e cambiabile, o lasciabile vuoto.
- **1.12.0** — 09/12/2026 — Cartellina A3 (PDF) per contenere le verifiche: un foglio A3 orizzontale per classe, tutto sulla metà destra, con intestazione (immagine caricata una volta in *Impostazioni → Cartellina A3*, salvata solo in locale e nel backup), anno scolastico, periodo, classe, data della prova, data di consegna (facoltativa: vuota la scrivi a penna), argomento, nomi di Dirigente e Insegnante, e 30 righe numerate con cognome-nome e voto a quarti (assenti e incompleti senza voto). Oltre 30 studenti: secondo foglio. I dati restano; riapri l'app due volte.
- **1.11.2** — 09/12/2026 — Griglie PDF: «Firma del docente» con la riga spostata in basso a destra.
- **1.11.1** — 09/12/2026 — Griglie PDF più sobrie: nella cella solo il voto (niente decimale tra parentesi), intestazione «Totale» (resta 26 / 40 nei punti), tolte la riga «Formula» e la legenda dei quarti; resta solo la riga «Voto = 1 + 9 · … = …».
- **1.11.0** — 09/12/2026 — Griglie PDF: tabella punteggi che si adatta agli esercizi con Tot/Max e Voto, formula con i numeri dello studente, legenda dei quarti, righe per le osservazioni (opzionali), campi nome/classe/data con riga. I dati restano; basta riaprire l'app due volte.
- **1.10.0** — 08/12/2026 — Impostazioni: **Salva backup in…** per scegliere dove salvare il backup. I dati restano; basta riaprire l'app due volte.
- **1.9.0** — 08/12/2026 — Griglie PDF: opzione **Ordina per il taglio** (attiva di base) per avere dopo il taglio due blocchi già in ordine alfabetico. I dati restano; basta riaprire l'app due volte.
- **1.8.0** — 08/12/2026 — **Griglie di valutazione in PDF** compilate dai punteggi (scheda Esporta; la griglia si incolla in Impostazioni e non è nel codice), 2 griglie A5 per foglio A4. I dati salvati restano compatibili; basta riaprire l'app due volte.
- **1.7.0** — 07/12/2026 — Correzione: sotto al voto provvisorio di ogni studente compare la **media complessiva** con le altre verifiche della classe, aggiornata a ogni punteggio (grigia finché non è completa). Basta riaprire l'app due volte; i dati restano.
- **1.6.0** — 07/12/2026 — Importazione di verifiche già corrette (Cognome, Nome, Classe, es1…esN, con rapporto di controllo prima di confermare). Riepilogo: colonne con i voti delle altre verifiche della classe e **media complessiva in tempo reale** (grigia finché la verifica in corso non è completa), colonne Studente e Media fisse. Nuova esportazione "Tutte le verifiche della classe". I dati salvati restano compatibili; basta riaprire l'app due volte.
- **1.5.0** — 03/12/2026 — Riepilogo: voti (anche provvisori e media) colorati con le stesse gradazioni dei punteggi, per fasce dal voto intero al "meno" del successivo.
- **1.4.1** — 03/12/2026 — Il totale (Riepilogo e intestazioni in Correzione) conta già 1 punto per ogni esercizio non corretto, coerente con il voto provvisorio. L'esportazione resta sui punti reali.
- **1.4.0** — 02/12/2026 — In Correzione: spunte per mostrare/nascondere ogni esercizio e interruttore "Nascondi righe già corrette". Basta riaprire l'app due volte; i dati restano.
- **1.3.0** — 02/12/2026 — In Correzione: cambio verifica dal menu in alto, filtro per tipo di verifica, possibilità di nascondere studenti/esercizi/tipi (anche tutti i completati) con ripristino. Basta riaprire l'app due volte; i dati restano.
- **1.2.0** — 02/12/2026 — Pulsante ↷ Ripeti accanto ad Annulla. Basta riaprire l'app due volte per ricevere l'aggiornamento; i dati restano.
- **1.1.0** — 02/12/2026 — Voto provvisorio in tempo reale (esercizi mancanti = 1): in Correzione si aggiorna a ogni tocco, nel Riepilogo i mancanti compaiono come 1 grigio. Basta riaprire l'app due volte per ricevere l'aggiornamento; i dati restano.
- **1.0.0** — 01/12/2026 — Prima versione: anagrafica incollata, tipi liberi, verifiche multiple, correzione a pulsanti con raggruppamenti e ordinamenti, riepilogo, esportazione TSV larga/lunga, backup/ripristino, installazione offline.
