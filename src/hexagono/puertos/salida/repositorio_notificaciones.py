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

    @abstractmethod
    def confirmar_reembolso_en_aviso_pendiente(self, referencia_pago: str) -> None:
        """Actualiza el aviso pendiente de compra incumplible al confirmar su reembolso."""
        raise NotImplementedError

    @abstractmethod
    def listar_pendientes_por_reserva(self, identificador_reserva: str) -> list[Notificacion]:
        """Lista los avisos pendientes de una reserva, ordenados por identificador."""
        raise NotImplementedError

    @abstractmethod
    def listar_pendientes(self) -> list[Notificacion]:
        """Lista todos los avisos pendientes, ordenados por identificador."""
        raise NotImplementedError

    @abstractmethod
    def tomar_pendiente(self, notificacion: Notificacion) -> Notificacion | None:
        """Bloquea un aviso pendiente sin esperar y devuelve sus datos si lo tomó."""
        raise NotImplementedError

    @abstractmethod
    def registrar_intento(self, notificacion: Notificacion) -> None:
        """Guarda el estado y el total de intentos en la transacción actual."""
        raise NotImplementedError
