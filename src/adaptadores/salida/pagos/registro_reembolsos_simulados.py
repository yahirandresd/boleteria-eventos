from sqlalchemy import Engine, column, table
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError

from hexagono.errores.error_pago import ErrorPago

_reembolsos = table("reembolsos_simulados", column("referencia"))


class RegistroReembolsosSimulados:
    """La fila persistida representa el desembolso de la pasarela simulada."""

    def __init__(self, motor: Engine) -> None:
        self._motor = motor

    def __call__(self, referencia: str) -> bool:
        insercion = (
            insert(_reembolsos).values(referencia=referencia)
            .on_conflict_do_nothing(index_elements=[_reembolsos.c.referencia])
            .returning(_reembolsos.c.referencia)
        )
        try:
            with self._motor.begin() as conexion:
                return conexion.execute(insercion).scalar_one_or_none() is not None
        except SQLAlchemyError as error:
            raise ErrorPago("No se pudo aplicar el reembolso simulado.") from error
