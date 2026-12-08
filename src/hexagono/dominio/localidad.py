from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from hexagono.dominio.estado_reserva import EstadoReserva
from hexagono.errores.error_registro_evento import ErrorRegistroEvento

if TYPE_CHECKING:
    from hexagono.dominio.reserva import Reserva


@dataclass
class Localidad:
    nombre: str
    aforo: int
    precio: int

    @classmethod
    def crear(cls, nombre: str, aforo: int, precio: int) -> "Localidad":
        """Crea una localidad nueva: aforo de al menos 1 y precio de al menos 1 peso (S-12)."""
        if aforo < 1:
            raise ErrorRegistroEvento(f'El aforo de la localidad "{nombre}" no es válido: debe ser de al menos 1.')
        if precio < 1:
            raise ErrorRegistroEvento(f'El precio de la localidad "{nombre}" no es válido: debe ser de al menos 1 peso.')
        return cls(nombre=nombre, aforo=aforo, precio=precio)

    def cupo_disponible(self, reservas: Iterable[Reserva], ahora: datetime) -> int:
        """Calcula el cupo con las reservas del evento al que pertenece la localidad."""
        ocupadas = sum(
            reserva.cantidad
            for reserva in reservas
            if reserva.localidad.nombre == self.nombre
            and (reserva.estado == EstadoReserva.PAGADA or reserva.esta_vigente(ahora))
        )
        return self.aforo - ocupadas
