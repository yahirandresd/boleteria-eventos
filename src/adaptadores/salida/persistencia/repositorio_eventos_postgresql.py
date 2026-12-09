from collections import defaultdict

from sqlalchemy import Connection, Row, column, delete, insert, select, table, update

from hexagono.dominio.estado_evento import EstadoEvento
from hexagono.dominio.evento import Evento
from hexagono.dominio.localidad import Localidad
from hexagono.puertos.salida.repositorio_eventos import RepositorioEventos

# Columnas que este repositorio lee y escribe de src/datos/esquema.sql.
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
    """Lee y guarda eventos en PostgreSQL con SQLAlchemy Core (ADR-004, ADR-005).

    Recibe la conexión de la unidad de trabajo, que abre la transacción y la confirma
    o revierte: el bloqueo dura hasta que esa transacción termina, y un evento nuevo
    se guarda junto con sus localidades o no se guarda nada.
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

    def listar_borradores(self) -> list[Evento]:
        # Solo se lee, sin FOR UPDATE: publicar o editar vuelve a leer el evento con
        # obtener_con_bloqueo (ADR-005). Se ordena por inicio y luego por identificador
        # para que la lista salga siempre en el mismo orden.
        consulta = (
            select(_eventos)
            .where(_eventos.c.estado == EstadoEvento.BORRADOR.value)
            .order_by(_eventos.c.inicio, _eventos.c.identificador)
        )
        filas = self._conexion.execute(consulta).all()
        if not filas:
            return []

        localidades = self._leer_localidades([fila.identificador for fila in filas])
        return [self._crear_evento(fila, localidades[fila.identificador]) for fila in filas]

    def agregar(self, evento: Evento) -> None:
        # Registrar no compite por cupo, así que no se bloquea nada (ADR-005). El evento
        # va primero porque cada localidad lo referencia.
        self._conexion.execute(
            insert(_eventos).values(
                identificador=evento.identificador,
                nombre=evento.nombre,
                lugar=evento.lugar,
                inicio=evento.inicio,
                estado=evento.estado.value,
            )
        )
        self._insertar_localidades(evento)

    def actualizar_estado(self, evento: Evento) -> None:
        # Solo se escribe el estado: el nombre, el lugar, el inicio y las localidades no
        # cambian al publicar. El servicio ya leyó el evento con obtener_con_bloqueo en
        # esta misma unidad de trabajo, que tiene el bloqueo y confirma el cambio (ADR-005).
        self._conexion.execute(
            update(_eventos)
            .where(_eventos.c.identificador == evento.identificador)
            .values(estado=evento.estado.value)
        )

    def actualizar(self, evento: Evento) -> None:
        # El servicio ya leyó el evento con obtener_con_bloqueo en esta misma unidad de
        # trabajo, que tiene el bloqueo y confirma o revierte todo junto (ADR-005). El
        # estado no se escribe: editar no lo cambia.
        self._conexion.execute(
            update(_eventos)
            .where(_eventos.c.identificador == evento.identificador)
            .values(nombre=evento.nombre, lugar=evento.lugar, inicio=evento.inicio)
        )
        # Se reemplazan todas las localidades. Solo se edita un evento en borrador, que no
        # tiene reservas (CU-04 solo reserva eventos publicados), así que ninguna reserva
        # referencia las filas que se borran.
        self._conexion.execute(
            delete(_localidades).where(_localidades.c.identificador_evento == evento.identificador)
        )
        self._insertar_localidades(evento)

    def _insertar_localidades(self, evento: Evento) -> None:
        # La clave interna de cada localidad la genera la base, en el orden de la lista:
        # así se leen después en el mismo orden. Un nombre repetido dentro del evento lo
        # rechaza también la restricción única del esquema (S-13).
        self._conexion.execute(
            insert(_localidades),
            [
                {
                    "identificador_evento": evento.identificador,
                    "nombre": localidad.nombre,
                    "aforo": localidad.aforo,
                    "precio": localidad.precio,
                }
                for localidad in evento.localidades
            ],
        )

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
