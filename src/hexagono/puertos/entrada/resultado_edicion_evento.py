from dataclasses import dataclass

from hexagono.puertos.entrada.datos_localidad import DatosLocalidad


@dataclass
class ResultadoEdicionEvento:
    """Identificador, datos, estado y localidades del evento después de editarlo.

    La fecha va como "AAAA-MM-DD" y la hora de inicio como "HH:MM", en hora de Colombia.
    """

    identificador_evento: str
    nombre: str
    fecha: str
    hora_inicio: str
    lugar: str
    estado: str
    localidades: list[DatosLocalidad]
