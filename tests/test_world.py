"""Test per il modello del mondo e delle isole 3D (Issue #15/#02, D1).

Copre i requisiti della product-spec v2.0.0:
- #02 Modello mondo e isole (3D): World (width/depth, raggio nucleo, gusci
  concentrici [115, 205, 285], collision_enabled, guides_visible) e Isola
  (posizione XYZ, dimensioni L/H/D, spostamento base per asse ± variazione,
  seed intero POSITIVO obbligatorio, guscio, ordine di creazione)
- #11 Persistenza: schema JSON v2.0.0 (D10): settings + current_turn +
  islands + turn_history, senza obstacles statici
- Determinismo: stesso seed = stessa sequenza di casualità

Workflow TDD Red-Green: questi test vengono scritti PRIMA dell'implementazione.
"""

import json
import random
from dataclasses import FrozenInstanceError, asdict
from pathlib import Path

import pytest

from src.persistence.world import (
    SCHEMA_VERSION,
    load_world,
    save_world,
    world_from_dict,
)
from src.world import (
    Isola,
    Nucleo,
    World,
    aggiorna_configurazione,
    determina_guscio,
    gusci_fuori_mondo,
)


# ---------------------------------------------------------------------------
# World — happy path (modello 3D, issue #27 D1)
# ---------------------------------------------------------------------------


class TestWorldCreation:
    """Test sulla corretta creazione del modello World 3D."""

    def test_world_valido_con_default(self):
        world = World(width=1000.0, depth=620.0)
        assert world.width == 1000.0
        assert world.depth == 620.0
        # Nucleo: raggio di default (D7)
        assert world.radius == 47.0
        # Gusci concentrici di default (design doc / D10)
        assert world.shells == [115.0, 205.0, 285.0]
        # Collisione nucleo attiva di default (D7), cerchi guida visibili (D8)
        assert world.collision_enabled is True
        assert world.guides_visible is True

    def test_world_default_quadrato(self):
        # Default: width == depth → mondo quadrato in pianta (#16/#03).
        # Rende più semplici proiezioni e verifica dei gusci; il rettangolo
        # resta possibile passando esplicitamente width != depth.
        world = World()
        assert world.width == 1000.0
        assert world.depth == 1000.0
        assert world.width == world.depth

    def test_world_default_ospita_i_gusci_di_default(self):
        # Coerenza: con i default il guscio esterno (285) sta dentro il mondo
        # quadrato (semi-assse 500 > 285), quindi nessun guscio è fuori.
        world = World()
        assert gusci_fuori_mondo(world) == []

    def test_world_valido_con_parametri_custom(self):
        world = World(
            width=2000.0,
            depth=1500.0,
            radius=60.0,
            shells=[100.0, 300.0, 500.0],
            collision_enabled=False,
            guides_visible=False,
        )
        assert world.width == 2000.0
        assert world.depth == 1500.0
        assert world.radius == 60.0
        assert world.shells == [100.0, 300.0, 500.0]
        assert world.collision_enabled is False
        assert world.guides_visible is False

    def test_world_accetta_interi_come_dimensioni(self):
        # Le dimensioni sono numeri reali: anche int devono essere accettati.
        world = World(width=1000, depth=620)
        assert world.width == 1000
        assert world.depth == 620

    def test_world_frozen_immutabile(self):
        world = World(width=1000.0, depth=620.0)
        with pytest.raises(FrozenInstanceError):
            world.width = 999.0


# ---------------------------------------------------------------------------
# World — validazione in __post_init__
# ---------------------------------------------------------------------------


