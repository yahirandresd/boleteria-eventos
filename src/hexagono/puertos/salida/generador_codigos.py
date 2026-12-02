from abc import ABC, abstractmethod


class GeneradorCodigos(ABC):
    @abstractmethod
    def generar(self) -> str:
        """Devuelve un código aleatorio de 128 bits representado como texto."""
