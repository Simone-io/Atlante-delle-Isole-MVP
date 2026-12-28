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
2. **Controlli su isole in configurazione:** un mondo corretto ma troppo piccolo può rendere non valide le posizioni di isole esistenti. Nuova funzione `isole_fuori_mondo(isole, world)` che restituisce i nomi fuori confine (ordine preservato, deterministico); `aggiorna_configurazione` accetta il parametro opzionale `isole` e rifiuta l'aggiornamento (stessa atomicità) se qualche isola risulterebbe fuori dal nuovo mondo.

**Regola futura — nucleo come primo elemento nella lista `islands`:** lo schema D10 tiene il nucleo nei `settings` (flat) e la lista `islands` contiene **solo isole**, quindi oggi la regola non ha effetto. Se in futuro il nucleo venisse modellato come entità dentro una lista di entità (es. per unificare creazione/posizione/persistenza), occuperebbe la **prima posizione** della lista `islands` — sia in ordine di creazione sia in posizione — per precedenza su tutte le altre entità (coerente con la precedenza sulle collisioni, vedi nota issue #21).

**Concetto di rescaling alla modifica delle dimensioni del mondo:** quando cambiano `width`/`depth`, il master può attivare (opzionale, "se selezionata") un **rescaling** che adegua:
- i **gusci concentrici**: sono entità puramente grafiche/confini, quindi basta riscalare i raggi proporzionalmente alle nuove dimensioni — per questo **non serve una funzione `guscio_fuori_mondo`** (un guscio non può "uscire" dal mondo: definisce il mondo stesso);
- le **posizioni delle isole** e i loro **spostamenti base**: vengono riscalati proporzionalmente insieme alle nuove dimensioni, così la geometria relativa del mondo resta coerente.

Il rescaling è un'operazione esplicita scelta dal master (non automatica): se non selezionata, le posizioni esistenti restano invariate e `isole_fuori_mondo` segnala eventuali isole fuori confine (meccanismo già implementato). L'implementazione concreta della funzione di rescaling (es. `rescale_configurazione`) è rimandata a quando servirà: finché non esiste, il controllo `isole_fuori_mondo` copre il caso limite del mondo rimpicciolito.

**Impatto:** 12 test nuovi (totale 136), coverage 100%.

---

## ⚠️ Da Definire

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