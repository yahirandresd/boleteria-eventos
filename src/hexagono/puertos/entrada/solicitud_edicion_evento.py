from dataclasses import dataclass, field

from hexagono.puertos.entrada.datos_localidad import DatosLocalidad


@dataclass
class SolicitudEdicionEvento:
    """Nuevos datos de un evento en borrador que el organizador quiere editar y sus localidades.

    Fecha ("2026-12-20") y hora de inicio ("19:00") llegan por separado.
    Un dato que falta llega como None, para poder decir cuál falta.
    """

    identificador_evento: str
    nombre: str | None = None
    fecha: str | None = None
    hora_inicio: str | None = None
    lugar: str | None = None
    localidades: list[DatosLocalidad] = field(default_factory=list)
