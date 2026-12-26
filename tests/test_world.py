"""Test per il modello del mondo e delle isole (Issue #15/#02).

Copre i requisiti della product-spec:
- #01 Modello mondo e isole: World (coordinate, raggio esterno positivo,
  gusci concentrici ordinati) e Isola (ID univoco non vuoto, nome 1-50
  caratteri, posizione, raggio positivo, seed intero POSITIVO obbligatorio)
- #05 Persistenza: salvataggio/caricamento JSON con schema versionato
- #06 Determinismo: stesso seed = stessa sequenza di casualità

Workflow TDD Red-Green: questi test vengono scritti PRIMA dell'implementazione.
"""

import json
import random
from dataclasses import FrozenInstanceError, asdict
from datetime import datetime
from pathlib import Path

import pytest

from src.persistence.world import load_world, save_world
from src.world import Isola, World


# ---------------------------------------------------------------------------
# World — happy path
# ---------------------------------------------------------------------------


class TestWorldCreation:
    """Test sulla corretta creazione del modello World."""

    def test_world_valido_con_default(self):
        world = World(x=0.0, y=0.0, radius_outer=100.0)
        assert world.x == 0.0
        assert world.y == 0.0
        assert world.radius_outer == 100.0
        # Gusci concentrici di default (product-spec #01: es. [10, 20, 30])
        assert world.shells == [10.0, 20.0, 30.0]
        # Seed di default per il determinismo
        assert world.seed == 42

    def test_world_valido_con_parametri_custom(self):
        world = World(
            x=1.5, y=-2.5, radius_outer=500.0, shells=[50.0, 100.0, 250.0], seed=7
        )
        assert world.x == 1.5
        assert world.y == -2.5
        assert world.radius_outer == 500.0
        assert world.shells == [50.0, 100.0, 250.0]
        assert world.seed == 7

    def test_world_accetta_interi_come_coordinate(self):
        # Le coordinate sono numeri reali: anche int devono essere accettati.
        # radius_outer=100 per contenere i gusci di default [10, 20, 30].
        world = World(x=1, y=2, radius_outer=100)
        assert world.x == 1
        assert world.y == 2

    def test_world_frozen_immutabile(self):
        world = World(x=0.0, y=0.0, radius_outer=100.0)
        with pytest.raises(FrozenInstanceError):
            world.radius_outer = 999.0


# ---------------------------------------------------------------------------
# World — validazione in __post_init__
# ---------------------------------------------------------------------------


