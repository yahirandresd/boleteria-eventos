from abc import ABC, abstractmethod

from hexagono.puertos.entrada.resultado_cartelera import ResultadoCartelera
from hexagono.puertos.entrada.solicitud_cartelera import SolicitudCartelera


class ConsultarCartelera(ABC):
    @abstractmethod
    def ejecutar(self, solicitud: SolicitudCartelera) -> ResultadoCartelera:
        """Consulta el listado o el detalle solicitado."""
