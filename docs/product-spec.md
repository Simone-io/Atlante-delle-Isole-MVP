# Atlante delle Isole - Specifica Prodotto (MVP)

**Versione:** 1.0.0  
**Data:** 2026-12-13  
**Stato:** APPROVATA - Fonte di verità per tutti i requisiti funzionali

---

## Panoramica del Prodotto

**Atlante delle Isole (MVP)** è un gioco di simulazione in cui isole si muovono attraverso un mondo strutturato a gusci concentrici. Il giocatore può creare nuove isole, osservare il loro movimento nel tempo, gestire collisioni e salvare lo stato del mondo per riprenderlo successivamente.

### Obiettivi MVP
- Simulazione deterministica (stesso seed → stesso comportamento)
- Gestione dinamica di N isole in un mondo a gusci concentrici
- Persistenza dello stato con schema versionato
- Interfaccia utente per controllo e visualizzazione
- Rendering grafico con JEV

### Vincoli Architetturali
- **Python standard library only** (nessuna dipendenza esterna oltre JEV)
- **Persistenza JSON** con campo `version` obbligatorio
- **Determinismo garantito** tramite seed intero positivo per `random.Random()`
- **No database**, solo file JSON locale

---

## Requisiti Funzionali

### #15 Modello mondo e isole (**GitHub #15**)

#### Comportamenti richiesti:

Il sistema deve gestire un modello del mondo che include:

- **Coordinate:** Ogni isola ha coordinate `(x, y)` in un sistema cartesiano
- **Dimensioni:** Il mondo è definito da un raggio esterno massimo (`radius_outer`)
- **Gusci concentrici:** Il mondo è diviso in guschi con raggi definiti (es. `[10, 20, 30]`)
- **Spostamenti:** Le isole possono spostarsi all'interno del mondo rispettando i confini dei gusci
- **Variazioni:** Ogni isola può avere proprietà variabili (posizione corrente, velocità, direzione)
- **Seed:** Il mondo deve supportare un seed per il comportamento deterministico
- **Ordine creazione:** Le isole vengono create in ordine sequenziale con ID incrementale o basato su timestamp

#### Vincoli:
- Coordinate devono essere numeri reali (float)
- Raggio esterno deve essere positivo (> 0)
- Gusci concentrici devono essere ordinati crescente (raggio interno < raggio esterno)

---

### #16 Configurazione mondo e nucleo (**GitHub #16**)

#### Comportamenti richiesti:

Il sistema deve supportare la creazione di nuove isole con:

- **Input:** Nome dell'isola, posizione iniziale `(x, y)`, raggio
- **Validazione input:** Verifica che tutte le proprietà siano valide prima della creazione
  - Nome non vuoto e lunghezza ragionevole (es. 1-50 caratteri)
  - Coordinate all'interno dei limiti del mondo
  - Raggio positivo e non eccessivo rispetto alle dimensioni dell'isola
- **ID univoco:** Ogni isola riceve un ID univoco al momento della creazione

#### Vincoli:
- Non creare isole con coordinate fuori dal mondo
- Non creare isole con raggio negativo o zero
- Validare che il nome contenga solo caratteri consentiti (lettere, numeri, spazi)

---

### #19 Movimento (**GitHub #19**)

#### Comportamenti richiesti:

Le isole devono muoversi nel tempo secondo:

- **Tempo discreto:** Il movimento avviene in tick temporali discreti
- **Velocità e direzione:** Ogni isola ha una velocità scalare e un angolo di direzione
- **Percorso:** Le isole seguono un percorso predefinito o generato deterministicamente
- **Aggiornamento stato:** Dopo ogni tick, le coordinate `(x, y)` vengono aggiornate

#### Vincoli:
- Il movimento deve essere deterministico (stesso seed → stesso percorso)
- Le isole non devono uscire dai confini del mondo
- Il tempo deve avanzare in modo incrementale (tick 1, 2, 3...)

---

### #21 Collisioni (**GitHub #21**)

#### Comportamenti richiesti:

Il sistema deve gestire le collisioni quando due o più isole occupano la stessa posizione o si sovrappongono:

