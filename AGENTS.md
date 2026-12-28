# Atlante delle Isole - Istruzioni per gli Agenti OpenCode

## Panoramica del Progetto

**Atlante delle Isole (MVP)** è un gioco di simulazione in cui isole si muovono attraverso un mondo tridimensionale strutturato a gusci concentrici. L'obiettivo è implementare un MVP funzionante usando **Python 3.10+ con framework Flet per la grafica** (decisione D3, issue #27).

Lo scopo è creare una simulazione deterministica (seed-based) dove le isole seguono percorsi, gestiscono collisioni e vengono persistiti in JSON con schema versionato.

---

## Struttura Repository

```
Atlante-delle-Isole-MVP/
├── AGENTS.md              # Questo file - istruzioni per gli agenti
├── docs/
│   ├── product-spec.md    # Specifica prodotto approvata (fonte di verità, v2.0.0)
│   ├── decisions.md       # Decisioni architetturali
│   ├── handoff.md         # Handoff document
│   └── plans/             # Design doc e piani
├── src/                   # Codice sorgente principale
│   ├── world.py           # Modello World e Isola (da rifare in 3D, issue #27 D1)
│   └── persistence/       # Salvataggio/caricamento JSON con schema versionato
├── tests/                 # Test suite pytest
└── README.md              # Documentazione pubblica
```

---

## Stack Tecnologico

