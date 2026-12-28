# Atlante delle Isole - Specifica Prodotto (MVP)

**Versione:** 2.0.0  
**Data:** 2026-12-28  
**Stato:** APPROVATA - Fonte di verità per tutti i requisiti funzionali

> **Allineamento 2026-12-28 (issue [#27](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/27)):** questa specifica è stata riconciliata con il documento di design del 2026-12-07 (`docs/plans/2026-12-07-Atlante-delle-Isole-MVP-design.md`), che resta la fonte corretta per il modello di dominio (mondo 3D + due proiezioni ortogonali). Le decisioni di riconciliazione D1–D11 sono documentate nella issue #27 e in `docs/decisions.md`.

---

## Panoramica del Prodotto

**Atlante delle Isole (MVP)** è un'applicazione desktop per Windows che consente a un master TTRPG di configurare un mondo tridimensionale di isole fluttuanti, farlo avanzare turno per turno e consultare gli stati precedenti. Le due viste della mappa rappresentano lo stesso stato tridimensionale tramite proiezioni ortogonali sincronizzate. Il mondo è gestito in locale e la simulazione deve poter riprendere in modo deterministico dopo la riapertura.

### Obiettivi MVP
- Simulazione deterministica (stesso stato iniziale + stessi seed → stessa sequenza)
- Gestione dinamica di N isole in un mondo 3D con gusci concentrici
- Due proiezioni ortogonali sincronizzate (frontale X/Y e dall'alto X/Z)
- Persistenza dello stato su file JSON locale con schema versionato
- Interfaccia utente per configurazione, creazione/modifica isole e avanzamento turni

### Vincoli Architetturali
- **Python 3.10+ con framework Flet** per lo sviluppo desktop (decisione D3, issue #27)
- **Rendering 2D via SVG/Canvas** per le proiezioni sincronizzate
- **Persistenza JSON** con schema versionato e regole di compatibilità
- **Determinismo garantito** tramite `random.Random(seed)` per isola (seed intero positivo obbligatorio)
- **No database**, solo file JSON locale

---

## Requisiti Funzionali

Numerazione: GitHub #15–#25 ↔ locale #02–#12. Mappatura completa in fondo al documento.

### #15/#02 Modello del mondo e delle isole (**GitHub #15**) — 🔄 RIAPERTA

> La issue #15 è stata **riaperta** dalla issue #27 (decisione D1): l'implementazione attuale in `src/world.py` usa un modello 2D circolare (`radius_outer` + gusci `[x,y]`) che è errato rispetto al design doc e va rifatto in 3D.

#### Comportamenti richiesti:

Il sistema deve gestire un modello del mondo **tridimensionale** (D1):

- **Mondo:** definito da dimensioni orizzontali `width` e `depth`
- **Coordinate:** ogni isola ha posizione `(x, y, z)` in un sistema cartesiano
- **Dimensioni isole:** ogni isola ha lunghezza/altezza/profondità (L/H/D)
- **Gusci concentrici:** limiti radiali configurabili (default `[115, 205, 285]`)
- **Spostamenti:** spostamento base per asse (X/Y/Z) con variazioni massime opzionali
- **Seed:** seed individuale per isola per il determinismo
- **Ordine di creazione:** sequenziale e stabile (usato come tie-breaker nelle collisioni)

#### Vincoli:
- Coordinate e dimensioni devono essere numeri reali (float64)
- Width/depth positivi; L/H/D delle isole positivi
- Gusci concentrici ordinati in modo crescente

---

### #16/#03 Configurazione del mondo e del nucleo (**GitHub #16**)

#### Comportamenti richiesti:

Il master deve poter configurare mappa, nucleo e gusci (D7):

- **Mappa:** dimensioni orizzontali `width` e `depth`
- **Nucleo:** entità concreta con raggio configurabile (default 47), fissa al centro del mondo
- **Gusci:** limiti radiali dei gusci concentrici
- **Collisione nucleo:** attiva di default (`collision_enabled: true`) e disattivabile

#### Vincoli:
- Il nucleo è presente nel modello di dominio e nello schema JSON (oggi assente: da aggiungere)
- La collisione con il nucleo blocca solo se `collision_enabled` è attivo
- Gli input non validi non vengono applicati

---

### #17/#04 Creazione e modifica delle isole (**GitHub #17**)

#### Comportamenti richiesti:

Il master imposta per ogni isola: nome, posizione `(x, y, z)`, dimensioni L/H/D, spostamento base per asse, variazioni massime opzionali, seed e guscio assegnato.

#### Vincoli:
- Gli input non validi non vengono applicati (nome vuoto, coordinate fuori dal mondo, dimensioni non positive, seed non intero positivo, guscio inesistente)
- Ogni isola riceve un ordine di creazione sequenziale e stabile

---

### #18/#05 Proiezioni sincronizzate della mappa (**GitHub #18**)

#### Comportamenti richiesti:

Due proiezioni ortogonali sincronizzate che rappresentano lo stesso stato tridimensionale (D2):

- **Vista frontale:** piano X/Y
- **Vista dall'alto:** piano X/Z
- Sagome dimensionate e nominate in entrambe le viste
- Nucleo centrato
- **Cerchi guida** attivabili/disattivabili tramite checkbox (`guides_visible`, D8)

#### Vincoli:
- Entrambe le viste mostrano le isole dello stesso turno
- La checkbox dei cerchi guida **non influenza la simulazione** (solo visualizzazione)

---

### #19/#06 Avanzamento del turno e casualità con seed (**GitHub #19**)

#### Comportamenti richiesti:

Turni discreti con spostamento **per asse** (D4):

- Un clic produce **un solo turno**
- Per ogni asse lo spostamento è `base ± variazione`, estratto dalla sequenza casuale dell'isola
- Senza variazione configurata si applica lo spostamento base
- Seed individuale per isola: `random.Random(seed_isola)`

#### Vincoli:
- Lo stesso stato iniziale produce la stessa sequenza (determinismo)
- Le variazioni e i seed sono per isola, non globali

---

### #20/#07 Vincoli dei gusci e passaggio ai bordi (**GitHub #20**)

#### Comportamenti richiesti:

- Il centro dell'isola è vincolato al proprio guscio
- All'arrivo fuori dal guscio l'isola prova a **scorrere sul confine** o resta ferma
- **Wrap orizzontale solo sugli assi X/Z**: l'isola riappare dal lato opposto solo se l'arrivo è valido
- **Verticale (Y) bloccata:** nessun wrap in verticale

#### Vincoli:
- Il wrap non consente un arrivo non valido (fuori guscio, sovrapposizione, collisione con nucleo attivo)
- I vincoli si valutano sull'arrivo, non lungo il percorso (D5)

---

### #21/#08 Collisioni e deviazione delle isole (**GitHub #21**)

#### Comportamenti richiesti:

**Tempistica (D5):** la verifica collisioni avviene **solo al punto di arrivo**; l'attraversamento di ostacoli durante il passo è consentito. Algoritmo brute-force ordered (isole processate in ordine di creazione), precisione float64.

**Rilevamento:** c'è collisione quando `distanza tra centri < raggio₁ + raggio₂` (la disuguaglianza invertita della versione precedente descriveva isole separate).

**Deviazione tra isole (D6):**
- L'isola **minore** cerca il punto libero più vicino accanto alla maggiore e mantiene il lato finché può riprendere la direzione prevista
- A pari volume precede la prima creata
- Se non può deviare, resta ferma per il turno

#### Vincoli:
- La gestione deve essere deterministica (stesso ordine di controllo → stesso risultato)
- Non permettere sovrapposizioni permanenti tra isole
- Il nucleo blocca solo se `collision_enabled` è attivo (D7)

---

### #22/#09 Fasci grafici attorno alle sagome (**GitHub #22**)

#### Comportamenti richiesti:

Un fascio dal nucleo a ogni isola, tracciato indipendentemente in ciascuna vista. **Stato unico di blocco (D9):**

- **Percorso libero:** fascio colorato normale
- **Tratto diretto ostruito ma percorso esistente:** il fascio aggira le altre sagome con il percorso più breve e appare **grigio interrotto con gap** nel punto d'interruzione (mostra il percorso intended)

Lo stato "nessun percorso = grigio fermo all'ostacolo" è **RIMOSSO**: in geometria 3D la situazione è praticamente irraggiungibile. La rimozione resta tracciata nella issue #27 (D9).

#### Vincoli:
- Il fascio **non influenza il movimento** delle isole
- Il calcolo del percorso più breve è deterministico

---

### #23/#10 Storico e linea del tempo in sola lettura (**GitHub #23**)

#### Comportamenti richiesti:

- Registro degli snapshot di turno (`turn_history` nello schema JSON)
- Gli snapshot mostrano isole presenti, coordinate e dimensioni del turno selezionato **in entrambe le viste**
- Consultazione in sola lettura tramite linea del tempo/slider

#### Vincoli:
- Modifica e avanzamento sono disponibili **solo al presente**
- Nessuna ramificazione dello storico

---

### #24/#11 Salvataggio, apertura e scambio del mondo (**GitHub #24**)

#### Comportamenti richiesti:

File JSON locale con schema versionato (D10):

- **Salvataggio:** serializzare impostazioni, turno corrente, isole e storico
- **Apertura:** ripristinare completamente il mondo, incluso lo stato deterministico
- **Scambio:** lo stesso file è valido per importazione ed esportazione

#### Vincoli:
- Schema del design doc (vedi sezione "Schema dello Stato del Mondo"): `settings{width, depth, radius, shells, collision_enabled, guides_visible}` + `current_turn` + `islands` + `turn_history`
- **Gli `obstacles` statici sono RIMOSSI** (D10): non esistono nel design doc; se servirà un ostacolo lo si modellerà come isola con velocità 0
- La riapertura conserva impostazioni, turno presente, stato deterministico e storico; gli avanzamenti successivi coincidono con quelli di una sessione equivalente non interrotta
- Un file illeggibile **non** viene caricato e il mondo aperto non viene sostituito

---

### #25/#12 Verifica dei flussi MVP su Windows (**GitHub #25**)

#### Comportamenti richiesti:

Validazione end-to-end sul sistema target (Windows):

- Il master configura un mondo, crea e modifica isole, avanza, consulta lo storico, salva e riapre il mondo
- Verifica della ripresa deterministica dopo la riapertura
- Copertura test suite >80% (happy path, boundary conditions, error handling)

#### Vincoli:
- I flussi devono funzionare senza dipendenze non distribuibili su Windows

---

## Schema dello Stato del Mondo (JSON)

Schema approvato dal design doc e dalla decisione D10 (issue #27). La versione target è **2.0.0**: è una breaking change rispetto allo schema attuale (`SCHEMA_VERSION = "1.1.0"` in `src/persistence/world.py`), quindi non si riparte da "1.0" come nel design doc (fonte storica):

```json
{
  "version": "2.0.0",
  "settings": {
    "width": 1000,
    "depth": 620,
    "radius": 47,
    "shells": [115, 205, 285],
    "collision_enabled": true,
    "guides_visible": true
  },
  "current_turn": 1,
  "islands": [],
  "turn_history": []
}
```

Ogni isola in `islands` contiene: nome, posizione XYZ, dimensioni L/H/D, spostamento base per asse, variazioni massime opzionali, seed, guscio assegnato e ordine di creazione.

---

## Matrice di Dipendenza tra Requisiti (Numerazione Locale)

| Req | Dipende da (Locale) | Implementa | GitHub Link |
|-----|---------------------|------------|-------------|
| #02 | - | Modello base mondo/isole (3D, D1) | [#15](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/15) |
| #03 | #02 | Configurazione mondo e nucleo | [#16](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/16) |
| #04 | #02, #03 | Creazione isole (usa modello) | [#17](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/17) |
| #05 | #02, #03, #04 | Proiezioni mappa sincronizzate | [#18](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/18) |
| #06 | #02, #03 | Movimento con seed (usa modello) | [#19](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/19) |
| #07 | #03, #05, #06 | Vincoli gusci e bordi | [#20](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/20) |
| #08 | #03, #06, #07 | Collisioni (usa modello + movimento) | [#21](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/21) |
| #09 | #04, #08 | Fasci grafici | [#22](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/22) |
| #10 | #04, #07, #08, #09 | Storico linea tempo (usa creazione + vincoli + collisioni + fasci) | [#23](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/23) |
| #11 | #07, #09, #10 | Salvataggio persistenza | [#24](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/24) |
| #12 | #08, #10, #11 | Verifica flussi MVP su Windows | [#25](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/25) |

---

## Note Finali

Questa specifica rappresenta la **fonte di verità** per tutti i requisiti funzionali del MVP Atlante delle Isole. Ogni implementazione deve:

1. Rispettare i comportamenti definiti in ogni requisito (vedere tabella "Matrice di Dipendenza tra Requisiti" per le dipendenze)
2. Seguire i vincoli architetturali e di persistenza
3. Garantire il determinismo dove richiesto
4. Mantenere la copertura test >80%

Per qualsiasi ambiguità, riferirsi a questa specifica prima di procedere con implementazioni o modifiche. In caso di contrasto tra documenti, vale la riconciliazione della issue #27 (decisioni D1–D11).

---

## Mappatura GitHub → Locale

GitHub usa numerazione sequenziale (#15–#25), il repo locale usa numerazione logica (#02–#12):

| GitHub | Locale | ID design doc | Titolo |
|--------|--------|---------------|--------|
| #15 | #02 | 01 | Modello del mondo e delle isole |
| #16 | #03 | 02 | Configurazione del mondo e del nucleo |
| #17 | #04 | 03 | Creazione e modifica delle isole |
| #18 | #05 | 04 | Proiezioni sincronizzate della mappa |
| #19 | #06 | 05 | Avanzamento del turno e casualità con seed |
| #20 | #07 | 06 | Vincoli dei gusci e passaggio ai bordi |
| #21 | #08 | 07 | Collisioni e deviazione delle isole |
| #22 | #09 | 08 | Fasci grafici attorno alle sagome |
| #23 | #10 | 09 | Storico e linea del tempo in sola lettura |
| #24 | #11 | 10 | Salvataggio, apertura e scambio del mondo |
| #25 | #12 | 11 | Verifica dei flussi MVP su Windows |

**Nota:** la mappatura design doc ↔ locale si fa per uguaglianza dei titoli (design doc N ↔ locale #(N+1)), come definito nella issue #27 (D11).