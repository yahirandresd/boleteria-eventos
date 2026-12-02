from dataclasses import dataclass
from datetime import datetime

from hexagono.dominio.estado_evento import EstadoEvento
from hexagono.dominio.localidad import Localidad


@dataclass
class Evento:
    identificador: str
    nombre: str
    inicio: datetime
    lugar: str
    estado: EstadoEvento
    localidades: list[Localidad]

    def esta_a_la_venta(self, ahora: datetime) -> bool:
        return self.estado == EstadoEvento.PUBLICADO and ahora < self.inicio
