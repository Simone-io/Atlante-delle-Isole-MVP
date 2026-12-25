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
│   └── product-spec.md     # Specifica del prodotto (da implementare)
├── src/                    # Codice sorgente Python
│   ├── __init__.py        # Package init
│   ├── task-issue-02.md   # Task file per Issue #15 (GitHub) / #02 (locale)
│   ├── world.py           # Modello World e Island (Issue #15 / #02)
│   ├── simulation.py      # Logica di simulazione (collisioni, movimento)
│   └── ui/                 # Componenti UI Flet
├── tests/                  # Test suite
│   ├── __init__.py        # Package init
│   └── test_world.py      # Test unitari Issue #15 / #02
├── README.md              # Questo file
└── requirements.txt        # Dipendenze Python (da creare)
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
pip install flet svglib pillow

# Avvia l'applicazione (quando implementata)
python src/main.py
```

## 📋 Stato Attuale

- ✅ **Design MVP approvato** — Documento di design completo con stack tecnologico, schema dati e criteri di accettazione
- ✅ **Configurazione OpenCode** — GitHub Copilot MCP server configurato
- ✅ **Script issue management** — `create-issues.sh` pronto per creare le 10 issue del MVP (GitHub #15-#26)
- 🚧 **Implementazione codice** — In corso (prossima iterazione)

## 🔍 Documentazione

- [Documento di Design MVP](docs/plans/2026-12-07-Atlante-delle-Isole-MVP-design.md) — Specifica tecnica completa
- [GitHub Issues](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues) — Lista delle issue del MVP (GitHub #15-#26)

## 📝 Licenza

Copyright © 2026 Divinum World Management. Tutti i diritti riservati.
