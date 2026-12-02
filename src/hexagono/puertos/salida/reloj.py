from abc import ABC, abstractmethod
from datetime import datetime


class Reloj(ABC):
    @abstractmethod
    def ahora(self) -> datetime:
        """Devuelve la fecha y hora actuales en la zona horaria de Colombia."""