class TestWorldValidazione:
    """Test sui vincoli di validazione del mondo (product-spec #02)."""

    def test_width_zero_non_valido(self):
        # Vincolo: width deve essere positivo (> 0)
        with pytest.raises(ValueError, match="width"):
            World(width=0.0, depth=620.0)

    def test_width_negativo_non_valido(self):
        with pytest.raises(ValueError, match="width"):
            World(width=-10.0, depth=620.0)

    def test_depth_zero_non_valido(self):
        with pytest.raises(ValueError, match="depth"):
            World(width=1000.0, depth=0.0)

    def test_depth_negativo_non_valido(self):
        with pytest.raises(ValueError, match="depth"):
            World(width=1000.0, depth=-620.0)

    def test_radius_nucleo_zero_non_valido(self):
        # Nucleo (D7): raggio positivo (> 0)
        with pytest.raises(ValueError, match="radius"):
            World(width=1000.0, depth=620.0, radius=0.0)

    def test_radius_nucleo_negativo_non_valido(self):
        with pytest.raises(ValueError, match="radius"):
            World(width=1000.0, depth=620.0, radius=-47.0)

    def test_shell_non_positiva_non_valida(self):
        # Vincolo: ogni guscio deve essere > 0
        with pytest.raises(ValueError, match="[Ss]hell"):
            World(width=1000.0, depth=620.0, shells=[0.0, 205.0])

    def test_shell_negativa_non_valida(self):
        with pytest.raises(ValueError, match="[Ss]hell"):
            World(width=1000.0, depth=620.0, shells=[-5.0, 205.0])

    def test_shell_non_ordinate_non_valide(self):
        # Vincolo product-spec: gusci concentrici ordinati in modo crescente
        with pytest.raises(ValueError, match="crescente"):
            World(width=1000.0, depth=620.0, shells=[300.0, 115.0, 285.0])

    def test_shell_duplicati_non_validi(self):
        # Gusci concentrici distinti: raggi duplicati non hanno senso
        with pytest.raises(ValueError, match="crescente"):
            World(width=1000.0, depth=620.0, shells=[115.0, 115.0, 285.0])

    def test_width_non_numerico_type_error(self):
        with pytest.raises(TypeError):
            World(width="grande", depth=620.0)  # type: ignore[arg-type]

    def test_depth_non_numerico_type_error(self):
        with pytest.raises(TypeError):
            World(width=1000.0, depth=None)  # type: ignore[arg-type]

    def test_radius_nucleo_non_numerico_type_error(self):
        with pytest.raises(TypeError):
            World(width=1000.0, depth=620.0, radius="piccolo")  # type: ignore[arg-type]

    def test_shell_non_numerica_type_error(self):
        with pytest.raises(TypeError):
            World(width=1000.0, depth=620.0, shells=["abc"])  # type: ignore[list-item]

    def test_width_nan_non_valido(self):
        # NaN sfugge ai confronti di range: va rifiutato esplicitamente
        with pytest.raises((TypeError, ValueError)):
            World(width=float("nan"), depth=620.0)

    def test_depth_infinito_non_valido(self):
        # inf passa il confronto > 0 ma produce geometria invalida
        with pytest.raises((TypeError, ValueError)):
            World(width=1000.0, depth=float("inf"))

    def test_shell_nan_non_valida(self):
        with pytest.raises((TypeError, ValueError)):
            World(width=1000.0, depth=620.0, shells=[float("nan")])

    def test_dimensione_bool_non_valida(self):
        # bool è sottotipo di int: deve essere escluso esplicitamente
        with pytest.raises(TypeError):
            World(width=True, depth=620.0)  # type: ignore[arg-type]

    def test_collision_enabled_non_booleano_type_error(self):
        with pytest.raises(TypeError):
            World(
                width=1000.0, depth=620.0, collision_enabled="sì"
            )  # type: ignore[arg-type]

    def test_guides_visible_non_booleano_type_error(self):
        with pytest.raises(TypeError):
            World(width=1000.0, depth=620.0, guides_visible=1)  # type: ignore[arg-type]

    def test_shells_non_iterabile_type_error(self):
        # Un valore scalare al posto della lista deve produrre un errore di
        # dominio esplicito, non "'float' object is not iterable"
        with pytest.raises(TypeError, match="shells"):
            World(width=1000.0, depth=620.0, shells=285.0)  # type: ignore[arg-type]

    def test_shells_vuota_accettata_con_guscio_implicito(self):
        # shells=[] è ammesso (decisions.md rev 2.7): il guscio esterno
        # implicito coincide con il limite orizzontale del mondo, quindi
        # nessun guscio esplicito può uscire dal mondo.
        mondo = World(width=600.0, depth=600.0, shells=[])
        assert mondo.shells == []
        assert gusci_fuori_mondo(mondo) == []

    def test_shells_e_guides_visible_keyword_only(self):
        # shells/guides_visible sono keyword-only: la forma posizionale legacy
        # (width, depth, radius, ...) non viene reinterpretata silenziosamente
        with pytest.raises(TypeError):
            World(1000.0, 620.0, [115.0])  # type: ignore[misc]


# ---------------------------------------------------------------------------
# Isola — happy path (modello 3D: XYZ + L/H/D, issue #27 D1)
# ---------------------------------------------------------------------------


class TestIsolaCreation:
    """Test sulla corretta creazione del modello Isola."""

    def test_isola_valida_con_default(self):
        isola = Isola(nome="Isola A", x=10.5, y=20.3, z=-4.0, lunghezza=8.0, altezza=3.0, profondita=5.0)
        assert isola.nome == "Isola A"
        assert isola.x == 10.5
        assert isola.y == 20.3
        assert isola.z == -4.0
        assert isola.lunghezza == 8.0
        assert isola.altezza == 3.0
        assert isola.profondita == 5.0
        # Seed di default per il determinismo
        assert isola.seed == 42

    def test_isola_con_seed_custom(self):
        isola = Isola(nome="Isola B", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0, seed=123)
        assert isola.seed == 123

    def test_isola_frozen_immutabile(self):
        isola = Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)
        with pytest.raises(FrozenInstanceError):
            isola.lunghezza = 99.0

    def test_isola_stessi_parametri_uguali(self):
        # Due isole con gli stessi parametri sono equivalenti (value equality)
        kwargs = dict(nome="A", x=1.0, y=2.0, z=3.0, lunghezza=4.0, altezza=5.0, profondita=6.0, seed=7)
        assert Isola(**kwargs) == Isola(**kwargs)


# ---------------------------------------------------------------------------
# Isola — validazione in __post_init__
# ---------------------------------------------------------------------------


