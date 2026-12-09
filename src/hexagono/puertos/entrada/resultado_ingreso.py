from dataclasses import dataclass


@dataclass
class ResultadoIngreso:
    """Usuario que inició sesión correctamente."""

    usuario: str
