"""Salvataggio e caricamento dello stato del mondo in JSON (product-spec #11).

Schema v2.0.0 (decisione D10, issue #27): payload flat con i campi
``version``, ``settings``, ``current_turn``, ``islands`` e ``turn_history``.
Gli ``obstacles`` statici della vecchia spec sono RIMOSSI: se servirà un
ostacolo lo si modellerà come isola con spostamento base 0.

Breaking change rispetto allo schema 1.x (wrapper ``timestamp``/``schema``/
``data``): i file con versione precedente non vengono caricati.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # solo per i type hint, non importato a runtime
    from src.world import Isola, World

#: Versione corrente dello schema di persistenza (semantica).
#: 2.0.0: modello mondo 3D + schema flat D10 (issue #27); breaking change
#: rispetto a 1.1.0 (wrapper timestamp/schema/data, modello 2D).
SCHEMA_VERSION = "2.0.0"

#: Campi obbligatori alla radice di ogni file di stato del mondo (schema D10).
CAMPI_OBBLIGATORI = ("version", "settings", "current_turn", "islands", "turn_history")


def save_world(
    world: "World",
    islands: list["Isola"],
    output_path: str,
    current_turn: int = 1,
    turn_history: list[dict[str, Any]] | None = None,
) -> None:
    """Salva lo stato del mondo in JSON con schema v2.0.0 (D10).

    Args:
        world: Il modello del mondo da persistere.
        islands: Lista delle isole correnti (anche vuota).
        output_path: Percorso del file di destinazione; le directory
            mancanti vengono create automaticamente.
        current_turn: Turno corrente della simulazione (default 1); serve alla
            ripresa deterministica dopo la riapertura (#24/#11).
        turn_history: Storico degli snapshot di turno (default lista vuota).

    Il file prodotto è umano-leggibile (indent=2) e contiene esattamente:
    ``version``, ``settings`` (width, depth, radius, shells, collision_enabled,
    guides_visible), ``current_turn``, ``islands`` e ``turn_history``.
    """
    payload = {
        "version": SCHEMA_VERSION,
        "settings": {
            "width": world.width,
            "depth": world.depth,
            "radius": world.radius,
            "shells": list(world.shells),
            "collision_enabled": world.collision_enabled,
            "guides_visible": world.guides_visible,
        },
        "current_turn": current_turn,
        "islands": [asdict(isola) for isola in islands],
        "turn_history": turn_history if turn_history is not None else [],
    }

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


def load_world(input_path: str) -> dict:
    """Carica lo stato del mondo da JSON validando lo schema v2.0.0 (D10).

    Args:
        input_path: Percorso del file JSON da leggere.

    Returns:
        Il contenuto completo del file come dizionario.

    Raises:
        ValueError: Se il file non è un oggetto JSON valido, se manca o non
            corrisponde alla versione di schema attesa (i file 1.x sono
            rifiutati: breaking change dichiarata), o se manca uno dei campi
            obbligatori dello schema D10. Un file illeggibile non viene
            caricato e il mondo aperto non viene sostituito (#24/#11).
    """
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise ValueError("Il file JSON non contiene un oggetto valido")

    if "version" not in data:
        raise ValueError("File manca il campo obbligatorio 'version'")

    if data["version"] != SCHEMA_VERSION:
        raise ValueError(
            f"Versione schema non supportata: '{data['version']}' "
            f"(attesa {SCHEMA_VERSION})"
        )

    for campo in CAMPI_OBBLIGATORI:
        if campo not in data:
            raise ValueError(f"File manca il campo obbligatorio '{campo}'")

    return data