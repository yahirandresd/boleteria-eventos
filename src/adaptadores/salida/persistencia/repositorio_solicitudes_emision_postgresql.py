from sqlalchemy import Connection, column, table
from sqlalchemy.dialects.postgresql import insert

from hexagono.puertos.salida.repositorio_solicitudes_emision import RepositorioSolicitudesEmision

_solicitudes = table(
    "solicitudes_emision",
    column("identificador_reserva"),
    column("referencia_pago"),
)


class RepositorioSolicitudesEmisionPostgresql(RepositorioSolicitudesEmision):
    def __init__(self, conexion: Connection) -> None:
        self._conexion = conexion

    def registrar_pendiente(self, identificador_reserva: str, referencia_pago: str) -> bool:
        insercion = (
            insert(_solicitudes)
            .values(identificador_reserva=identificador_reserva, referencia_pago=referencia_pago)
            .on_conflict_do_nothing(index_elements=[_solicitudes.c.identificador_reserva])
            .returning(_solicitudes.c.identificador_reserva)
        )
        return self._conexion.execute(insercion).scalar_one_or_none() is not None
