# Atlante delle Isole — Documento di Design MVP

**Data:** 7 dicembre 2026  
**Stato:** Decisioni aperte risolte, pronto per sviluppo

---

## 📋 Problema

L'MVP è un'applicazione desktop per Windows che consente a un master TTRPG di configurare un mondo di isole, farlo avanzare un turno alla volta e consultare gli stati precedenti. Le due viste della mappa rappresentano lo stesso stato tridimensionale. Il mondo è gestito in locale e la simulazione deve poter riprendere in modo deterministico dopo la riapertura.

**Fase 2 confermata:** la demo valida i flussi di creazione delle isole, avanzamento dei turni e navigazione dello storico. Non applica i vincoli fisici. Nell'MVP, se esiste un percorso, il fascio deve essere instradato intorno alle altre sagome.

---

## 🔍 Trovamenti per Branch

### 1. Stack Tecnologico
**Scelta:** Python con Flet framework per sviluppo desktop Windows

- **Rendering 2D via HTML/Canvas**: facile implementazione delle proiezioni sincronizzate
- **Facile deployment Windows**: packaging semplice, distribuzione diretta agli utenti
- **Determinismo simulazione Python puro**: sequenze casuali riproducibili
- **Web UI nativo**: esperienza utente moderna senza complessità di desktop app native

### 2. File Mondo — Persistenza Dati
**Struttura dati:** JSON con i seguenti componenti:
- `impostazioni_base`: dimensioni mappa, raggio nucleo, limiti gusci, collisione nucleo, visibilità cerchi guida
- `stato_isole`: nome, posizione XYZ, dimensioni L/H/D, spostamento base per asse, variazioni massime opzionali, seed, guscio assegnato, ordine di creazione
- `turno_corrente`: turno presente e stato necessario alla ripresa deterministica (progressione sequenze casuali o dati equivalenti)
- `fasci_attivi`: stato dei fasci grafici per ciascuna vista

**Formato:** JSON testuale con schema definito e regole di compatibilità versione.

### 3. Simulazione Logica — Collisioni e Movimento
**Gestione collisioni:** verifica avviene **solo al punto di arrivo** (non durante il movimento). Gli entità possono attraversare ostacoli durante lo spostamento e vengono controllate le collisioni esclusivamente quando raggiungono la destinazione.

- **Attraversamento durante il passo:** i vincoli si valutano solo alla destinazione, non lungo l'intero percorso
- **Algoritmo collisioni:** brute-force ordered (isole processate in ordine di creazione)
- **Precisione numerica:** float64 per massima precisione nei calcoli deterministici

### 4. Visual Feedback — Fasci Grafici
**Caso "nessun percorso":** rappresentazione con **fascio grigio interrotto**

- Colorazione diversa (grigio invece del colore originale) + gap visivo nel tratto
- Comunica chiaramente il "blocco" senza ambiguità
- Coerente con le regole fisiche: il fascio esiste ma non può raggiungere la destinazione

---

## 🎯 Raccomandazione Approvata

### Stack Tecnologico
**Python 3.10+ + Flet** per lo sviluppo dell'MVP.

Flet offre il miglior compromesso tra semplicità di sviluppo, rendering 2D moderno e deployment Windows diretto. La simulazione deterministica è nativa in Python puro senza dipendenze esterne complesse.

### Schema File Mondo
```json
{
  "version": "1.0",
  "settings": {
    "width": 1000,
    "depth": 620,
    "radius": 47,
    "shells": [115, 205, 285],
    "collision_enabled": true,
    "guides_visible": true
  },
  "current_turn": 1,
  "islands": [...],
  "turn_history": [...]
}
```

### Regole di Movimento Approvate
- **Collisioni:** verifica solo alla destinazione (non durante il movimento)
- **Wrap orizzontale:** solo nelle direzioni X/Z, verticale bloccata
- **Attraversamento ostacoli:** consentito durante lo spostamento
- **Determinismo:** sequenze casuali per isola con seed individuale

### Rendering Fasci Grafici
- **Percorso libero:** fascio colorato normale (blu ciano)
- **Perccorso ostruito ma esistente:** fascio grigio interrotto con gap visivo
- **Nessun percorso:** fascio grigio che si ferma all'ostacolo più vicino

---

## 📝 Criteri di Accettazione Aggiornati

