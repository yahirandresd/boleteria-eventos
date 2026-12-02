from abc import ABC, abstractmethod

from hexagono.puertos.entrada.resultado_pago import ResultadoPago
from hexagono.puertos.entrada.solicitud_pago import SolicitudPago


class PagarReserva(ABC):
    @abstractmethod
    def ejecutar(self, solicitud: SolicitudPago) -> ResultadoPago:
        """Procesa la solicitud y devuelve el estado resultante del pago."""
        raise NotImplementedError
