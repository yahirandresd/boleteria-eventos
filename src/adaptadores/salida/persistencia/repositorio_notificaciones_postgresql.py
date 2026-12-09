from sqlalchemy import Connection, column, table, update
from sqlalchemy.dialects.postgresql import insert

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