class TestIsolaValidazione:
    """Test sui vincoli di validazione dell'isola (product-spec #02)."""

    def test_nome_vuoto_non_valido(self):
        # Vincolo product-spec: nome non vuoto (1-50 caratteri)
        with pytest.raises(ValueError, match="[Nn]ome"):
            Isola(nome="", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)

    def test_nome_solo_spazi_non_valido(self):
        with pytest.raises(ValueError, match="[Nn]ome"):
            Isola(nome="   ", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)

    def test_nome_troppo_lungo_non_valido(self):
        # Vincolo: nome max 50 caratteri
        with pytest.raises(ValueError, match="50"):
            Isola(nome="x" * 51, x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)

    def test_nome_esattamente_50_caratteri_valido(self):
        # Boundary: 50 caratteri è il limite massimo accettato
        isola = Isola(nome="x" * 50, x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)
        assert len(isola.nome) == 50

    def test_nome_non_stringa_type_error(self):
        with pytest.raises(TypeError):
            Isola(nome=123, x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)  # type: ignore[arg-type]

    def test_lunghezza_zero_non_valida(self):
        # Vincolo: dimensioni L/H/D positive (> 0), zero escluso
        with pytest.raises(ValueError, match="[Ll]unghezza"):
            Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=0.0, altezza=1.0, profondita=1.0)

    def test_altezza_negativa_non_valida(self):
        with pytest.raises(ValueError, match="[Aa]ltezza"):
            Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=-2.5, profondita=1.0)

    def test_profondita_nan_non_valida(self):
        # NaN passa i confronti di range: va rifiutato esplicitamente
        with pytest.raises((TypeError, ValueError)):
            Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=float("nan"))

    def test_dimensione_non_numerica_type_error(self):
        with pytest.raises(TypeError):
            Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza="molto", altezza=1.0, profondita=1.0)  # type: ignore[arg-type]

    def test_coordinata_non_numerica_type_error(self):
        with pytest.raises(TypeError):
            Isola(nome="A", x="lontano", y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)  # type: ignore[arg-type]

    def test_coordinata_nan_non_valida(self):
        with pytest.raises((TypeError, ValueError)):
            Isola(nome="A", x=float("nan"), y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)

    def test_coordinata_infinita_non_valida(self):
        with pytest.raises((TypeError, ValueError)):
            Isola(nome="A", x=float("inf"), y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)

    def test_coordinata_bool_non_valida(self):
        # bool è sottotipo di int: deve essere escluso esplicitamente
        with pytest.raises(TypeError):
            Isola(nome="A", x=True, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)  # type: ignore[arg-type]

    def test_seed_zero_non_valido(self):
        # Determinismo: seed intero POSITIVO obbligatorio (> 0), zero escluso
        with pytest.raises(ValueError, match="[Ss]eed"):
            Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0, seed=0)

    def test_seed_negativo_non_valido(self):
        with pytest.raises(ValueError, match="[Ss]eed"):
            Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0, seed=-1)

    def test_seed_float_non_intero_type_error(self):
        # Il seed deve essere un intero: i float non sono ammessi
        with pytest.raises(TypeError):
            Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0, seed=42.0)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Isola — spostamento per asse, variazioni, guscio e ordine di creazione
# (product-spec #02/#06, issue #27 D4)
# ---------------------------------------------------------------------------


class TestIsolaSpostamentoEGuscio:
    """Test sui campi 'spostamento base ± variazione, guscio e ordine'.

    Il modello 3D sostituisce velocità/direzione angolare con lo spostamento
    base per asse (X/Y/Z) e le variazioni massime opzionali per asse (D4).
    """

    def test_spostamenti_default(self):
        isola = Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)
        assert isola.spostamento_base_x == 0.0
        assert isola.spostamento_base_y == 0.0
        assert isola.spostamento_base_z == 0.0
        assert isola.variazione_max_x is None
        assert isola.variazione_max_y is None
        assert isola.variazione_max_z is None
        assert isola.guscio is None
        assert isola.ordine_creazione is None

    def test_spostamento_base_per_asse(self):
        # Lo spostamento base può essere negativo: governa la direzione per asse
        isola = Isola(
            nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0,
            spostamento_base_x=5.0, spostamento_base_y=-2.0, spostamento_base_z=3.5,
        )
        assert isola.spostamento_base_x == 5.0
        assert isola.spostamento_base_y == -2.0
        assert isola.spostamento_base_z == 3.5

    def test_variazione_max_per_asse(self):
        # Variazioni massime opzionali per asse (>= 0)
        isola = Isola(
            nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0,
            variazione_max_x=2.0, variazione_max_y=None, variazione_max_z=0.5,
        )
        assert isola.variazione_max_x == 2.0
        assert isola.variazione_max_y is None
        assert isola.variazione_max_z == 0.5

    def test_variazione_zero_valida(self):
        # Boundary: variazione 0 = spostamento puramente base per quell'asse
        isola = Isola(
            nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0,
            variazione_max_x=0.0,
        )
        assert isola.variazione_max_x == 0.0

    def test_variazione_negativa_non_valida(self):
        with pytest.raises(ValueError, match="[Vv]ariazione"):
            Isola(
                nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0,
                variazione_max_x=-1.5,
            )

    def test_spostamento_base_non_numerico_type_error(self):
        with pytest.raises(TypeError):
            Isola(
                nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0,
                spostamento_base_x="veloce",  # type: ignore[arg-type]
            )

    def test_variazione_non_numerica_type_error(self):
        with pytest.raises(TypeError):
            Isola(
                nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0,
                variazione_max_y="molto",  # type: ignore[arg-type]
            )

    def test_guscio_valido(self):
        # Il master assegna il guscio (issue #17/#04): indice >= 0
        isola = Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0, guscio=2)
        assert isola.guscio == 2

    def test_guscio_negativo_non_valido(self):
        with pytest.raises(ValueError, match="[Gg]uscio"):
            Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0, guscio=-1)

    def test_guscio_non_intero_type_error(self):
        with pytest.raises(TypeError):
            Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0, guscio=1.5)  # type: ignore[arg-type]

    def test_ordine_creazione_valido(self):
        isola = Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0, ordine_creazione=3)
        assert isola.ordine_creazione == 3

    def test_ordine_creazione_zero_valido(self):
        # Boundary: l'ordine parte da 0 (primo elemento creato)
        isola = Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0, ordine_creazione=0)
        assert isola.ordine_creazione == 0

    def test_ordine_creazione_negativo_non_valido(self):
        with pytest.raises(ValueError, match="creazione"):
            Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0, ordine_creazione=-1)

    def test_ordine_creazione_non_intero_type_error(self):
        with pytest.raises(TypeError):
            Isola(
                nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0,
                ordine_creazione="primo",  # type: ignore[arg-type]
            )


