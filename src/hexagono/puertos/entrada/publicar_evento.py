from abc import ABC, abstractmethod

from hexagono.puertos.entrada.resultado_publicacion_evento import ResultadoPublicacionEvento
from hexagono.puertos.entrada.solicitud_publicacion_evento import SolicitudPublicacionEvento


class PublicarEvento(ABC):
    @abstractmethod
    def ejecutar(self, solicitud: SolicitudPublicacionEvento) -> ResultadoPublicacionEvento:
        """Publica el evento indicado y devuelve su identificador, nombre y estado."""
