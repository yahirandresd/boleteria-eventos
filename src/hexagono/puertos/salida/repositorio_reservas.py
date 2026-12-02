from abc import ABC, abstractmethod

from hexagono.dominio.reserva import Reserva


class RepositorioReservas(ABC):
    @abstractmethod
    def listar_por_evento(self, identificador_evento: str) -> list[Reserva]:
        """Devuelve las reservas del evento para calcular cupo, limite y descuento."""
        raise NotImplementedError

    @abstractmethod
    def agregar(self, reserva: Reserva) -> None:
        """Registra una nueva reserva en la unidad de trabajo actual."""
        raise NotImplementedError

    @abstractmethod
    def actualizar_estado(self, reserva: Reserva) -> None:
        """Guarda el estado de una reserva existente en la transaccion actual."""
        raise NotImplementedError
