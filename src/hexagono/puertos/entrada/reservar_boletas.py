from abc import ABC, abstractmethod

from hexagono.puertos.entrada.resultado_reserva import ResultadoReserva
from hexagono.puertos.entrada.solicitud_reserva import SolicitudReserva


class ReservarBoletas(ABC):
    @abstractmethod
    def ejecutar(self, solicitud: SolicitudReserva) -> ResultadoReserva:
        """Procesa la solicitud y devuelve los datos de la reserva creada."""
