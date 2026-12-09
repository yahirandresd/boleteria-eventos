from abc import ABC, abstractmethod

from hexagono.puertos.entrada.resultado_edicion_evento import ResultadoEdicionEvento
from hexagono.puertos.entrada.solicitud_edicion_evento import SolicitudEdicionEvento


class EditarEvento(ABC):
    @abstractmethod
    def ejecutar(self, solicitud: SolicitudEdicionEvento) -> ResultadoEdicionEvento:
        """Reemplaza los datos y las localidades del evento en borrador y devuelve sus datos.

        Lanza ErrorRegistroEvento si falta un dato o alguno no es válido, y
        ErrorEdicionEvento si el evento no existe, no está en borrador o es un evento
        publicado al que se le cambian las localidades; en esos casos no se guarda nada.
        """
        raise NotImplementedError
