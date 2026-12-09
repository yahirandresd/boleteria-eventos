from sqlalchemy import Connection, column, insert, select, table, update

from hexagono.dominio.boleta import Boleta
from hexagono.dominio.estado_boleta import EstadoBoleta
from hexagono.puertos.salida.repositorio_boletas import RepositorioBoletas

_boletas = table(
    "boletas",
    column("identificador"),
    column("identificador_reserva"),
    column("codigo"),
    column("qr"),
    column("valor"),
    column("estado"),
)


class RepositorioBoletasPostgresql(RepositorioBoletas):
    def __init__(self, conexion: Connection) -> None:
        self._conexion = conexion

    def agregar_juego(self, boletas: tuple[Boleta, ...]) -> None:
        if not boletas:
            return

        valores = [
            {
                "identificador_reserva": boleta.identificador_reserva,
                "codigo": boleta.codigo,
                "qr": boleta.qr,
                "valor": boleta.valor,
                "estado": boleta.estado.value,
            }
            for boleta in boletas
        ]
        self._conexion.execute(insert(_boletas).values(valores))

    def existe_codigo(self, codigo: str) -> bool:
        coincidencia = select(_boletas.c.identificador).where(_boletas.c.codigo == codigo)
        return self._conexion.execute(select(coincidencia.exists())).scalar_one()

    def listar_vigentes_por_reserva(self, identificador_reserva: str) -> list[Boleta]:
        filas = self._conexion.execute(
            select(_boletas)
            .where(
                _boletas.c.identificador_reserva == identificador_reserva,
                _boletas.c.estado == EstadoBoleta.EMITIDA.value,
            )
            .order_by(_boletas.c.identificador)
        )
        return [
            Boleta(
                identificador=fila.identificador,
                identificador_reserva=fila.identificador_reserva,
                codigo=fila.codigo,
                qr=fila.qr,
                valor=fila.valor,
                estado=EstadoBoleta(fila.estado),
            )
            for fila in filas
        ]

    def actualizar_estado(self, boleta: Boleta) -> None:
        # Solo se escribe el estado: el código, el QR y el valor se conservan al anularla.
        # El servicio ya bloqueó el evento en esta misma unidad de trabajo, que confirma
        # el cambio junto con el de las reservas y los pagos (ADR-004, ADR-005).
        self._conexion.execute(
            update(_boletas)
            .where(_boletas.c.identificador == boleta.identificador)
            .values(estado=boleta.estado.value)
        )
