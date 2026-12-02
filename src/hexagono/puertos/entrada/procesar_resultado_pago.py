from abc import ABC, abstractmethod

from hexagono.dominio.estado_pago import EstadoPago


class ProcesarResultadoPago(ABC):
    @abstractmethod
    def ejecutar(self, referencia: str, resultado: EstadoPago) -> EstadoPago:
        """Aplica una respuesta aprobada o rechazada y devuelve el estado persistido."""
        raise NotImplementedError
