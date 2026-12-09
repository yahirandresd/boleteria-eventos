from abc import ABC, abstractmethod


class VerificadorClave(ABC):
    @abstractmethod
    def coincide(self, contrasena: str, resumen: str, sal: str) -> bool:
        """Indica si la contraseña corresponde al resumen y la sal almacenados."""
        raise NotImplementedError