class TestWorldValidazione:
    """Test sui vincoli di validazione del mondo (product-spec #01)."""

    def test_radius_outer_zero_non_valido(self):
        # Vincolo: raggio esterno deve essere positivo (> 0)
        with pytest.raises(ValueError, match="radius_outer"):
            World(x=0.0, y=0.0, radius_outer=0.0)

    def test_radius_outer_negativo_non_valido(self):
        with pytest.raises(ValueError, match="radius_outer"):
            World(x=0.0, y=0.0, radius_outer=-10.0)

    def test_shell_non_positiva_non_valida(self):
        # Vincolo: ogni guscio deve essere > 0
        with pytest.raises(ValueError, match="[Ss]hell"):
            World(x=0.0, y=0.0, radius_outer=100.0, shells=[0.0, 20.0])

    def test_shell_negativa_non_valida(self):
        with pytest.raises(ValueError, match="[Ss]hell"):
            World(x=0.0, y=0.0, radius_outer=100.0, shells=[-5.0, 20.0])

    def test_shell_uguale_al_radius_non_valida(self):
        # Vincolo: guscio interno < raggio esterno (shell >= radius_outer invalido)
        with pytest.raises(ValueError, match="[Ss]hell"):
            World(x=0.0, y=0.0, radius_outer=100.0, shells=[50.0, 100.0])

    def test_shell_oltre_radius_non_valida(self):
        with pytest.raises(ValueError, match="[Ss]hell"):
            World(x=0.0, y=0.0, radius_outer=100.0, shells=[50.0, 150.0])

    def test_shell_non_ordinate_non_valide(self):
        # Vincolo product-spec: gusci concentrici ordinati in modo crescente
        with pytest.raises(ValueError, match="crescente"):
            World(x=0.0, y=0.0, radius_outer=100.0, shells=[30.0, 10.0, 20.0])

    def test_shell_duplicati_non_validi(self):
        # Gusci concentrici distinti: raggi duplicati non hanno senso
        with pytest.raises(ValueError, match="crescente"):
            World(x=0.0, y=0.0, radius_outer=100.0, shells=[10.0, 10.0, 30.0])

    def test_coordinate_non_numeriche_type_error(self):
        with pytest.raises(TypeError):
            World(x="abc", y=0.0, radius_outer=100.0)

    def test_radius_outer_non_numerico_type_error(self):
        with pytest.raises(TypeError):
            World(x=0.0, y=0.0, radius_outer="grande")  # type: ignore[arg-type]

    def test_shell_non_numerica_type_error(self):
        with pytest.raises(TypeError):
            World(x=0.0, y=0.0, radius_outer=100.0, shells=["abc"])  # type: ignore[list-item]

    def test_seed_non_intero_type_error(self):
        # Il seed deve essere un intero (non float, non stringa)
        with pytest.raises(TypeError):
            World(x=0.0, y=0.0, radius_outer=100.0, seed=3.14)

    def test_seed_non_positivo_non_valido(self):
        # Determinismo: seed intero POSITIVO obbligatorio (> 0)
        with pytest.raises(ValueError, match="[Ss]eed"):
            World(x=0.0, y=0.0, radius_outer=100.0, seed=0)

    def test_seed_negativo_non_valido(self):
        with pytest.raises(ValueError, match="[Ss]eed"):
            World(x=0.0, y=0.0, radius_outer=100.0, seed=-42)


# ---------------------------------------------------------------------------
# Isola — happy path
# ---------------------------------------------------------------------------


class TestIsolaCreation:
    """Test sulla corretta creazione del modello Isola."""

    def test_isola_valida_con_default(self):
        isola = Isola(id="i1", nome="Isola A", x=10.5, y=20.3, raggio=5.0)
        assert isola.id == "i1"
        assert isola.nome == "Isola A"
        assert isola.x == 10.5
        assert isola.y == 20.3
        assert isola.raggio == 5.0
        # Seed di default per il determinismo
        assert isola.seed == 42

    def test_isola_con_seed_custom(self):
        isola = Isola(id="i2", nome="Isola B", x=0.0, y=0.0, raggio=1.0, seed=123)
        assert isola.seed == 123

    def test_isola_frozen_immutabile(self):
        isola = Isola(id="i1", nome="A", x=0.0, y=0.0, raggio=1.0)
        with pytest.raises(FrozenInstanceError):
            isola.raggio = 99.0

    def test_isola_stessi_parametri_uguali(self):
        # Due isole con gli stessi parametri sono equivalenti (value equality)
        a = Isola(id="i1", nome="A", x=1.0, y=2.0, raggio=3.0, seed=7)
        b = Isola(id="i1", nome="A", x=1.0, y=2.0, raggio=3.0, seed=7)
        assert a == b


# ---------------------------------------------------------------------------
# Isola — validazione in __post_init__
# ---------------------------------------------------------------------------


