# Issues - Atlante delle Isole (MVP)

## Issue Tracker

| ID | Titolo | Stato | Priorità | Note |
|----|--------|-------|----------|------|
| #01 | Creare la memoria di progetto per OpenCode | ✅ DONE | Alta | Memoria di progetto per agenti OpenCode |
| #02 | Modello del mondo e delle isole | ❌ TODO | Alta | Fondamentale - base per tutto il resto |
| #03 | Configurazione del mondo e del nucleo | ❌ TODO | Alta | Dipende da #01, #02 |
| #04 | Creazione e modifica delle isole | ❌ TODO | Alta | UI: inserimento e modifica isole |
| #05 | Proiezioni sincronizzate della mappa | ⚠️ DA DEFINIRE | Alta | Rendering: viste frontale e dall'alto |
| #06 | Avanzamento del turno e casualità con seed | ❌ TODO | Alta | Dipende da #01, #02 |
| #07 | Vincoli dei gusci e passaggio ai bordi | ❌ TODO | Media | Dipende da #02, #05 |
| #08 | Collisioni e deviazione delle isole | ⚠️ DA DEFINIRE | Media | Gestisce edge case movimento |
| #09 | Fasci grafici attorno alle sagome | ⚠️ DA DEFINIRE | Bassa | Feature grafica opzionale MVP |
| #10 | Storico e linea del tempo in sola lettura | ❌ TODO | Alta | Dipende da #04, #07, #08 |
| #11 | Salvataggio, apertura e scambio del mondo | ❌ TODO | Alta | Necessario per salvataggio stato |
| #12 | Verifica dei flussi MVP su Windows | ✅ IN PROGRESS | Alta | Test end-to-end |

---

## Dettagli Issue

### #01 - Creare la memoria di progetto per OpenCode
**Stato:** DONE | **Priorità:** Alta

Predisporre i seguenti file Markdown versionati:
- `AGENTS.md`: istruzioni e letture da consultare a ogni sessione.
- `docs/product-spec.md`: specifica già approvata, fonte di verità del prodotto.
- `docs/decisions.md`: decisioni confermate e punti aperti in sezioni separate, con riferimento a stack, formato, deviazione delle isole e tracciamento dei fasci.
- `docs/handoff.md`: stato, lavoro verificato, test, blocchi e prossima issue; aggiornare il file a ogni sessione.

**Accettazione:** Una nuova chat, senza accesso alle conversazioni precedenti, identifica l'MVP, distingue il prototipo dall'implementazione e individua la prossima issue senza inventare decisioni.

**Dipendenze:** Nessuna dipendenza da altre issue; rendere disponibile la specifica approvata.

### #02 - Modello del mondo e delle isole
**Stato:** TODO | **Priorità:** Alta

Definire lo stato del mondo e i dati delle isole.

**Accettazione:** Il modello rappresenta coordinate, dimensioni, spostamenti, variazioni, seed, guscio e ordine di creazione.

**Dipendenze:** Nessuna.

### #03 - Configurazione del mondo e del nucleo
**Stato:** TODO | **Priorità:** Alta

Rendere configurabili la mappa, il nucleo e i tre gusci.

**Accettazione:** Il master modifica dimensioni orizzontali, raggio e limiti; la collisione del nucleo è attiva di default e disattivabile.

**Dipendenze:** #01, #02.

### #04 - Creazione e modifica delle isole
**Stato:** TODO | **Priorità:** Alta

Implementare i flussi di inserimento e modifica.

**Accettazione:** Il master imposta nome, posizione, dimensioni, spostamento, variazioni, seed e guscio; gli input non validi non vengono applicati.

**Dipendenze:** #01, #02, #03.

### #05 - Proiezioni sincronizzate della mappa
**Stato:** DA DEFINIRE | **Priorità:** Alta

Mostrare lo stesso stato nelle viste frontale e dall'alto.

**Accettazione:** Le due viste mostrano sagome dimensionate e nominate, nucleo centrato e cerchi guida attivabili.

**Dipendenze:** #01, #02, #04.

### #06 - Avanzamento del turno e casualità con seed
**Stato:** TODO | **Priorità:** Alta

Calcolare lo spostamento per asse a ogni avanzamento manuale.

**Accettazione:** Un clic vale un turno; variazioni e seed sono per isola; lo stesso stato iniziale produce la stessa sequenza.

**Dipendenze:** #01, #02.

### #07 - Vincoli dei gusci e passaggio ai bordi
**Stato:** TODO | **Priorità:** Media

Vincolare il centro al guscio e applicare il passaggio orizzontale.

**Accettazione:** L'isola prova a scorrere sul confine o resta ferma; riappare dal lato opposto solo se l'arrivo è valido.

**Dipendenze:** #02, #05, #06.

### #08 - Collisioni e deviazione delle isole
**Stato:** DA DEFINIRE | **Priorità:** Media

Impedire sovrapposizioni e risolvere le deviazioni.

**Accettazione:** La minore cerca il punto libero più vicino e mantiene il lato; a pari volume precede la prima creata; il nucleo blocca solo se attivo.

**Dipendenze:** #03, #06, #07.

### #09 - Fasci grafici attorno alle sagome
**Stato:** DA DEFINIRE | **Priorità:** Bassa

Tracciare un fascio dal nucleo a ogni isola in ciascuna vista.

**Accettazione:** Se il tratto diretto è ostruito e un percorso esiste, il fascio aggira le altre sagome con il percorso più breve; non influenza il movimento.

**Dipendenze:** #04, #08.

### #10 - Storico e linea del tempo in sola lettura
**Stato:** TODO | **Priorità:** Alta

Registrare e consultare gli stati dei turni.

**Accettazione:** Coordinate, dimensioni e isole presenti sono visibili per turno in entrambe le viste; solo il presente consente modifica e avanzamento.

**Dipendenze:** #04, #07, #08, #09.

### #11 - Salvataggio, apertura e scambio del mondo
**Stato:** TODO | **Priorità:** Alta

Usare un file locale per mondo, valido anche per importazione ed esportazione.

**Accettazione:** La riapertura conserva impostazioni, turno e storico e riprende la stessa sequenza; un file illeggibile non sostituisce il mondo aperto.

**Dipendenze:** #07, #09, #10.

### #12 - Verifica dei flussi MVP su Windows
**Stato:** IN PROGRESS | **Priorità:** Alta

Validare i casi d'uso end-to-end sul sistema target.

**Accettazione:** Su Windows si configura un mondo, si creano e modificano isole, si avanza, si consulta lo storico e si verifica la ripresa deterministica dopo la riapertura.

**Dipendenze:** #08, #10, #11.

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

# Lancia il gioco (quando UI/Rendering pronti)
python src/game/main.py

# Salva stato mondo in JSON
python src/persistence/save_world.py --world <id> --output data/world.json
```
