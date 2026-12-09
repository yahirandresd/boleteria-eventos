from dataclasses import dataclass
from datetime import datetime

from hexagono.dominio.estado_evento import EstadoEvento
from hexagono.dominio.localidad import Localidad
from hexagono.errores.error_cancelacion_evento import ErrorCancelacionEvento
from hexagono.errores.error_edicion_evento import ErrorEdicionEvento
from hexagono.errores.error_publicacion_evento import ErrorPublicacionEvento
from hexagono.errores.error_registro_evento import ErrorRegistroEvento


@dataclass
class Evento:
    identificador: str
    nombre: str
    inicio: datetime
    lugar: str
    estado: EstadoEvento
    localidades: list[Localidad]

    @classmethod
    def crear(
        cls,
        identificador: str,
        nombre: str,
        inicio: datetime,
        lugar: str,
        localidades: list[Localidad],
        ahora: datetime,
    ) -> "Evento":
        """Crea un evento nuevo en borrador: al menos una localidad, sin nombres repetidos (S-13) e inicio futuro (S-14)."""
        cls.validar_datos(inicio, localidades, ahora)
        return cls(
            identificador=identificador,
            nombre=nombre,
            inicio=inicio,
            lugar=lugar,
            estado=EstadoEvento.BORRADOR,
            localidades=list(localidades),
        )

    @staticmethod
    def validar_datos(inicio: datetime, localidades: list[Localidad], ahora: datetime) -> None:
        """Valida las localidades y la fecha compartidas por el registro y la edición."""
        if not localidades:
            raise ErrorRegistroEvento("Se requiere al menos una localidad.")
        nombres: set[str] = set()
        for localidad in localidades:
            if localidad.nombre in nombres:
                raise ErrorRegistroEvento(f'El nombre de localidad "{localidad.nombre}" está repetido.')
            nombres.add(localidad.nombre)
        if inicio <= ahora:
            raise ErrorRegistroEvento("La fecha y hora de inicio deben ser posteriores a las actuales.")

    def editar(
        self,
        nombre: str,
        inicio: datetime,
        lugar: str,
        localidades: list[Localidad],
        ahora: datetime,
    ) -> None:
        """Reemplaza los datos de un evento en borrador con las mismas reglas del registro; conserva el identificador y el estado."""
        if self.estado == EstadoEvento.PUBLICADO and list(localidades) != self.localidades:
            raise ErrorEdicionEvento("Las localidades de un evento publicado no se modifican.")
        if self.estado != EstadoEvento.BORRADOR:
            raise ErrorEdicionEvento("Solo se puede editar un evento en borrador.")
        self.validar_datos(inicio, localidades, ahora)
        self.nombre = nombre
        self.inicio = inicio
        self.lugar = lugar
        self.localidades = list(localidades)

    def esta_a_la_venta(self, ahora: datetime) -> bool:
        return self.estado == EstadoEvento.PUBLICADO and ahora < self.inicio

    def publicar(self, ahora: datetime) -> None:
        """Pasa el evento de borrador a publicado; revisa el estado antes que la hora de inicio (S-14)."""
        if self.estado == EstadoEvento.PUBLICADO:
            raise ErrorPublicacionEvento("El evento ya está publicado.")
        if self.estado == EstadoEvento.CANCELADO:
            raise ErrorPublicacionEvento("El evento está cancelado.")
        if ahora >= self.inicio:
            raise ErrorPublicacionEvento("Ya llegó la hora de inicio del evento.")
        self.estado = EstadoEvento.PUBLICADO

    def cancelar(self, ahora: datetime) -> None:
        """Pasa el evento de borrador o publicado a cancelado; revisa el estado antes que la hora de inicio (escenarios 7 y 13)."""
        if self.estado == EstadoEvento.CANCELADO:
            raise ErrorCancelacionEvento("El evento ya está cancelado.")
        if ahora >= self.inicio:
            raise ErrorCancelacionEvento("El evento ya inició.")
        self.estado = EstadoEvento.CANCELADO
