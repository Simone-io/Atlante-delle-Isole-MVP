# Decisioni Architetturali - Atlante delle Isole

Questo documento registra le decisioni architetturali prese durante lo sviluppo del progetto **Atlante delle Isole (MVP)**, distinguendo tra quelle già confermate e quelle ancora da definire.

---

## ✅ Confermate

### Stack Tecnologico
**Decisione:** Python 3.10+ con framework **Flet** per lo sviluppo desktop Windows  
**Motivazione:** Flet offre il miglior compromesso tra semplicità di sviluppo, rendering 2D moderno (SVG/Canvas per le proiezioni sincronizzate) e deployment Windows diretto. La simulazione deterministica è nativa in Python puro.  
**Impatto:** Web UI nativa senza complessità di desktop app native; packaging semplice.  
**Nota (issue #27, D3):** le referenze precedenti a "JEV / standard library only" erano errori del second brain del 13/12; il design doc del 07/12 (fonte corretta) stabiliva Flet. Nessun codice UI esisteva ancora, quindi il cambio non ha costo di rifattorizzazione.

### Persistenza Dati
**Decisione:** Formato JSON con schema versionato  
**Motivazione:** Leggibilità umana, facile debug, compatibilità cross-platform, supporta import/export semplice.  
**Schema (D10):** `settings{width, depth, radius, shells[115,205,285], collision_enabled, guides_visible}` + `current_turn` + `islands` + `turn_history`. Gli `obstacles` statici della vecchia spec sono **rimossi**: se servirà un ostacolo lo si modellerà come isola con velocità 0.  
**Versione schema:** target **2.0.0** — breaking change rispetto allo schema attuale (`SCHEMA_VERSION = "1.1.0"` in `src/persistence/world.py`); gli esempi nei doc che riportano `"version": "1.0"` riprendono la numerazione del design doc (fonte storica), non il target di migrazione.  
**Impatto:** Salvataggio stato mondo persistente anche senza server, valido per backup e trasferimento dati.

### Determinismo
**Decisione:** `random.Random(seed)` per ogni isola (non globale)  
**Motivazione:** Garantisce che lo stesso seed produca sempre la stessa sequenza di eventi, fondamentale per debug e replay.  
**Vincolo:** Seed intero positivo obbligatorio per ogni isola.  
**Impatto:** Stesso stato iniziale → stessa sequenza deterministica, riproducibile in qualsiasi momento.

### Modello di Dominio: Mondo 3D (issue #27, D1)
**Decisione:** Mondo tridimensionale con `width`/`depth`; isole con posizione XYZ e dimensioni L/H/D.  
**Motivazione:** Il design doc del 07/12 è la fonte corretta; il modello 2D circolare (`radius_outer` + gusci `[x,y]`) introdotto dal second brain è errato.  
**Impatto:** `src/world.py` (PR #26) va rifatto; issue #15 riaperta.

### Movimento: Turni Discreti per Asse (issue #27, D4)
**Decisione:** Turni discreti con spostamento **per asse** (`base ± variazione`), seed per isola; wrap orizzontale solo X/Z, verticale bloccata.  
**Motivazione:** Il modello velocità-scalare/direzione-angolare della vecchia spec era un'invenzione non richiesta dal design doc.

### Collisioni: Verifica Solo all'Arrivo (issue #27, D5)
**Decisione:** Verifica collisioni **solo al punto di arrivo**; attraversamento ostacoli consentito durante il passo; brute-force ordered per ordine di creazione; float64.  
**Motivazione:** Regola esplicita del design doc. Corregge la disuguaglianza invertita della vecchia spec ("raggio₁+raggio₂ < distanza" descrive isole separate: la collisione è `distanza < raggio₁ + raggio₂`).

### Deviazione tra Isole (issue #27, D6)
**Decisione:** La **minore** cerca il punto libero più vicino accanto alla maggiore e mantiene il lato; a pari volume precede la prima creata; se non può deviare resta ferma per il turno.  
**Motivazione:** Il generico "pathfinding A*/BFS" della vecchia spec era troppo vago rispetto alle regole del design doc.

### Nucleo (issue #27, D7)
**Decisione:** Entità concreta con raggio configurabile (default 47), fissa al centro; `collision_enabled` **true di default** e disattivabile.  
**Impatto:** Da aggiungere al modello e allo schema JSON (criterio di accettazione #16).

### Fasci Grafici: Stato Unico di Blocco (issue #27, D9)
**Decisione:** Se il tratto diretto è ostruito ma esiste un percorso, il fascio aggira le altre sagome con il percorso più breve e appare **grigio interrotto con gap** nel punto d'interruzione. Lo stato "nessun percorso = grigio fermo all'ostacolo" è **RIMOSSO** (in geometria 3D praticamente irraggiungibile). Il fascio non influenza il movimento.

### Proiezioni Ortogonali Sincronizzate (issue #27, D2)
**Decisione:** Due proiezioni ortogonali sincronizzate che rappresentano lo stesso stato tridimensionale: vista frontale X/Y + vista dall'alto X/Z.  
**Impatto:** La scelta implementativa del rendering (Canvas vs SVG generato) resta aperta — vedi "Da Definire" più avanti.

### Cerchi Guida (issue #27, D8)
**Decisione:** `guides_visible` presente nello schema JSON + checkbox UI per attivarli/disattivarli.  
**Vincolo:** La visibilità dei cerchi guida **non influenza la simulazione** (solo visualizzazione).

### Numerazione Issues (issue #27, D11)
**Decisione:** La numerazione del second brain è corretta: GitHub #15–#25 ↔ locale #02–#12. Il design doc usa ID interni 01–11 con lo stesso ordine; la mappatura si fa per uguaglianza dei titoli (design N ↔ locale #(N+1)). `create-issues.sh` è allineato ai numeri GitHub reali via matching dei titoli, mantenendo l'ID interno del design doc nel body.

### Rifacimento modello 3D — scelte implementative (issue #15)
**Decisione:** Quattro scelte di design durante il rifacimento 3D (#15/#02):
1. **`id` rimosso da `Isola`:** la spec #17/#04 non lo elenca; `ordine_creazione` è l'identificativo sequenziale stabile e il tie-breaker nelle collisioni (D6).
2. **`seed` rimosso da `World`:** lo schema D10 non lo prevede; il determinismo è solo per-isola (`random.Random(seed_isola)`).
3. **`load_world` rifiuta file con schema ≠ 2.0.0** con `ValueError`, nessuna migrazione automatica: breaking change dichiarata (D10); un file illeggibile non viene caricato e il mondo aperto non viene sostituito (#24/#11).
4. **`current_turn`/`turn_history` come parametri di `save_world`** (default 1 / lista vuota): `World`/`Isola` restano modelli puri; la logica turni è scope di #19/#06 e un eventuale refactor in un contenitore `StatoMondo` spetta a #23/#10.

**Impatto:** modello e schema allineati esattamente a D1/D10; 80 test, coverage 100%.

### Configurazione mondo e nucleo — scelte implementative (issue #16)
**Decisione:** Tre scelte di design per la configurazione del mondo e del nucleo (#16/#03):
1. **`Nucleo` come entità concreta contenuta in `World`:** nuovo dataclass frozen `Nucleo(raggio=47.0, collision_enabled=True)` con helper geometrico `distanza_da_centro(x, y, z)` e proprietà semantica `collisione_attiva`; `World` lo contiene nel campo `nucleo`. I campi piatti `radius`/`collision_enabled` restano accessibili come **proprietà delegate** (compatibilità retroattiva) e il costruttore accetta entrambe le forme — `nucleo=Nucleo(...)` (consigliata) oppure i legacy `radius=`/`collision_enabled=` — mutuamente esclusive (conflito → `TypeError`).
2. **Schema JSON v2.0.0 invariato:** D10 approva `settings` flat (`radius` + `collision_enabled`); la mappatura Nucleo↔flat avviene nel layer di persistenza (`save_world` appiattisce, nuova funzione `world_from_dict` ricostruisce il `World` validato dai settings). Nessuna breaking change di schema.
3. **API di configurazione atomica:** `aggiorna_configurazione(world, *, width=None, depth=None, raggio_nucleo=None, shells=None, collision_enabled=None, guides_visible=None)` restituisce un **nuovo** `World` validato; qualsiasi input non valido solleva eccezione senza effetti collaterali ("gli input non validi non vengono applicati", garantito dall'immutabilità frozen). La logica di blocco per la collisione col nucleo resta fuori scope (spetta a #21/#08): `Nucleo` espone solo entità, validazione e geometria di base.

**Impatto:** 44 test nuovi (totale 124), coverage 100%; UI Flet (pannello configurazione + checkbox `guides_visible`, D8) rinviata alla creazione dell'app — da tracciare su issue #16.

### Verifica posizioni isole e convenzione coordinate (issue #16, follow-up review)
**Decisione:** Due regole aggiuntive emerse dalla review della PR #30:
1. **Convenzione geometrica assunta:** il mondo è centrato nell'origine (coerente con D7: nucleo fisso al centro e gusci radiali dall'origine in `determina_guscio`), quindi i confini orizzontali sono `|x| <= width/2` e `|z| <= depth/2`, **inclusivi**. La verticale Y non ha limiti definiti nella spec (D4: verticale bloccata) e non viene controllata.
2. **Controllo sui gusci in configurazione:** un mondo corretto ma troppo piccolo può rendere non validi i gusci esistenti. Nuova funzione `gusci_fuori_mondo(world)` che restituisce i raggi dei gusci fuori confine (ordine crescente, deterministico); `aggiorna_configurazione` rifiuta l'aggiornamento (stessa atomicità) se qualche guscio risulterebbe fuori dal nuovo mondo. **Le isole non vengono controllate:** devono stare all'interno dei gusci, quindi un mondo con gusci validi contiene automaticamente le isole.

**Regola futura — nucleo come primo elemento nella lista `islands`:** lo schema D10 tiene il nucleo nei `settings` (flat) e la lista `islands` contiene **solo isole**, quindi oggi la regola non ha effetto. Se in futuro il nucleo venisse modellato come entità dentro una lista di entità (es. per unificare creazione/posizione/persistenza), occuperebbe la **prima posizione** della lista `islands` — sia in ordine di creazione sia in posizione — per precedenza su tutte le altre entità (coerente con la precedenza sulle collisioni, vedi nota issue #21).

**Criterio geometrico di "guscio fuori dal mondo":** un guscio è una sfera di raggio R centrata nell'origine; esce dal mondo se eccede il semi-assse più piccolo del rettangolo orizzontale, cioè `R > min(width/2, depth/2)` (confine **inclusivo**: `R = min(...)` è ancora valido). Il `/2` deriva dalla convenzione di coordinate: mondo centrato nell'origine → confini a `±width/2`, `±depth/2`. La verticale Y non viene controllata (D4).

**Impatto:** 136 test, coverage 100%.

### Dimensioni di default del mondo — quadrato in pianta (issue #16)
**Decisione:** i default di `width` e `depth` sono **uguali** (`DEFAULT_WIDTH = DEFAULT_DEPTH = 1000.0`, costanti in `src/world.py`), quindi il mondo predefinito è un **quadrato in pianta** (in 3D, base quadrata con verticale Y libera). Motivazione: rende più semplici proiezioni e verifica dei gusci (un solo semi-assse da controllare); resta comunque possibile creare mondi a **rettangolo/parallelepipedo** passando esplicitamente `width != depth`. Coerenza verificata: con i default il guscio esterno (285) sta dentro il mondo (semi-assse 500 > 285), quindi `gusci_fuori_mondo` è vuota.

**Impatto:** `World()` è ora costruibile senza argomenti; 2 test nuovi (totale 138), coverage 100%.

### Meccanica dei gusci — sorpasso e bypass (issue #20, definita in review PR #30)
**Decisione:** la meccanica di sorpasso dei gusci concentrici viene definita ora a livello documentale (implementazione rinviata alla issue #20/#07). Ogni guscio espone un parametro `overtaking_limit: int | None` che stabilisce quanto un'isola può sorpassarlo:
- `None` = le isole possono sorpassare il guscio liberamente;
- `50` = l'isola può sporgere ma il suo **centro** deve restare entro il raggio del guscio (d ≤ R);
- `100` = l'isola deve stare **interamente** entro il raggio del guscio (d + r_isola ≤ R).

Valori accettati oggi solo `{None, 50, 100}`; il tipo `int | None` è scelto per restare aperto a una eventuale percentuale continua in futuro (es. 75) senza cambiare lo schema dei dati.

**Default:** tutti i gusci hanno `overtaking_limit = 50`, tranne il più esterno che ha `100`.

**Raggio effettivo dell'isola:** metà della diagonale del box L/H/D, `r_isola = sqrt(L² + H² + D²) / 2` (sfera circoscritta, conservativa). Needed per i controlli "interamente dentro" e "centro dentro".

**Bypass per isola:** ogni isola espone `bypass_guscio: bool = False`. Se `True`, l'isola ignora i limiti dei gusci **tranne quello più esterno**, che rimane sempre con comportamento `100` (l'isola non può mai uscire dal mondo).

**Percorso implementativo previsto per #20:** fino a allora il modello resta con `shells: list[float]`; alla issue #20 si introduce una nuova classe `Guscio(radius, overtaking_limit)` esportata in JSON come dizionario (come le isole), e `bypass_guscio` viene aggiunto alla classe `Isola`. Questo comporta un **breaking change di schema** (version bump da 2.0.0) da gestire nel layer di persistenza.

**Impatto:** documentazione; nessuna modifica al modello in questa revisione.

### Follow-up review PR #30 — rifiniture API di configurazione (issue #16)
**Decisione:** Quattro rifiniture emerse dalla seconda passata di review della PR #30:
1. **`shells=[]` è ammesso e documentato:** senza gusci espliciti il "guscio esterno" implicito coincide con il limite orizzontale del mondo (`min(width/2, depth/2)`); le isole possono quindi occupare qualsiasi punto entro i confini. `gusci_fuori_mondo` restituisce lista vuota (nessun guscio esplicito può uscire).
2. **`shells` e `guides_visible` keyword-only** in `World.__init__`: la forma posizionale legacy `(width, depth, radius, ...)` non viene più reinterpretata silenziosamente (il terzo posizionale era il raggio pre-PR); un errore di tipo esplicito sostituisce l'ambiguità.
3. **Check `isinstance(shells, (list, tuple))`** in `World.__init__` e `aggiorna_configurazione`: un valore scalare produce un TypeError di dominio ("shells deve essere una lista di raggi") invece del grezzo `'float' object is not iterable`.
4. **Ordine di validazione:** il conflitto tra le forme del nucleo (`nucleo=` vs `radius=`/`collision_enabled=`) è verificato **dopo** la validazione di width/depth/shells/guides, così gli errori sui campi di base hanno priorità sugli errori di forma del nucleo.

**Impatto:** 4 test nuovi (totale 142), coverage 100%; nessuna modifica allo schema JSON.

---

## ⚠️ Da Definire

### Rescaling alla modifica delle dimensioni del mondo (futuro, issue #16)
**Problema:** quando cambiano `width`/`depth`, le posizioni esistenti e i gusci possono non essere più coerenti con il nuovo mondo. Oggi `gusci_fuori_mondo` + `aggiorna_configurazione` **rifiutano** la modifica se qualche guscio eccede il mondo (vincolo valido finché il rescaling non esiste).

**Decisione:** ⏳ Da implementare in futuro — concetto già definito: quando cambiano le dimensioni del mondo, il master può attivare (opzionale, "se selezionata") un **rescaling** che adegua:
- i **gusci concentrici**: entità puramente grafiche/confini → basta riscalare i raggi proporzionalmente alle nuove dimensioni;
- le **posizioni delle isole** e i loro **spostamenti base**: riscalati proporzionalmente insieme alle nuove dimensioni, così la geometria relativa resta coerente.

Il rescaling è un'operazione esplicita scelta dal master (non automatica): se non selezionata, le posizioni esistenti restano invariate. In caso di rescaling i limiti attuali (`gusci_fuori_mondo`) **non si applicano** per quell'occasione: il rescaling adegua la geometria invece di rifiutarla. L'implementazione concreta (es. `rescale_configurazione`) è rimandata a quando servirà; nel frattempo il controllo `gusci_fuori_mondo` copre il caso limite del mondo rimpicciolito.

### Rendering SVG delle Proiezioni (Issue #05 / GitHub #18)
**Problema:** Come implementare tecnicamente le due proiezioni ortogonali sincronizzate (frontale X/Y, dall'alto X/Z) con Flet?  
**Opzioni da valutare:**
- **Componenti CustomPaint/Flet Canvas:** disegno diretto su canvas Flet.
- **SVG generato e renderizzato:** generazione SVG per vista, aggiornata a ogni turno.

**Decisione:** ⏳ Da definire in Issue #18 (Proiezioni)  
**Note:** I requisiti funzionali sono chiari (D2); resta la scelta implementativa di rendering.

---

## Decisioni Future

Le decisioni contrassegnate con ⚠️ devono essere risolte prima dell'implementazione delle rispettive issue. Ogni decisione deve:
1. Essere discussa nel contesto specifico (issue correlata)
2. Avere una motivazione chiara documentata
3. Considerare trade-off tra semplicità, performance e funzionalità

---

## Revision History

| Versione | Data | Autore | Cambiamenti |
|----------|------|--------|-------------|
| 1.0 | 2026-12-13 | - | Creazione iniziale - decisioni confermate + da definire |
| 2.0 | 2026-12-28 | - | Issue #27: stack Flet (D3), modello 3D (D1), movimento per asse (D4), collisioni all'arrivo (D5), deviazione (D6), nucleo (D7), fasci (D9), schema D10; riferimenti issue corretti |
| 2.1 | 2026-12-28 | - | Review PR #28: aggiunte voci esplicite D2/D8/D11; precisazione versione schema D10 = 2.0.0 (breaking change vs 1.1.0) |
| 2.2 | 2026-12-28 | - | Issue #15 completata: rifacimento modello 3D (D1) + schema persistenza v2.0.0 (D10); registrate le 4 scelte implementative del rework |
| 2.3 | 2026-12-28 | - | Issue #16 implementata: entità concreta `Nucleo` (D7), API atomica `aggiorna_configurazione`, ricostruzione `world_from_dict`; registrate le 3 scelte implementative della configurazione |
| 2.4 | 2026-12-28 | - | Issue #16 follow-up review: convenzione coordinate (mondo centrato nell'origine, confini X/Z inclusivi), controlli su isole in `aggiorna_configurazione` (`isole_fuori_mondo`), regola futura nucleo-primo-elemento; nota collisioni nucleo lasciata su issue #21 |
| 2.5 | 2026-12-28 | - | Issue #16 review: precisata la regola nucleo-primo-elemento (riferimento esplicito alla lista `islands`, che oggi contiene solo isole); aggiunto il concetto di rescaling opzionale alla modifica di width/depth (gusci grafici + posizioni/spostamenti isole), senza funzione `guscio_fuori_mondo` |
| 2.6 | 2026-12-28 | - | Issue #16 review: rimosso `isole_fuori_mondo`, aggiunta `gusci_fuori_mondo` (criterio `R > min(width/2, depth/2)`) usata da `aggiorna_configurazione` per rifiutare mondi troppo piccoli per i gusci; definite a livello documentale la meccanica dei gusci per #20 (`overtaking_limit` None|50|100, default 50 tranne esterno=100, `bypass_guscio`, raggio isola = metà diagonale, futura classe `Guscio`); default `width == depth` (mondo quadrato in pianta); concetto di rescaling spostato tra le cose da fare in futuro |
| 2.7 | 2026-12-29 | - | Issue #16 review (seconda passata): `shells=[]` ammesso con guscio esterno implicito = limite del mondo; `shells`/`guides_visible` keyword-only in `World.__init__`; check `isinstance` su `shells` con messaggio di dominio; conflitto nucleo-vs-legacy rinviato dopo la validazione dei campi di base; typo docstring corretto |