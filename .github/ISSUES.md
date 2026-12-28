# Issues - Atlante delle Isole (MVP)

> **⚠️ Issue ombrello [#27](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/27)** — Allineamento requisiti design doc (07/12) vs second brain (13/12). Le decisioni D1–D11 e i commenti alle issue contengono correzioni ai requisiti: **leggere sempre anche i commenti**, non solo il body.

## Issue Tracker

| GitHub | Locale | ID | Titolo | Stato | Priorità | Note |
|--------|--------|----|--------|-------|----------|------|
| #15 | #02 | Modello del mondo e delle isole | ✅ DONE | Alta | Rifatto in 3D (D1): modello World/Isola + schema persistenza v2.0.0 (D10) |
| #16 | #03 | Configurazione del mondo e del nucleo | ❌ TODO | Alta | Dipende da #02 |
| #17 | #04 | Creazione e modifica delle isole | ❌ TODO | Alta | UI: inserimento e modifica isole |
| #18 | #05 | Proiezioni sincronizzate della mappa | ⚠️ DA DEFINIRE | Alta | Rendering: viste frontale e dall'alto |
| #19 | #06 | Avanzamento del turno e casualità con seed | ❌ TODO | Alta | Dipende da #02, #04 |
| #20 | #07 | Vincoli dei gusci e passaggio ai bordi | ❌ TODO | Media | Dipende da #05, #06, #03 |
| #21 | #08 | Collisioni e deviazione delle isole | ⚠️ DA DEFINIRE | Media | Gestisce edge case movimento |
| #22 | #09 | Fasci grafici attorno alle sagome | ⚠️ DA DEFINIRE | Bassa | Feature grafica opzionale MVP |
| #23 | #10 | Storico e linea del tempo in sola lettura | ❌ TODO | Alta | Dipende da #04, #07, #08, #09 |
| #24 | #11 | Salvataggio, apertura e scambio del mondo | ❌ TODO | Alta | Necessario per salvataggio stato |
| #25 | #12 | Verifica dei flussi MVP su Windows | ✅ IN PROGRESS | Bassa | Coverage target >80% (da implementare) |

---

## Dettagli Issue

### #15/#02 - Modello del mondo e delle isole (**DONE**)
**Stato:** DONE | **Priorità:** Alta

Definire lo stato del mondo e i dati delle isole.

**Accettazione:** Il modello rappresenta coordinate, dimensioni, spostamenti, variazioni, seed, guscio e ordine di creazione.

**Dipendenze:** Nessuna.

**Implementazione:** `src/world.py` (dataclass frozen `World` 3D — width/depth, radius nucleo, shells [115,205,285], collision_enabled, guides_visible — e `Isola` con posizione XYZ, dimensioni L/H/D, spostamento base per asse ± variazione, seed, guscio, ordine di creazione; più helper `determina_guscio` 3D), `src/persistence/world.py` (`save_world`/`load_world` con schema v2.0.0 flat D10: settings + current_turn + islands + turn_history, senza obstacles), `tests/test_world.py` (80 test, coverage 100%).

**✅ Nota issue #27 (D1):** la issue era stata riaperta perché il modello PR #26 era 2D circolare (`radius_outer` + gusci `[x,y]`). Il rifacimento in 3D è completato: mondo con width/depth, isole con posizione XYZ e dimensioni L/H/D, spostamento per asse (D4), schema persistenza v2.0.0 (D10, breaking change rispetto a 1.1.0); vedi [issue #27](https://github.com/Simone-io/Atlante-delle-Isole-MVP/issues/27) (decisione D1 e commenti).

### #16/#03 - Configurazione del mondo e del nucleo (**GitHub #16**)
**Stato:** TODO | **Priorità:** Alta

Rendere configurabili la mappa, il nucleo e i tre gusci.

**Accettazione:** Il master modifica dimensioni orizzontali, raggio e limiti; la collisione del nucleo è attiva di default e disattivabile.

**Dipendenze:** #15/#02.

### #17/#04 - Creazione e modifica delle isole (**GitHub #17**)
**Stato:** TODO | **Priorità:** Alta

Implementare i flussi di inserimento e modifica.

**Accettazione:** Il master imposta nome, posizione, dimensioni, spostamento, variazioni, seed e guscio; gli input non validi non vengono applicati.

**Dipendenze:** #15/#02, #16/#03.

### #18/#05 - Proiezioni sincronizzate della mappa (**GitHub #18**)
**Stato:** DA DEFINIRE | **Priorità:** Alta

Mostrare lo stesso stato nelle viste frontale e dall'alto.

**Accettazione:** Le due viste mostrano sagome dimensionate e nominate, nucleo centrato e cerchi guida attivabili.

**Dipendenze:** #15/#02, #16/#03, #17/#04.

### #19/#06 - Avanzamento del turno e casualità con seed (**GitHub #19**)
**Stato:** TODO | **Priorità:** Alta

Calcolare lo spostamento per asse a ogni avanzamento manuale.

**Accettazione:** Un clic vale un turno; variazioni e seed sono per isola; lo stesso stato iniziale produce la stessa sequenza.

**Dipendenze:** #15/#02, #16/#03.

### #20/#07 - Vincoli dei gusci e passaggio ai bordi (**GitHub #20**)
**Stato:** TODO | **Priorità:** Media

Vincolare il centro al guscio e applicare il passaggio orizzontale.

**Accettazione:** L'isola prova a scorrere sul confine o resta ferma; riappare dal lato opposto solo se l'arrivo è valido.

**Dipendenze:** #16/#03, #18/#05, #19/#06.

### #21/#08 - Collisioni e deviazione delle isole (**GitHub #21**)
**Stato:** DA DEFINIRE | **Priorità:** Media

Impedire sovrapposizioni e risolvere le deviazioni.

**Accettazione:** La minore cerca il punto libero più vicino e mantiene il lato; a pari volume precede la prima creata; il nucleo blocca solo se attivo.

**Dipendenze:** #16/#03, #19/#06, #20/#07.

### #22/#09 - Fasci grafici attorno alle sagome (**GitHub #22**)
**Stato:** DA DEFINIRE | **Priorità:** Bassa

Tracciare un fascio dal nucleo a ogni isola in ciascuna vista.

**Accettazione:** Se il tratto diretto è ostruito e un percorso esiste, il fascio aggira le altre sagome con il percorso più breve; non influenza il movimento.

**Dipendenze:** #17/#04, #21/#08.

### #23/#10 - Storico e linea del tempo in sola lettura (**GitHub #23**)
**Stato:** TODO | **Priorità:** Alta

Registrare e consultare gli stati dei turni.

**Accettazione:** Coordinate, dimensioni e isole presenti sono visibili per turno in entrambe le viste; solo il presente consente modifica e avanzamento.

**Dipendenze:** #17/#04, #20/#07, #21/#08, #22/#09.

### #24/#11 - Salvataggio, apertura e scambio del mondo (**GitHub #24**)
**Stato:** TODO | **Priorità:** Alta

Usare un file locale per mondo, valido anche per importazione ed esportazione.

**Accettazione:** La riapertura conserva impostazioni, turno e storico e riprende la stessa sequenza; un file illeggibile non sostituisce il mondo aperto.

**Dipendenze:** #20/#07, #22/#09, #23/#10.

### #25/#12 - Verifica dei flussi MVP su Windows (**GitHub #25**)
**Stato:** IN PROGRESS | **Priorità:** Bassa

Validare i casi d'uso end-to-end sul sistema target.

**Accettazione:** Su Windows si configura un mondo, si creano e modificano isole, si avanza, si consulta lo storico e si verifica la ripresa deterministica dopo la riapertura.

**Dipendenze:** #21/#08, #23/#10, #24/#11.

---

## Stati:
- ✅ **DONE**: Completato
- ❌ **TODO**: Da implementare
- ⚠️ **DA DEFINIRE**: Requisito funzionale da specificare prima dell'implementazione

---

## Workflow di Sviluppo

1. **Analisi**: Leggi `docs/product-spec.md` prima di implementare qualsiasi feature
2. **Implementazione**: Crea test prima del codice (TDD Red-Green)
3. **Test**: Esegui `pytest` dopo ogni modifica significativa
4. **Handoff**: Test green, codice conforme conventions, documentazione aggiornata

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
