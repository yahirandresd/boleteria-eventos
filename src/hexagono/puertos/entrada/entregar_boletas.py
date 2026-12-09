from abc import ABC, abstractmethod

from hexagono.puertos.entrada.resultado_entrega_boletas import ResultadoEntregaBoletas
from hexagono.puertos.entrada.solicitud_entrega_boletas import SolicitudEntregaBoletas


class EntregarBoletas(ABC):
    @abstractmethod
    def emitir(self, solicitud: SolicitudEntregaBoletas) -> ResultadoEntregaBoletas:
        """Emite las boletas de una reserva pagada y solicita su entrega."""
        raise NotImplementedError

    @abstractmethod
    def procesar_pendientes(self) -> None:
        """Retoma las solicitudes de emisión que siguen pendientes."""
        raise NotImplementedError
