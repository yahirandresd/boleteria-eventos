from collections import defaultdict

from sqlalchemy import Connection, Row, column, select, table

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
        consulta = select(_eventos).where(_eventos.c.identificador == identificador)
        fila = self._conexion.execute(consulta.with_for_update()).one_or_none()
        return self._evento_con_localidades(fila)

    def obtener(self, identificador: str) -> Evento | None:
        consulta = select(_eventos).where(_eventos.c.identificador == identificador)
        fila = self._conexion.execute(consulta).one_or_none()
        return self._evento_con_localidades(fila)

    def listar_publicados(self) -> list[Evento]:
        consulta = select(_eventos).where(_eventos.c.estado == EstadoEvento.PUBLICADO.value)
        filas = self._conexion.execute(consulta).all()
        if not filas:
            return []

        localidades = self._leer_localidades([fila.identificador for fila in filas])
        return [self._crear_evento(fila, localidades[fila.identificador]) for fila in filas]

    def _evento_con_localidades(self, fila: Row | None) -> Evento | None:
        if fila is None:
            return None

        localidades = self._leer_localidades([fila.identificador])
        return self._crear_evento(fila, localidades[fila.identificador])

    def _leer_localidades(self, identificadores: list[str]) -> defaultdict[str, list[Localidad]]:
        filas = self._conexion.execute(
            select(
                _localidades.c.identificador_evento,
                _localidades.c.nombre,
                _localidades.c.aforo,
                _localidades.c.precio,
            )
            .where(_localidades.c.identificador_evento.in_(identificadores))
            .order_by(_localidades.c.identificador)
        )
        localidades: defaultdict[str, list[Localidad]] = defaultdict(list)
        for fila in filas:
            localidades[fila.identificador_evento].append(
                Localidad(nombre=fila.nombre, aforo=fila.aforo, precio=fila.precio)
            )
        return localidades

    @staticmethod
    def _crear_evento(fila: Row, localidades: list[Localidad]) -> Evento:
        return Evento(
            identificador=fila.identificador,
            nombre=fila.nombre,
            inicio=fila.inicio,
            lugar=fila.lugar,
            estado=EstadoEvento(fila.estado),
            localidades=localidades,
        )