- **Linguaggio:** Python 3.10+
- **Framework UI:** Flet (web-based desktop app per Windows) — decisione D3, issue #27
- **Rendering:** SVG/Canvas per le due proiezioni ortogonali sincronizzate (frontale X/Y, dall'alto X/Z)
- **Persistenza:** JSON con schema versionato (`version` field nel file)
- **Test:** pytest + coverage (>80% target)
- **Tipizzazione:** dataclass (Python stdlib `dataclasses`)

---

## Conventions

### Modelli e Dati

Tutti i modelli di dominio usano **dataclass** con:
- Attributi immutabili dove possibile (`field(init=False)` per calcoli derivati)
- Metodi `__post_init__` per validazione e calcolo lazy
- Documentazione docstring chiara per ogni attributo

Esempio:
```python
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Isola:
    id: str
    nome: str
    x: float
    y: float
    raggio: float
    seed: int = field(default_factory=lambda: 42)
```

### Persistenza JSON

File di stato mondo devono includere:
- `version`: stringa semantica (es. `"2.0.0"` per lo schema D10)
- Schema del design doc (D10, issue #27): `settings` + `current_turn` + `islands` + `turn_history`

Esempio (schema approvato dalla decisione D10, issue #27; breaking change rispetto allo schema attuale `SCHEMA_VERSION = "1.1.0"` in `src/persistence/world.py` → target versione **2.0.0**):
```json
{
  "version": "2.0.0",
  "settings": {
    "width": 1000,
    "depth": 1000,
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

### Test

- **pytest** come framework di test principale
- Nome file: `test_*.py` nella cartella `tests/`
- Target coverage: >80% (usare `coverage run -m pytest`)
- Ogni test deve targettare una specifica failure mode

---

## Workflow di Sviluppo

### 1. Analisi

Prima di implementare qualsiasi feature:
- Leggi **docs/product-spec.md** per i requisiti funzionali
- Leggi il body della issue E **anche i suoi commenti**: le correzioni ai requisiti (es. decisioni D1–D11 della issue #27) possono arrivare solo nei commenti
- Identifica la failure mode da coprire (es. "cosa succede se due isole occupano stessa posizione?")
- Controlla issue correlate in `src/` o `tests/`

### 2. Implementazione

- Crea test **prima** del codice (TDD Red-Green)
- Implementa solo il minimo necessario per far passare i test
- Non fare refactoring o fix adiacenti durante la fase green
- Mantieni le funzioni piccole e focalizzate su un singolo concetto

### 3. Test

- Esegui `pytest` dopo ogni modifica significativa
- Verifica coverage con `coverage run -m pytest`
- Assicurati che i test coprano:
  - Casi normali (happy path)
  - Boundary conditions (valori limite, nulli, vuoti)
  - Error handling (input invalidi, stati inconsistenti)

### 4. Handoff

Prima di passare al prossimo step o a un altro agente:
- I test devono essere green
- Il codice deve seguire le conventions definite qui
- Documenta eventuali decisioni architetturali non ovvie nel codice (commenti brevi)
- Aggiorna README.md se necessario (vedi [issue #25](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/25))

---

## Issue e Priorità

### Mappatura GitHub → Locale

GitHub usa numerazione sequenziale (#15-#25), il repo locale usa numerazione logica (#02-#12):

| GitHub | Locale | ID | Titolo | Stato | Priorità | Note |
|--------|--------|----|--------|-------|----------|------|
| #15 | #02 | Modello del mondo e delle isole | 🔄 RIAPERTA | Alta | Fondamentale - modello 2D errato, va rifatto in 3D (issue #27, D1) |
| #16 | #03 | Configurazione del mondo e del nucleo | ❌ TODO | Alta | Dipende da #02; aggiungere nucleo allo schema (D7) |
| #17 | #04 | Creazione e modifica delle isole | ❌ TODO | Alta | UI: inserimento e modifica |
| #18 | #05 | Proiezioni sincronizzate della mappa | ⚠️ DA DEFINIRE | Alta | Due proiezioni ortogonali X/Y + X/Z (D2) |
| #19 | #06 | Avanzamento del turno e casualità con seed | ❌ TODO | Alta | Turni discreti, spostamento per asse base±variazione (D4) |
| #20 | #07 | Vincoli dei gusci e passaggio ai bordi | ⚠️ DA DEFINIRE | Media | Wrap orizzontale solo X/Z, verticale bloccata (D4) |
| #21 | #08 | Collisioni e deviazione delle isole | ⚠️ DA DEFINIRE | Media | Verifica solo all'arrivo; deviazione minore→maggiore (D5, D6) |
| #22 | #09 | Fasci grafici attorno alle sagome | ⚠️ DA DEFINIRE | Bassa | Stato unico di blocco con gap grigio interrotto (D9) |
| #23 | #10 | Storico e linea del tempo in sola lettura | ❌ TODO | Alta | Dipende da #04, #07, #08, #09 |
| #24 | #11 | Salvataggio, apertura e scambio del mondo | ❌ TODO | Alta | Schema D10 senza obstacles statici |
| #25 | #12 | Verifica dei flussi MVP su Windows | ✅ IN PROGRESS | Bassa | Coverage target >80% (da implementare) |

> **⚠️ Issue ombrello [#27](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/27):** contiene le decisioni di riconciliazione D1–D11 tra il design doc (07/12, fonte corretta per il modello di dominio) e il second brain (13/12). Le correzioni ai requisiti sono anche nei **commenti** delle issue.

### Stati:
- ✅ **DONE**: Completato
- ❌ **TODO**: Da implementare  
- ⚠️ **DA DEFINIRE**: Requisito funzionale da specificare prima dell'implementazione

---

## Risorse e Riferimenti

- **Specifica Prodotto:** `docs/product-spec.md` - fonte di verità per tutti i requisiti funzionali (v2.0.0, riconciliata con #27)
- **Design doc:** `docs/plans/2026-12-07-Atlante-delle-Isole-MVP-design.md` - fonte corretta per il modello di dominio (mondo 3D + due proiezioni ortogonali)
- **Issue ombrello #27:** decisioni di riconciliazione D1–D11 (anche nei commenti delle issue)
- **README:** `README.md` - documentazione pubblica, aggiornare con issue #25/#12

---

## Comandi Utili

```bash
# Esegui test suite completa
pytest tests/

# Verifica coverage (>80% target)
coverage run -m pytest tests/
coverage report

# Lancia il gioco (quando UI Flet pronta)
python -m src.main

# Salva/carica stato mondo in JSON (API: save_world/load_world in src/persistence/world.py)
```

---

## Note Importanti

- **Stack Flet:** Python 3.10+ con framework Flet (decisione D3, issue #27); non aggiungere librerie non necessarie
- **Determinismo è cruciale:** Usare `random.Random(seed)` con seed intero positivo obbligatorio
- **JSON schema versionato:** Ogni modifica allo schema deve incrementare la versione; schema attuale = D10 (senza obstacles statici)
- **TDD rigoroso:** Mai implementare senza test corrispondenti
