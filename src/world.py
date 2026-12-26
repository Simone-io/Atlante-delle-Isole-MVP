"""Modelli del mondo e delle isole (Issue #15/#02).

Fonte di verità: docs/product-spec.md, requisito #01 "Modello mondo e isole".

Vincoli principali:
- Coordinate come numeri reali (float/int)
- Raggio esterno del mondo positivo (> 0)
- Gusci concentrici ordinati in modo crescente, tutti < radius_outer
- Seed intero POSITIVO obbligatorio per il determinismo (spec #06)
"""

from __future__ import annotations

from dataclasses import dataclass, field


def _is_number(value: object) -> bool:
    """True se value è un numero reale (int o float, esclusi i bool)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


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
    """

    id: str
    nome: str
    x: float
    y: float
    raggio: float
    seed: int = 42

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