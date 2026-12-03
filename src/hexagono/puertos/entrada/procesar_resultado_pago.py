from abc import ABC, abstractmethod

from hexagono.puertos.entrada.resultado_procesar_pago import ResultadoProcesarPago
from hexagono.puertos.entrada.solicitud_procesar_resultado_pago import (
    SolicitudProcesarResultadoPago,
)


class ProcesarResultadoPago(ABC):
    @abstractmethod
    def ejecutar(self, solicitud: SolicitudProcesarResultadoPago) -> ResultadoProcesarPago:
        """Aplica una respuesta aprobada o rechazada y devuelve el estado persistido."""
        raise NotImplementedError
