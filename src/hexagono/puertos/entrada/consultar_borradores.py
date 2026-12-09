from abc import ABC, abstractmethod

from hexagono.puertos.entrada.resultado_borradores import ResultadoBorradores


class ConsultarBorradores(ABC):
    @abstractmethod
    def ejecutar(self) -> ResultadoBorradores:
        """Consulta los eventos en borrador con sus datos completos y sus localidades."""
        raise NotImplementedError
