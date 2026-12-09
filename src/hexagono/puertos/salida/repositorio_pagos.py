from abc import ABC, abstractmethod

from hexagono.dominio.pago import Pago


class RepositorioPagos(ABC):
    @abstractmethod
    def obtener_pendiente(self, identificador_reserva: str) -> Pago | None:
        """Busca el intento pendiente de la reserva, si existe."""
        raise NotImplementedError

    @abstractmethod
    def obtener_por_referencia(self, referencia: str) -> Pago | None:
        """Busca el pago asociado a la referencia, si existe."""
        raise NotImplementedError

    @abstractmethod
    def obtener_ultimo_intento(self, identificador_reserva: str) -> Pago | None:
        """Devuelve el intento más reciente, sin filtrar por estado, o None si no existe.

        Ordena por hora de creación descendente y, en caso de empate, por número
        de intento descendente.
        """
        raise NotImplementedError

    @abstractmethod
    def listar_referencias_reembolso_pendiente(self) -> list[str]:
        """Lista referencias que pueden recuperarse tras un reinicio."""
        raise NotImplementedError

    @abstractmethod
    def listar_por_evento(self, identificador_evento: str) -> list[Pago]:
        """Lista los pagos aprobados y pendientes de las reservas del evento."""
        raise NotImplementedError

    @abstractmethod
    def agregar(self, pago: Pago) -> None:
        """Registra un intento de pago en la unidad de trabajo actual."""
        raise NotImplementedError

    @abstractmethod
    def actualizar(self, pago: Pago) -> None:
        """Guarda el resultado de un pago existente en la unidad de trabajo actual."""
        raise NotImplementedError
