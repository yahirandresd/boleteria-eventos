from types import TracebackType

from sqlalchemy import Connection, Engine, RootTransaction

from adaptadores.salida.persistencia.repositorio_boletas_postgresql import (
    RepositorioBoletasPostgresql,
)
from adaptadores.salida.persistencia.repositorio_eventos_postgresql import (
    RepositorioEventosPostgresql,
)
from adaptadores.salida.persistencia.repositorio_notificaciones_postgresql import (
    RepositorioNotificacionesPostgresql,
)
from adaptadores.salida.persistencia.repositorio_pagos_postgresql import (
    RepositorioPagosPostgresql,
)
from adaptadores.salida.persistencia.repositorio_reservas_postgresql import (
    RepositorioReservasPostgresql,
)
from adaptadores.salida.persistencia.repositorio_solicitudes_emision_postgresql import (
    RepositorioSolicitudesEmisionPostgresql,
)
from hexagono.puertos.salida.unidad_de_trabajo import UnidadDeTrabajo


class UnidadDeTrabajoPostgresql(UnidadDeTrabajo):
    """Abre una transacción de PostgreSQL con SQLAlchemy Core (ADR-004, ADR-005).

    Los repositorios de eventos, reservas y pagos comparten la conexión de la transacción:
    el bloqueo de la fila del evento dura hasta que se confirma o se revierte, y el pago se
    guarda junto con el estado de la reserva. Cada uso abre una unidad nueva con el motor
    que recibe de la configuración.
    """

    def __init__(self, motor: Engine) -> None:
        self._motor = motor
        self._conexion: Connection | None = None
        self._transaccion: RootTransaction | None = None

    def __enter__(self) -> "UnidadDeTrabajoPostgresql":
        # Se usa el aislamiento por defecto de PostgreSQL (READ COMMITTED): después de
        # esperar el bloqueo del evento, cada consulta ve las reservas que confirmó la
        # transacción anterior, y así el cupo y el límite se cuentan con datos al día.
        self._conexion = self._motor.connect()
        try:
            self._transaccion = self._conexion.begin()
            self.boletas = RepositorioBoletasPostgresql(self._conexion)
            self.eventos = RepositorioEventosPostgresql(self._conexion)
            self.reservas = RepositorioReservasPostgresql(self._conexion)
            self.pagos = RepositorioPagosPostgresql(self._conexion)
            self.notificaciones = RepositorioNotificacionesPostgresql(self._conexion)
            self.solicitudes_emision = RepositorioSolicitudesEmisionPostgresql(self._conexion)
        except BaseException:
            # Si la preparación falla, Python no llama a __exit__: se devuelve aquí la
            # conexión al pool y la excepción original sigue su camino.
            self._liberar()
            raise
        return self

    def __exit__(
        self,
        tipo_error: type[BaseException] | None,
        error: BaseException | None,
        traza: TracebackType | None,
    ) -> None:
        # Si el servicio rechazó la solicitud o falló antes de confirmar, se revierte y el
        # cupo queda intacto. El error no se suprime: sigue hacia el servicio y la web.
        try:
            if self._transaccion is not None and self._transaccion.is_active:
                self._transaccion.rollback()
        finally:
            self._liberar()

    def confirmar(self) -> None:
        if self._transaccion is None:
            raise RuntimeError("La unidad de trabajo no está abierta.")
        self._transaccion.commit()

    def _liberar(self) -> None:
        # Cerrar la conexión revierte lo que no se haya confirmado y la devuelve al pool.
        conexion = self._conexion
        self._conexion = None
        self._transaccion = None
        if conexion is not None:
            conexion.close()