class TestIsolaValidazione:
    """Test sui vincoli di validazione dell'isola (product-spec #01/#02)."""

    def test_id_vuoto_non_valido(self):
        with pytest.raises(ValueError, match="ID"):
            Isola(id="", nome="A", x=0.0, y=0.0, raggio=1.0)

    def test_id_solo_spazi_non_valido(self):
        with pytest.raises(ValueError, match="ID"):
            Isola(id="   ", nome="A", x=0.0, y=0.0, raggio=1.0)

    def test_id_non_stringa_type_error(self):
        with pytest.raises(TypeError):
            Isola(id=123, nome="A", x=0.0, y=0.0, raggio=1.0)  # type: ignore[arg-type]

    def test_nome_vuoto_non_valido(self):
        # Vincolo product-spec #02: nome non vuoto (1-50 caratteri)
        with pytest.raises(ValueError, match="[Nn]ome"):
            Isola(id="i1", nome="", x=0.0, y=0.0, raggio=1.0)

    def test_nome_solo_spazi_non_valido(self):
        with pytest.raises(ValueError, match="[Nn]ome"):
            Isola(id="i1", nome="   ", x=0.0, y=0.0, raggio=1.0)

    def test_nome_troppo_lungo_non_valido(self):
        # Vincolo: nome max 50 caratteri
        with pytest.raises(ValueError, match="50"):
            Isola(id="i1", nome="x" * 51, x=0.0, y=0.0, raggio=1.0)

    def test_nome_esattamente_50_caratteri_valido(self):
        # Boundary: 50 caratteri è il limite massimo accettato
        isola = Isola(id="i1", nome="x" * 50, x=0.0, y=0.0, raggio=1.0)
        assert len(isola.nome) == 50

    def test_raggio_zero_non_valido(self):
        # Vincolo: raggio positivo (> 0), zero escluso
        with pytest.raises(ValueError, match="[Rr]aggio"):
            Isola(id="i1", nome="A", x=0.0, y=0.0, raggio=0.0)

    def test_raggio_negativo_non_valido(self):
        with pytest.raises(ValueError, match="[Rr]aggio"):
            Isola(id="i1", nome="A", x=0.0, y=0.0, raggio=-2.5)

    def test_seed_zero_non_valido(self):
        # Determinismo: seed intero POSITIVO obbligatorio (> 0), zero escluso
        with pytest.raises(ValueError, match="[Ss]eed"):
            Isola(id="i1", nome="A", x=0.0, y=0.0, raggio=1.0, seed=0)

    def test_seed_negativo_non_valido(self):
        with pytest.raises(ValueError, match="[Ss]eed"):
            Isola(id="i1", nome="A", x=0.0, y=0.0, raggio=1.0, seed=-1)

    def test_seed_float_non_intero_type_error(self):
        # Il seed deve essere un intero: i float non sono ammessi
        with pytest.raises(TypeError):
            Isola(id="i1", nome="A", x=0.0, y=0.0, raggio=1.0, seed=42.0)  # type: ignore[arg-type]

    def test_coordinate_non_numeriche_type_error(self):
        with pytest.raises(TypeError):
            Isola(id="i1", nome="A", x="lontano", y=0.0, raggio=1.0)  # type: ignore[arg-type]

    def test_nome_non_stringa_type_error(self):
        with pytest.raises(TypeError):
            Isola(id="i1", nome=123, x=0.0, y=0.0, raggio=1.0)  # type: ignore[arg-type]

    def test_raggio_non_numerico_type_error(self):
        with pytest.raises(TypeError):
            Isola(id="i1", nome="A", x=0.0, y=0.0, raggio="molto")  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Determinismo (preparazione per Issue #19/#06)
# ---------------------------------------------------------------------------


class TestDeterminismo:
    """Il seed deve garantire che stesso seed = stessa sequenza di casualità."""

    def test_stesso_seed_stessa_sequenza(self):
        r1 = random.Random(42)
        r2 = random.Random(42)
        seq1 = [r1.random() for _ in range(10)]
        seq2 = [r2.random() for _ in range(10)]
        assert seq1 == seq2

    def test_seed_diversi_sequenze_diverse(self):
        r1 = random.Random(42)
        r2 = random.Random(43)
        seq1 = [r1.random() for _ in range(10)]
        seq2 = [r2.random() for _ in range(10)]
        assert seq1 != seq2


# ---------------------------------------------------------------------------
# Persistenza JSON con schema versionato (product-spec #05)
# ---------------------------------------------------------------------------


class TestPersistenza:
    """Test su save_world/load_world: schema versionato e integrità dei dati."""

    def _mondo_esempio(self):
        world = World(
            x=1.0, y=-2.0, radius_outer=500.0, shells=[10.0, 20.0, 30.0], seed=99
        )
        islands = [
            Isola(id="i1", nome="Isola A", x=10.5, y=20.3, raggio=5.0, seed=1),
            Isola(id="i2", nome="Isola B", x=-3.0, y=7.0, raggio=2.5),
        ]
        return world, islands

    def test_save_load_roundtrip_integrità_dati(self, tmp_path):
        # Salvare, ricaricare e verificare che i dati siano intatti
        world, islands = self._mondo_esempio()
        out = tmp_path / "mondo.json"
        save_world(world, islands, str(out))

        loaded = load_world(str(out))
        assert loaded["data"]["world"] == asdict(world)
        assert loaded["data"]["islands"] == [asdict(i) for i in islands]

    def test_schema_versionato_con_campi_obbligatori(self, tmp_path):
        # Vincolo product-spec #05: schema con version, timestamp, schema, data
        world, islands = self._mondo_esempio()
        out = tmp_path / "mondo.json"
        save_world(world, islands, str(out))

        loaded = load_world(str(out))
        assert set(loaded.keys()) >= {"version", "timestamp", "schema", "data"}
        assert loaded["version"] == "1.0.0"

    def test_timestamp_iso_parseabile(self, tmp_path):
        world, islands = self._mondo_esempio()
        out = tmp_path / "mondo.json"
        save_world(world, islands, str(out))

        loaded = load_world(str(out))
        # Il timestamp deve essere un ISO timestamp valido (parseabile)
        parsed = datetime.fromisoformat(loaded["timestamp"])
        assert parsed.tzinfo is not None  # timestamp in UTC

    def test_schema_descrive_mondo_e_isole(self, tmp_path):
        world, islands = self._mondo_esempio()
        out = tmp_path / "mondo.json"
        save_world(world, islands, str(out))

        loaded = load_world(str(out))
        assert loaded["schema"]["world"]["radius_outer"] == 500.0
        assert loaded["schema"]["world"]["shells"] == [10.0, 20.0, 30.0]
        assert [i["id"] for i in loaded["schema"]["islands"]] == ["i1", "i2"]

    def test_json_umanamente_leggibile_indentato(self, tmp_path):
        # Vincolo product-spec #05: formato JSON umano-leggibile (indentazione)
        world, islands = self._mondo_esempio()
        out = tmp_path / "mondo.json"
        save_world(world, islands, str(out))

        testo = out.read_text(encoding="utf-8")
        assert "\n" in testo  # su più righe → indentato
        json.loads(testo)  # e comunque JSON valido

    def test_save_crea_directory_inesistente(self, tmp_path):
        world, islands = self._mondo_esempio()
        out = tmp_path / "sub" / "dir" / "mondo.json"
        save_world(world, islands, str(out))
        assert out.exists()

    def test_save_mondo_senza_isole(self, tmp_path):
        # Boundary: mondo valido con lista isole vuota
        world = World(x=0.0, y=0.0, radius_outer=100.0)
        out = tmp_path / "vuoto.json"
        save_world(world, [], str(out))

        loaded = load_world(str(out))
        assert loaded["data"]["islands"] == []

    def test_load_file_senza_version_solleva_errore(self, tmp_path):
        # Validazione schema versionato: il campo 'version' è obbligatorio
        bad = tmp_path / "bad.json"
        bad.write_text('{"foo": 1}', encoding="utf-8")
        with pytest.raises(ValueError, match="version"):
            load_world(str(bad))

    def test_load_file_senza_data_solleva_errore(self, tmp_path):
        bad = tmp_path / "bad.json"
        bad.write_text(
            '{"version": "1.0.0", "timestamp": "x", "schema": {}}', encoding="utf-8"
        )
        with pytest.raises(ValueError, match="data"):
            load_world(str(bad))

    def test_load_json_non_oggetto_solleva_errore(self, tmp_path):
        # La radice del file deve essere un oggetto JSON, non una lista
        bad = tmp_path / "bad.json"
        bad.write_text("[1, 2, 3]", encoding="utf-8")
        with pytest.raises(ValueError, match="oggetto"):
            load_world(str(bad))

    def test_load_file_esistente(self, tmp_path):
        # Happy path: il file viene trovato e letto correttamente
        world, islands = self._mondo_esempio()
        out = Path(tmp_path) / "esiste.json"
        save_world(world, islands, str(out))
        assert load_world(str(out))["version"] == "1.0.0"