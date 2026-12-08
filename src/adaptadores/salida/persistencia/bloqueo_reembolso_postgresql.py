from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, text

_CLAVE = "hashtextextended('reembolso:' || :referencia, 0)"


class BloqueoReembolsoPostgresql:
    """Serializa los intentos de una referencia sin bloquear la fila del evento."""

    def __init__(self, motor: Engine) -> None:
        self._motor = motor

    @contextmanager
    def __call__(self, referencia: str) -> Iterator[bool]:
        parametros = {"referencia": referencia}
        with self._motor.connect() as conexion:
            adquirido = conexion.execute(
                text(f"SELECT pg_try_advisory_lock({_CLAVE})"), parametros
            ).scalar_one()
            try:
                conexion.commit()
                yield adquirido
            finally:
                if adquirido:
                    try:
                        # El bloqueo de sesión sobrevive a los commits y al retorno al pool.
                        conexion.rollback()
                        conexion.execute(text(f"SELECT pg_advisory_unlock({_CLAVE})"), parametros)
                        conexion.commit()
                    except BaseException:
                        conexion.invalidate()
                        raise
