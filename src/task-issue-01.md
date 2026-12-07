# Issue #01 — Modello del mondo e delle isole

## 📋 Descrizione

Definire lo stato del mondo e i dati delle isole. Il modello rappresenta coordinate, dimensioni, spostamenti, variazioni, seed, guscio e ordine di creazione.

## ✅ Criteri di Accettazione

- [ ] **Modello World** — Classe `World` con:
  - [ ] `width`, `depth`: dimensioni orizzontali della mappa
  - [ ] `radius`: raggio del nucleo centrale
  - [ ] `shells`: lista dei tre gusci concentrici `[115, 205, 285]`
  - [ ] `collision_enabled`: booleano per collisione nucleo (default: true)
  - [ ] `guides_visible`: booleano per visibilità cerchi guida (default: true)

- [ ] **Modello Island** — Classe `Island` con:
  - [ ] `name`: nome dell'isola (stringa)
  - [ ] `position`: tuple `(x, y, z)` coordinate 3D
  - [ ] `dimensions`: tuple `(length, height, depth)` dimensioni sagoma
  - [ ] `offset_x`, `offset_y`, `offset_z`: spostamento base per asse
  - [ ] `max_variation_x`, `max_variation_y`, `max_variation_z`: variazioni massime opzionali (None se disabilitate)
  - [ ] `seed`: seed randomico per questa isola (int)
  - [ ] `shell`: guscio assegnato (1, 2 o 3)
  - [ ] `creation_order`: ordine di creazione (int incrementale)

- [ ] **WorldState** — Classe compositore con:
  - [ ] `settings`: dizionario impostazioni base
  - [ ] `islands`: lista di oggetti Island in ordine di creazione
  - [ ] `current_turn`: turno corrente (int, default: 1)
  - [ ] `turn_history`: lista di snapshot storici per turno

- [ ] **Validazione input** — Tutti i campi devono essere validati prima dell'assegnazione:
  - [ ] Coordinate e dimensioni nel range valido
  - [ ] Seed intero positivo
  - [ ] Guscio tra 1 e 3
  - [ ] Input non validi sollevano eccezione

- [ ] **Persistenza JSON** — Salvataggio in formato definito dal design document:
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

## 📁 File da Creare

- `src/world.py` — Modelli World, Island, WorldState
- `src/serialization.py` — Funzioni serialize/deserialize JSON con validazione
- `tests/test_world.py` — Test unitari modelli e validazione

## 🔗 Dipendenze

Nessuna dipendenza esterna oltre a Python standard library.

## 📝 Note di Implementazione

- Usare `dataclass` per i modelli World e Island
- Validare input con `assert` o custom exceptions
- Seed randomico: usare `random.Random(seed)` per determinismo
- Turn history: lista di dizionari serializzabili
