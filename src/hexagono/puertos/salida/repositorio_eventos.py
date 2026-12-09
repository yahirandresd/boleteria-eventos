from abc import ABC, abstractmethod

from hexagono.dominio.evento import Evento


class RepositorioEventos(ABC):
    @abstractmethod
    def obtener_con_bloqueo(self, identificador: str) -> Evento | None:
        """Lee el evento y mantiene el bloqueo hasta el fin de la transaccion."""
        raise NotImplementedError

    @abstractmethod
    def listar_publicados(self) -> list[Evento]:
        """Lee los eventos publicados sin adquirir un bloqueo de escritura."""
        raise NotImplementedError

    @abstractmethod
    def listar_borradores(self) -> list[Evento]:
        """Lee los eventos en borrador con sus localidades, sin bloqueo de escritura."""
        raise NotImplementedError

    @abstractmethod
    def obtener(self, identificador: str) -> Evento | None:
        """Lee un evento con sus localidades, sin bloqueo de escritura."""
        raise NotImplementedError

    @abstractmethod
    def agregar(self, evento: Evento) -> None:
        """Guarda un evento nuevo con sus localidades en la unidad de trabajo actual."""
        raise NotImplementedError

    @abstractmethod
    def actualizar_estado(self, evento: Evento) -> None:
        """Guarda el estado de un evento existente en la transaccion actual."""
        raise NotImplementedError

    @abstractmethod
    def actualizar(self, evento: Evento) -> None:
        """Guarda nombre, lugar e inicio de un evento existente y reemplaza todas sus localidades en la transaccion actual."""
        raise NotImplementedError
