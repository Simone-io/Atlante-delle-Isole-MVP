# Atlante delle Isole - Istruzioni per gli Agenti OpenCode

## Panoramica del Progetto

**Atlante delle Isole (MVP)** è un gioco di simulazione in cui isole si muovono attraverso un mondo strutturato a gusci concentrici. L'obiettivo è implementare un MVP funzionante usando **Python standard library + JEV per la grafica**, senza dipendenze esterne oltre quelle del sistema.

Lo scopo è creare una simulazione deterministica (seed-based) dove le isole seguono percorsi, gestiscono collisioni e vengono persistiti in JSON con schema versionato.

---

## Struttura Repository

```
divinuim-world-management/
├── AGENTS.md              # Questo file - istruzioni per gli agenti
├── docs/
│   ├── product-spec.md    # Specifica prodotto approvata (fonte di verità)
│   └── ...                # Documentazione aggiuntiva
├── src/                   # Codice sorgente principale
│   ├── models/            # Dataclass per modelli (Mondo, Isola, ecc.)
│   ├── game/              # Logica di gioco (movimento, collisioni)
│   └── ui/                # Interfaccia utente e rendering JEV
├── tests/                 # Test suite pytest
├── data/                  # File JSON persistiti (schema versionato)
├── pyproject.toml         # Configurazione progetto + dipendenze
└── README.md              # Documentazione pubblica
```

---

## Stack Tecnologico

- **Linguaggio:** Python 3.x (standard library only)
- **Grafica:** JEV (Java Edition Viewer - wrapper per rendering)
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
- `version`: stringa semantica (es. `"1.0.0"`)
- `timestamp`: ISO timestamp del salvataggio
- `schema`: descrizione dello schema corrente

Esempio:
```json
{
  "version": "1.0.0",
  "timestamp": "2026-12-13T10:30:00Z",
  "schema": {
    "world": {"radius_outer": 500, "shells": [10, 20, 30]},
    "islands": [{"id": "i1", "nome": "Isola A", ...}]
  },
  "data": {...}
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
- Aggiorna README.md se necessario (vedi [issue #26](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/26))

---

## Issue e Priorità

### Mappatura GitHub → Locale

GitHub usa numerazione sequenziale (#15-#26), il repo locale usa numerazione logica (#02-#12):

| GitHub | Locale | ID | Titolo | Stato | Priorità | Note |
|--------|--------|----|--------|-------|----------|------|
| #15 | #02 | Modello del mondo e delle isole | ❌ TODO | Alta | Fondamentale - base per tutto il resto |
| #16 | #03 | Configurazione del mondo e del nucleo | ⏳ DA DEFINIRE | Alta | Dipende da #02 |
| #17 | #04 | Creazione e modifica delle isole | ⏳ DA DEFINIRE | Alta | UI: inserimento e modifica |
| #18 | #05 | Proiezioni sincronizzate della mappa | ⚠️ DA DEFINIRE | Alta | Rendering: viste frontale e dall'alto |
| #19 | #06 | Avanzamento del turno e casualità con seed | ⏳ DA DEFINIRE | Alta | Dipende da #02, #04 |
| #20 | #07 | Vincoli dei gusci e passaggio ai bordi | ⚠️ DA DEFINIRE | Media | Dipende da #05, #06, #03 |
| #21 | #08 | Collisioni e deviazione delle isole | ⚠️ DA DEFINIRE | Media | Gestisce edge case movimento |
| #22 | #09 | Fasci grafici attorno alle sagome | ⚠️ DA DEFINIRE | Bassa | Feature grafica opzionale MVP |
| #23 | #10 | Storico e linea del tempo in sola lettura | ⏳ DA DEFINIRE | Alta | Dipende da #04, #07, #08, #09 |
| #24 | #11 | Salvataggio, apertura e scambio del mondo | ⏳ DA DEFINIRE | Alta | Necessario per salvataggio stato |
| - | #12 | Verifica dei flussi MVP su Windows | ✅ IN PROGRESS | Bassa | Coverage target >80% (da implementare) |

### Stati:
- ✅ **DONE**: Completato
- ❌ **TODO**: Da implementare  
- ⚠️ **DA DEFINIRE**: Requisito funzionale da specificare prima dell'implementazione

---

## Risorse e Riferimenti

- **Specifica Prodotto:** `docs/product-spec.md` - fonte di verità per tutti i requisiti funzionali
- **README:** `README.md` - documentazione pubblica, aggiornare con issue #12
- **pyproject.toml:** Configurazione progetto, dipendenze (solo JEV + pytest)

---

## Comandi Utili

```bash
# Esegui test suite completa
pytest tests/

# Verifica coverage (>80% target)
coverage run -m pytest tests/
coverage report

# Lancia il gioco (quando UI/Rendering pronti)
python src/game/main.py

# Salva stato mondo in JSON
python src/persistence/save_world.py --world <id> --output data/world.json
```

---

## Note Importanti

- **Nessuna dipendenza esterna oltre JEV:** Non aggiungere librerie non necessarie
- **Determinismo è cruciale:** Usare `random.Random(seed)` con seed intero positivo obbligatorio
- **JSON schema versionato:** Ogni modifica allo schema deve incrementare la versione
- **TDD rigoroso:** Mai implementare senza test corrispondenti
