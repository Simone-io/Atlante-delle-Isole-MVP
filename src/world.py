"""Modelli del mondo, del nucleo e delle isole 3D (Issue #15/#02 + #16/#03).

Fonte di verità: docs/product-spec.md v2.0.0, requisiti #02 "Modello del
mondo e delle isole" (modello tridimensionale, riconciliazione issue #27) e
#03 "Configurazione del mondo e del nucleo" (issue GitHub #16).

Vincoli principali:
- Mondo 3D definito da dimensioni orizzontali width/depth (positive)
- Nucleo: entità concreta ``Nucleo`` fissa al centro, raggio configurabile
  (default 47) e collisione attiva di default e disattivabile (D7, #16/#03)
- Gusci concentrici ordinati in modo crescente (default [115, 205, 285])
- Isole con posizione XYZ e dimensioni L/H/D positive
- Spostamento base per asse ± variazione massima opzionale (D4)
- Seed intero POSITIVO obbligatorio per isola per il determinismo (#06)
- Configurazione atomica: ``aggiorna_configurazione`` applica solo input validi;
  un mondo troppo piccolo per ospitare i gusci viene rifiutato (#16/#03)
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


# Dimensioni di default del mondo: width == depth, quindi il mondo predefinito
# è un quadrato (in pianta). Rende più semplici proiezioni e verifica dei
# gusci; resta comunque possibile creare mondi a rettangolo/parallelepipedo
# passando esplicitamente width != depth (#16/#03).
DEFAULT_WIDTH = 1000.0
DEFAULT_DEPTH = 1000.0


@dataclass(frozen=True)
class Nucleo:
    """Entità concreta del nucleo centrale del mondo (#16/#03, decisione D7).

    Il nucleo è fisso al centro del mondo (origine del sistema cartesiano) ed
    è caratterizzato da un raggio configurabile e dallo stato della collisione.

    Attributi:
        raggio: Raggio del nucleo, numero reale positivo (> 0); default 47.0
            (valore del design doc, D7).
        collision_enabled: Se la collisione delle isole con il nucleo è attiva
            (default True, D7); disattivabile dal master (#16/#03). La logica
            di blocco effettiva è scope di #21/#08: qui il nucleo espone solo
            lo stato e la geometria di base.
    """

    raggio: float = 47.0
    collision_enabled: bool = True

    def __post_init__(self) -> None:
        """Valida gli attributi secondo i vincoli della product-spec #16."""
        if not _is_number(self.raggio):
            raise TypeError("radius (nucleo) deve essere un numero")
        if self.raggio <= 0:
            raise ValueError("radius (nucleo) deve essere positivo (> 0)")

        if not isinstance(self.collision_enabled, bool):
            raise TypeError("collision_enabled deve essere un booleano")

    @property
    def collisione_attiva(self) -> bool:
        """True se la collisione con il nucleo blocca (D7).

        Alias semantico di ``collision_enabled`` pensato per il consumo da parte
        della logica di collisione (#21/#08): "il nucleo blocca solo se
        collision_enabled è attivo".
        """
        return self.collision_enabled

    def distanza_da_centro(self, x: float, y: float, z: float) -> float:
        """Distanza euclidea 3D tra un punto e il centro del mondo (origine).

        Il nucleo è fisso all'origine (D7), quindi questa è la distanza dal
        centro del nucleo. Gli input devono essere numeri reali finiti:
        NaN/infiniti vengono rifiutati perché minerebbero il determinismo
        della simulazione (product-spec #06).

        Args:
            x: Coordinata X del punto.
            y: Coordinata Y del punto.
            z: Coordinata Z del punto.

        Returns:
            La distanza euclidea dal centro del mondo.

        Raises:
            TypeError: Se x, y o z non sono numeri reali finiti.
        """
        for nome, valore in (("x", x), ("y", y), ("z", z)):
            if not _is_number(valore):
                raise TypeError(f"La coordinata {nome} deve essere un numero (float)")
        return math.sqrt(x**2 + y**2 + z**2)


@dataclass(frozen=True)
class World:
    """Rappresenta il mondo tridimensionale con nucleo e gusci concentrici.

    Attributi:
        width: Dimensione orizzontale X del mondo (numero reale > 0); default
            ``DEFAULT_WIDTH`` (1000.0), uguale a ``depth`` per un mondo
            quadrato in pianta di default (#16/#03).
        depth: Dimensione orizzontale Z del mondo (numero reale > 0); default
            ``DEFAULT_DEPTH`` (1000.0). Passando ``width != depth`` esplicito
            si ottiene comunque un mondo a rettangolo/parallelepipedo.
        shells: Raggi dei gusci concentrici, ordinati in modo crescente e
            strettamente positivi (default [115.0, 205.0, 285.0]).
        guides_visible: Visibilità dei cerchi guida nelle proiezioni
            (default True, D8); non influenza la simulazione.
        nucleo: Entità concreta del nucleo centrale (#16/#03, D7): raggio
            configurabile (default 47.0) e collisione attiva di default.

    Proprietà di compatibilità (delegano al nucleo, D7):
        radius: Raggio del nucleo (``nucleo.raggio``).
        collision_enabled: Stato della collisione con il nucleo
            (``nucleo.collision_enabled``).

    Il costruttore accetta due forme mutuamente esclusive per il nucleo:
    ``nucleo=Nucleo(...)`` (forma esplicita, consigliata) oppure i campi
    legacy piatti ``radius=...`` / ``collision_enabled=...``.
    """

    width: float = DEFAULT_WIDTH
    depth: float = DEFAULT_DEPTH
    shells: list[float] = field(default_factory=lambda: [115.0, 205.0, 285.0])
    guides_visible: bool = True
    nucleo: Nucleo = field(default_factory=Nucleo)

    def __init__(
        self,
        width: float = DEFAULT_WIDTH,
        depth: float = DEFAULT_DEPTH,
        *,
        shells: list[float] | None = None,
        guides_visible: bool = True,
        nucleo: Nucleo | None = None,
        radius: float | None = None,
        collision_enabled: bool | None = None,
    ) -> None:
        """Costruisce un World validato in modo atomico (tutto o niente).

        Se qualsiasi input è non valido viene sollevata eccezione e nessun
        stato parziale viene creato ("gli input non validi non vengono
        applicati", product-spec #16/#03).

        Args:
            width: Dimensione orizzontale X (> 0); default ``DEFAULT_WIDTH``
                (1000.0), uguale a depth per un mondo quadrato di default.
            depth: Dimensione orizzontale Z (> 0); default ``DEFAULT_DEPTH``
                (1000.0). width != depth è ammesso (rettangolo/parallelepipedo).
            shells: Raggi dei gusci concentrici (default [115, 205, 285]);
                keyword-only per evitare ambiguità con la forma posizionale
                legacy. ``shells=[]`` è ammesso: in tal caso il guscio esterno
                implicito coincide con il limite orizzontale del mondo
                (min(width/2, depth/2)) — vedi decisions.md rev 2.7.
            guides_visible: Visibilità cerchi guida (default True, D8);
                keyword-only.
            nucleo: Entità Nucleo esplicita; in conflitto con i campi legacy.
            radius: Raggio del nucleo (forma legacy piatta); equivale a
                ``nucleo=Nucleo(raggio=radius)``.
            collision_enabled: Collisione nucleo (forma legacy piatta);
                equivale a ``nucleo=Nucleo(collision_enabled=...)``.

        Raises:
            TypeError: Se un valore non è del tipo atteso, o se vengono
                passati insieme ``nucleo`` e i campi legacy.
            ValueError: Se un valore viola i vincoli di dominio (es. width
                <= 0, gusci non ordinati in modo crescente).
        """
        # Validazione in ordine di campo, prima di ogni assegnazione: il World
        # è frozen e viene popolato solo se tutto risulta valido.
        if not _is_number(width):
            raise TypeError("width deve essere un numero (float)")
        if width <= 0:
            raise ValueError("width deve essere positivo (> 0)")

        if not _is_number(depth):
            raise TypeError("depth deve essere un numero (float)")
        if depth <= 0:
            raise ValueError("depth deve essere positivo (> 0)")

        if shells is not None and not isinstance(shells, (list, tuple)):
            raise TypeError("shells deve essere una lista di raggi")

        shells_valori = list(
            [115.0, 205.0, 285.0] if shells is None else shells
        )
        for shell in shells_valori:
            if not _is_number(shell):
                raise TypeError(f"Shell {shell!r} non è un numero valido")
            if shell <= 0:
                raise ValueError(
                    f"Shell {shell} fuori range valido (deve essere > 0)"
                )

        # Vincolo product-spec #02: gusci concentrici ordinati in modo crescente
        if any(a >= b for a, b in zip(shells_valori, shells_valori[1:])):
            raise ValueError("I gusci devono essere ordinati in modo crescente")

        if not isinstance(guides_visible, bool):
            raise TypeError("guides_visible deve essere un booleano")

        # Conflitto tra le due forme del nucleo: verificato DOPO la validazione
        # di width/depth/shells/guides, così gli errori sui campi di base hanno
        # priorità sugli errori di forma del nucleo.
        if nucleo is not None and (radius is not None or collision_enabled is not None):
            raise TypeError(
                "Specificare 'nucleo' oppure i campi legacy 'radius'/"
                "'collision_enabled', non entrambi"
            )

        if nucleo is None:
            raggio = 47.0 if radius is None else radius
            collisione = True if collision_enabled is None else collision_enabled
            nucleo = Nucleo(raggio=raggio, collision_enabled=collisione)
        elif not isinstance(nucleo, Nucleo):
            raise TypeError("nucleo deve essere un'istanza di Nucleo")

        object.__setattr__(self, "width", width)
        object.__setattr__(self, "depth", depth)
        object.__setattr__(self, "shells", shells_valori)
        object.__setattr__(self, "guides_visible", guides_visible)
        object.__setattr__(self, "nucleo", nucleo)

    @property
    def radius(self) -> float:
        """Raggio del nucleo (delega a ``nucleo.raggio``, D7)."""
        return self.nucleo.raggio

    @property
    def collision_enabled(self) -> bool:
        """Stato della collisione con il nucleo (delega, D7)."""
        return self.nucleo.collision_enabled


def gusci_fuori_mondo(world: World) -> list[float]:
    """Restituisce i raggi dei gusci concentrici che escono dal mondo.

    Un mondo corretto ma troppo piccolo può rendere non validi i gusci
    esistenti (es. rimpicciolendo ``width``/``depth``): questa funzione
    permette di verificarlo prima di applicare una nuova configurazione
    (#16/#03). Le isole **non** vengono controllate: devono stare all'interno
    dei gusci, quindi un mondo con gusci validi contiene automaticamente le
    isole.

    Convenzione geometrica (assunzione documentata in decisions.md): il mondo è
    centrato nell'origine (il nucleo è fisso al centro, D7), quindi i confini
    orizzontali sono ``|x| <= width/2`` e ``|z| <= depth/2``, **inclusivi**. Un
    guscio di raggio R (sfera centrata nell'origine) esce dal mondo se eccede
    il semi-assse più piccolo: ``R > min(width/2, depth/2)``. La verticale Y non
    ha limiti definiti nella spec (D4: verticale bloccata) e non viene controllata.

    Args:
        world: Mondo di riferimento con width/depth aggiornati.

    Returns:
        Lista dei raggi dei gusci fuori confine, in ordine crescente (come la
        lista ``shells``); vuota se tutti i gusci stanno dentro il mondo.
    """
    limite = min(world.width / 2.0, world.depth / 2.0)
    return [raggio for raggio in world.shells if raggio > limite]


def aggiorna_configurazione(
    world: World,
    *,
    width: float | None = None,
    depth: float | None = None,
    raggio_nucleo: float | None = None,
    shells: list[float] | None = None,
    collision_enabled: bool | None = None,
    guides_visible: bool | None = None,
) -> World:
    """Aggiorna la configurazione del mondo in modo atomico (#16/#03).

    Il master modifica le impostazioni tramite questa funzione: per ogni
    parametro omesso (``None``) viene mantenuto il valore corrente del
    ``world``. La funzione restituisce un **nuovo** ``World`` validato; se
    qualsiasi input è non valido solleva TypeError/ValueError e il mondo
    originale (immutabile, frozen) resta invariato — "gli input non validi
    non vengono applicati" (product-spec #16).

    Se la nuova configurazione rende qualche guscio fuori dal mondo (vedi
    :func:`gusci_fuori_mondo`), l'aggiornamento viene **rifiutato**: un mondo
    corretto ma troppo piccolo non può ospitare i gusci esistenti, e in quel
    caso nessuna configurazione parziale viene applicata. Le isole non vengono
    controllate perché devono stare all'interno dei gusci.

    Args:
        world: Mondo corrente da aggiornare (non viene modificato).
        width: Nuova dimensione orizzontale X (> 0), se da cambiare.
        depth: Nuova dimensione orizzontale Z (> 0), se da cambiare.
        raggio_nucleo: Nuovo raggio del nucleo (> 0, D7), se da cambiare.
        shells: Nuovi raggi dei gusci concentrici (ordinati in modo crescente);
            sostituiscono interamente la lista corrente, se da cambiare.
        collision_enabled: Nuovo stato della collisione con il nucleo (D7).
        guides_visible: Nuova visibilità dei cerchi guida (D8); non influenza
            la simulazione.

    Returns:
        Un nuovo ``World`` con la configurazione aggiornata e validata.

    Raises:
        TypeError: Se un valore non è del tipo atteso.
        ValueError: Se un valore viola i vincoli di dominio (es. width <= 0,
            gusci non ordinati in modo crescente) oppure se qualche guscio
            risulterebbe fuori dal mondo con la nuova configurazione.
    """
    nuovo_raggio = world.nucleo.raggio if raggio_nucleo is None else raggio_nucleo
    nuova_collisione = (
        world.nucleo.collision_enabled
        if collision_enabled is None
        else collision_enabled
    )
    if shells is not None and not isinstance(shells, (list, tuple)):
        raise TypeError("shells deve essere una lista di raggi")
    nuovo = World(
        width=world.width if width is None else width,
        depth=world.depth if depth is None else depth,
        shells=list(world.shells) if shells is None else list(shells),
        guides_visible=(
            world.guides_visible if guides_visible is None else guides_visible
        ),
        nucleo=Nucleo(raggio=nuovo_raggio, collision_enabled=nuova_collisione),
    )

    # Un mondo corretto ma troppo piccolo può rendere non validi i gusci
    # esistenti: la verifica usa i nuovi confini X/Z (#16/#03). L'atomicità è
    # garantita: il world originale non viene toccato in nessun caso.
    fuori = gusci_fuori_mondo(nuovo)
    if fuori:
        raggi = ", ".join(str(raggio) for raggio in fuori)
        raise ValueError(
            "Gusci fuori dal mondo con la nuova configurazione: " + raggi
        )

    return nuovo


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