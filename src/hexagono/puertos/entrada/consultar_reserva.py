from abc import ABC, abstractmethod

from hexagono.puertos.entrada.resultado_consulta_reserva import ResultadoConsultaReserva
from hexagono.puertos.entrada.solicitud_consulta_reserva import SolicitudConsultaReserva


class ConsultarReserva(ABC):
    @abstractmethod
    def ejecutar(self, solicitud: SolicitudConsultaReserva) -> ResultadoConsultaReserva:
        """Devuelve el estado y las boletas disponibles para la reserva consultada."""
        raise NotImplementedError
