# Handoff Document - Atlante delle Isole (MVP)

Questo documento descrive lo stato corrente del progetto **Atlante delle Isole** per handoff a team esterni o future sessioni di sviluppo.

---

## Panoramica Progetto

- **Nome:** Atlante delle Isole (MVP)
- **Scopo:** Applicazione desktop per Windows in cui un master TTRPG configura un mondo 3D di isole fluttuanti, lo fa avanzare turno per turno e consulta gli stati precedenti
- **Stack Tecnologico:** Python 3.10+ con framework **Flet** (decisione D3, issue #27); rendering 2D via SVG/Canvas per le proiezioni sincronizzate
- **Persistenza:** JSON con schema versionato (`version` field nel file)
- **Test Framework:** pytest + coverage (target >80%)

> **⚠️ Riconciliazione requisiti (issue [#27](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/27), 2026-12-28):** il design doc del 2026-12-07 (`docs/plans/2026-12-07-Atlante-delle-Isole-MVP-design.md`) è la fonte corretta per il modello di dominio (mondo 3D + due proiezioni ortogonali). Le decisioni D1–D11 sono in #27 e in `docs/decisions.md`. **Leggere anche i commenti delle issue**, non solo i body.

---

## Stato Repository

### File esistenti
- `AGENTS.md` - Istruzioni per gli agenti OpenCode (conventions, workflow, issue tracking)
- `README.md` - Documentazione pubblica
- `create-issues.sh` - Script di allineamento/creazione issue su GitHub
- `.github/ISSUES.md` - Tracker issues locale
- `docs/product-spec.md` - Specifica prodotto v2.0.0 (fonte di verità, riconciliata con #27)
- `docs/decisions.md` - Decisioni architetturali
- `docs/plans/2026-12-07-Atlante-delle-Isole-MVP-design.md` - Design doc approvato (fonte per il modello di dominio)
- `src/world.py` - Modello `World` 3D e `Isola` (dataclass frozen, validazione in `__post_init__`) — **✅ rifatto in 3D** (issue #15 completata, D1)
- `src/persistence/world.py` - `save_world`/`load_world` con schema v2.0.0 flat (D10) — **✅ allineato**
- `tests/test_world.py` - Test suite (80 test, coverage 100%)

### Cartelle Principali
```
Atlante-delle-Isole-MVP/
├── AGENTS.md              # Istruzioni agenti
├── README.md              # Documentazione pubblica
├── create-issues.sh       # Script issue GitHub
├── .github/ISSUES.md      # Tracker issues locale
├── docs/
│   ├── product-spec.md    # Specifica prodotto (fonte di verità)
│   ├── decisions.md       # Decisioni architetturali
│   └── plans/             # Design doc e piani
├── src/                   # Codice sorgente Python
│   ├── world.py           # Modello mondo/isole (da rifare in 3D)
│   └── persistence/       # Salvataggio/caricamento JSON
└── tests/                 # Test suite pytest
```

---

## Stato delle Issue

| Issue (GitHub) | Issue (Locale) | Titolo | Stato | Note |
|-----------------|----------------|--------|-------|------|
| #15 | #02 | Modello mondo e isole | ✅ **DONE** | Rifatto in 3D (D1): World/Isola + schema persistenza v2.0.0 (D10), 80 test coverage 100% |
| #16 | #03 | Configurazione mondo e nucleo | ❌ TODO | Dipende da #15/#02; aggiungere nucleo allo schema (D7) |
| #17 | #04 | Creazione e modifica delle isole | ❌ TODO | UI: inserimento e modifica |
| #18 | #05 | Proiezioni sincronizzate della mappa | ⚠️ DA DEFINIRE | Due proiezioni ortogonali X/Y + X/Z (D2); ripristinata in product-spec |
| #19 | #06 | Avanzamento del turno e casualità con seed | ❌ TODO | Turni discreti, spostamento per asse base±variazione (D4) |
| #20 | #07 | Vincoli dei gusci e passaggio ai bordi | ⚠️ DA DEFINIRE | Wrap orizzontale solo X/Z, verticale bloccata (D4) |
| #21 | #08 | Collisioni e deviazione delle isole | ⚠️ DA DEFINIRE | Verifica solo all'arrivo; deviazione minore→maggiore (D5, D6) |
| #22 | #09 | Fasci grafici attorno alle sagome | ⚠️ DA DEFINIRE | Stato unico di blocco con gap grigio interrotto (D9) |
| #23 | #10 | Storico e linea del tempo in sola lettura | ❌ TODO | Dipende da #17/#04, #20/#07, #21/#08, #22/#09 |
| #24 | #11 | Salvataggio, apertura e scambio del mondo | ❌ TODO | Schema D10 senza obstacles statici |
| #25 | #12 | Verifica dei flussi MVP su Windows | ✅ IN PROGRESS | Coverage target >80% (da implementare) |

---

## Lavoro Verificato

- **PR #26 (mergeata 2026-12-27):** modello `World`/`Isola` + persistenza JSON + test suite (77 test, coverage 100%). Il modello era 2D circolare (`radius_outer`, gusci `[x,y]`, velocità/direzione angolare): errato rispetto al design doc.
- **Issue #27 (riconciliazione requisiti):** decisioni D1–D11 definite; correzioni documentali applicate (product-spec v2.0.0, ISSUES.md, handoff.md, README.md, decisions.md, create-issues.sh, AGENTS.md).
- **Rifacimento modello 3D (issue #15, post-#27):** `src/world.py` riscritto con modello 3D (`World`: width/depth, radius nucleo 47, shells [115,205,285], collision_enabled, guides_visible; `Isola`: posizione XYZ, dimensioni L/H/D, spostamento base per asse ± variazione max opzionale, seed, guscio, ordine di creazione — rimossi `id`, `raggio`, `velocita`/`direzione` e seed del mondo); `src/persistence/world.py` riscritto con schema v2.0.0 flat D10 (`settings` + `current_turn` + `islands` + `turn_history`, senza obstacles; i file 1.x vengono rifiutati); `determina_guscio` adattato alla distanza 3D dall'origine. Test suite riscritta: 80 test, coverage 100%.

---

## Blocchi Identificati

### ✅ Blocco Critico Risolto: modello 3D (#15/#02)
**Descrizione:** `src/world.py` implementava il modello 2D sbagliato (radius_outer + gusci [x,y]). Il design doc richiede mondo 3D con width/depth, isole XYZ + L/H/D.
**Esito:** rifatto in 3D secondo D1/D10 (issue #27) con TDD: `src/world.py`, `src/persistence/world.py` (schema v2.0.0) e `tests/test_world.py` (80 test, coverage 100%).

### 🟡 Punti Aperti
- **Stack Flet:** nessun codice UI esiste ancora; il cambio JEV→Flet non ha costo di rifattorizzazione (D3)
- **Nucleo nello schema:** `radius` e `collision_enabled` vanno aggiunti al modello e allo schema JSON (D7, criterio di accettazione #16)

---

## Prossimo Lavoro

### Priorità: Issue #16/#03 Configurazione del mondo e del nucleo

Il modello 3D (#15/#02) è completo: le issue successive possono procedere.

**Obiettivi (da product-spec #16/#03):**
1. UI Flet per configurare mappa (width/depth), nucleo (radius, default 47) e gusci
2. `collision_enabled` attiva di default e disattivabile (D7); la collisione con il nucleo blocca solo se attivo
3. Gli input non validi non vengono applicati

**Conventions da Rispettare:**
- ✅ Dataclass con `frozen=True` dove possibile
- ✅ Metodi `__post_init__` per validazione e calcolo lazy
- ✅ Docstring chiare per ogni attributo
- ✅ Test TDD (Red-Green) prima di implementare codice

---

## Istruzioni per Future Sessioni

### 1. Leggi la Documentazione Prima di Iniziare
- **docs/product-spec.md** - Fonte di verità per tutti i requisiti funzionali (v2.0.0, riconciliata)
- **AGENTS.md** - Conventions, workflow e issue tracking
- **docs/decisions.md** - Decisioni architetturali prese
- **Issue #27 e i commenti delle issue** - Decisioni D1–D11 e correzioni ai requisiti

### 2. Ordine di Implementazione
Il modello 3D (#15/#02) deve essere rifatto **prima** di procedere a Issue #16+.  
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
| 2.0 | 2026-12-28 | - | Allineamento issue #27: stato reale post-PR #26, stack Flet, modello 3D da rifare, riferimenti issue corretti |
| 2.1 | 2026-12-28 | - | Issue #15 completata: modello 3D (D1) + schema persistenza v2.0.0 (D10), 80 test coverage 100%; prossimo lavoro = issue #16/#03 |