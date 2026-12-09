from sqlalchemy import Connection, column, select, table, update
from sqlalchemy.dialects.postgresql import insert

from hexagono.puertos.salida.repositorio_solicitudes_emision import RepositorioSolicitudesEmision

_solicitudes = table(
    "solicitudes_emision",
    column("identificador_reserva"),
    column("referencia_pago"),
    column("estado"),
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

    def listar_pendientes(self) -> list[str]:
        consulta = select(_solicitudes.c.identificador_reserva).where(
            _solicitudes.c.estado == "pendiente"
        )
        return list(self._conexion.execute(consulta).scalars().all())

    def obtener_estado(self, identificador_reserva: str) -> str | None:
        consulta = select(_solicitudes.c.estado).where(
            _solicitudes.c.identificador_reserva == identificador_reserva
        )
        return self._conexion.execute(consulta).scalar_one_or_none()

    def marcar_completada(self, identificador_reserva: str) -> None:
        self._conexion.execute(
            update(_solicitudes)
            .where(
                _solicitudes.c.identificador_reserva == identificador_reserva,
                _solicitudes.c.estado == "pendiente",
            )
            .values(estado="completada")
        )

    def marcar_descartada(self, identificador_reserva: str) -> None:
        self._conexion.execute(
            update(_solicitudes)
            .where(
                _solicitudes.c.identificador_reserva == identificador_reserva,
                _solicitudes.c.estado == "pendiente",
            )
            .values(estado="descartada")
        )
