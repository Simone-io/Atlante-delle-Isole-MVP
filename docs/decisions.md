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