# ---------------------------------------------------------------------------
# determina_guscio — derivazione del guscio dalla posizione 3D (product-spec #02)
# ---------------------------------------------------------------------------


class TestDeterminaGuscio:
    """L'isola a distanza d dal centro appartiene al primo guscio con raggio >= d.

    La distanza è euclidea 3D dall'origine (il nucleo è fisso al centro, D7).
    """

    def _mondo(self):
        return World(width=1000.0, depth=620.0, shells=[10.0, 20.0, 30.0])

    def test_centro_mondo_nel_primo_guscio(self):
        isola = Isola(nome="A", x=0.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)
        assert determina_guscio(isola, self._mondo()) == 0

    def test_dentro_il_primo_guscio(self):
        # Boundary: distanza <= raggio del guscio → appartiene a quel guscio
        isola = Isola(nome="A", x=5.0, y=5.0, z=5.0, lunghezza=1.0, altezza=1.0, profondita=1.0)  # d ≈ 8.66 ≤ 10
        assert determina_guscio(isola, self._mondo()) == 0

    def test_tra_primo_e_secondo_guscio(self):
        isola = Isola(nome="A", x=15.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)  # 10 < 15 ≤ 20
        assert determina_guscio(isola, self._mondo()) == 1

    def test_boundary_esattamente_sul_raggio_del_guscio(self):
        isola = Isola(nome="A", x=20.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)  # d == 20 → guscio 1
        assert determina_guscio(isola, self._mondo()) == 1

    def test_terzo_guscio(self):
        isola = Isola(nome="A", x=0.0, y=25.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)  # 20 < 25 ≤ 30
        assert determina_guscio(isola, self._mondo()) == 2

    def test_distanza_3D_non_solo_orizzontale(self):
        # La distanza considera tutti e tre gli assi: sqrt(16+9+0) = 5 ≤ 10
        isola = Isola(nome="A", x=4.0, y=3.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)
        assert determina_guscio(isola, self._mondo()) == 0

    def test_oltre_tutti_i_gusci_restituisce_none(self):
        isola = Isola(nome="A", x=100.0, y=0.0, z=0.0, lunghezza=1.0, altezza=1.0, profondita=1.0)  # d > 30
        assert determina_guscio(isola, self._mondo()) is None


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
# Persistenza JSON schema v2.0.0 (product-spec #11, decisione D10)
# ---------------------------------------------------------------------------


