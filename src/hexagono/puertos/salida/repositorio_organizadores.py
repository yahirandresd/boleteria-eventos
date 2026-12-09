from abc import ABC, abstractmethod

from hexagono.dominio.organizador import Organizador


class RepositorioOrganizadores(ABC):
    @abstractmethod
    def buscar(self, usuario: str) -> Organizador | None:
        """Devuelve el organizador con ese usuario, o None si no existe."""
        raise NotImplementedError
