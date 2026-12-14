# Decisioni Architetturali - Atlante delle Isole

Questo documento registra le decisioni architetturali prese durante lo sviluppo del progetto **Atlante delle Isole (MVP)**, distinguendo tra quelle già confermate e quelle ancora da definire.

---

## ✅ Confermate

### Stack Tecnologico
**Decisione:** Python 3.x standard library + JEV per rendering grafico  
**Motivazione:** Minimizzare dipendenze esterne, mantenere portabilità e semplicità di deployment. Niente `pip install` aggiuntive oltre a JEV.  
**Impatto:** Codice più leggero, meno problemi di ambiente, facile da distribuire.

### Persistenza Dati
**Decisione:** Formato JSON con schema versionato  
**Motivazione:** Leggibilità umana, facile debug, compatibilità cross-platform, supporta import/export semplice.  
**Schema:** File locale per mondo con campo `"version": "1.0"` obbligatorio.  
**Impatto:** Salvataggio stato mondo persistente anche senza server, valido per backup e trasferimento dati.

### Determinismo
**Decisione:** `random.Random(seed)` per ogni isola (non globale)  
**Motivazione:** Garantisce che lo stesso seed produca sempre la stessa sequenza di eventi, fondamentale per debug e replay.  
**Vincolo:** Seed intero positivo obbligatorio per ogni isola.  
**Impatto:** Stesso stato iniziale → stessa sequenza deterministica, riproducibile in qualsiasi momento.

---

## ⚠️ Da Definire

### Deviazione Isole (Issue #07)
**Problema:** Come calcolare percorso più breve aggirando ostacoli quando un'isola deve deviare dal suo percorso?  
**Opzioni da valutare:**
- **A\* (A-Star):** Algoritmo di ricerca del percorso ottimo, funziona bene su griglie e mappe con ostacoli.
- **Dijkstra:** Alternativa a A*, garantisce ottimalità ma meno efficiente per percorsi singoli.
- **Voronoi:** Genera regioni basate sulla distanza dai punti, utile per pattern di movimento complesso.
- **Algoritmi geometrici:** Approccio basato su triangolazioni e intersezioni di segmenti.

**Decisione:** ⏳ Da definire in Issue #07 (Collisioni)  
**Note:** La scelta dipenderà dalla struttura del mondo (griglia vs continuo) e dalle performance richieste.

---

### Tracciamento Fasci Grafici (Issue #08)
**Problema:** Come disegnare raggi dal nucleo alle isole per visualizzare connessioni o aree di influenza?  
**Opzioni da valutare:**
- **Raycasting:** Algoritmo che traccia raggi attraverso la mappa, utile per rendering 3D.
- **Linee geometriche semplici:** Segmenti lineari diretti tra punti, implementazione minima.
- **Algoritmi di tracciamento:** Approcci più complessi per curve o percorsi ottimali.

**Decisione:** ⏳ Da definire in Issue #08 (Fasci grafici)  
**Note:** Per MVP si consiglia approccio minimale (linee geometriche) per ridurre complessità.

---

### Gestione Collisioni (Issue #04)
**Problema:** Qual è la priorità tra isole quando occupano la stessa posizione nello spazio?  
**Opzioni da valutare:**
- **FIFO (First In First Out):** Isola creata prima ha priorità, mantiene ordine temporale.
- **Volume maggiore:** Isola con raggio più grande prevale, logica intuitiva per "occupazione spaziale".
- **Seed più basso:** Isola con seed numerico inferiore ha priorità, deterministico ma arbitrario.

**Decisione:** ⏳ Da definire in Issue #04 (Collisioni)  
**Note:** FIFO è la scelta più semplice e prevedibile; volume maggiore è più intuitiva per gameplay.

---

### Formato Turn History (Issue #05)
**Problema:** Come serializzare la cronologia dei turni nel file JSON persistente?  
**Opzioni da valutare:**
- **Lista di dict semplici:** `[{ "turn": 1, "state": {...} }, ...]` - leggibile, facile da parseare.
- **Oggetti complessi JSON:** Strutture nidificate con metadati aggiuntivi (timestamp, eventi).

**Decisione:** ⏳ Da definire in Issue #05 (Persistenza)  
**Note:** Per MVP si consiglia lista di dict semplici per mantenere leggibilità e facilità di debug.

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