class TestPersistenza:
    """Test su save_world/load_world: schema v2.0.0 flat e integrità dei dati."""

    def _mondo_esempio(self):
        world = World(
            width=1000.0, depth=620.0, radius=47.0, shells=[115.0, 205.0, 285.0],
            collision_enabled=True, guides_visible=False,
        )
        islands = [
            Isola(
                nome="Isola A", x=10.5, y=20.3, z=-4.0, lunghezza=8.0, altezza=3.0,
                profondita=5.0, seed=1, guscio=0, ordine_creazione=0,
            ),
            Isola(
                nome="Isola B", x=-3.0, y=7.0, z=2.0, lunghezza=2.0, altezza=1.5,
                profondita=2.5, seed=99, guscio=1, ordine_creazione=1,
            ),
        ]
        return world, islands

    def test_save_load_roundtrip_integrità_dati(self, tmp_path):
        # Salvare, ricaricare e verificare che i dati siano intatti
        world, islands = self._mondo_esempio()
        out = tmp_path / "mondo.json"
        save_world(world, islands, str(out))

        loaded = load_world(str(out))
        assert loaded["settings"] == {
            "width": 1000.0,
            "depth": 620.0,
            "radius": 47.0,
            "shells": [115.0, 205.0, 285.0],
            "collision_enabled": True,
            "guides_visible": False,
        }
        assert loaded["islands"] == [asdict(i) for i in islands]

    def test_schema_v2_con_campi_obbligatori(self, tmp_path):
        # Schema D10: version + settings + current_turn + islands + turn_history
        world, islands = self._mondo_esempio()
        out = tmp_path / "mondo.json"
        save_world(world, islands, str(out))

        loaded = load_world(str(out))
        assert set(loaded.keys()) == {"version", "settings", "current_turn", "islands", "turn_history"}
        assert loaded["version"] == SCHEMA_VERSION == "2.0.0"

    def test_current_turn_e_turn_history_preservati(self, tmp_path):
        # Lo stato del turno deve sopravvivere al roundtrip (ripresa deterministica)
        world, islands = self._mondo_esempio()
        out = tmp_path / "mondo.json"
        history = [{"turno": 1, "isole": []}]
        save_world(world, islands, str(out), current_turn=5, turn_history=history)

        loaded = load_world(str(out))
        assert loaded["current_turn"] == 5
        assert loaded["turn_history"] == history

    def test_current_turn_default_a_1(self, tmp_path):
        world, islands = self._mondo_esempio()
        out = tmp_path / "mondo.json"
        save_world(world, islands, str(out))

        loaded = load_world(str(out))
        assert loaded["current_turn"] == 1
        assert loaded["turn_history"] == []

    def test_schema_non_contiene_obstacles(self, tmp_path):
        # D10: gli obstacles statici sono RIMOSSI dallo schema
        world, islands = self._mondo_esempio()
        out = tmp_path / "mondo.json"
        save_world(world, islands, str(out))

        testo = out.read_text(encoding="utf-8")
        assert "obstacles" not in testo

    def test_json_umanamente_leggibile_indentato(self, tmp_path):
        # Formato JSON umano-leggibile (indentazione)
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
        world = World(width=1000.0, depth=620.0)
        out = tmp_path / "vuoto.json"
        save_world(world, [], str(out))

        loaded = load_world(str(out))
        assert loaded["islands"] == []

    def test_load_file_senza_version_solleva_errore(self, tmp_path):
        # Validazione schema versionato: il campo 'version' è obbligatorio
        bad = tmp_path / "bad.json"
        bad.write_text('{"foo": 1}', encoding="utf-8")
        with pytest.raises(ValueError, match="version"):
            load_world(str(bad))

    def test_load_schema_vecchio_v1_solleva_errore(self, tmp_path):
        # Breaking change: i file con schema precedente (es. 1.1.0) non sono validi
        bad = tmp_path / "old.json"
        bad.write_text(
            '{"version": "1.1.0", "timestamp": "x", "schema": {}, "data": {}}',
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="[Ss]chema"):
            load_world(str(bad))

    def test_load_file_senza_campi_d10_solleva_errore(self, tmp_path):
        # Schema 2.0.0 ma senza i campi D10 obbligatori
        bad = tmp_path / "bad.json"
        bad.write_text('{"version": "2.0.0", "settings": {}}', encoding="utf-8")
        with pytest.raises(ValueError, match="current_turn"):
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
        assert load_world(str(out))["version"] == SCHEMA_VERSION


# ---------------------------------------------------------------------------
# Nucleo — entità concreta configurabile (Issue #16/#03, decisione D7)
# ---------------------------------------------------------------------------


class TestNucleo:
    """Test sul dataclass Nucleo: raggio configurabile e collisione nucleo."""

    def test_nucleo_default(self):
        # D7: raggio di default 47 (design doc), collisione attiva di default
        nucleo = Nucleo()
        assert nucleo.raggio == 47.0
        assert nucleo.collision_enabled is True

    def test_nucleo_custom(self):
        nucleo = Nucleo(raggio=60.0, collision_enabled=False)
        assert nucleo.raggio == 60.0
        assert nucleo.collision_enabled is False

    def test_raggio_zero_non_valido(self):
        # Vincolo: raggio del nucleo positivo (> 0), come per World.radius
        with pytest.raises(ValueError, match="radius"):
            Nucleo(raggio=0.0)

    def test_raggio_negativo_non_valido(self):
        with pytest.raises(ValueError, match="radius"):
            Nucleo(raggio=-47.0)

    def test_raggio_nan_non_valido(self):
        # NaN sfugge ai confronti di range: va rifiutato esplicitamente.
        # _is_number solleva sempre TypeError per valori non finiti.
        with pytest.raises(TypeError, match="radius"):
            Nucleo(raggio=float("nan"))

    def test_raggio_infinito_non_valido(self):
        # inf passa il confronto > 0 ma produce geometria invalida
        with pytest.raises(TypeError, match="radius"):
            Nucleo(raggio=float("inf"))

    def test_raggio_non_numerico_type_error(self):
        with pytest.raises(TypeError):
            Nucleo(raggio="grande")  # type: ignore[arg-type]

    def test_raggio_bool_non_valido(self):
        # bool è sottotipo di int: deve essere escluso esplicitamente
        with pytest.raises(TypeError):
            Nucleo(raggio=True)  # type: ignore[arg-type]

    def test_collision_enabled_non_booleano_type_error(self):
        with pytest.raises(TypeError):
            Nucleo(collision_enabled="sì")  # type: ignore[arg-type]

    def test_nucleo_frozen_immutabile(self):
        nucleo = Nucleo()
        with pytest.raises(FrozenInstanceError):
            nucleo.raggio = 99.0

    def test_nucleo_equality_valori_uguali(self):
        assert Nucleo(raggio=60.0, collision_enabled=False) == Nucleo(
            raggio=60.0, collision_enabled=False
        )

    def test_distanza_da_centro_origine(self):
        # Il nucleo è fisso all'origine (D7): la distanza dal centro è 0
        assert Nucleo().distanza_da_centro(0.0, 0.0, 0.0) == 0.0

    def test_distanza_da_centro_valore_noti(self):
        # Tripla pitagorica (0, 3, 4): distanza euclidea = 5
        assert Nucleo().distanza_da_centro(0.0, 3.0, 4.0) == pytest.approx(5.0)

    def test_distanza_da_centro_simmetrica(self):
        # La distanza non dipende dal segno delle coordinate
        nucleo = Nucleo()
        assert nucleo.distanza_da_centro(1.0, -2.0, 3.0) == pytest.approx(
            nucleo.distanza_da_centro(-1.0, 2.0, -3.0)
        )

    def test_distanza_da_centro_input_non_valido_type_error(self):
        # NaN/inf minerebbero il determinismo: rifiutati come nel resto del modello
        with pytest.raises(TypeError):
            Nucleo().distanza_da_centro(float("nan"), 0.0, 0.0)

    def test_collisione_attiva_riflette_collision_enabled(self):
        # Alias semantico per la logica di collisione (#21/#08): D7
        assert Nucleo().collisione_attiva is True
        assert Nucleo(collision_enabled=False).collisione_attiva is False


