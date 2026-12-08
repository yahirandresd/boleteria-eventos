from abc import ABC, abstractmethod

from hexagono.puertos.entrada.resultado_registro_evento import ResultadoRegistroEvento
from hexagono.puertos.entrada.solicitud_registro_evento import SolicitudRegistroEvento


class RegistrarEvento(ABC):
    @abstractmethod
    def ejecutar(self, solicitud: SolicitudRegistroEvento) -> ResultadoRegistroEvento:
        """Registra el evento en borrador con sus localidades y devuelve sus datos.

        Lanza ErrorRegistroEvento si falta un dato o alguno no es válido; en ese caso
        no se guarda nada.
        """
