from abc import ABC, abstractmethod

from hexagono.puertos.entrada.resultado_ingreso import ResultadoIngreso
from hexagono.puertos.entrada.solicitud_ingreso import SolicitudIngreso


class IngresarOrganizador(ABC):
    @abstractmethod
    def ejecutar(self, solicitud: SolicitudIngreso) -> ResultadoIngreso:
        """Verifica el usuario y la contraseña del organizador y devuelve el usuario que ingresó.

        Lanza ErrorIngreso, con el mensaje «El usuario o la contraseña no son correctos»,
        si falta un dato, si el usuario no existe o si la contraseña no coincide; el mismo
        mensaje en todos los casos para no revelar cuál de los dos datos falló.
        """
        raise NotImplementedError
