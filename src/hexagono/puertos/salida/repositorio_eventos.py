from abc import ABC, abstractmethod

from hexagono.dominio.evento import Evento


class RepositorioEventos(ABC):
    @abstractmethod
    def obtener_con_bloqueo(self, identificador: str) -> Evento | None:
        """Lee el evento y mantiene el bloqueo hasta el fin de la transaccion."""
        raise NotImplementedError