class TestWorldNucleo:
    """Test di integrazione World ↔ Nucleo (D7: entità concreta contenuta)."""

    def test_world_default_contiene_nucleo_default(self):
        world = World(width=1000.0, depth=620.0)
        assert isinstance(world.nucleo, Nucleo)
        assert world.nucleo.raggio == 47.0
        assert world.nucleo.collision_enabled is True

    def test_world_radius_deleghi_al_nucleo(self):
        # Compatibilità retroattiva: world.radius legge dal nucleo (D7)
        world = World(width=1000.0, depth=620.0, radius=60.0)
        assert world.radius == 60.0
        assert world.nucleo.raggio == 60.0

    def test_world_collision_enabled_deleghi_al_nucleo(self):
        world = World(width=1000.0, depth=620.0, collision_enabled=False)
        assert world.collision_enabled is False
        assert world.nucleo.collision_enabled is False

    def test_world_costruito_con_nucleo_custom(self):
        nucleo = Nucleo(raggio=80.0, collision_enabled=False)
        world = World(width=1000.0, depth=620.0, nucleo=nucleo)
        assert world.nucleo == nucleo
        assert world.radius == 80.0
        assert world.collision_enabled is False

    def test_world_nucleo_e_legacy_conflitto_type_error(self):
        # Non si possono passare entrambe le forme: ambiguità → errore esplicito
        with pytest.raises(TypeError, match="nucleo"):
            World(
                width=1000.0, depth=620.0,
                nucleo=Nucleo(raggio=80.0), radius=60.0,
            )

    def test_world_nucleo_non_istanza_type_error(self):
        # Il parametro nucleo accetta solo istanze di Nucleo
        with pytest.raises(TypeError, match="Nucleo"):
            World(width=1000.0, depth=620.0, nucleo={"raggio": 47.0})  # type: ignore[arg-type]

    def test_world_frozen_nucleo_non_sostituibile(self):
        world = World(width=1000.0, depth=620.0)
        with pytest.raises(FrozenInstanceError):
            world.nucleo = Nucleo(raggio=99.0)

    def test_world_equality_dipende_anche_dal_nucleo(self):
        w1 = World(width=1000.0, depth=620.0, radius=47.0)
        w2 = World(width=1000.0, depth=620.0, radius=60.0)
        assert w1 != w2


# ---------------------------------------------------------------------------
# aggiorna_configurazione — API atomica di configurazione (#16/#03)
# ---------------------------------------------------------------------------


