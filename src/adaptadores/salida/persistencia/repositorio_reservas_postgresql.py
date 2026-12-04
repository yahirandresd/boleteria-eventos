from datetime import datetime

from sqlalchemy import Connection, Row, column, insert, select, table, update

from hexagono.dominio.comprador import Comprador
from hexagono.dominio.estado_evento import EstadoEvento
from hexagono.dominio.estado_reserva import EstadoReserva
from hexagono.dominio.evento import Evento
from hexagono.dominio.localidad import Localidad
from hexagono.dominio.reserva import Reserva
from hexagono.puertos.salida.repositorio_reservas import RepositorioReservas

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

_reservas = table(
    "reservas",
    column("identificador"),
    column("identificador_evento"),
    column("identificador_localidad"),
    column("documento"),
    column("correo"),
    column("celular"),
    column("cantidad"),
    column("creacion"),
    column("vencimiento"),
    column("estado"),
    column("valor"),
    column("descuento_aplicado"),
)

# Las reservas vencidas o anuladas no cuentan para el cupo, el límite ni el descuento.
# Si una vigente ya alcanzó su vencimiento lo decide el núcleo con el Reloj (ADR-008).
_ESTADOS_QUE_CUENTAN = (EstadoReserva.VIGENTE.value, EstadoReserva.PAGADA.value)


class RepositorioReservasPostgresql(RepositorioReservas):
    """Consulta y guarda reservas en PostgreSQL con SQLAlchemy Core (ADR-004, ADR-005).

    Recibe la conexión de la unidad de trabajo. Cartelera consulta sin bloquear el
    evento. Reserva toma el bloqueo en su repositorio de eventos antes de consultar
    las reservas y guardar la nueva.
    """

    def __init__(self, conexion: Connection) -> None:
        self._conexion = conexion

    def listar_por_evento(self, identificador_evento: str) -> list[Reserva]:
        """Lee las reservas candidatas para el cupo, con su estado y vencimiento."""
        contexto = self._cargar_evento_y_localidades(identificador_evento)
        if contexto is None:
            return []
        evento, localidades = contexto

        filas_reservas = self._conexion.execute(
            select(
                _reservas.c.identificador,
                _reservas.c.identificador_localidad,
                _reservas.c.documento,
                _reservas.c.correo,
                _reservas.c.celular,
                _reservas.c.cantidad,
                _reservas.c.creacion,
                _reservas.c.vencimiento,
                _reservas.c.estado,
                _reservas.c.valor,
                _reservas.c.descuento_aplicado,
            )
            .where(
                _reservas.c.identificador_evento == identificador_evento,
                _reservas.c.estado.in_(_ESTADOS_QUE_CUENTAN),
            )
            .order_by(_reservas.c.creacion, _reservas.c.identificador)
        ).all()

        return [self._crear_reserva(fila, evento, localidades) for fila in filas_reservas]

    def obtener_por_identificador(self, identificador: str) -> Reserva | None:
        fila = self._conexion.execute(
            select(_reservas).where(_reservas.c.identificador == identificador)
        ).one_or_none()
        if fila is None:
            return None

        contexto = self._cargar_evento_y_localidades(fila.identificador_evento)
        if contexto is None:
            return None
        evento, localidades = contexto
        return self._crear_reserva(fila, evento, localidades)

    def _cargar_evento_y_localidades(
        self, identificador_evento: str
    ) -> tuple[Evento, dict[int, Localidad]] | None:
        fila_evento = self._conexion.execute(
            select(
                _eventos.c.identificador,
                _eventos.c.nombre,
                _eventos.c.lugar,
                _eventos.c.inicio,
                _eventos.c.estado,
            ).where(_eventos.c.identificador == identificador_evento)
        ).one_or_none()

        if fila_evento is None:
            return None

        filas_localidades = self._conexion.execute(
            select(
                _localidades.c.identificador,
                _localidades.c.nombre,
                _localidades.c.aforo,
                _localidades.c.precio,
            )
            .where(_localidades.c.identificador_evento == identificador_evento)
            .order_by(_localidades.c.identificador)
        ).all()

        # La clave interna de la localidad solo sirve para unir la reserva con su localidad.
        localidades = {
            fila.identificador: Localidad(nombre=fila.nombre, aforo=fila.aforo, precio=fila.precio)
            for fila in filas_localidades
        }

        evento = Evento(
            identificador=fila_evento.identificador,
            nombre=fila_evento.nombre,
            inicio=fila_evento.inicio,
            lugar=fila_evento.lugar,
            estado=EstadoEvento(fila_evento.estado),
            localidades=list(localidades.values()),
        )

        return evento, localidades

    @staticmethod
    def _crear_reserva(fila: Row, evento: Evento, localidades: dict[int, Localidad]) -> Reserva:
        return Reserva(
            identificador=fila.identificador,
            evento=evento,
            localidad=localidades[fila.identificador_localidad],
            comprador=Comprador(
                documento=fila.documento,
                correo=fila.correo,
                celular=fila.celular,
            ),
            cantidad=fila.cantidad,
            creacion=fila.creacion,
            vencimiento=fila.vencimiento,
            estado=EstadoReserva(fila.estado),
            valor=fila.valor,
            descuento_aplicado=fila.descuento_aplicado,

        )

    def agregar(self, reserva: Reserva) -> None:
        # El núcleo reconoce la localidad por su nombre dentro del evento; la base, por su
        # clave interna. El servicio ya comprobó que la localidad pertenece al evento.
        identificador_localidad = self._conexion.execute(
            select(_localidades.c.identificador).where(
                _localidades.c.identificador_evento == reserva.evento.identificador,
                _localidades.c.nombre == reserva.localidad.nombre,
            )
        ).scalar_one()

        # Se guardan el correo y el celular de esta solicitud, no los de reservas
        # anteriores del mismo documento (S-16).
        self._conexion.execute(
            insert(_reservas).values(
                identificador=reserva.identificador,
                identificador_evento=reserva.evento.identificador,
                identificador_localidad=identificador_localidad,
                documento=reserva.comprador.documento,
                correo=reserva.comprador.correo,
                celular=reserva.comprador.celular,
                cantidad=reserva.cantidad,
                creacion=reserva.creacion,
                vencimiento=reserva.vencimiento,
                estado=reserva.estado.value,
                valor=reserva.valor,
                descuento_aplicado=reserva.descuento_aplicado,
            )
        )

    def marcar_vencidas(self, ahora: datetime) -> None:
        self._conexion.execute(
            update(_reservas)
            .where(
                _reservas.c.estado == EstadoReserva.VIGENTE.value,
                _reservas.c.vencimiento <= ahora,
            )
            .values(estado=EstadoReserva.VENCIDA.value)
        )

    def actualizar_estado(self, reserva: Reserva) -> None:
        # Solo se escribe el estado: el vencimiento y los demás datos de la reserva no
        # cambian al pagarla. El servicio ya leyó la reserva y bloqueó su evento en esta
        # misma unidad de trabajo, que confirma el cambio (ADR-004, ADR-005).
        self._conexion.execute(
            update(_reservas)
            .where(_reservas.c.identificador == reserva.identificador)
            .values(estado=reserva.estado.value)
        )
