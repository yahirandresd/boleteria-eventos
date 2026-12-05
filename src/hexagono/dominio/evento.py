from dataclasses import dataclass
from datetime import datetime

from hexagono.dominio.estado_evento import EstadoEvento
from hexagono.dominio.localidad import Localidad
from hexagono.errores.error_registro_evento import ErrorRegistroEvento


@dataclass
class Evento:
    identificador: str
    nombre: str
    inicio: datetime
    lugar: str
    estado: EstadoEvento
    localidades: list[Localidad]

    @classmethod
    def crear(
        cls,
        identificador: str,
        nombre: str,
        inicio: datetime,
        lugar: str,
        localidades: list[Localidad],
        ahora: datetime,
    ) -> "Evento":
        """Crea un evento nuevo en borrador: al menos una localidad, sin nombres repetidos (S-13) e inicio futuro (S-14)."""
        if not localidades:
            raise ErrorRegistroEvento("Se requiere al menos una localidad.")
        nombres: set[str] = set()
        for localidad in localidades:
            if localidad.nombre in nombres:
                raise ErrorRegistroEvento(f'El nombre de localidad "{localidad.nombre}" está repetido.')
            nombres.add(localidad.nombre)
        if inicio <= ahora:
            raise ErrorRegistroEvento("La fecha y hora de inicio deben ser posteriores a las actuales.")
        return cls(
            identificador=identificador,
            nombre=nombre,
            inicio=inicio,
            lugar=lugar,
            estado=EstadoEvento.BORRADOR,
            localidades=list(localidades),
        )

    def esta_a_la_venta(self, ahora: datetime) -> bool:
        return self.estado == EstadoEvento.PUBLICADO and ahora < self.inicio
