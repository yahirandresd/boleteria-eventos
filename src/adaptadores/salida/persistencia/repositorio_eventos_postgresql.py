from sqlalchemy import Connection, column, select, table

from hexagono.dominio.estado_evento import EstadoEvento
from hexagono.dominio.evento import Evento
from hexagono.dominio.localidad import Localidad
from hexagono.puertos.salida.repositorio_eventos import RepositorioEventos

# Columnas que este repositorio lee de src/datos/esquema.sql.
_eventos = table(
    "eventos",
    column("identificador"),
    column("nombre"),
    column("lugar"),
    column("inicio"),
    column("estado"),
)

_localidades = table(
    "localidades",
    column("identificador"),
    column("identificador_evento"),
    column("nombre"),
    column("aforo"),
    column("precio"),
)


class RepositorioEventosPostgresql(RepositorioEventos):
    """Lee eventos de PostgreSQL con SQLAlchemy Core (ADR-004, ADR-005).

    Recibe la conexión de la unidad de trabajo, que abre la transacción y la confirma
    o revierte: el bloqueo dura hasta que esa transacción termina.
    """

    def __init__(self, conexion: Connection) -> None:
        self._conexion = conexion

    def obtener_con_bloqueo(self, identificador: str) -> Evento | None:
        # Se bloquea solo la fila del evento, y siempre antes que cualquier otra fila,
        # para evitar bloqueos cruzados (ADR-005). Las localidades se leen sin bloqueo.
        fila_evento = self._conexion.execute(
            select(
                _eventos.c.identificador,
                _eventos.c.nombre,
                _eventos.c.lugar,
                _eventos.c.inicio,
                _eventos.c.estado,
            )
            .where(_eventos.c.identificador == identificador)
            .with_for_update()
        ).one_or_none()

        if fila_evento is None:
            return None

        filas_localidades = self._conexion.execute(
            select(
                _localidades.c.nombre,
                _localidades.c.aforo,
                _localidades.c.precio,
            )
            .where(_localidades.c.identificador_evento == identificador)
            .order_by(_localidades.c.identificador)
        ).all()

        return Evento(
            identificador=fila_evento.identificador,
            nombre=fila_evento.nombre,
            inicio=fila_evento.inicio,
            lugar=fila_evento.lugar,
            estado=EstadoEvento(fila_evento.estado),
            localidades=[
                Localidad(nombre=fila.nombre, aforo=fila.aforo, precio=fila.precio)
                for fila in filas_localidades
            ],
        )
