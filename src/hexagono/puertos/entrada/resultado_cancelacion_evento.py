from dataclasses import dataclass


@dataclass
class ResultadoCancelacionEvento:
    """Resumen de la cancelación y de los reembolsos solicitados."""

    identificador_evento: str
    nombre: str
    estado: str
    reembolsos_solicitados: int
    reembolsos_pendientes: int
