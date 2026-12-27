"""Modelli del mondo e delle isole (Issue #15/#02).

Fonte di verità: docs/product-spec.md, requisito #01 "Modello mondo e isole".

Vincoli principali:
- Coordinate come numeri reali (float/int)
- Raggio esterno del mondo positivo (> 0)
- Gusci concentrici ordinati in modo crescente, tutti < radius_outer
- Seed intero POSITIVO obbligatorio per il determinismo (spec #06)
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field


def _is_number(value: object) -> bool:
    """True se value è un numero reale finito (int o float, esclusi i bool).

    NaN e infinito vengono rifiutati esplicitamente: sfuggono ai confronti di
    range (``NaN <= 0`` è sempre False) e minerebbero il determinismo della
    simulazione (product-spec #06).
    """
    if isinstance(value, bool):
        return False
    if not isinstance(value, (int, float)):
        return False
    return math.isfinite(value)


@dataclass(frozen=True)
class World:
    """Rappresenta il mondo con coordinate, dimensioni e gusci concentrici.

    Attributi:
        x: Coordinate X del centro del mondo (numero reale).
        y: Coordinate Y del centro del mondo (numero reale).
        radius_outer: Raggio esterno massimo del mondo, deve essere > 0.
        shells: Raggi dei gusci concentrici, ordinati in modo crescente e
            strettamente minori di radius_outer (default [10.0, 20.0, 30.0]).
        seed: Seed intero positivo (> 0) per il comportamento deterministico
            della simulazione (product-spec #06).
    """

    x: float
    y: float
    radius_outer: float
    shells: list[float] = field(default_factory=lambda: [10.0, 20.0, 30.0])
    seed: int = 42

    def __post_init__(self) -> None:
        """Valida gli attributi secondo i vincoli della product-spec #01."""
        if not _is_number(self.x) or not _is_number(self.y):
            raise TypeError("Le coordinate x e y devono essere numeri (float)")

        if not _is_number(self.radius_outer):
            raise TypeError("radius_outer deve essere un numero")
        if self.radius_outer <= 0:
            raise ValueError("radius_outer deve essere positivo (> 0)")

        if isinstance(self.seed, bool) or not isinstance(self.seed, int):
            raise TypeError("seed deve essere un intero")
        if self.seed <= 0:
            raise ValueError("Seed deve essere intero POSITIVO (> 0)")

        for shell in self.shells:
            if not _is_number(shell):
                raise TypeError(f"Shell {shell!r} non è un numero valido")
            if shell <= 0 or shell >= self.radius_outer:
                raise ValueError(
                    f"Shell {shell} fuori range valido (deve essere > 0 e < radius_outer)"
                )

        # Vincolo product-spec #01: gusci concentrici ordinati in modo crescente
        if any(a >= b for a, b in zip(self.shells, self.shells[1:])):
            raise ValueError("I gusci devono essere ordinati in modo crescente")


@dataclass(frozen=True)
class Isola:
    """Rappresenta un'isola fluttuante nel mondo.

    Attributi:
        id: Identificativo univoco non vuoto (es. "i1", "isla-principale").
        nome: Nome dell'isola, non vuoto e massimo 50 caratteri.
        x: Coordinate X dell'isola nel sistema cartesiano del mondo.
        y: Coordinate Y dell'isola nel sistema cartesiano del mondo.
        raggio: Raggio dell'isola, deve essere positivo (> 0).
        seed: Seed intero POSITIVO (> 0) per il determinismo; mai zero o
            negativo (product-spec #06). Default 42.
        velocita: Velocità scalare di spostamento (>= 0); la direzione governa
            l'angolo di moto (product-spec #01 "variazioni", #03 movimento).
        direzione: Angolo di direzione in gradi; valori non normalizzati sono
            ammessi (la normalizzazione spetta al movimento, issue #19/#06).
        guscio: Indice del guscio concentrico assegnato all'isola (>= 0),
            impostato dal master (issue #17/#04); None se non ancora assegnato.
        ordine_creazione: Posizione sequenziale di creazione dell'isola
            (>= 0, product-spec #01 "ordine creazione"); None se non assegnato.
    """

    id: str
    nome: str
    x: float
    y: float
    raggio: float
    seed: int = 42
    velocita: float = 0.0
    direzione: float = 0.0
    guscio: int | None = None
    ordine_creazione: int | None = None

    def __post_init__(self) -> None:
        """Valida gli attributi secondo i vincoli della product-spec #01/#02."""
        if not isinstance(self.id, str):
            raise TypeError("L'ID dell'isola deve essere una stringa")
        if not self.id or len(self.id.strip()) == 0:
            raise ValueError("ID non può essere vuoto")

        if not isinstance(self.nome, str):
            raise TypeError("Il nome dell'isola deve essere una stringa")
        if not self.nome or len(self.nome.strip()) == 0:
            raise ValueError("Nome non può essere vuoto")
        if len(self.nome) > 50:
            raise ValueError("Nome max 50 caratteri")

        if not _is_number(self.x) or not _is_number(self.y):
            raise TypeError("Le coordinate x e y devono essere numeri (float)")

        if not _is_number(self.raggio):
            raise TypeError("Il raggio deve essere un numero")
        if self.raggio <= 0:
            raise ValueError("Raggio deve essere positivo (> 0)")

        if isinstance(self.seed, bool) or not isinstance(self.seed, int):
            raise TypeError("Seed deve essere intero POSITIVO (> 0)")
        if self.seed <= 0:
            raise ValueError("Seed deve essere intero POSITIVO (> 0)")

        # Variazioni per lo spostamento (product-spec #01/#03)
        if not _is_number(self.velocita):
            raise TypeError("La velocità deve essere un numero")
        if self.velocita < 0:
            raise ValueError("Velocità non può essere negativa (>= 0)")

        if not _is_number(self.direzione):
            raise TypeError("La direzione deve essere un numero")

        # Guscio assegnato: indice intero >= 0 oppure None (non ancora assegnato)
        if self.guscio is not None:
            if isinstance(self.guscio, bool) or not isinstance(self.guscio, int):
                raise TypeError("Il guscio deve essere un intero >= 0 o None")
            if self.guscio < 0:
                raise ValueError("Il guscio deve essere un indice >= 0")

        # Ordine di creazione sequenziale (product-spec #01)
        if self.ordine_creazione is not None:
            if isinstance(self.ordine_creazione, bool) or not isinstance(
                self.ordine_creazione, int
            ):
                raise TypeError("L'ordine di creazione deve essere un intero >= 0 o None")
            if self.ordine_creazione < 0:
                raise ValueError("L'ordine di creazione deve essere >= 0")


def determina_guscio(isola: Isola, world: World) -> int | None:
    """Deriva l'indice del guscio in cui cade il centro dell'isola.

    Regola deterministica (product-spec #01): l'isola appartiene al primo
    guscio il cui raggio è maggiore o uguale alla distanza del centro
    dell'isola dal centro del mondo. Se la distanza supera tutti i raggi dei
    gusci, restituisce ``None`` (l'isola è fuori dai gusci ma eventualmente
    ancora dentro ``radius_outer``).

    Args:
        isola: L'isola di cui si vuole determinare il guscio.
        world: Il mondo contenente i gusci concentrici e il centro.

    Returns:
        L'indice del guscio (0-based) oppure None se oltre l'ultimo guscio.
    """
    distanza = math.hypot(isola.x - world.x, isola.y - world.y)
    for indice, raggio in enumerate(world.shells):
        if distanza <= raggio:
            return indice
    return None