| Scenario | Risultato atteso |
| --- | --- |
| Configurazione e modifica delle isole | Il master configura mappa, nucleo e gusci e crea o modifica le isole con tutti i campi previsti. Gli input non validi non vengono applicati. |
| Viste sincronizzate e guide | Entrambe le viste mostrano le isole dello stesso turno, con nomi, sagome dimensionate e nucleo centrato. La checkbox dei cerchi guida non cambia l'esito della simulazione. |
| Avanzamento e variazione | Un clic produce un solo turno. L'estrazione per asse rispetta l'intervallo configurato e la sequenza della singola isola; senza variazione si applica lo spostamento base, salvo i vincoli fisici. |
| Arrivo non valido | Un arrivo fuori dal guscio, in sovrapposizione con un'isola o in collisione con il nucleo quando attivo non viene accettato. Si applicano le regole di scorrimento o deviazione pertinenti; il wrap non consente un arrivo non valido e non si applica in verticale. |
| Deviazione tra isole | L'isola minore cerca la posizione libera valida più vicina accanto alla maggiore e mantiene il lato finché può riprendere la direzione prevista. Se non può deviare, resta ferma per il turno. A pari volume precede la prima creata. |
| Fascio ostruito | Se esiste un percorso, in ciascuna vista il fascio aggira le altre sagome con il percorso più breve senza alterare il movimento. Se il percorso è ostruito ma esiste, il fascio appare grigio interrotto. |
| Consultazione dello storico | Gli snapshot mostrano isole presenti, coordinate e dimensioni del turno selezionato in entrambe le viste. Modifica e avanzamento sono disponibili solo al presente, senza ramificazioni. |
| Riapertura e ripresa | La riapertura ripristina impostazioni, turno presente, stato deterministico e storico. Gli avanzamenti successivi coincidono con quelli di una sessione equivalente non interrotta. |
| Importazione illeggibile | Il file non viene caricato e il mondo aperto non viene sostituito. |
| Flusso completo su Windows | Il master configura un mondo, crea e modifica isole, avanza, consulta lo storico, salva e riapre il mondo, quindi verifica la ripresa deterministica. |

---

## 🚀 Prossimi Passi

1. **Setup progetto Python + Flet**
   - Creare repository con struttura base
   - Implementare modello dati (Island, World)
   - Definire schema JSON per file di salvataggio

2. **Implementazione UI base**
   - Due viste SVG sincronizzate (frontale X/Y e dall'alto X/Z)
   - Nucleo fisso centrato con collisione opzionale
   - Cerchi guida attivabili/disattivabili

3. **Flusso creazione/modifica isole**
   - Dialogo per nuova isola con tutti i campi
   - Validazione input (range, seed, guscio)
   - Selezione isola da mappa o elenco

4. **Logica avanzamento turno**
   - Estrazione spostamenti per asse (base ± variazione)
   - Applicazione vincoli gusci e collisioni
   - Gestione wrap orizzontale con arrivo valido
   - Deviazioni tra isole (minore cerca posizione libera)

5. **Rendering fasci grafici**
   - Dijkstra per calcolo percorsi più brevi
   - Tracciamento indipendente per vista
   - Resa grigio interrotto quando percorso ostruito

6. **Storico e persistenza**
   - Salvataggio JSON con turno corrente e storico
   - Slider per consultazione snapshot passati
   - Ripresa deterministica dopo riapertura

7. **Test su Windows**
   - Validazione flussi end-to-end
   - Verifica riproducibilità sequenze casuali
   - Test casi limite (wrap, collisioni, fasci)

---

## 📎 Appendice — GitHub Issues Mappatura

| ID interno | Titolo | Criterio d'accettazione |
| --- | --- | --- |
| 01 | Modello del mondo e delle isole | Il modello rappresenta coordinate, dimensioni, spostamenti, variazioni, seed, guscio e ordine di creazione. |
| 02 | Configurazione del mondo e del nucleo | Il master modifica dimensioni orizzontali, raggio e limiti; la collisione del nucleo è attiva di default e disattivabile. |
| 03 | Creazione e modifica delle isole | Il master imposta nome, posizione, dimensioni, spostamento, variazioni, seed e guscio; gli input non validi non vengono applicati. |
| 04 | Proiezioni sincronizzate della mappa | Le due viste mostrano sagome dimensionate e nominate, nucleo centrato e cerchi guida attivabili. |
| 05 | Avanzamento del turno e casualità con seed | Un clic vale un turno; variazioni e seed sono per isola; lo stesso stato iniziale produce la stessa sequenza. |
| 06 | Vincoli dei gusci e passaggio ai bordi | L'isola prova a scorrere sul confine o resta ferma; riappare dal lato opposto solo se l'arrivo è valido. |
| 07 | Collisioni e deviazione delle isole | La minore cerca il punto libero più vicino e mantiene il lato; a pari volume precede la prima creata; il nucleo blocca solo se attivo. |
| 08 | Fasci grafici attorno alle sagome | Se il tratto diretto è ostruito e un percorso esiste, il fascio aggira le altre sagome con il percorso più breve; non influenza il movimento. |
| 09 | Storico e linea del tempo in sola lettura | Coordinate, dimensioni e isole presenti sono visibili per turno in entrambe le viste; solo il presente consente modifica e avanzamento. |
| 10 | Salvataggio, apertura e scambio del mondo | La riapertura conserva impostazioni, turno e storico e riprende la stessa sequenza; un file illeggibile non sostituisce il mondo aperto. |
| 11 | Verifica dei flussi MVP su Windows | Su Windows si configura un mondo, si creano e modificano isole, si avanza, si consulta lo storico e si verifica la ripresa deterministica dopo la riapertura. |

---

*Documento generato automaticamente dalla sessione brainstorming.*
