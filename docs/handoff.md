# Handoff Document - Atlante delle Isole (MVP)

Questo documento descrive lo stato corrente del progetto **Atlante delle Isole** per handoff a team esterni o future sessioni di sviluppo.

---

## Panoramica Progetto

- **Nome:** Atlante delle Isole (MVP)
- **Scopo:** Gioco di simulazione in cui isole si muovono attraverso un mondo strutturato a gusci concentrici
- **Stack Tecnologico:** Python 3.x standard library + JEV per rendering grafico
- **Persistenza:** JSON con schema versionato (`version` field nel file)
- **Test Framework:** pytest + coverage (target >80%)

---

## Stato Repository

### File Creati Wave 1 ✅
- `AGENTS.md` - Istruzioni per gli agenti OpenCode (conventions, workflow, issue tracking)
- `docs/product-spec.md` - Specifica prodotto approvata (fonte di verità per requisiti funzionali)

### File Creati Wave 2 (in corso) 🚧
- `docs/decisions.md` - Decisioni architetturali confermate e da definire ✅ **CREATO**
- `docs/handoff.md` - Handoff document (Wave 2) ✅ **CREATO**

### Cartelle Principali
```
divinuim-world-management/
├── AGENTS.md              # Istruzioni agenti (Wave 1)
├── docs/
│   ├── product-spec.md    # Specifica prodotto (Wave 1)
│   ├── decisions.md       # Decisioni architetturali (Wave 2) ✅
│   └── handoff.md         # Handoff document (Wave 2) ✅
├── src/                   # Codice sorgente principale
│   ├── models/            # Dataclass per modelli (vuoto - da implementare)
│   ├── game/              # Logica di gioco (vuota - da implementare)
│   └── ui/                # Interfaccia utente e rendering JEV (vuota - da implementare)
├── tests/                 # Test suite pytest (da implementare con TDD)
├── data/                  # File JSON persistiti (schema versionato)
├── pyproject.toml         # Configurazione progetto + dipendenze
└── README.md              # Documentazione pubblica
```

---

## Stato delle Issue

| Issue (GitHub) | Issue (Locale) | Titolo | Stato | Note |
|-----------------|----------------|--------|-------|------|
| #15 | #02 | Modello mondo e isole | ❌ **NON IMPLEMENTATA** (da iniziare) | Fondamentale - base per tutto il resto |
| #16 | #03 | Configurazione mondo e nucleo | ⏳ DA DEFINIRE | Dipende da completamento #15/#02 |
| #17 | #04 | Creazione e modifica delle isole | ⏳ DA DEFINIRE | UI: inserimento e modifica |
| #18 | #05 | Proiezioni sincronizzate della mappa | ⚠️ DA DEFINIRE | Requisito architetturale chiave |
| #19 | #06 | Avanzamento del turno e casualità con seed | ⏳ DA DEFINIRE | Dipende da #15/#02, #17/#04 |
| #20 | #07 | Vincoli dei gusci e passaggio ai bordi | ⚠️ DA DEFINIRE | Specifica comportamento da definire |
| #21 | #08 | Collisioni e deviazione delle isole | ⚠️ DA DEFINIRE | Gestisce edge case movimento |
| #22 | #09 | Fasci grafici attorno alle sagome | ⚠️ DA DEFINIRE | Feature grafica opzionale MVP |
| #23 | #10 | Storico e linea del tempo in sola lettura | ⏳ DA DEFINIRE | Dipende da #17/#04, #21/#08, #22/#09 |
| #24 | #11 | Salvataggio, apertura e scambio del mondo | ⏳ DA DEFINIRE | Necessario per salvataggio stato |
| - | #12 | Verifica dei flussi MVP su Windows | ✅ IN PROGRESS | Coverage target >80% (da implementare) |

---

## Lavoro Verificato

**Nessuno.** Questo è un MVP fresh start - Wave 1 ha creato solo documentazione (AGENTS.md, product-spec.md). Il codice sorgente `src/` è vuoto e deve essere implementato partendo da Issue #15/#02.

---

## Blocchi Identificati

### 🔴 Blocco Critico: Issue #15/#02 non implementata
**Descrizione:** `src/` è completamente vuoto, nessun modello del mondo o delle isole definito.  
**Impatto:** Impossibile procedere con qualsiasi altra issue senza prima definire la struttura dati fondamentale.  
**Azione Richiesta:** Implementare Issue #15/#02 "Modello del mondo e delle isole" come priorità assoluta.

### 🟡 Punti Aperti
- **Vincoli gusci e bordi (#07):** Specifica comportamento da definire prima dell'implementazione
- **Fasci grafici (#09):** Requisito funzionale da specificare prima dell'implementazione

---

## Prossimo Lavoro

### Priorità Assoluta: Issue #15/#02 "Modello del mondo e delle isole"

**Obiettivi:**
1. Creare dataclass `Mondo` con:
   - Coordinate (x, y)
   - Dimensioni (raggio esterno, gusci concentrici)
   - Metodi di validazione
   
2. Definire struttura `Isola` con:
   - ID univoco
   - Nome
   - Posizione (x, y)
   - Raggio
   - Seed deterministico (intero positivo obbligatorio)

3. Implementare persistenza JSON con schema versionato:
   ```json
   {
     "version": "1.0",
     "timestamp": "ISO_TIMESTAMP",
     "schema": {...},
     "data": {...}
   }
   ```

**Conventions da Rispettare:**
- ✅ Dataclass con `frozen=True` dove possibile
- ✅ Metodi `__post_init__` per validazione e calcolo lazy
- ✅ Docstring chiare per ogni attributo
- ✅ Test TDD (Red-Green) prima di implementare codice

**Comandi Utili:**
```bash
# Verifica stato test suite
pytest tests/ --collect-only

# Esegui coverage target >80%
coverage run -m pytest tests/
coverage report

# Struttura progetto attesa
ls -la src/  # Deve essere vuoto all'inizio
```

---

## Istruzioni per Future Sessioni

### 1. Leggi la Documentazione Prima di Iniziare
- **docs/product-spec.md** - Fonte di verità per tutti i requisiti funzionali
- **AGENTS.md** - Conventions, workflow e issue tracking
- **docs/decisions.md** - Decisioni architetturali prese (confermate e da definire)

### 2. Ordine di Implementazione
Issue #01 deve essere completata **prima** di procedere a Issue #02+.  
Non saltare step: la struttura dati fondamentale è prerequisito per tutto il resto.

### 3. Rispettare Conventions AGENTS.md
- Dataclass con `frozen=True` e `__post_init__`
- pytest come framework di test principale
- JSON schema versionato (`version` field obbligatorio)
- TDD rigoroso: mai implementare senza test corrispondenti

### 4. Documentazione Decisioni Non Ovvie
Qualsiasi decisione architetturale non immediatamente evidente deve essere registrata in `docs/decisions.md`.

---

## Comandi Utili

```bash
# Verifica stato test suite
pytest tests/ --collect-only

# Esegui coverage target >80%
coverage run -m pytest tests/
coverage report

# Struttura progetto attesa (src vuoto all'inizio)
ls -la src/

# Leggi specifica prodotto prima di iniziare
cat docs/product-spec.md

# Leggi decisioni architetturali
cat docs/decisions.md
```

---

## Revision History

| Versione | Data | Autore | Cambiamenti |
|----------|------|--------|-------------|
| 1.0 | 2026-12-13 | - | Creazione iniziale - Wave 2 completato (decisions.md, handoff.md) |
