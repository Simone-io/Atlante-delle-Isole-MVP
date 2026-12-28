# Atlante delle Isole — World Management Tool

**MVP (Minimum Viable Product)** per la gestione di mondi TTRPG con isole fluttuanti in uno spazio 3D.

## 📖 Descrizione

Atlante delle Isole è un'applicazione desktop per Windows che permette a un master TTRPG di:
- Configurare un mondo tridimensionale (dimensioni mappa, nucleo centrale, gusci concentrici)
- Creare e modificare isole fluttuanti con proprietà personalizzate
- Avanzare il mondo turno per turno con variazioni deterministiche
- Consultare lo storico degli stati passati
- Salvare e ricaricare mondi in modo deterministico

## 🎯 Stack Tecnologico

- **Linguaggio:** Python 3.10+
- **Framework UI:** Flet (web-based desktop app)
- **Rendering:** SVG per proiezioni sincronizzate (vista frontale X/Y e vista dall'alto X/Z)
- **Persistenza:** JSON con schema definito e versioning

## 📁 Struttura della Repository

```
.
├── .gem-team.yaml          # Configurazione gem-team (routing modelli, quality settings)
├── .opencode/              # Configurazione OpenCode MCP servers
│   └── opencode.jsonc      # GitHub Copilot integration
├── create-issues.sh        # Script per creare le issue del MVP su GitHub
├── docs/
│   ├── plans/
│   │   └── 2026-12-07-Atlante-delle-Isole-MVP-design.md  # Documento di design approvato
│   ├── product-spec.md     # Specifica prodotto (fonte di verità, v2.0.0)
│   ├── decisions.md        # Decisioni architetturali
│   └── handoff.md          # Handoff document
├── src/                    # Codice sorgente Python
│   ├── __init__.py        # Package init
│   ├── world.py           # Modello World, Nucleo e Isola 3D (Issue #15/#02 + #16/#03 — D1/D7)
│   └── persistence/       # Salvataggio/caricamento JSON con schema versionato
├── tests/                  # Test suite
│   ├── __init__.py        # Package init
│   └── test_world.py      # Test unitari Issue #15/#02 e #16/#03
└── README.md              # Questo file
```

## 🚀 Istruzioni di Installazione

### Prerequisiti

- Python 3.10 o superiore
- Git Bash (su Windows)
- GitHub CLI (`gh`) per la gestione delle issue

### Setup Locale

```bash
# Clona il repository
git clone <repository-url>
cd Atlante-delle-Isole-MVP

# Crea ambiente virtuale
python -m venv venv
source venv/bin/activate  # Linux/Mac
# o: venv\Scripts\activate  # Windows

# Installa dipendenze
pip install flet

# Avvia l'applicazione (quando implementata)
python -m src.main
```

## 📋 Stato Attuale

- ✅ **Design MVP approvato** — Documento di design completo con stack tecnologico, schema dati e criteri di accettazione
- ✅ **Configurazione OpenCode** — GitHub Copilot MCP server configurato
- ✅ **Script issue management** — `create-issues.sh` allineato alle 11 issue del MVP (GitHub #15–#25)
- ✅ **Riconciliazione requisiti** — Issue [#27](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/27): decisioni D1–D11, product-spec v2.0.0
- ✅ **Modello mondo/isole 3D** — Issue #15 completata (decisione D1): `World` (width/depth, nucleo, gusci) e `Isola` (XYZ + L/H/D, spostamento per asse), schema persistenza v2.0.0 (D10)
- ✅ **Configurazione mondo e nucleo** — Issue #16 completata (decisione D7): entità concreta `Nucleo`, API atomica `aggiorna_configurazione` (rifiuto atomico se i gusci escono dal mondo), verifica `gusci_fuori_mondo`, ricostruzione `world_from_dict`; 142 test coverage 100%

## 🔍 Documentazione

- [Documento di Design MVP](docs/plans/2026-12-07-Atlante-delle-Isole-MVP-design.md) — Specifica tecnica completa
- [Specifica Prodotto](docs/product-spec.md) — Fonte di verità dei requisiti funzionali (v2.0.0, riconciliata con #27)
- [GitHub Issues](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues) — Lista delle issue del MVP (GitHub #15–#25)

## 📝 Licenza

Copyright © 2026 Divinum World Management. Tutti i diritti riservati.
