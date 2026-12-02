from abc import ABC, abstractmethod

from hexagono.dominio.tipo_publico import TipoPublico


class ConsultaSia(ABC):
    @abstractmethod
    def clasificar(self, documento: str) -> TipoPublico:
        """Devuelve el tipo de publico aplicable o lanza ErrorConsultaSia."""
        raise NotImplementedError