- **Rilevamento:** Controllare se il raggio di un'isola + raggio dell'altra < distanza tra centri
- **Gestione:** Quando avviene una collisione, decidere come gestire (es. spostare l'isola più recente, fondere isole, ecc.)
- **Logging:** Registrare le collisioni avvenute per debug e analisi

#### Vincoli:
- La gestione delle collisioni deve essere deterministica
- Non permettere sovrapposizioni permanenti tra isole
- Le collisioni devono essere gestite in modo consistente (stesso ordine di controllo → stesso risultato)

---

### #20 Persistenza (**GitHub #25**)

#### Comportamenti richiesti:

Il sistema deve supportare il salvataggio e il caricamento dello stato del mondo:

- **Salvataggio:** Serializzare lo stato completo del mondo in JSON
- **Schema versionato:** Ogni file JSON include un campo `version` che identifica la versione dello schema
- **Caricamento:** Deserializzare lo stato da JSON e ripristinare completamente il mondo
- **Timestamp:** Includere timestamp ISO del salvataggio/caricamento

#### Vincoli:
- Il formato JSON deve essere umano-leggibile (indentazione)
- Lo schema deve includere almeno: `version`, `timestamp`, `schema`, `data`
- La versione dello schema deve essere incrementata quando cambiano i campi
- I dati devono essere serializzabili completamente (nessun oggetto non serializzabile)

---

### #21 Determinismo (**GitHub #20**)

#### Comportamenti richiesti:

Il sistema deve garantire comportamento deterministico:

- **Seed obbligatorio:** Ogni simulazione richiede un seed intero positivo (> 0)
- **Random controllato:** Usare `random.Random(seed)` invece di `random.random()` globale
- **Stesso stato → stessa sequenza:** Dati lo stesso seed e le stesse azioni iniziali, la sequenza di eventi deve essere identica

#### Vincoli:
- Il seed deve essere un intero positivo (>= 1)
- Tutti i valori casuali devono provenire dallo stesso istanza `random.Random(seed)`
- Lo stato interno della simulazione non deve influenzare il seed

---

### #20 Deviazione isole (**GitHub #20**)

#### Comportamenti richiesti:

Le isole devono poter aggirare ostacoli seguendo percorsi ottimali:

- **Percorso più breve:** Calcolare il percorso minimo tra due punti evitando ostacoli
- **Ostacoli statici:** Il mondo può contenere ostacoli immutabili che le isole non possono attraversare
- **Algoritmo:** Implementare un algoritmo di pathfinding (es. A* o BFS semplificato)

#### Vincoli:
- Il percorso deve essere calcolato in modo deterministico
- Le isole devono rimanere all'interno dei confini del mondo
- La complessità computazionale deve essere ragionevole per N isole

---

### #22 Fasci grafici (**GitHub #22**)

#### Comportamenti richiesti:

Il sistema deve supportare il tracciamento di raggi grafici:

- **Raggi dal nucleo:** Disegnare linee che partono da un punto centrale (nucleo) e puntano verso le isole
- **Angoli:** Calcolare gli angoli tra il nucleo e ogni isola
- **Visualizzazione:** I raggi devono essere visibili nel rendering grafico

#### Vincoli:
- Il nucleo deve essere definito come punto di riferimento (es. centro del mondo o posizione fissa)
- I raggi devono essere disegnati solo quando richiesto dall'utente
- La visualizzazione non deve impattare significativamente le prestazioni

---

### #25 Persistenza (**GitHub #24**)

#### Comportamenti richiesti:

Il sistema deve fornire un'interfaccia utente per gestire il gioco:

- **Creazione isole:** Interfaccia per aggiungere nuove isole con nome, posizione e raggio
- **Controllo tempo:** Pulsanti per avanzare/arrestare la simulazione (tick avanti/indietro)
- **Visualizzazione stato:** Mostrare informazioni sulle isole (nome, coordinate, velocità)
- **Gestione ostacoli:** Interfaccia per aggiungere/rimuovere ostacoli statici

#### Vincoli:
- L'interfaccia deve essere intuitiva e semplice da usare
- Tutte le operazioni devono fornire feedback visivo immediato
- Lo stato dell'applicazione deve essere sempre consistente con i dati interni

---

### #25 Rendering (**GitHub #19**)

#### Comportamenti richiesti:

Il sistema deve disegnare il mondo usando JEV:

- **Mondo completo:** Disegnare i confini del mondo e i gusci concentrici
- **Isole:** Disegnare ogni isola come cerchio con etichetta del nome
- **Percorsi:** Visualizzare i percorsi seguiti dalle isole (opzionale)
- **Fasci grafici:** Disegnare i raggi dal nucleo alle isole quando richiesto

#### Vincoli:
- Il rendering deve essere efficiente per N isole ragionevoli (< 100)
- I colori devono essere distintivi per distinguere le diverse isole
- Le etichette devono essere leggibili e non sovrapposte eccessivamente

---

### #26 Test (**GitHub #25** - vedi [issue #25](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/25))

#### Comportamenti richiesti:

Il sistema deve includere una suite di test completa:

- **pytest:** Usare pytest come framework di test principale
- **Coverage target:** Ottenere >80% di coverage del codice sorgente
- **Casi di test:** Coprire happy path, boundary conditions, error handling
- **Test isolati:** Ogni test deve essere indipendente e riproducibile

#### Vincoli:
- I test devono essere nella cartella `tests/` con nome `test_*.py`
- Non usare dipendenzioni esterne per i test (solo pytest + stdlib)
- I test di integrazione devono verificare l'interazione tra componenti

---

### #27 Documentazione (**GitHub #26** - vedi [issue #26](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/26))

#### Comportamenti richiesti:

Il sistema deve includere documentazione completa:

- **README.md:** Documentazione pubblica con installazione, avvio e descrizione del progetto
- **API docs:** Documentazione delle classi principali (Mondo, Isola, ecc.)
- **AGENTS.md:** Istruzioni per gli agenti OpenCode che lavorano sul progetto
- **docs/product-spec.md:** Specifica prodotto approvata (questo file)

#### Vincoli:
- La documentazione deve essere aggiornata quando cambiano i requisiti
- Deve includere esempi di uso pratico dove utile
- Deve essere leggibile da sviluppatori esterni al progetto

---

## Schema dello Stato del Mondo (JSON)

```json
{
  "version": "1.0.0",
  "timestamp": "2026-12-13T10:30:00Z",
  "schema": {
    "world": {
      "radius_outer": 500,
      "shells": [10, 20, 30],
      "seed": 42
    },
    "islands": [
      {
        "id": "i1",
        "nome": "Isola A",
        "x": 10.5,
        "y": 20.3,
        "raggio": 5.0,
        "velocita": 2.0,
        "direzione": 45.0,
        "seed_isola": 123
      }
    ],
    "obstacles": [
      {
        "id": "o1",
        "x": 100.0,
        "y": 100.0,
        "raggio": 15.0
      }
    ]
  },
  "data": {}
}
```

---

## Matrice di Dipendenza tra Requisiti (Numerazione Locale)

| Req | Dipende da (Locale) | Implementa | GitHub Link |
|-----|---------------------|------------|-------------|
| #02 | - | Modello base mondo/isole | [#15](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/15) |
| #03 | #02 | Configurazione mondo e nucleo | [#16](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/16) |
| #04 | #02, #03 | Creazione isole (usa modello) | [#17](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/17) |
| #05 | #02, #04 | Proiezioni mappa sincronizzate | [#18](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/18) |
| #06 | #02, #03 | Movimento con seed (usa modello) | [#19](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/19) |
| #07 | #03, #05, #06 | Vincoli gusci e bordi | [#20](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/20) |
| #08 | #03, #06, #07 | Collisioni (usa modello + movimento) | [#21](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/21) |
| #09 | #04, #08 | Fasci grafici opzionali | [#22](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/22) |
| #10 | #04, #07, #08, #09 | Storico linea tempo (usa creazione + vincoli + collisioni + fasci) | [#23](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/23) |
| #11 | #07, #09, #10 | Salvataggio persistenza | [#24](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/24) |

---

## Note Finali

Questa specifica rappresenta la **fonte di verità** per tutti i requisiti funzionali del MVP Atlante delle Isole. Ogni implementazione deve:

1. Rispettare i comportamenti definiti in ogni requisito (vedere tabella "Matrice di Dipendenza tra Requisiti" per le dipendenze)
2. Seguire i vincoli architetturali e di persistenza
3. Garantire il determinismo dove richiesto
4. Mantenere la copertura test >80%

Per qualsiasi ambiguità, riferirsi a questa specifica prima di procedere con implementazioni o modifiche.

---

## Mappatura GitHub → Locale

Questa specifica utilizza i numeri di issue GitHub (#15-#26) come identificatori ufficiali. Il repository locale usa una numerazione logica sequenziale (#02-#11) per i requisiti funzionali, che mappano così:

| GitHub | Locale | Titoli |
|--------|--------|--------|
| #15 | #02 | Modello del mondo e delle isole |
| #16 | #03 | Configurazione del mondo e del nucleo |
| #17 | #04 | Creazione e modifica delle isole |
| #18 | #05 | Proiezioni sincronizzate della mappa |
| #19 | #06 | Avanzamento del turno e casualità con seed |
| #20 | #07 | Vincoli dei gusci e passaggio ai bordi |
| #21 | #08 | Collisioni e deviazione delle isole |
| #22 | #09 | Fasci grafici attorno alle sagome |
| #23 | #10 | Storico e linea del tempo in sola lettura |
| #24 | #11 | Salvataggio, apertura e scambio del mondo |
| - | #12 | Verifica dei flussi MVP su Windows (IN PROGRESS) |

**Nota:** L'issue #15 (Creare la memoria di progetto per OpenCode) è già completata e non appare nella matrice di dipendenza.
