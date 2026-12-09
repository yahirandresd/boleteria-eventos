from abc import ABC, abstractmethod


class RepositorioSolicitudesEmision(ABC):
    @abstractmethod
    def registrar_pendiente(self, identificador_reserva: str, referencia_pago: str) -> bool:
        """Crea una solicitud por reserva y conserva cualquier solicitud previa."""
        raise NotImplementedError

    @abstractmethod
    def listar_pendientes(self) -> list[str]:
        """Lista los identificadores de las reservas con emisión pendiente."""
        raise NotImplementedError

    @abstractmethod
    def obtener_estado(self, identificador_reserva: str) -> str | None:
        """Devuelve el estado de la solicitud de la reserva, si existe."""
        raise NotImplementedError

    @abstractmethod
    def marcar_completada(self, identificador_reserva: str) -> None:
        """Marca como completada la solicitud pendiente de la reserva."""
        raise NotImplementedError

    @abstractmethod
    def marcar_descartada(self, identificador_reserva: str) -> None:
        """Marca como descartada la solicitud pendiente de la reserva."""
        raise NotImplementedError
