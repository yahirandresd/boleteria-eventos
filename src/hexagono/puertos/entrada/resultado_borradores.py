from dataclasses import dataclass, field

from hexagono.puertos.entrada.resultado_registro_evento import ResultadoRegistroEvento


@dataclass
class ResultadoBorradores:
    """Datos de los eventos en borrador para las pantallas del organizador."""

    borradores: list[ResultadoRegistroEvento] = field(default_factory=list)