class TestAggiornaConfigurazione:
    """Test su aggiorna_configurazione: aggiornamento atomico e validato."""

    def _world_base(self):
        return World(
            width=1000.0, depth=620.0, radius=47.0, shells=[115.0, 205.0, 285.0],
            collision_enabled=True, guides_visible=True,
        )

    def test_senza_parametri_restituisce_copia_equivalente(self):
        # Nessun parametro fornito: il world risultante è equivalente all'originale
        base = self._world_base()
        nuovo = aggiorna_configurazione(base)
        assert nuovo == base
        assert nuovo is not base  # sempre un nuovo oggetto (immutabilità)

    def test_aggiorna_solo_width_mantiene_il_resto(self):
        base = self._world_base()
        nuovo = aggiorna_configurazione(base, width=2000.0)
        assert nuovo.width == 2000.0
        # Tutto il resto invariato
        assert nuovo.depth == base.depth
        assert nuovo.radius == base.radius
        assert nuovo.shells == base.shells
        assert nuovo.collision_enabled == base.collision_enabled
        assert nuovo.guides_visible == base.guides_visible

    def test_aggiorna_multiplo_in_una_chiamata(self):
        base = self._world_base()
        nuovo = aggiorna_configurazione(
            base, width=800.0, depth=400.0, raggio_nucleo=30.0,
            shells=[50.0, 150.0], collision_enabled=False, guides_visible=False,
        )
        assert nuovo.width == 800.0
        assert nuovo.depth == 400.0
        assert nuovo.radius == 30.0
        assert nuovo.shells == [50.0, 150.0]
        assert nuovo.collision_enabled is False
        assert nuovo.guides_visible is False

    def test_originale_non_modificato(self):
        # L'atomicità: il world di partenza resta intatto dopo l'aggiornamento
        base = self._world_base()
        aggiorna_configurazione(base, width=9999.0, collision_enabled=False)
        assert base.width == 1000.0
        assert base.collision_enabled is True

    def test_input_non_valido_solleva_e_non_applica(self):
        # "Gli input non validi non vengono applicati" (product-spec #16)
        base = self._world_base()
        with pytest.raises(ValueError):
            aggiorna_configurazione(base, width=-5.0)
        # Il world originale è invariato e nessun world parziale viene creato
        assert base.width == 1000.0

    def test_shells_non_ordinate_solleva(self):
        base = self._world_base()
        with pytest.raises(ValueError, match="crescente"):
            aggiorna_configurazione(base, shells=[300.0, 100.0])

    def test_raggio_nucleo_zero_solleva(self):
        base = self._world_base()
        with pytest.raises(ValueError, match="radius"):
            aggiorna_configurazione(base, raggio_nucleo=0.0)

    def test_collision_enabled_non_booleano_solleva(self):
        base = self._world_base()
        with pytest.raises(TypeError):
            aggiorna_configurazione(base, collision_enabled="sì")  # type: ignore[arg-type]

    def test_guides_visible_non_booleano_solleva(self):
        base = self._world_base()
        with pytest.raises(TypeError):
            aggiorna_configurazione(base, guides_visible=1)  # type: ignore[arg-type]

    def test_shells_non_iterabile_solleva_type_error(self):
        base = self._world_base()
        # Errore di dominio esplicito invece del grezzo
        # "'float' object is not iterable"
        with pytest.raises(TypeError, match="shells"):
            aggiorna_configurazione(base, shells=285.0)  # type: ignore[arg-type]

    def test_aggiorna_collisione_disattivabile_e_riattivabile(self):
        # D7: la collisione del nucleo è disattivabile e riattivabile
        base = self._world_base()
        off = aggiorna_configurazione(base, collision_enabled=False)
        assert off.collision_enabled is False
        on = aggiorna_configurazione(off, collision_enabled=True)
        assert on.collision_enabled is True

    def test_aggiorna_preserva_determinismo_dei_valori_non_toccati(self):
        # Aggiornare un campo non deve alterare gli altri (configurazione stabile)
        base = self._world_base()
        nuovo = aggiorna_configurazione(base, guides_visible=False)
        assert nuovo.width == 1000.0 and nuovo.depth == 620.0
        assert nuovo.shells == [115.0, 205.0, 285.0]

    def test_aggiorna_width_valido_applicato(self):
        # Nessun controllo sulle posizioni delle isole: basta il guscio interno
        base = self._world_base()
        nuovo = aggiorna_configurazione(base, width=1200.0)
        assert nuovo.width == 1200.0

    def test_guscio_oltre_il_mondo_solleva(self):
        # Un guscio che eccede il mondo rende non valido l'update: viene
        # rifiutato (atomicità, product-spec #16). min(width/2, depth/2) = 310
        base = self._world_base()
        with pytest.raises(ValueError, match="Gusci"):
            aggiorna_configurazione(base, width=400.0, depth=300.0)

    def test_guscio_oltre_il_mondo_non_applica(self):
        # Input rifiutato → il mondo originale resta intatto
        base = self._world_base()
        with pytest.raises(ValueError):
            aggiorna_configurazione(base, width=400.0, depth=300.0)
        assert base.width == 1000.0

    def test_guscio_sul_confine_incluso_valido(self):
        # Confine inclusivo: guscio esattamente su min(width/2, depth/2) è valido
        base = self._world_base()
        nuovo = aggiorna_configurazione(base, width=600.0, depth=600.0, shells=[300.0])
        assert nuovo.shells == [300.0]


# ---------------------------------------------------------------------------
# gusci_fuori_mondo — verifica che i gusci stiano dentro il mondo (#16)
# ---------------------------------------------------------------------------


