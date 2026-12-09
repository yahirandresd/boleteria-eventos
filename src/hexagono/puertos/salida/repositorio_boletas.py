from abc import ABC, abstractmethod

from hexagono.dominio.boleta import Boleta


class RepositorioBoletas(ABC):
    @abstractmethod
    def agregar_juego(self, boletas: tuple[Boleta, ...]) -> None:
        """Guarda el juego completo en la transacción de la unidad de trabajo."""
        raise NotImplementedError

    @abstractmethod
    def existe_codigo(self, codigo: str) -> bool:
        """Indica si el código pertenece a una boleta, incluso si está anulada."""
        raise NotImplementedError

    @abstractmethod
    def listar_vigentes_por_reserva(self, identificador_reserva: str) -> list[Boleta]:
        """Devuelve las boletas emitidas y no anuladas de la reserva."""
        raise NotImplementedError

    @abstractmethod
    def actualizar_estado(self, boleta: Boleta) -> None:
        """Guarda el estado de una boleta existente en la transacción actual; el código no cambia."""
        raise NotImplementedError
