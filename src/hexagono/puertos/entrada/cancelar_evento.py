from abc import ABC, abstractmethod

from hexagono.puertos.entrada.resultado_cancelacion_evento import ResultadoCancelacionEvento
from hexagono.puertos.entrada.solicitud_cancelacion_evento import SolicitudCancelacionEvento


class CancelarEvento(ABC):
    @abstractmethod
    def ejecutar(self, solicitud: SolicitudCancelacionEvento) -> ResultadoCancelacionEvento:
        """Cancela el evento indicado y devuelve su estado y cuántos reembolsos se solicitaron.

        Anula sus reservas vigentes y pagadas y las boletas de estas, y pide el reembolso
        de cada pago aprobado; los reembolsos que fallan quedan pendientes.

        Lanza ErrorCancelacionEvento si el evento no existe, ya está cancelado o ya inició;
        en esos casos no se guarda nada.
        """
        raise NotImplementedError
