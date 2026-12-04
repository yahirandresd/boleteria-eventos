from abc import ABC, abstractmethod
from datetime import datetime

from hexagono.dominio.reserva import Reserva


class RepositorioReservas(ABC):
    @abstractmethod
    def obtener_por_identificador(self, identificador: str) -> Reserva | None:
        """Devuelve la reserva en cualquier estado, o None si no existe."""
        raise NotImplementedError

    @abstractmethod
    def listar_por_evento(self, identificador_evento: str) -> list[Reserva]:
        """Devuelve las reservas del evento para calcular cupo, limite y descuento."""
        raise NotImplementedError

    @abstractmethod
    def agregar(self, reserva: Reserva) -> None:
        """Registra una nueva reserva en la unidad de trabajo actual."""
        raise NotImplementedError

    @abstractmethod
    def marcar_vencidas(self, ahora: datetime) -> None:
        """Marca como vencidas las reservas vigentes cuyo plazo ya terminó.

        La escritura debe comprobar que el estado siga siendo vigente y que el
        vencimiento sea menor o igual a ahora. La unidad de trabajo confirma el
        cambio de estado.
        """
        raise NotImplementedError

    @abstractmethod
    def actualizar_estado(self, reserva: Reserva) -> None:
        """Guarda el estado de una reserva existente en la transaccion actual."""
        raise NotImplementedError