class TestGusciFuoriMondo:
    """Test su gusci_fuori_mondo: gusci concentrici fuori dal mondo.

    Convenzione (assunzione documentata in decisions.md): il mondo è centrato
    nell'origine, quindi i confini orizzontali sono |x| <= width/2 e
    |z| <= depth/2. Un guscio di raggio R (sfera centrata nell'origine) esce
    dal mondo se R > min(width/2, depth/2). La verticale Y non ha limiti
    definiti nella spec (D4: verticale bloccata) e non viene controllata.

    Le isole non vengono controllate: devono stare all'interno dei gusci,
    quindi un mondo con gusci validi contiene automaticamente le isole.
    """

    def _mondo(self):
        return World(width=1000.0, depth=620.0)  # min(500, 310) = 310

    def test_gusci_default_dentro_il_mondo(self):
        # Default [115, 205, 285] con mondo 1000x620: tutti entro 310
        assert gusci_fuori_mondo(self._mondo()) == []

    def test_guscio_sul_confine_incluso_valido(self):
        # Confine inclusivo: R = min(width/2, depth/2) è ancora dentro il mondo
        mondo = World(width=600.0, depth=600.0, shells=[300.0])
        assert gusci_fuori_mondo(mondo) == []

    def test_guscio_oltre_x_non_valido(self):
        # width=400 → min(200, 310) = 200; gusci 205 e 285 > 200 escono dal mondo
        mondo = World(width=400.0, depth=620.0, shells=[115.0, 205.0, 285.0])
        assert gusci_fuori_mondo(mondo) == [205.0, 285.0]

    def test_guscio_oltre_z_non_valido(self):
        # depth=300 → min(500, 150) = 150; gusci 205 e 285 escono dal mondo
        mondo = World(width=1000.0, depth=300.0, shells=[115.0, 205.0, 285.0])
        assert gusci_fuori_mondo(mondo) == [205.0, 285.0]

    def test_piu_gusci_ritorna_tutti_i_fuori_in_ordine(self):
        # Determinismo: ordine crescente dei raggi (come la lista shells)
        mondo = World(width=400.0, depth=300.0, shells=[100.0, 250.0, 400.0])
        assert gusci_fuori_mondo(mondo) == [250.0, 400.0]

    def test_verticale_y_non_rilevante(self):
        # Y non ha confini definiti nella spec: il controllo è solo orizzontale
        mondo = World(width=1000.0, depth=620.0)
        assert gusci_fuori_mondo(mondo) == []

    def test_mondo_piccolo_tutti_i_gusci_fuori(self):
        # width=10 → min(5, 310) = 5: nessun guscio default sta dentro
        mondo = World(width=10.0, depth=620.0, shells=[115.0, 205.0, 285.0])
        assert gusci_fuori_mondo(mondo) == [115.0, 205.0, 285.0]

    def test_nessun_guscio_restituisce_lista_vuota(self):
        mondo = World(width=1000.0, depth=620.0, shells=[50.0])
        assert gusci_fuori_mondo(mondo) == []


# ---------------------------------------------------------------------------
# world_from_dict — ricostruzione del World dai settings JSON (#16/#03)
# ---------------------------------------------------------------------------


class TestWorldFromDict:
    """Test su world_from_dict: reconstruction validata del modello dal dict."""

    def _settings_completi(self):
        return {
            "width": 1000.0,
            "depth": 620.0,
            "radius": 47.0,
            "shells": [115.0, 205.0, 285.0],
            "collision_enabled": True,
            "guides_visible": False,
        }

    def test_roundtrip_save_load_reconstruction(self, tmp_path):
        # Salvare, ricaricare e ricostruire il World: deve essere equivalente
        world = World(
            width=1000.0, depth=620.0, radius=47.0, shells=[115.0, 205.0, 285.0],
            collision_enabled=True, guides_visible=False,
        )
        out = tmp_path / "mondo.json"
        save_world(world, [], str(out))

        loaded = load_world(str(out))
        ricostruito = world_from_dict(loaded)
        assert ricostruito == world

    def test_roundtrip_con_collisione_disattivata(self, tmp_path):
        # D7: collision_enabled=False deve sopravvivere al roundtrip completo
        world = World(width=800.0, depth=400.0, radius=30.0, collision_enabled=False)
        out = tmp_path / "mondo.json"
        save_world(world, [], str(out))

        ricostruito = world_from_dict(load_world(str(out)))
        assert ricostruito.collision_enabled is False
        assert ricostruito.radius == 30.0
        assert ricostruito.nucleo.collision_enabled is False

    def test_settings_mancanti_solleva_valueerror(self):
        # Ogni campo obbligatorio di settings deve essere presente (D10)
        for campo in ("width", "depth", "radius", "shells", "collision_enabled", "guides_visible"):
            settings = self._settings_completi()
            del settings[campo]
            with pytest.raises(ValueError, match=campo):
                world_from_dict({"version": SCHEMA_VERSION, "settings": settings})

    def test_settings_non_oggetto_solleva_valueerror(self):
        with pytest.raises(ValueError, match="settings"):
            world_from_dict({"version": SCHEMA_VERSION, "settings": "non-un-dict"})

    def test_data_non_oggetto_solleva_valueerror(self):
        with pytest.raises(ValueError, match="oggetto"):
            world_from_dict(["no", "un", "dict"])

    def test_valori_invalidi_propagano_validazione_dominio(self):
        # La validazione di dominio (World/Nucleo) viene riusata: raggio <= 0
        settings = self._settings_completi()
        settings["radius"] = 0.0
        with pytest.raises(ValueError, match="radius"):
            world_from_dict({"version": SCHEMA_VERSION, "settings": settings})

    def test_shells_non_ordinate_propagano_validazione(self):
        settings = self._settings_completi()
        settings["shells"] = [300.0, 100.0]
        with pytest.raises(ValueError, match="crescente"):
            world_from_dict({"version": SCHEMA_VERSION, "settings": settings})

    def test_shells_non_lista_solleva_valueerror(self):
        # shells deve essere una lista di raggi (non un valore scalare)
        settings = self._settings_completi()
        settings["shells"] = 285.0
        with pytest.raises(ValueError, match="lista"):
            world_from_dict({"version": SCHEMA_VERSION, "settings": settings})

    def test_width_non_numerico_propaga_type_error(self):
        settings = self._settings_completi()
        settings["width"] = "grande"
        with pytest.raises(TypeError):
            world_from_dict({"version": SCHEMA_VERSION, "settings": settings})