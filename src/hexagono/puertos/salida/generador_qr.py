from abc import ABC, abstractmethod


class GeneradorQr(ABC):
    @abstractmethod
    def generar(self, codigo: str) -> str:
        """Devuelve en Base64 puro el PNG de un QR que contiene solo el código."""
