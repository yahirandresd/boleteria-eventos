from abc import ABC, abstractmethod

from hexagono.dominio.notificacion import Notificacion


class RepositorioNotificaciones(ABC):
    @abstractmethod
    def guardar_si_no_existe(self, notificacion: Notificacion) -> bool:
        """Inserta un aviso nuevo y conserva el original si su identidad ya existe."""
        raise NotImplementedError
