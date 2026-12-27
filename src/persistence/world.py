"""Salvataggio e caricamento dello stato del mondo in JSON (product-spec #05).

Schema versionato: ogni file contiene i campi obbligatori
``version``, ``timestamp``, ``schema`` e ``data``. La versione dello schema
va incrementata a ogni modifica strutturale dei dati persistiti.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # solo per i type hint, non importato a runtime
    from src.world import Isola, World

#: Versione corrente dello schema di persistenza (semantica).
#: 1.1.0: aggiunti campi variazioni/guscio/ordine_creazione a Isola (#15/#02).
SCHEMA_VERSION = "1.1.0"

#: Campi obbligatori alla radice di ogni file di stato del mondo.
CAMPI_OBBLIGATORI = ("version", "timestamp", "schema", "data")


def save_world(world: "World", islands: list["Isola"], output_path: str) -> None:
    """Salva lo stato del mondo in JSON con schema versionato.

    Args:
        world: Il modello del mondo da persistere.
        islands: Lista delle isole correnti (anche vuota).
        output_path: Percorso del file di destinazione; le directory
            mancanti vengono create automaticamente.

    Il file prodotto è umano-leggibile (indent=2) e contiene:
    ``version``, ``timestamp`` (ISO/UTC), ``schema`` (descrizione) e
    ``data`` (stato completo serializzabile).
    """
    payload = {
        "version": SCHEMA_VERSION,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "schema": {
            "world": {
                "radius_outer": world.radius_outer,
                "shells": list(world.shells),
                "seed": world.seed,
            },
            "islands": [{"id": i.id, "nome": i.nome} for i in islands],
        },
        "data": {
            "world": asdict(world),
            "islands": [asdict(isola) for isola in islands],
        },
    }

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


def load_world(input_path: str) -> dict:
    """Carica lo stato del mondo da JSON validando lo schema versionato.

    Args:
        input_path: Percorso del file JSON da leggere.

    Returns:
        Il contenuto completo del file come dizionario.

    Raises:
        ValueError: Se il file non è un oggetto JSON valido o se manca uno
            dei campi obbligatori (``version``, ``timestamp``, ``schema``,
            ``data``).
    """
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise ValueError("Il file JSON non contiene un oggetto valido")

    for campo in CAMPI_OBBLIGATORI:
        if campo not in data:
            raise ValueError(f"File manca il campo obbligatorio '{campo}'")

    return data
