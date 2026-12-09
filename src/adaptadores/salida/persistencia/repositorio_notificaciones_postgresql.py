from sqlalchemy import Connection, Row, and_, column, select, table, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.sql.elements import ColumnElement

from hexagono.dominio.notificacion import Notificacion
from hexagono.puertos.salida.repositorio_notificaciones import RepositorioNotificaciones

_notificaciones = table(
    "notificaciones",
    column("identificador"),
    column("tipo"),
    column("identificador_reserva"),
    column("referencia_pago"),
    column("destinatario"),
    column("contenido"),
    column("estado"),
    column("intentos"),
)


class RepositorioNotificacionesPostgresql(RepositorioNotificaciones):
    def __init__(self, conexion: Connection) -> None:
        self._conexion = conexion

    def guardar_si_no_existe(self, notificacion: Notificacion) -> bool:
        insercion = (
            insert(_notificaciones)
            .values(
                tipo=notificacion.tipo,
                identificador_reserva=notificacion.identificador_reserva,
                referencia_pago=notificacion.referencia_pago,
                destinatario=notificacion.destinatario,
                contenido=notificacion.contenido,
                estado=notificacion.estado,
                intentos=notificacion.intentos,
            )
            .on_conflict_do_nothing()
            .returning(_notificaciones.c.identificador)
        )
        return self._conexion.execute(insercion).scalar_one_or_none() is not None

    def descartar_entrega_pendiente(self, identificador_reserva: str) -> None:
        self._conexion.execute(
            update(_notificaciones)
            .where(
                _notificaciones.c.identificador_reserva == identificador_reserva,
                _notificaciones.c.tipo == "entrega",
                _notificaciones.c.estado == "pendiente",
            )
            .values(estado="descartada")
        )

    def confirmar_reembolso_en_aviso_pendiente(self, referencia_pago: str) -> None:
        self._conexion.execute(
            update(_notificaciones)
            .where(
                _notificaciones.c.tipo == "compra_incumplible",
                _notificaciones.c.referencia_pago == referencia_pago,
                _notificaciones.c.estado == "pendiente",
            )
            .values(contenido="La compra no se pudo completar. Tu reembolso ya se confirmó.")
        )

    def listar_pendientes_por_reserva(self, identificador_reserva: str) -> list[Notificacion]:
        filas = self._conexion.execute(
            select(_notificaciones)
            .where(
                _notificaciones.c.identificador_reserva == identificador_reserva,
                _notificaciones.c.estado == "pendiente",
            )
            .order_by(_notificaciones.c.identificador)
        )
        return [self._crear_notificacion(fila) for fila in filas]

    def listar_pendientes(self) -> list[Notificacion]:
        filas = self._conexion.execute(
            select(_notificaciones)
            .where(_notificaciones.c.estado == "pendiente")
            .order_by(_notificaciones.c.identificador)
        )
        return [self._crear_notificacion(fila) for fila in filas]

    def tomar_pendiente(self, notificacion: Notificacion) -> Notificacion | None:
        fila = self._conexion.execute(
            select(_notificaciones)
            .where(
                and_(
                    self._identidad(notificacion),
                    _notificaciones.c.estado == "pendiente",
                )
            )
            .order_by(_notificaciones.c.identificador)
            .limit(1)
            .with_for_update(skip_locked=True)
        ).one_or_none()
        if fila is None:
            return None
        return self._crear_notificacion(fila)

    def registrar_intento(self, notificacion: Notificacion) -> None:
        self._conexion.execute(
            update(_notificaciones)
            .where(
                and_(
                    self._identidad(notificacion),
                    _notificaciones.c.estado == "pendiente",
                )
            )
            .values(estado=notificacion.estado, intentos=notificacion.intentos)
        )

    @staticmethod
    def _identidad(notificacion: Notificacion) -> ColumnElement[bool]:
        identidad = [_notificaciones.c.tipo == notificacion.tipo]
        if notificacion.tipo == "compra_incumplible":
            identidad.append(_notificaciones.c.referencia_pago == notificacion.referencia_pago)
        else:
            identidad.append(
                _notificaciones.c.identificador_reserva == notificacion.identificador_reserva
            )
        return and_(*identidad)

    @staticmethod
    def _crear_notificacion(fila: Row) -> Notificacion:
        return Notificacion(
            tipo=fila.tipo,
            identificador_reserva=fila.identificador_reserva,
            destinatario=fila.destinatario,
            contenido=fila.contenido,
            referencia_pago=fila.referencia_pago,
            estado=fila.estado,
            intentos=fila.intentos,
        )
