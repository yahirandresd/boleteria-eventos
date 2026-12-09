from abc import ABC, abstractmethod

from hexagono.puertos.salida.mensaje import Mensaje


class ServicioMensajeria(ABC):
    @abstractmethod
    def enviar(self, mensaje: Mensaje) -> None:
        """Envía el mensaje o lanza ErrorMensajeria si el servicio no pudo enviarlo."""
        raise NotImplementedError
