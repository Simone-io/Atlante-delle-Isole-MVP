"""Modelli del mondo e delle isole 3D (Issue #15/#02, decisione D1 issue #27).

Fonte di verità: docs/product-spec.md v2.0.0, requisito #02 "Modello del
mondo e delle isole" (modello tridimensionale, riconciliazione issue #27).

Vincoli principali:
- Mondo 3D definito da dimensioni orizzontali width/depth (positive)
- Nucleo fisso al centro con raggio configurabile (default 47, D7)
- Gusci concentrici ordinati in modo crescente (default [115, 205, 285])
- Isole con posizione XYZ e dimensioni L/H/D positive
- Spostamento base per asse ± variazione massima opzionale (D4)
- Seed intero POSITIVO obbligatorio per isola per il determinismo (#06)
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
    """Rappresenta il mondo tridimensionale con nucleo e gusci concentrici.

    Attributi:
        width: Dimensione orizzontale X del mondo (numero reale > 0).
        depth: Dimensione orizzontale Z del mondo (numero reale > 0).
        radius: Raggio del nucleo, entità fissa al centro del mondo
            (default 47.0, decisione D7 issue #27); deve essere > 0.
        shells: Raggi dei gusci concentrici, ordinati in modo crescente e
            strettamente positivi (default [115.0, 205.0, 285.0]).
        collision_enabled: Se la collisione con il nucleo è attiva
            (default True, D7); disattivabile dal master (#16/#03).
        guides_visible: Visibilità dei cerchi guida nelle proiezioni
            (default True, D8); non influenza la simulazione.
    """

    width: float
    depth: float
    radius: float = 47.0
    shells: list[float] = field(default_factory=lambda: [115.0, 205.0, 285.0])
    collision_enabled: bool = True
    guides_visible: bool = True

    def __post_init__(self) -> None:
        """Valida gli attributi secondo i vincoli della product-spec #02."""
        if not _is_number(self.width):
            raise TypeError("width deve essere un numero (float)")
        if self.width <= 0:
            raise ValueError("width deve essere positivo (> 0)")

        if not _is_number(self.depth):
            raise TypeError("depth deve essere un numero (float)")
        if self.depth <= 0:
            raise ValueError("depth deve essere positivo (> 0)")

        if not _is_number(self.radius):
            raise TypeError("radius (nucleo) deve essere un numero")
        if self.radius <= 0:
            raise ValueError("radius (nucleo) deve essere positivo (> 0)")

        for shell in self.shells:
            if not _is_number(shell):
                raise TypeError(f"Shell {shell!r} non è un numero valido")
            if shell <= 0:
                raise ValueError(
                    f"Shell {shell} fuori range valido (deve essere > 0)"
                )

        # Vincolo product-spec #02: gusci concentrici ordinati in modo crescente
        if any(a >= b for a, b in zip(self.shells, self.shells[1:])):
            raise ValueError("I gusci devono essere ordinati in modo crescente")

        if not isinstance(self.collision_enabled, bool):
            raise TypeError("collision_enabled deve essere un booleano")
        if not isinstance(self.guides_visible, bool):
            raise TypeError("guides_visible deve essere un booleano")


@dataclass(frozen=True)
class Isola:
    """Rappresenta un'isola fluttuante nel mondo tridimensionale.

    Attributi:
        nome: Nome dell'isola, non vuoto e massimo 50 caratteri.
        x: Coordinate X dell'isola nel sistema cartesiano del mondo.
        y: Coordinate Y dell'isola nel sistema cartesiano del mondo.
        z: Coordinate Z dell'isola nel sistema cartesiano del mondo.
        lunghezza: Dimensione L dell'isola, deve essere positiva (> 0).
        altezza: Dimensione H dell'isola, deve essere positiva (> 0).
        profondita: Dimensione D dell'isola, deve essere positiva (> 0).
        spostamento_base_x/y/z: Spostamento base per asse (D4); valori
            negativi ammessi (governano la direzione del moto per asse).
        variazione_max_x/y/z: Variazione massima opzionale per asse
            (>= 0 o None); None significa che su quell'asse si applica solo
            lo spostamento base (#19/#06).
        seed: Seed intero POSITIVO (> 0) per il determinismo; mai zero o
            negativo (product-spec #06). Default 42.
        guscio: Indice del guscio concentrico assegnato all'isola (>= 0),
            impostato dal master (issue #17/#04); None se non ancora assegnato.
        ordine_creazione: Posizione sequenziale di creazione dell'isola
            (>= 0, product-spec #02); usato come tie-breaker nelle collisioni
            (D6). None se non assegnato.
    """

    nome: str
    x: float
    y: float
    z: float
    lunghezza: float
    altezza: float
    profondita: float
    spostamento_base_x: float = 0.0
    spostamento_base_y: float = 0.0
    spostamento_base_z: float = 0.0
    variazione_max_x: float | None = None
    variazione_max_y: float | None = None
    variazione_max_z: float | None = None
    seed: int = 42
    guscio: int | None = None
    ordine_creazione: int | None = None

    def __post_init__(self) -> None:
        """Valida gli attributi secondo i vincoli della product-spec #02."""
        if not isinstance(self.nome, str):
            raise TypeError("Il nome dell'isola deve essere una stringa")
        if not self.nome or len(self.nome.strip()) == 0:
            raise ValueError("Nome non può essere vuoto")
        if len(self.nome) > 50:
            raise ValueError("Nome max 50 caratteri")

        for asse in ("x", "y", "z"):
            valore = getattr(self, asse)
            if not _is_number(valore):
                raise TypeError(f"La coordinata {asse} deve essere un numero (float)")

        for dimensione in ("lunghezza", "altezza", "profondita"):
            valore = getattr(self, dimensione)
            if not _is_number(valore):
                raise TypeError(f"{dimensione.capitalize()} deve essere un numero")
            if valore <= 0:
                raise ValueError(
                    f"{dimensione.capitalize()} deve essere positiva (> 0)"
                )

        for asse in ("x", "y", "z"):
            valore = getattr(self, f"spostamento_base_{asse}")
            if not _is_number(valore):
                raise TypeError(
                    f"Lo spostamento base per l'asse {asse.upper()} deve essere un numero"
                )

        for asse in ("x", "y", "z"):
            valore = getattr(self, f"variazione_max_{asse}")
            if valore is None:
                continue
            if not _is_number(valore):
                raise TypeError(
                    f"La variazione massima per l'asse {asse.upper()} deve essere un numero o None"
                )
            if valore < 0:
                raise ValueError(
                    f"La variazione massima per l'asse {asse.upper()} non può essere negativa (>= 0)"
                )

        if isinstance(self.seed, bool) or not isinstance(self.seed, int):
            raise TypeError("Seed deve essere intero POSITIVO (> 0)")
        if self.seed <= 0:
            raise ValueError("Seed deve essere intero POSITIVO (> 0)")

        # Guscio assegnato: indice intero >= 0 oppure None (non ancora assegnato)
        if self.guscio is not None:
            if isinstance(self.guscio, bool) or not isinstance(self.guscio, int):
                raise TypeError("Il guscio deve essere un intero >= 0 o None")
            if self.guscio < 0:
                raise ValueError("Il guscio deve essere un indice >= 0")

        # Ordine di creazione sequenziale (product-spec #02)
        if self.ordine_creazione is not None:
            if isinstance(self.ordine_creazione, bool) or not isinstance(
                self.ordine_creazione, int
            ):
                raise TypeError("L'ordine di creazione deve essere un intero >= 0 o None")
            if self.ordine_creazione < 0:
                raise ValueError("L'ordine di creazione deve essere >= 0")


def determina_guscio(isola: Isola, world: World) -> int | None:
    """Deriva l'indice del guscio in cui cade il centro dell'isola.

    Regola deterministica (product-spec #02): l'isola appartiene al primo
    guscio il cui raggio è maggiore o uguale alla distanza 3D del centro
    dell'isola dal centro del mondo (l'origine; il nucleo è fisso al centro,
    D7). Se la distanza supera tutti i raggi dei gusci, restituisce ``None``.

    Args:
        isola: L'isola di cui si vuole determinare il guscio.
        world: Il mondo contenente i gusci concentrici.

    Returns:
        L'indice del guscio (0-based) oppure None se oltre l'ultimo guscio.
    """
    distanza = math.sqrt(isola.x**2 + isola.y**2 + isola.z**2)
    for indice, raggio in enumerate(world.shells):
        if distanza <= raggio:
            return indice
    return None