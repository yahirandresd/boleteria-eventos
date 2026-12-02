from abc import ABC, abstractmethod


class VencerReservas(ABC):
    @abstractmethod
    def ejecutar(self) -> None:
        """Actualiza el estado de las reservas que alcanzaron su vencimiento."""
