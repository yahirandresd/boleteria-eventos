from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from hexagono.dominio.estado_reserva import EstadoReserva

if TYPE_CHECKING:
    from hexagono.dominio.reserva import Reserva


@dataclass
class Localidad:
    nombre: str
    aforo: int
    precio: int

    def cupo_disponible(self, reservas: Iterable[Reserva], ahora: datetime) -> int:
        """Calcula el cupo con las reservas del evento al que pertenece la localidad."""
        ocupadas = sum(
            reserva.cantidad
            for reserva in reservas
            if reserva.localidad.nombre == self.nombre
            and (reserva.estado == EstadoReserva.PAGADA or reserva.esta_vigente(ahora))
        )
        return self.aforo - ocupadas
