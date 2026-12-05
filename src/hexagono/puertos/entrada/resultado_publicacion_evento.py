from dataclasses import dataclass


@dataclass
class ResultadoPublicacionEvento:
    """Identificador, nombre y estado del evento después de publicarlo."""

    identificador_evento: str
    nombre: str
    estado: str
