from abc import ABC, abstractmethod


class RepositorioSolicitudesEmision(ABC):
    @abstractmethod
    def registrar_pendiente(self, identificador_reserva: str, referencia_pago: str) -> bool:
        """Crea una solicitud por reserva y conserva cualquier solicitud previa."""
        raise NotImplementedError
