from abc import ABC, abstractmethod

from hexagono.dominio.estado_pago import EstadoPago
from hexagono.dominio.pago import Pago


class PasarelaPago(ABC):
    @abstractmethod
    def cobrar(self, pago: Pago) -> tuple[str, EstadoPago]:
        """Devuelve la referencia y el estado inicial: aprobado, rechazado o pendiente."""
        raise NotImplementedError

    @abstractmethod
    def reembolsar(self, referencia: str) -> None:
        """Reembolsa una sola vez por referencia original, aunque se repita la solicitud."""
        raise NotImplementedError
