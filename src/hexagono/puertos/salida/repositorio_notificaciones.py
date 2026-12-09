from abc import ABC, abstractmethod

from hexagono.dominio.notificacion import Notificacion


class RepositorioNotificaciones(ABC):
    @abstractmethod
    def guardar_si_no_existe(self, notificacion: Notificacion) -> bool:
        """Inserta un aviso nuevo y conserva el original si su identidad ya existe."""
        raise NotImplementedError

    @abstractmethod
    def descartar_entrega_pendiente(self, identificador_reserva: str) -> None:
        """Descarta el aviso de entrega pendiente de la reserva en la transacción actual."""
        raise NotImplementedError
