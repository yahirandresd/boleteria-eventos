from abc import ABC, abstractmethod

from hexagono.puertos.entrada.solicitud_envio_avisos import SolicitudEnvioAvisos


class EnviarAvisos(ABC):
    @abstractmethod
    def enviar_de_reserva(self, solicitud: SolicitudEnvioAvisos) -> None:
        """Envía los avisos pendientes de una reserva."""
        raise NotImplementedError

    @abstractmethod
    def procesar_pendientes(self) -> None:
        """Retoma todos los avisos pendientes."""
        raise NotImplementedError
