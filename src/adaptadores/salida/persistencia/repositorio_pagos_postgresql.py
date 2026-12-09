from sqlalchemy import Connection, Row, column, func, insert, select, table, update
from sqlalchemy.exc import IntegrityError

from hexagono.dominio.estado_pago import EstadoPago
from hexagono.dominio.pago import Pago
from hexagono.errores.error_pago import ErrorPago
from hexagono.puertos.salida.repositorio_pagos import RepositorioPagos

# Columnas que este repositorio lee y escribe de src/datos/esquema.sql.
_pagos = table(
    "pagos",
    column("identificador"),
    column("identificador_reserva"),
    column("referencia"),
    column("numero_intento"),
    column("valor"),
    column("creacion"),
    column("estado"),
    column("respuesta_pasarela"),
    column("intentos_reembolso"),
)

_reservas = table(
    "reservas",
    column("identificador"),
    column("identificador_evento"),
)
# Índice único parcial de src/datos/esquema.sql: un solo pago pendiente por reserva.
_INDICE_UN_PENDIENTE = "pagos_un_pendiente_por_reserva"


class RepositorioPagosPostgresql(RepositorioPagos):
    """Consulta y guarda pagos en PostgreSQL con SQLAlchemy Core (ADR-004, ADR-005).

    Recibe la conexión de la unidad de trabajo, que confirma o revierte. El índice único
    parcial de la tabla impide dos pagos pendientes de la misma reserva, también cuando
    dos intentos llegan al mismo tiempo (EAC-04).
    """

    def __init__(self, conexion: Connection) -> None:
        self._conexion = conexion

    def obtener_pendiente(self, identificador_reserva: str) -> Pago | None:
        # El índice único parcial garantiza que hay a lo sumo uno.
        fila = self._conexion.execute(
            select(_pagos).where(
                _pagos.c.identificador_reserva == identificador_reserva,
                _pagos.c.estado == EstadoPago.PENDIENTE.value,
            )
        ).one_or_none()
        return self._crear_pago(fila)

    def obtener_por_referencia(self, referencia: str) -> Pago | None:
        fila = self._conexion.execute(
            select(_pagos).where(_pagos.c.referencia == referencia)
        ).one_or_none()
        return self._crear_pago(fila)

    def obtener_ultimo_intento(self, identificador_reserva: str) -> Pago | None:
        fila = self._conexion.execute(
            select(_pagos)
            .where(_pagos.c.identificador_reserva == identificador_reserva)
            .order_by(_pagos.c.creacion.desc(), _pagos.c.numero_intento.desc())
            .limit(1)
        ).one_or_none()
        return self._crear_pago(fila)

    def listar_referencias_reembolso_pendiente(self) -> list[str]:
        filas = self._conexion.execute(
            select(_pagos.c.referencia)
            .where(_pagos.c.estado == EstadoPago.REEMBOLSO_PENDIENTE.value)
            .order_by(_pagos.c.creacion, _pagos.c.referencia)
        )
        return list(filas.scalars())

    def listar_por_evento(self, identificador_evento: str) -> list[Pago]:
        filas = self._conexion.execute(
            select(_pagos)
            .join(_reservas, _pagos.c.identificador_reserva == _reservas.c.identificador)
            .where(
                _reservas.c.identificador_evento == identificador_evento,
                _pagos.c.estado.in_((EstadoPago.APROBADO.value, EstadoPago.PENDIENTE.value)),
            )
        )
        return [self._crear_pago(fila) for fila in filas]

    def agregar(self, pago: Pago) -> None:
        # El bloqueo de la reserva serializa la asignación, incluso si aún no tiene pagos.
        self._conexion.execute(
            select(_reservas.c.identificador)
            .where(_reservas.c.identificador == pago.identificador_reserva)
            .with_for_update(key_share=True)
        )
        ultimo = self._conexion.execute(
            select(func.max(_pagos.c.numero_intento)).where(
                _pagos.c.identificador_reserva == pago.identificador_reserva
            )
        ).scalar_one()
        numero_intento = (ultimo or 0) + 1
        try:
            self._conexion.execute(
                insert(_pagos).values(
                    identificador=pago.identificador,
                    identificador_reserva=pago.identificador_reserva,
                    referencia=pago.referencia,
                    numero_intento=numero_intento,
                    valor=pago.valor,
                    creacion=pago.creacion,
                    estado=pago.estado.value,
                    respuesta_pasarela=pago.respuesta_pasarela,
                    intentos_reembolso=pago.intentos_reembolso,
                )
            )
        except IntegrityError as error:
            # Otro intento de la misma reserva guardó antes su pago pendiente (escenarios 4
            # y 5). Se traduce a un error del núcleo (ADR-010): la unidad de trabajo revierte
            # y la web muestra el rechazo. Cualquier otra violación sigue como está.
            if self._restriccion_violada(error) == _INDICE_UN_PENDIENTE:
                raise ErrorPago("La reserva ya tiene un pago pendiente.") from error
            raise

    def actualizar(self, pago: Pago) -> None:
        # Se actualizan el estado, la hora de respuesta y los intentos de reembolso. La
        # referencia, el valor y la creación del pago no cambian después de guardarlo.
        self._conexion.execute(
            update(_pagos)
            .where(_pagos.c.identificador == pago.identificador)
            .values(
                estado=pago.estado.value,
                respuesta_pasarela=pago.respuesta_pasarela,
                intentos_reembolso=pago.intentos_reembolso,
            )
        )

    @staticmethod
    def _crear_pago(fila: Row | None) -> Pago | None:
        if fila is None:
            return None

        return Pago(
            identificador=fila.identificador,
            identificador_reserva=fila.identificador_reserva,
            referencia=fila.referencia,
            valor=fila.valor,
            creacion=fila.creacion,
            estado=EstadoPago(fila.estado),
            respuesta_pasarela=fila.respuesta_pasarela,
            intentos_reembolso=fila.intentos_reembolso,
            numero_intento=fila.numero_intento,
        )

    @staticmethod
    def _restriccion_violada(error: IntegrityError) -> str | None:
        # psycopg informa en el diagnóstico el nombre del índice o la restricción violada.
        diagnostico = getattr(error.orig, "diag", None)
        return getattr(diagnostico, "constraint_name", None)
